-- Separate v1 poll protocol. Votes are availability, never event signups.
-- Event creation is an explicit separate action using the reserved canonical key.
local _,ns=...
local DAY=86400
local function Public(v) return not (issecretvalue and issecretvalue(v)) end
local function Int(v,lo,hi) return Public(v) and type(v)=='number' and v==v and v>=lo and v<=hi and v%1==0 end
local function Text(v,n) return Public(v) and type(v)=='string' and #v>0 and #v<=n and not v:find('[%c|]') and v:find('%S') end
local function Count(t) local n=0 for _ in pairs(t) do n=n+1 end return n end
local function Clone(r)
  local out={}; for k,v in pairs(r) do if type(v)=='table' then out[k]=Clone(v) else out[k]=v end end; return out
end
local function Store()
  local guild=ns.GuildKey()
  if not guild or not ns.cdb or not ns.Member(ns.me) then return end
  ns.cdb.activityPolls=ns.cdb.activityPolls or {}
  local s=ns.cdb.activityPolls[guild]
  if not s then s={polls={},votes={},conflicts={},voteConflicts={}}; ns.cdb.activityPolls[guild]=s end
  return s,guild
end
local function Changed() if ns.RefreshActivityPolls then ns.RefreshActivityPolls() end end
local function Poll(id,r)
  if type(id)~='string' or #id>180 or type(r)~='table' or not Text(r.owner,80) or not ns.Member(r.owner)
    or id:sub(1,#r.owner+3)~=r.owner..'\031P:' or not Text(r.title,80)
    or not Int(r.created,ns.Now()-30*DAY,ns.Now()+300) or not Int(r.changedAt,r.created,ns.Now()+300)
    or not Int(r.revision,1,1000000) or not Int(r.generation,1,r.revision)
    or not Int(r.minutes,15,480) or not Int(r.capacity,2,40) or type(r.slots)~='table'
    or #r.slots<2 or #r.slots>5 or Count(r.slots)~=#r.slots
    or (r.status~='open' and r.status~='approved' and r.status~='cancelled') then return end
  local slots,selected={},false
  for i,v in ipairs(r.slots) do
    if not Int(v,r.created+60,r.created+28*DAY) or i>1 and v<=r.slots[i-1] then return end
    slots[i]=v; if r.selected==v then selected=true end
  end
  if r.status=='approved' then if not selected then return end elseif r.selected~=nil then return end
  return {owner=r.owner,title=r.title,created=r.created,changedAt=r.changedAt,revision=r.revision,generation=r.generation,
    minutes=r.minutes,capacity=r.capacity,slots=slots,status=r.status,selected=r.selected}
end
local function Fingerprint(r)
  return table.concat({r.owner,r.title,r.created,r.changedAt,r.revision,r.generation,r.minutes,r.capacity,
    table.concat(r.slots,','),r.status,tostring(r.selected)},'\030')
end
local function Vote(id,r,p)
  if type(id)~='string' or type(r)~='table' or not Text(r.who,80) or not ns.Member(r.who)
    or type(r.poll)~='string' or id~=r.poll..'\030'..r.who or not p or not ns.Member(p.owner) or p.status~='open'
    or r.generation~=p.generation or not Int(r.sequence,1,1000000)
    or not Int(r.changedAt,p.created,ns.Now()+300) or type(r.choices)~='table' or Count(r.choices)>5 then return end
  local choices={}
  for at,value in pairs(r.choices) do
    local found=false; for _,slot in ipairs(p.slots) do if at==slot then found=true end end
    if not found or (value~='yes' and value~='maybe' and value~='no') then return end
    choices[at]=value
  end
  return {who=r.who,poll=r.poll,generation=r.generation,sequence=r.sequence,changedAt=r.changedAt,choices=choices}
end
local function VotePrint(r,p)
  local out={r.who,r.poll,r.generation,r.sequence,r.changedAt}
  for _,slot in ipairs(p.slots) do out[#out+1]=r.choices[slot] or '?' end
  return table.concat(out,'\030')
end
local function Merge(sender,b,channel)
  if channel~='GUILD' or not ns.Member(sender) or type(b)~='table' or b.schema~=1 then return false end
  local s,guild=Store(); if not s or b.guild~=guild then return false end
  if b.kind=='poll' then
    local r=Poll(b.id,b.record); if not r or r.owner~=sender then return false end
    local cur=s.polls[b.id]
    if cur then
      if cur.owner~=r.owner or cur.created~=r.created then return false end
      if r.revision==cur.revision then
        if Fingerprint(cur)~=Fingerprint(r) then s.conflicts[b.id]=true; Changed() end
        return false
      end
      if cur.status~='open' or r.revision<cur.revision and r.status~='open' then
        if r.revision>cur.revision or r.status~='open' then s.conflicts[b.id]=true; Changed() end
        return false
      end
      if r.revision<cur.revision or r.generation<cur.generation then return false end
      -- Same generation cannot silently replace the times/title voters saw.
      if r.generation==cur.generation and (r.title~=cur.title or r.minutes~=cur.minutes or r.capacity~=cur.capacity
        or table.concat(r.slots,',')~=table.concat(cur.slots,',')) then return false end
    elseif Count(s.polls)>=200 then return false end
    s.polls[b.id]=r
    -- A fork is not resolved by guessing which later owner record is authoritative.
    Changed(); return true
  elseif b.kind=='vote' then
    local raw=b.record; local p=type(raw)=='table' and s.polls[raw.poll]
    local r=Vote(b.id,raw,p); if not r or r.who~=sender or s.conflicts[r.poll] then return false end
    local cur=s.votes[b.id]
    if cur and cur.generation==r.generation then
      if r.sequence<cur.sequence then return false end
      if r.sequence==cur.sequence then
        if VotePrint(cur,p)~=VotePrint(r,p) then s.voteConflicts[b.id]=true; Changed() end
        return false
      end
    elseif cur and r.generation<cur.generation then return false
    elseif not cur and Count(s.votes)>=2000 then return false end
    s.votes[b.id]=r; s.voteConflicts[b.id]=nil; Changed(); return true
  end
  return false
end
function ns.MergeActivityPoll(sender,b,channel)
  local ok,result=pcall(Merge,sender,b,channel); return ok and result==true
end
ns.comm.p=function(sender,b,channel) ns.MergeActivityPoll(sender,b,channel) end
local function Send(kind,id,r)
  local _,guild=Store(); return ns.Send('p',{schema=1,guild=guild,kind=kind,id=id,record=Clone(r)})
end
local serial=0
function ns.SaveActivityPoll(opts,id,expected)
  local s=Store(); if not s or type(opts)~='table' then return nil,'Guild membership is required.' end
  local cur=id and s.polls[id]
  if id and (not cur or cur.owner~=ns.me or cur.status~='open' or s.conflicts[id] or cur.revision~=expected) then return nil,'Poll changed or is not yours to edit.' end
  if not id then
    if Count(s.polls)>=200 then return nil,'Poll storage is full.' end
    repeat serial=serial+1; id=ns.me..'\031P:'..ns.Now()..':'..math.random(100000,999999)..':'..serial until not s.polls[id]
  end
  local revision=cur and cur.revision+1 or 1
  local r=Poll(id,{owner=ns.me,title=opts.title,created=cur and cur.created or ns.Now(),changedAt=ns.Now(),
    revision=revision,generation=revision,minutes=opts.minutes,capacity=opts.capacity,slots=opts.slots,status='open'})
  if not r then return nil,'Use a title, 2–5 distinct ascending times within 28 days, 15–480 minutes and 2–40 players.' end
  for _,slot in ipairs(r.slots) do if slot<ns.Now()+60 then return nil,'Every proposed time must still be in the future.' end end
  s.polls[id]=r; local queued=Send('poll',id,r); Changed(); return id,queued==false and 'Saved locally; queue refused the share. Use Share my records to retry.' or nil
end
function ns.VoteActivityPoll(id,expected,choices)
  local s=Store(); local p=s and s.polls[id]
  if not p or p.revision~=expected or p.status~='open' or s.conflicts[id] then return nil,'Poll changed; review it before voting.' end
  local key=id..'\030'..ns.me; local cur=s.votes[key]
  local r=Vote(key,{who=ns.me,poll=id,generation=p.generation,sequence=(cur and cur.sequence or 0)+1,changedAt=ns.Now(),choices=choices},p)
  if not r then return nil,'Invalid availability choices.' end
  if not cur and Count(s.votes)>=2000 then return nil,'Vote storage is full.' end
  s.votes[key]=r; s.voteConflicts[key]=nil; local queued=Send('vote',key,r); Changed(); return true,queued==false and 'Vote saved locally; queue refused the share. Use Share my records to retry.' or nil
end
function ns.ActivityPollView(id)
  local s=Store(); local p=s and s.polls[id]; if not p then return end
  local out=Clone(p); out.id=id; out.conflict=s.conflicts[id]==true; out.counts={}; out.mine={}
  for _,slot in ipairs(p.slots) do out.counts[slot]={yes=0,maybe=0,no=0} end
  for key,v in pairs(s.votes) do
    if v.poll==id and v.generation==p.generation and ns.Member(v.who) and not s.voteConflicts[key] then
      for at,value in pairs(v.choices) do if out.counts[at] then out.counts[at][value]=out.counts[at][value]+1 end end
      if v.who==ns.me then out.mine=Clone(v.choices) end
    end
  end
  return out
end
function ns.ActivityPollList()
  local s=Store(); local out={}
  for id,p in pairs(s and s.polls or {}) do if ns.Member(p.owner) and p.created>=ns.Now()-30*DAY then out[#out+1]=ns.ActivityPollView(id) end end
  table.sort(out,function(a,b) if a.created~=b.created then return a.created>b.created end return a.id<b.id end)
  return out
end
-- Explicit organizer approval closes voting. This is not an event commit.
function ns.ApproveActivityPollDraft(id,expected,selected)
  local s=Store(); local p=s and s.polls[id]
  if not p or p.owner~=ns.me or s.conflicts[id] then return nil,'Only the organizer can approve a conflict-free poll.' end
  if p.status=='approved' and p.selected==selected then return ns.ActivityPollDraft(id) end
  if p.status~='open' or p.revision~=expected then return nil,'Poll changed; review before approving.' end
  if not Int(selected,ns.Now()+60,ns.Now()+28*DAY) then return nil,'Choose a future proposed time.' end
  local r=Clone(p); r.status='approved'; r.selected=selected; r.revision=r.revision+1; r.changedAt=ns.Now()
  r=Poll(id,r); if not r then return nil,'Choose a proposed time.' end
  s.polls[id]=r; local queued=Send('poll',id,r); Changed(); return ns.ActivityPollDraft(id),queued==false and 'Draft saved locally; queue refused the share. Use Share my records to retry.' or nil
end
function ns.CancelActivityPoll(id,expected)
  local s=Store(); local p=s and s.polls[id]
  if not p or p.owner~=ns.me or p.status~='open' or p.revision~=expected or s.conflicts[id] then return nil,'Poll changed or cannot be cancelled.' end
  local r=Clone(p); r.status='cancelled'; r.revision=r.revision+1; r.changedAt=ns.Now()
  s.polls[id]=r; local queued=Send('poll',id,r); Changed(); return true,queued==false and 'Cancellation saved locally; queue refused the share. Use Share my records to retry.' or nil
end
-- Immutable approval evidence for the separate idempotent event boundary.
-- No creator argument or caller-supplied event fields are accepted.
function ns.ActivityPollApproval(id,expected)
  local s=Store(); local p=s and s.polls[id]
  if not p or p.status~='approved' or s.conflicts[id] or p.revision~=expected or not Poll(id,p) then return end
  return {schema=1,poll=id,owner=p.owner,created=p.created,approvedAt=p.changedAt,revision=p.revision,
    generation=p.generation,title=p.title,starts=p.selected,minutes=p.minutes,capacity=p.capacity,proposed=Clone(p.slots)}
end
function ns.FlagActivityPollConflict(id)
  local s=Store(); if not s then return end
  s.conflicts[id]=true; Changed()
end
function ns.ActivityPollDraft(id)
  local s,guild=Store(); local p=s and s.polls[id]
  if not p or p.status~='approved' or s.conflicts[id] or not ns.Member(p.owner) then return nil,'No unambiguous approved draft.' end
  if p.selected<ns.Now()+60 then return nil,'The approved time has passed or is too soon.' end
  local final=ns.ActivityPollFinalizationStatus and ns.ActivityPollFinalizationStatus(id,p.revision)
  if final and final.state=='blocked' then return nil,final.reason end
  local recorded=final and final.state=='recorded' or false
  return {schema=1,id=id..':draft',poll=id,guild=guild,owner=p.owner,pollRevision=p.revision,title=p.title,
    starts=p.selected,minutes=p.minutes,capacity=p.capacity,approvedAt=p.changedAt,state=recorded and 'activity_recorded' or 'proposal_only',
    activityCreated=recorded,event=recorded and final.event or nil}
end
-- Explicit repair/share action only; sender-authenticated records cannot be relayed.
function ns.ShareOwnActivityPolls()
  local s=Store(); if not s then return 0 end
  local n,rejected=0,0
  local function Share(kind,id,record) if Send(kind,id,record)==false then rejected=rejected+1 else n=n+1 end end
  for id,p in pairs(s.polls) do if p.owner==ns.me and not s.conflicts[id] and p.created>=ns.Now()-30*DAY then Share('poll',id,p) end end
  for id,v in pairs(s.votes) do
    local p=s.polls[v.poll]
    if v.who==ns.me and p and p.status=='open' and v.generation==p.generation and not s.conflicts[v.poll] and not s.voteConflicts[id] then Share('vote',id,v) end
  end
  return n,rejected
end
