local ADDON,ns=...
-- Isolated session-only, sender-owned opt-in advertisements. Uppercase M is
-- reserved for this schema; lowercase p is the separate time-poll protocol.
local KIND,SCHEMA,LEASE,CAP='M',1,90,1000
local channelAvailable=ns.comm[KIND]==nil
ns.MentorMatchingUnavailable=not channelAvailable
ns.MENTOR_COMM_KIND=KIND;ns.MENTOR_SCHEMA=SCHEMA
ns.MENTOR_LANGUAGES={en='English',es='Spanish',fr='French',de='German',pt='Portuguese',it='Italian',pl='Polish',ru='Russian',ko='Korean',zh='Chinese',ja='Japanese'}
local profiles,guild,profileCount,lastPublish,lastQuery={},nil,0,-math.huge,-math.huge
local owner,character
local function Public(v) return not (issecretvalue and issecretvalue(v)) end
local function Int(v,a,b) return Public(v) and type(v)=='number' and v==v and v>=a and v<=b and v%1==0 end
local function Reset()
  local current=ns.GuildKey()
  if guild~=current or owner~=ns.me or character~=ns.cdb then profiles={};profileCount=0;guild=current;owner=ns.me;character=ns.cdb;lastPublish=-math.huge;lastQuery=-math.huge;ns.CancelEphemeral('mentor-profile');ns.CancelEphemeral('mentor-query') end
end
local function Member(who)
  return Public(who) and type(who)=='string' and #who<=80 and ns.Member(who)==who
end
local function Online(who) return Member(who) and (who==ns.me or (ns.roster[who] or {}).online==true) end
local function Active(row)
  return row and not row.conflict and not row.packet.o and row.packet.e>ns.Now() and (row.who==ns.me or GetTime()-row.seenAt<=LEASE) and Online(row.who)
end
local function Copy(packet)
  local out={};for key,value in pairs(packet) do out[key]=value end;return out
end
local function Fit(packet) return #('S'..KIND..ns.Serialize(packet))<=250 end
local function Valid(packet)
  if type(packet)~='table' or packet.v~=SCHEMA or not Public(packet.g) or packet.g~=guild then return false end
  local keys,count={},0
  for key in pairs(packet) do count=count+1;keys[key]=true end
  if packet.q==true then return count==3 and keys.v and keys.g and keys.q and Fit(packet) end
  if not Int(packet.t,math.max(0,ns.Now()-14400),ns.Now()+300) or type(packet.o)~='boolean' then return false end
  if packet.o then return count==4 and keys.v and keys.g and keys.t and keys.o and Fit(packet) end
  local allowed={v=true,g=true,t=true,o=true,m=true,b=true,s=true,e=true,c=true,p=true,l=true}
  for key in pairs(keys) do if not allowed[key] then return false end end
  return (packet.m=='m' or packet.m=='l' or packet.m=='b')
    and Int(packet.b,math.max(0,ns.Now()-14400),ns.Now()+300)
    and Int(packet.s,packet.b,packet.b+13500) and Int(packet.e,packet.s+900,packet.b+14400)
    and packet.e>ns.Now() and packet.t>=packet.b
    and (packet.c==nil or type(packet.c)=='string' and ns.GUIDE_SPECS[packet.c]~=nil)
    and (packet.p==nil or Int(packet.p,1,1000) and ns.GUIDE_PROFESSIONS[packet.p]~=nil)
    and (packet.l==nil or type(packet.l)=='string' and ns.MENTOR_LANGUAGES[packet.l]~=nil) and Fit(packet)
end
local function Prune()
  for who,row in pairs(profiles) do
    -- Retain the latest revision/tombstone through the maximum offer lifetime
    -- so a delayed old opt-in cannot resurrect a withdrawn profile.
    if not Member(who) or row.packet.t<ns.Now()-14400 then profiles[who]=nil;profileCount=profileCount-1 end
  end
end
local function Accept(sender,packet)
  Reset()
  if not Online(sender) or not Valid(packet) or packet.q then return false end
  local signature=ns.Canonical(packet);local old=profiles[sender]
  if old and packet.t<old.packet.t then return false end
  if old and packet.t==old.packet.t then
    -- Consent withdrawal wins a same-revision collision in either arrival order.
    -- Two differing active declarations are ambiguous, never first-arrival consent.
    if packet.o and not old.packet.o then
      profiles[sender]={who=sender,packet=Copy(packet),signature=signature,seenAt=GetTime()}
      ns.Changed();return true
    elseif old.packet.o and not packet.o then return false
    elseif signature~=old.signature then
      if not old.conflict then old.conflict=true;ns.Changed() end
    else
      local active=Active(old);old.seenAt=GetTime();if not active and Active(old) then ns.Changed() end
    end
    return false
  end
  if not old then
    local limit=CAP-((sender~=ns.me and not profiles[ns.me]) and 1 or 0)
    if profileCount>=limit then Prune();if profileCount>=limit then return false end end
    profileCount=profileCount+1
  end
  profiles[sender]={who=sender,packet=Copy(packet),signature=signature,seenAt=GetTime()}
  ns.Changed();return true
end
local function Revision()
  local s=ns.CommunityState();local old=s and s.mentorSequence
  if not Int(old,0,ns.Now()+300) then old=0 end
  local row=profiles[ns.me]
  return ns.NextVersion(math.max(old,row and row.packet.t or 0))
end
local function Publish(force)
  Reset();local row=profiles[ns.me]
  if not channelAvailable or not row or not Member(ns.me) or not guild or not force and GetTime()-lastPublish<60 then return false end
  if not row.packet.o and not Active(row) then return false end
  local key,revision=guild,row.packet.t
  local accepted=ns.SendEphemeral(KIND,Copy(row.packet),10,function()
    Reset();local current=profiles[ns.me]
    return guild==key and current and current.packet.t==revision and (current.packet.o or Active(current))
  end,'mentor-profile')
  if accepted then lastPublish=GetTime() end
  return accepted
end
function ns.QueryMentors()
  Reset();if not channelAvailable or not Active(profiles[ns.me]) or GetTime()-lastQuery<20 then return false end
  local key=guild
  local sent=ns.SendEphemeral(KIND,{v=SCHEMA,g=guild,q=true},10,function() Reset();return guild==key and Active(profiles[ns.me]) end,'mentor-query')
  if sent then lastQuery=GetTime() end;return sent
end
function ns.SetMentorProfile(opts,context)
  Reset();if not channelAvailable then return false,'Mentor addon channel is unavailable.' end
  local current=profiles[ns.me]
  if context and (context.guild~=guild or context.owner~=ns.me or context.character~=ns.cdb or context.revision~=(current and current.packet.t or 0)) then return false,'Your guild or opt-in changed; reopen this form.' end
  opts=type(opts)=='table' and opts or {}
  if not guild or not Member(ns.me) then return false,'Wait for the guild roster.' end
  local delay,minutes=opts.delay or 0,opts.minutes or 60
  if not Int(delay,0,120) or not Int(minutes,15,240) or delay+minutes>240 then return false,'Choose 15–240 minutes within the next four hours.' end
  local now=ns.Now();local packet={v=SCHEMA,g=guild,o=false,m=opts.mode,b=now,s=now+delay*60,e=now+(delay+minutes)*60,t=Revision(),c=opts.class,p=opts.profession,l=opts.language}
  if not Valid(packet) then return false,'Choose supported declared topics/language and a valid opt-in mode; the single-packet limit also applies.' end
  local old=profiles[ns.me]
  if not Accept(ns.me,packet) then return false,'The opt-in registry is full or the declaration is no longer valid.' end
  if not Publish(true) then profiles[ns.me]=old;if not old then profileCount=profileCount-1 end;return false,'The opt-in could not be queued. No new availability was enabled.' end
  ns.CommunityState().mentorSequence=packet.t
  ns.QueryMentors();return true,'Opt-in queued for guild addon users; receipt and expertise are unverified.'
end
function ns.MentorOwnerContext()
  Reset();local row=profiles[ns.me];return {guild=guild,owner=ns.me,character=ns.cdb,revision=row and row.packet.t or 0}
end
function ns.StopMentoring(context)
  Reset();local current=profiles[ns.me]
  if context and (context.guild~=guild or context.owner~=ns.me or context.character~=ns.cdb or context.revision~=(current and current.packet.t or 0)) then return false,'Your guild or opt-in changed; refresh before stopping.' end
  if not guild or not Member(ns.me) then return false end
  local packet={v=SCHEMA,g=guild,o=true,t=Revision()}
  Accept(ns.me,packet);ns.CommunityState().mentorSequence=packet.t
  local sent=Publish(true)
  return true,sent and 'Stopped locally; withdrawal queued.' or 'Stopped locally. Remote suggestions expire by lease if the withdrawal cannot arrive.'
end
function ns.MentorProfile(who)
  Reset();local row=profiles[who]
  if not row then return nil end
  local p=row.packet
  return {who=who,mode=p.m,class=p.c,profession=p.p,language=p.l,starts=p.s,expires=p.e,t=p.t,off=p.o,
    active=Active(row)==true,conflict=row.conflict==true,leaseSeconds=math.max(0,LEASE-(GetTime()-row.seenAt))}
end
local function Muted(who)
  local s=ns.CommunityState();local untilAt=s and type(s.mentorMutes)=='table' and s.mentorMutes[who]
  return type(untilAt)=='number' and untilAt>ns.Now()
end
local function Candidate(who)
  local own,peer=profiles[ns.me],profiles[who]
  if who==ns.me or not Active(own) or not Active(peer) or Muted(who) then return nil end
  local a,b=own.packet,peer.packet
  if a.m~='b' and b.m~='b' and a.m==b.m then return nil end
  local first,last=math.max(ns.Now(),a.s,b.s),math.min(a.e,b.e)
  if last-first<60 or a.l and b.l and a.l~=b.l then return nil end
  local criteria,unknown,score={}, {},0
  if a.c and b.c and a.c==b.c then criteria[#criteria+1]='Shared declared class topic: '..a.c;score=score+2
  elseif not a.c or not b.c then unknown[#unknown+1]='Class topic unspecified on one or both profiles.'
  else unknown[#unknown+1]='Declared class topics differ.' end
  if a.p and b.p and a.p==b.p then criteria[#criteria+1]='Shared declared profession: '..ns.GUIDE_PROFESSIONS[a.p];score=score+2
  elseif not a.p or not b.p then unknown[#unknown+1]='Profession topic unspecified on one or both profiles.'
  else unknown[#unknown+1]='Declared profession topics differ.' end
  if score==0 then return nil end
  if a.l and b.l then criteria[#criteria+1]='Shared preferred language: '..ns.MENTOR_LANGUAGES[a.l];score=score+1
  else unknown[#unknown+1]='Preferred language unknown; ask first.' end
  criteria[#criteria+1]='Declared availability overlaps; expertise and actual attendance are unverified.'
  return {who=who,score=score,criteria=criteria,unknown=unknown,starts=first,expires=last,
    context=ns.Canonical({guild=guild,owner=ns.me,peer=who,own=own.signature,peerData=peer.signature})}
end
function ns.MentorMatches()
  Reset();Prune();local rows={}
  if not Active(profiles[ns.me]) then return rows,0 end
  for who in pairs(profiles) do local row=Candidate(who);if row then rows[#rows+1]=row end end
  table.sort(rows,function(a,b) if a.score~=b.score then return a.score>b.score end;if a.starts~=b.starts then return a.starts<b.starts end;return a.who<b.who end)
  local total=#rows;while #rows>50 do table.remove(rows) end;return rows,total
end
function ns.MuteMentor(who,minutes,context)
  Reset();local row=Candidate(who)
  if not row or row.context~=context or not Int(minutes,1,10080) then return false end
  local s=ns.CommunityState();s.mentorMutes=type(s.mentorMutes)=='table' and s.mentorMutes or {}
  s.mentorMutes[who]=ns.Now()+minutes*60;ns.Changed();return true
end
function ns.MentorMutes()
  local s=ns.CommunityState();local out={}
  for who,untilAt in pairs(s and type(s.mentorMutes)=='table' and s.mentorMutes or {}) do
    if type(who)=='string' and #who<=80 and type(untilAt)=='number' and untilAt>ns.Now() then out[#out+1]={who=who,untilAt=untilAt} end
  end
  table.sort(out,function(a,b) return a.who<b.who end);return out
end
function ns.UnmuteMentor(who,expected,context)
  Reset()
  if context and (context.guild~=guild or context.owner~=ns.me or context.character~=ns.cdb) then return false end
  local s=ns.CommunityState();if not s or type(s.mentorMutes)~='table' or s.mentorMutes[who]~=expected then return false end
  s.mentorMutes[who]=nil;ns.Changed();return true
end
function ns.PrepareMentorContact(who,context)
  Reset();local row=Candidate(who)
  if not row or row.context~=context then return false,'This suggestion changed, expired or is no longer mutually opted in. Refresh it.' end
  if InCombatLockdown and InCombatLockdown() then return false,'Prepare contact after combat.' end
  if type(ChatFrame_SendTell)~='function' then return false,'Use the guild roster to prepare a manual whisper.' end
  local ok=pcall(ChatFrame_SendTell,who)
  return ok,ok and 'Whisper prepared only. Review it and press Enter yourself to send.' or 'The game did not open a whisper. No message was sent.'
end
-- Old clients ignore this unknown case-sensitive kind; no helper/Discord sync
-- field is added. Sender identity always comes from the authenticated channel.
if channelAvailable then ns.comm[KIND]=function(sender,packet,channel)
  Reset();if sender==ns.me or channel~='GUILD' or not Online(sender) or not Valid(packet) then return end
  if packet.q then
    if Active(profiles[ns.me]) and GetTime()-lastPublish>=20 then Publish(true) end
  else Accept(sender,packet) end
end end
ns.On('PLAYER_LOGIN',function()
  Reset()
  local s=ns.CommunityState()
  -- Remember revision only, never restore opt-in. Withdraw an older session's
  -- declaration after reload; leases bound uncertainty if the packet is lost.
  if s and Int(s.mentorSequence,1,ns.Now()+300) then
    local loginOwner,loginCharacter,loginGuild=ns.me,ns.cdb,ns.GuildKey()
    local tries=0
    local function Withdraw()
      if ns.me~=loginOwner or ns.cdb~=loginCharacter or ns.GuildKey()~=loginGuild then return end
      tries=tries+1
      if profiles[ns.me] then return end
      if Member(ns.me) then ns.StopMentoring() elseif tries<6 then C_Timer.After(5,Withdraw) end
    end
    C_Timer.After(2,Withdraw)
  end
  local function Tick() Reset();Prune();if Active(profiles[ns.me]) then profiles[ns.me].seenAt=GetTime();Publish(false) end;C_Timer.After(30,Tick) end
  C_Timer.After(30,Tick)
end)
ns.On('PLAYER_GUILD_UPDATE',Reset)
