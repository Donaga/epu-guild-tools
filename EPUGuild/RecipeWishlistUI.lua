-- Independent explicit controls. No scans, whispers, requests or purchases on open.
local _,ns=...
local win,selected,page,context= nil,nil,1,nil
local function Current(c) return c and c.character==ns.cdb and c.who==ns.me and c.guild==ns.GuildKey() and c.store==(ns.cdb and ns.cdb.recipeWishlist) end
local function Bind() return {character=ns.cdb,who=ns.me,guild=ns.GuildKey(),store=ns.cdb and ns.cdb.recipeWishlist} end
local function GuardActions()
  local captured=context
  for _,button in ipairs({win.save,win.remove,win.candidate,win.capture,win.previous,win.next,win.refresh}) do
    button.wishAction=button.wishAction or button:GetScript('OnClick')
    button:SetScript('OnClick',function(...)
      if captured~=context or not Current(captured) then
        if not Current(context) then
          selected=nil;page=1;for _,box in ipairs({win.key,win.prof,win.note,win.recipe}) do box:SetText('') end
          win.details:SetText('Private context changed. Reopen to review this character’s wishes.')
        end
        win.status:SetText('Character, guild or wishlist store changed; reopen the private wishlist.');return
      end
      button.wishAction(...)
    end)
  end
end
local function Label(parent,text,x,y,width,size)
  local f=ns.InterfaceFont(parent,size or 12,ns.InterfaceColors.text); f:SetPoint('TOPLEFT',x,-y);f:SetWidth(width);f:SetWordWrap(true);f:SetText(text);return f
end
local function Button(parent,text,x,y,width,fn)
  local b=ns.InterfaceButton(parent,text,width,24);b:SetPoint('TOPLEFT',x,-y);b:SetScript('OnClick',fn);return b
end
local function Input(parent,x,y,width,hint)
  local b=ns.InterfaceInput(parent,width,hint);b:SetPoint('TOPLEFT',x,-y);b:SetAutoFocus(false);return b
end
local function Render()
  if not Current(context) then
    selected=nil;page=1;context=Bind()
    for _,box in ipairs({win.key,win.prof,win.note,win.recipe}) do box:SetText('') end
    win.candidateIndex=nil;win.status:SetText('Current character/context loaded. Private drafts and selection were reset.')
  end
  local list,hidden=ns.RecipeWishList();context.store=ns.cdb and ns.cdb.recipeWishlist;GuardActions();page=math.max(1,math.min(page,math.max(1,#list)))
  local row=list[page];selected=row and row.id
  win.counter:SetText(#list..' relevant wishes; '..hidden..' retained for inactive professions. '..page..' / '..math.max(1,#list))
  local profs={};for id,p in pairs(ns.GuidePlayer().professions) do profs[#profs+1]=ns.GUIDE_PROFESSIONS[id]..'='..id end;table.sort(profs)
  win.professions:SetText('Detected professions: '..table.concat(profs,', '))
  if not row then win.details:SetText('No saved wish for a currently detected profession. Add an item output or named service below.');return end
  win.key:SetText(row.key);win.prof:SetText(tostring(row.professionID));win.note:SetText(row.note or '')
  local lines={row.profession..' / '..row.key,row.localScan.message,
    'Local scan: '..tostring(row.localScan.at or 'unknown')..' epoch. Source status: '..row.sourceStatus..'; exact recipe knowledge: '..row.knowledge,
    row.output.message,'Eligible recorded output/service crafters (not exact recipe-ID matches or guaranteed availability):'}
  local names={} for _,c in ipairs(row.crafters) do names[#names+1]=c.who..' (scan '..c.at..')' end
  lines[#lines+1]=#names>0 and table.concat(names,', ') or 'None with current membership, profession and fresh records.'
  local v=row.evidence
  if v then
    lines[#lines+1]='Native recipe '..v.recipeID..' → base item '..v.item..'; observed '..v.at..' epoch; age '..math.max(0,ns.Now()-v.at)..' seconds.'
    local c=v.context; lines[#lines+1]='Client '..c.version..' build '..c.build..' / interface '..c.interface..' / project '..c.project..' / '..c.locale..'; '..v.contract
    lines[#lines+1]='API: '..v.api..'. Game-reported source (retained observation): '..(v.sourceText or 'Unknown; no verified source text.')
    lines[#lines+1]='Native yield: '..tostring(v.minimum or '?')..'–'..tostring(v.maximum or '?')..'; exact variants remain unverified.'
  else lines[#lines+1]='Source unknown. No Classic/third-party loot table fallback.' end
  if row.lastAttempt and not row.lastAttempt.ok then lines[#lines+1]='Latest capture: '..tostring(row.lastAttempt.reason) end
  win.details:SetText(table.concat(lines,'\n\n'));win.content:SetHeight(math.max(365,win.details:GetStringHeight()+16));win.scroll:SetVerticalScroll(0)
end
function ns.OpenRecipeWishlist()
  if not win then
    win=ns.InterfaceWindow('EPUGuildRecipeWishlist',UIParent,'Private recipe wishlist',820,740)
    Label(win,'Current character only. Saved wishes and source text are private. Nothing is requested, whispered, bought or learned here.',18,46,780)
    win.counter=Label(win,'',18,85,780);win.professions=Label(win,'',18,110,780)
    win.scroll=CreateFrame('ScrollFrame',nil,win,'UIPanelScrollFrameTemplate');win.scroll:SetPoint('TOPLEFT',18,-145);win.scroll:SetSize(760,365)
    win.content=CreateFrame('Frame',nil,win.scroll);win.content:SetWidth(740);win.content:SetHeight(365);win.scroll:SetScrollChild(win.content)
    win.details=Label(win.content,'',0,0,740,11)
    Label(win,'Output key (item:ID or spell:Name) / profession ID / private note',18,520,780)
    win.key=Input(win,18,545,240,'item:ID or spell:Name');win.prof=Input(win,270,545,100,'Profession ID');win.note=Input(win,382,545,410,'Private note')
    win.save=Button(win,'Save wish / note',18,580,140,function() local id,msg=ns.SaveRecipeWish(win.key:GetText(),tonumber(win.prof:GetText()),win.note:GetText());Render();win.status:SetText(msg) end)
    win.remove=Button(win,'Remove wish',170,580,115,function() if selected then ns.RemoveRecipeWish(selected);Render();win.status:SetText('Removed privately.') end end)
    win.candidate=Button(win,'Next guild output',298,580,150,function()
      local rows=ns.RecipeWishCandidates();win.candidateIndex=(win.candidateIndex or 0)%math.max(1,#rows)+1;local c=rows[win.candidateIndex]
      if c then win.key:SetText(c.key);win.prof:SetText(tostring(c.professionID));win.note:SetText('');win.status:SetText('Guild output suggestion only. Save explicitly; this is not evidence that your recipe spell is missing.') end
    end)
    win.recipe=Input(win,18,618,140,'Exact recipe ID')
    win.capture=Button(win,'Capture native source',170,618,180,function()
      local ok,msg=ns.CaptureRecipeWishSource(selected,tonumber(win.recipe:GetText()));Render();win.status:SetText(msg)
    end)
    win.previous=Button(win,'Previous',490,618,90,function()page=page-1;Render()end)
    win.next=Button(win,'Next',592,618,90,function()page=page+1;Render()end)
    win.refresh=Button(win,'Refresh',694,618,98,function()Render()end)
    win.status=Label(win,'Open your own profession window before explicit native capture. Evidence expires after seven days.',18,666,780,11)
  end
  win:Show();Render()
end
local original=SlashCmdList.EPUGUILD
SlashCmdList.EPUGUILD=function(text)
  if type(text)=='string' and text:match('^%s*(.-)%s*$'):lower()=='wishlist' then ns.OpenRecipeWishlist();return end
  return original(text)
end
