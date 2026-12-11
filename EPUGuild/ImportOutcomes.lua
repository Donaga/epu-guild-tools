local ADDON,ns=...
-- Private local observations only: never consulted by import permissions/replay.
local KINDS={request=true,status=true,news=true,news_remove=true,checklist=true,sync_helper=true,guild_invite=true,event_create=true,event_response=true}
local STATES={applied=true,partial=true,no_change=true,rejected=true,pending=true,unknown=true}
local REASONS={data_changed=true,data_partial=true,unchanged=true,handler_pending=true,stale_bridge=true,role_blocked=true,expired_request=true,unsupported_kind=true,already_handled=true,unobserved=true}
local function Readable(v) return not (issecretvalue and issecretvalue(v)) end
local function Text(v,n) return Readable(v) and type(v)=='string' and #v<=n end
function ns.InboxOutcomeSignature(entry)
  if type(entry)~='table' then return end
  local out,keys,total={}, {},0
  for k,v in pairs(entry) do
    if not Text(k,80) then return end
    if k~='bridge' and k~='bridgeIssued' then
      if not Readable(v) then return end
      local value
      if type(v)=='string' and #v<=8000 then value='s'..#v..':'..v
      elseif type(v)=='boolean' then value=v and 'b1' or 'b0'
      elseif type(v)=='number' and v==v and math.abs(v)<=1e15 and v%1==0 then value='n'..string.format('%.0f',v)
      else return end
      total=total+#k+#value;if total>24000 or #keys>=48 then return end
      keys[#keys+1]=k;out[k]=value
    end
  end
  table.sort(keys);local parts={}
  for _,k in ipairs(keys) do local v=out[k];parts[#parts+1]=#k..':'..k..#v..':'..v end
  local s=table.concat(parts,';');local a,b=0,0
  for i=1,#s do local byte=s:byte(i);a=(a*131+byte)%4294967296;b=(b*257+byte)%4294967296 end
  return string.format('%.0f-%.0f-%d',a,b,#s)
end
local function Target(e)
  local g=ns.G();local c=ns.CasualStore and ns.CasualStore();local p=ns.PlanningStore and ns.PlanningStore()
  if not g then return end
  if e.kind=='request' and Text(e.id,180) then return g.requests['d-'..e.id] end
  if e.kind=='status' and Text(e.rid,180) then return g.requests[e.rid] end
  if e.kind=='news' or e.kind=='news_remove' then local news=ns.GuildStore();return news and news.news[e.nid or ('d-'..e.id)] end
  if e.kind=='guild_invite' and c and Text(e.source,180) then return c.inviteRequests[e.source] end
  if e.kind=='event_create' and c and Text(e.who,80) then return c.guildEvents[e.who..'\031'..e.id] end
  if e.kind=='event_response' and c and Text(e.event,180) and Text(e.who,80) then return c.eventResponses[e.event..'\030'..e.who] end
  if e.kind=='sync_helper' and c and Text(e.who,80) then return c.syncHelpers[ns.Member(e.who) or e.who] end
  if e.kind=='checklist' and p and Text(e.who,80) and Text(e.step,80) then return p.onboarding[(ns.Member(e.who) or e.who)..'\031'..e.step] end
end
local function Snapshot(e)
  local ok,value=pcall(function() return ns.Canonical(Target(e)) end)
  return ok and value or nil
end
function ns.BeginInboxOutcome(e)
  if not ns.db or not Text(e.id,180) or not Text(e.kind,40) then return end
  return {guild=ns.GuildKey(),character=ns.me,signature=ns.InboxOutcomeSignature(e),before=Snapshot(e)}
end
local function Store()
  local s=ns.db.importOutcomes
  if type(s)=='table' and (not Readable(s.v) or s.v~=1) then return end -- preserve unsupported/future schema
  if type(s)~='table' or type(s.rows)~='table' then s={v=1,rows={}};ns.db.importOutcomes=s end
  -- Keep only recent, structurally readable records; cap globally, not per guild.
  local rows={}
  for index,r in ipairs(s.rows) do
    if index>400 then break end
    if type(r)=='table' and Readable(r.at) and type(r.at)=='number' and r.at<=ns.Now()+300 and r.at>=ns.Now()-30*86400
      and Text(r.guild,180) and Text(r.character,80) and Text(r.id,180) and Text(r.kind,40) and Text(r.signature,80)
      and Text(r.state,30) and STATES[r.state] and Text(r.reason,40) and REASONS[r.reason] and Readable(r.handled) and type(r.handled)=='boolean'
      and Text(r.next,30) and (r.next=='none' or r.next=='fulfil_manual' or r.next=='invite_manual' or r.next=='calendar_manual') then
      rows[#rows+1]={guild=r.guild,character=r.character,id=r.id,kind=r.kind,signature=r.signature,at=r.at,state=r.state,reason=r.reason,handled=r.handled,next=r.next}
    end
    if #rows>=200 then break end
  end
  s.rows=rows;return rows
end
function ns.FinishInboxOutcome(e,before,handled,reason)
  if not ns.db or type(before)~='table' or not before.signature or before.guild~=ns.GuildKey() or before.character~=ns.me then return end
  local rows=Store();if not rows then return end;local state,code='unknown','unobserved';local after=Snapshot(e)
  if reason=='already_handled' then
    for _,r in ipairs(rows) do if r.guild==before.guild and r.character==ns.me and r.id==e.id and r.signature==before.signature then return end end
    code='already_handled'
  elseif reason and REASONS[reason] then
    code=reason;state=(reason=='role_blocked' or reason=='stale_bridge' or reason=='expired_request') and 'rejected' or 'unknown'
  elseif before.before and after and before.before~=after then state=handled and 'applied' or 'partial';code=handled and 'data_changed' or 'data_partial'
  elseif handled and KINDS[e.kind] and before.before and after then state='no_change';code='unchanged'
  elseif not handled then state='pending';code='handler_pending' end
  local nextStep=(e.kind=='guild_invite' and 'invite_manual' or e.kind=='event_create' and 'calendar_manual' or e.kind=='request' and 'fulfil_manual' or 'none')
  local record={guild=before.guild,character=ns.me,id=e.id,signature=before.signature,kind=KINDS[e.kind] and e.kind or 'unknown',at=ns.Now(),state=state,reason=code,handled=handled==true,next=nextStep}
  for i=#rows,1,-1 do local r=rows[i];if r.guild==record.guild and r.character==record.character and r.id==record.id then table.remove(rows,i) end end
  table.insert(rows,1,record);while #rows>200 do table.remove(rows) end
end
