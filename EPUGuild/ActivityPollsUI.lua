-- Independent window; activity creation requires a separate explicit confirmation.
local _,ns=...
local win,selected,pending,createPreview,viewContext
local function Context() return {owner=ns.me,character=ns.cdb,guild=ns.GuildKey()} end
local function Current(c) return c and c.owner==ns.me and c.character==ns.cdb and c.guild==ns.GuildKey() end
local white={0.92,0.92,0.94}; local muted={0.7,0.73,0.78}
local function Label(parent,text,x,y,w,size)
  local f=ns.InterfaceFont(parent,size or 12,white); f:SetPoint('TOPLEFT',x,-y); f:SetWidth(w); f:SetWordWrap(true); f:SetText(text); return f
end
local function Button(parent,text,x,y,w,fn)
  local b=ns.InterfaceButton(parent,text,w,24); b:SetPoint('TOPLEFT',x,-y); b:SetScript('OnClick',fn); return b
end
local function Input(parent,x,y,w,placeholder)
  local b=ns.InterfaceInput(parent,w,placeholder); b:SetPoint('TOPLEFT',x,-y); b:SetAutoFocus(false); return b
end
local function Status(message) win.message:SetText(message or '') end
local function TimeText(at)
  local p=ns.EventTimePreview(at)
  return p and (p.viewerLocal..' local | '..p.utc..'\nRealm: '..p.server..' ('..p.serverBasis..')') or 'Time unavailable'
end
local function FormOptions()
  local slots={}
  for _,box in ipairs(win.new.times) do
    local value=box:GetText():match('^%s*(.-)%s*$')
    if value~='' then
      local wall,occurrence=value:match('^(.-)%s+(earlier)$')
      if not wall then wall,occurrence=value:match('^(.-)%s+(later)$') end
      local at=ns.ParseEventLocal(wall or value,occurrence)
      if not at then return nil,'Invalid or ambiguous local time. For a repeated DST time append earlier or later.' end
      slots[#slots+1]=at
    end
  end
  table.sort(slots)
  if #slots<2 then return nil,'Enter at least two proposed local times.' end
  return {title=win.new.title:GetText(),minutes=tonumber(win.new.minutes:GetText()),capacity=tonumber(win.new.capacity:GetText()),slots=slots}
end
local function OptionsKey(o) return ns.Serialize(o) end
local function Render()
  if not win or not win:IsShown() then return end
  viewContext=Context(); pending=nil; win.confirm:Hide(); win.finalize:Hide(); win.approval:SetText('')
  local context=viewContext
  local list=ns.ActivityPollList(); local p
  for _,item in ipairs(list) do if item.id==selected then p=item end end
  if not p then p=list[1]; selected=p and p.id end
  win.detail:Show(); win.new:Hide()
  win.heading:SetText(p and (p.title..' — '..p.owner..' — '..p.status) or 'No shared polls received')
  win.summary:SetText(p and (p.conflict and 'Conflicting organizer revisions. Handoff blocked; create a new poll.' or 'Received votes only; missing votes are unknown. Availability is not a signup. Activity creation requires explicit organizer confirmation.')
    or 'Create a poll or ask its organizer to use Share my records. There is no automatic relay or delivery receipt.')
  for i,row in ipairs(win.slots) do
    local at=p and p.slots[i]
    row:SetShown(at~=nil)
    if at then
      local n=p.counts[at]; row.text:SetText(TimeText(at))
      row.count:SetText('Yes '..n.yes..' · Maybe '..n.maybe..' · No '..n.no..' · Mine: '..(p.mine[at] or 'not voted'))
      for j,value in ipairs({'yes','maybe','no'}) do
        local b=row.votes[j]; b:SetShown(p.status=='open' and not p.conflict)
        local id,rev=p.id,p.revision
        b:SetScript('OnClick',function()
          if not Current(context) then Render(); Status('Character or guild changed; review this poll again.'); return end
          local current=ns.ActivityPollView(id); local choices=current and current.mine or {}; choices[at]=value
          local ok,err=ns.VoteActivityPoll(id,rev,choices); Status(err or (ok and 'Vote queued for guild delivery; no receipt is available.'))
        end)
      end
      row.choose:SetShown(p.owner==ns.me and p.status=='open' and not p.conflict)
      local id,rev=p.id,p.revision
      row.choose:SetScript('OnClick',function()
        if not Current(context) then Render(); return end
        pending={id=id,revision=rev,at=at,context=context}
        win.approval:SetText('Approve this time as a draft only? '..TimeText(at)..'\nCloses voting. Does not create or publish an activity, send chat, copy a calendar event or sign anyone up.')
        win.confirm:SetLabel('Approve draft only'); win.confirm:Show()
      end)
    end
  end
  win.cancel:SetShown(p and p.owner==ns.me and p.status=='open' and not p.conflict)
  local id,rev=p and p.id,p and p.revision
  win.cancel:SetScript('OnClick',function() if not Current(context) then Render(); return end; local ok,err=ns.CancelActivityPoll(id,rev); Status(err or (ok and 'Poll cancellation queued.')) end)
  win.draft:Hide()
  if p and p.status=='approved' and not p.conflict then
    local d,reason=ns.ActivityPollDraft(p.id)
    if d then
      win.draft:SetText((d.activityCreated and 'EPU activity recorded locally — ' or 'Approved proposal — ')..TimeText(d.starts)..
        (d.activityCreated and '\nVotes are not signups. Guild delivery is unconfirmed.' or '\nCreate activity requires another confirmation. No signups or chat/calendar publication.'))
      win.draft:Show()
      if d.activityCreated then
        win.summary:SetText('One canonical activity is recorded locally. Votes remain separate from signups; delivery is unconfirmed.')
        win.finalize:SetLabel('Open activity'); win.finalize:Show()
        win.finalize:SetScript('OnClick',function() if not Current(context) then Render(); return end; local current=ns.ActivityPollDraft(d.poll); if not current or current.event~=d.event then Render(); return end; ns.UI:Show(); ns.UI:OpenDetails('event',d.event) end)
      elseif p.owner==ns.me then
        win.finalize:SetLabel('Create activity...'); win.finalize:Show()
        local id,revision=p.id,p.revision
        win.finalize:SetScript('OnClick',function()
          if not Current(context) then Render(); return end
          pending={id=id,revision=revision,finalize=true,context=context}; win.finalize:Hide(); win.draft:Hide()
          win.approval:SetText('Create the EPU activity at this approved time? '..TimeText(d.starts)..'\nOne fixed event identity. Votes do not sign anyone up. No chat or calendar action.')
          win.confirm:SetLabel('Confirm create'); win.confirm:Show()
        end)
      end
    else
      win.draft:SetText(reason or 'Activity evidence unavailable.'); win.draft:Show()
    end
  end
end
function ns.RefreshActivityPolls() if win and win:IsShown() and not win.new:IsShown() then Render() end end
function ns.OpenActivityPolls()
  if win then win:Show(); Render(); return end
  win=ns.InterfaceWindow('EPUGuildActivityPolls',UIParent,'Event-time availability polls',780,650)
  win.message=Label(win,'',16,610,744,11)
  win.new=CreateFrame('Frame',nil,win); win.new:SetAllPoints(); win.new:Hide()
  win.detail=CreateFrame('Frame',nil,win); win.detail:SetAllPoints()
  win.create=Button(win,'New poll',16,44,100,function() pending=nil; createPreview=nil; win.detail:Hide(); win.new:Show(); win.new.share:Hide(); Status('Times are entered in your local timezone. Nothing is shared until confirmation.') end)
  Button(win,'Previous',124,44,90,function()
    local list=ns.ActivityPollList(); for i,p in ipairs(list) do if p.id==selected then selected=list[i==1 and #list or i-1].id; break end end; Render()
  end)
  Button(win,'Next',222,44,70,function()
    local list=ns.ActivityPollList(); for i,p in ipairs(list) do if p.id==selected then selected=list[i==#list and 1 or i+1].id; break end end; Render()
  end)
  Button(win,'Refresh view',300,44,110,function() Render(); Status('Showing local records. Refresh does not request or publish records.') end)
  Button(win,'Share my records',418,44,150,function() if not Current(viewContext) then Render(); Status('Character or guild changed; review before sharing.'); return end; local n,rejected=ns.ShareOwnActivityPolls(); Status(n..' own records queued; '..(rejected or 0)..' refused. Other members must share their own records; no delivery receipt.') end)
  win.heading=Label(win.detail,'',16,82,744,14)
  win.summary=Label(win.detail,'',16,110,744,11)
  win.slots={}
  for i=1,5 do
    local row=CreateFrame('Frame',nil,win.detail); row:SetSize(744,76); row:SetPoint('TOPLEFT',16,-(148+(i-1)*76)); win.slots[i]=row
    row.text=Label(row,'',0,0,550,11); row.count=Label(row,'',0,38,430,11); row.votes={}
    for j,value in ipairs({'Yes','Maybe','No'}) do row.votes[j]=Button(row,value,436+(j-1)*62,38,58,function() end) end
    row.choose=Button(row,'Choose time',628,38,110,function() end)
  end
  win.cancel=Button(win.detail,'Cancel poll',16,540,110,function() end)
  win.approval=Label(win.detail,'',138,535,600,11)
  win.confirm=Button(win.detail,'Approve draft only',16,576,150,function()
    local p=pending; if not p then return end
    if not Current(p.context) then Render(); Status('Character or guild changed; review approval again.'); return end
    if p.finalize then
      local id,message=ns.CreateGuildEventFromPoll(p.id,p.revision); Render(); Status(message or (id and 'Activity recorded locally; delivery unconfirmed.'))
    else
      local d,err=ns.ApproveActivityPollDraft(p.id,p.revision,p.at); Render(); Status(err or (d and 'Draft approved; no activity created. Sharing queued, not delivery-confirmed.'))
    end
  end); win.confirm:Hide()
  win.finalize=Button(win.detail,'Create activity...',16,576,150,function() end); win.finalize:Hide()
  win.draft=Label(win.detail,'',180,535,580,11)
  Label(win.new,'Poll title (shared with guild members)',16,88,700); win.new.title=Input(win.new,16,110,650,'Poll title')
  Label(win.new,'Duration in minutes / planned player count',16,146,700)
  win.new.minutes=Input(win.new,16,168,120,'Minutes'); win.new.minutes:SetText('60')
  win.new.capacity=Input(win.new,150,168,120,'Players'); win.new.capacity:SetText('5')
  Label(win.new,'2 or 3 local times: YYYY-MM-DD HH:MM. Append earlier/later for a repeated DST hour.',16,206,730)
  win.new.times={}
  for i=1,3 do win.new.times[i]=Input(win.new,16,230+(i-1)*36,650,'YYYY-MM-DD HH:MM') end
  win.new.preview=Label(win.new,'',16,390,730,12)
  win.new.review=Button(win.new,'Review proposed times',16,346,190,function()
    local o,err=FormOptions(); if not o then createPreview=nil; win.new.share:Hide(); Status(err); return end
    createPreview={key=OptionsKey(o),context=Context()}; local lines={}
    for _,at in ipairs(o.slots) do lines[#lines+1]=TimeText(at) end
    win.new.preview:SetText(table.concat(lines,'\n\n')); win.new.share:Show(); Status('Review each local/UTC instant. Realm uses the current offset, not future DST evidence.')
  end)
  win.new.share=Button(win.new,'Share poll',16,564,140,function()
    local o,err=FormOptions()
    if not o or not createPreview or not Current(createPreview.context) or createPreview.key~=OptionsKey(o) then win.new.share:Hide(); Status(err or 'Form changed; review the proposed times again.'); return end
    local id,why=ns.SaveActivityPoll(o)
    if id then selected=id; Render(); Status(why or 'Poll queued for guild delivery. Votes are not signups; delivery is unconfirmed.') else Status(why) end
  end); win.new.share:Hide()
  win:SetScript('OnHide',function() pending=nil; createPreview=nil end)
  win:Show(); Render()
end
local slash=SlashCmdList.EPUGUILD
SlashCmdList.EPUGUILD=function(message)
  if type(message)=='string' and message:lower():match('^%s*polls%s*$') then ns.OpenActivityPolls(); return end
  return slash(message)
end
