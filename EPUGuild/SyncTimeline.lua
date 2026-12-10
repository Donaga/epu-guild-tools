local ADDON,ns=...
-- Read-only current-character observations. Loaded companion reports are not
-- independently authenticated in Lua and never become action authority.
local states={applied=true,partial=true,no_change=true,rejected=true,pending=true,unknown=true}
local kinds={unknown='Unknown companion action',request='Bank request',status='Request status',news='Announcement',news_remove='Announcement removal',checklist='Checklist',sync_helper='Helper grant',guild_invite='Guild invite request',event_create='Event creation',event_response='Event signup'}
local reasons={data_changed=true,data_partial=true,unchanged=true,handler_pending=true,stale_bridge=true,role_blocked=true,expired_request=true,unsupported_kind=true,already_handled=true,unobserved=true}
local fields={'id','signature','kind','at','state','reason','handled','next'}
local function Public(v) return not (issecretvalue and issecretvalue(v)) end
local function Text(v,n) return Public(v) and type(v)=='string' and #v<=n end
local function Stamp(v) return Public(v) and type(v)=='number' and v==v and v>=ns.Now()-30*86400 and v<=ns.Now()+300 end
local function Row(r)
  if type(r)~='table' or not Text(r.id,180) or not Text(r.signature,80) or not Text(r.kind,40) or not kinds[r.kind]
    or not Text(r.state,30) or not states[r.state] or not Text(r.reason,40) or not reasons[r.reason] or not Stamp(r.at)
    or not Public(r.handled) or type(r.handled)~='boolean' or not Text(r.next,30) then return false end
  local expected={applied='data_changed',partial='data_partial',no_change='unchanged',pending='handler_pending'}
  if expected[r.state] and r.reason~=expected[r.state] then return false end
  if r.state=='rejected' and r.reason~='stale_bridge' and r.reason~='role_blocked' and r.reason~='expired_request' then return false end
  if r.state=='unknown' and r.reason~='unsupported_kind' and r.reason~='already_handled' and r.reason~='unobserved' then return false end
  if (r.state=='applied' or r.state=='no_change') and not r.handled or (r.state=='partial' or r.state=='pending') and r.handled then return false end
  return r.next==({guild_invite='invite_manual',event_create='calendar_manual',request='fulfil_manual'})[r.kind] or r.next=='none' and r.kind~='guild_invite' and r.kind~='event_create' and r.kind~='request'
end
local function Token(r)
  local out={};for _,key in ipairs(fields) do out[key]=r[key] end;return ns.Canonical(out)
end
local function Metadata(guild)
  local d=EPUGuildInboxDrop;local m=type(d)=='table' and d.importEvidence
  if type(m)~='table' or not Public(m.v) or m.v~=1 or not Text(m.guild,180) or m.guild~=guild or not Text(m.character,80) or m.character~=ns.me
    or not Stamp(m.written) or not Stamp(m.submitted) or not Public(m.upload_sequence) or not ns.PositiveInt(m.upload_sequence,1e15) or type(m.actions)~='table' or #m.actions>200 then return end
  local allowed={v=true,guild=true,character=true,written=true,submitted=true,upload_sequence=true,actions=true}
  for key in pairs(m) do if not Text(key,40) or not allowed[key] then return end end
  local records={}
  for index,r in pairs(m.actions) do
    if type(index)~='number' or index%1~=0 or index<1 or index>#m.actions or not Row(r) then return end
    for key in pairs(r) do
      local known=key=='bot_received';for _,field in ipairs(fields) do if key==field then known=true end end
      if not known then return end
    end
    if not Public(r.bot_received) then return end
    if r.bot_received~=nil and (not Stamp(r.bot_received) or ns.Now()-r.bot_received>86400) then return end
    local token=Token(r);if records[token] then return end
    records[token]={submitted=m.submitted,sequence=m.upload_sequence,received=r.bot_received,written=m.written}
  end
  return records
end
function ns.SyncTimelineRows()
  if not ns.db or not ns.me or (not ns.IsTrusted(ns.me) and not (ns.IsSyncHelper and ns.IsSyncHelper(ns.me))) then return {},'permission' end
  local guild=ns.GuildKey();local s=ns.db.importOutcomes
  if not guild or type(s)~='table' or not Public(s.v) or s.v~=1 or type(s.rows)~='table' then return {},'empty' end
  local metadata=Metadata(guild);local rows={}
  for index,r in ipairs(s.rows) do
    if index>400 or #rows>=200 then break end
    if type(r)=='table' and Text(r.guild,180) and r.guild==guild and Text(r.character,80) and r.character==ns.me and Row(r) then
      local report=metadata and metadata[Token(r)]
      rows[#rows+1]={kind=r.kind,label=kinds[r.kind],at=r.at,state=r.state,reason=r.reason,handled=r.handled,next=r.next,
        submitted=report and report.submitted,bot_received=report and report.received,loaded_report=report and report.written,
        upload_sequence=report and report.sequence}
    end
  end
  table.sort(rows,function(a,b) if a.at~=b.at then return a.at>b.at end;return a.kind<b.kind end)
  return rows,metadata and 'loaded_report' or 'local_only'
end
