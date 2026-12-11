local ADDON,ns=...
local function Future(event,now)
  return type(event)=='table' and event.status=='scheduled' and type(event.starts)=='number'
    and event.starts>now and type(event.ends)=='number' and event.ends>event.starts
end
local function Data(id)
  local g=ns.CasualStore();local s=ns.CommunityState()
  return g,s,g and g.guildEvents and g.guildEvents[id]
end
local function Snooze(s,id,event)
  local value=type(s.eventReminderSnoozes)=='table' and s.eventReminderSnoozes[id]
  if type(value)=='table' and value.starts==event.starts and type(value.untilAt)=='number'
    and value.untilAt==value.untilAt and value.untilAt<math.huge and type(value.serial)=='number'
    and value.serial==value.serial and value.serial>0 and value.serial<=1e9 and value.serial%1==0
    and type(value.repeatAfter)=='boolean' then return value end
end
function ns.EventReminderEvidence(id,now)
  now=now or ns.Now()
  local g,s,event=Data(id)
  local out={eligible=false,reason='unavailable',label='No current event data.'}
  if not g or not s or not event then return out end
  if event.status~='scheduled' then out.reason='cancelled';out.label='This event is cancelled.';return out end
  if not Future(event,now) then out.reason='past';out.label='This event has started or has no valid future time.';return out end
  if not ns.Member(event.who) then out.reason='organiser-left';out.label='The organiser is no longer in the guild; review this event.';return out end
  local reply=g.eventResponses[id..'\030'..ns.me]
  if reply and reply.state=='declined' then out.reason='declined';out.label='Your EPU response is declined; no reminder.';return out end
  local snapshot=ns.CalendarSignupSnapshot and ns.CalendarSignupSnapshot(id)
  local native=snapshot and snapshot.rows and snapshot.rows[ns.me]
  if native and native.state=='declined' then out.reason='native-declined';out.label='Your fresh WoW calendar snapshot is declined; no reminder.';return out end
  local followed=type(s.followed)=='table' and s.followed[ns.PersonalToken('event',id)]
  if not followed and not (reply and (reply.state=='going' or reply.state=='tentative')) then
    out.reason='not-followed';out.label='Follow this event or respond to receive reminders.';return out
  end
  out.eligible=true;out.reason='interest';out.label='Event interest';out.starts=event.starts
  out.revision='reminder:'..event.starts;out.minutes=math.ceil((event.starts-now)/60)
  local evidence=event.places and ns.EventWaitlistEvidence(id) or {}
  local own,used=nil,{t=0,h=0,d=0}
  for _,row in ipairs(evidence) do
    if row.who==ns.me then own=row end
    if row.status=='Confirmed' and used[row.role] then used[row.role]=used[row.role]+1 end
  end
  if event.who==ns.me and event.places then
    local roles={}
    for _,role in ipairs({'t','h','d'}) do
      local missing=math.max(0,(event.places[role] or 0)-used[role])
      if missing>0 then roles[#roles+1]=ns.EVENT_ROLES[role]..' '..missing end
    end
    if #roles>0 then
      out.reason='role-needed';out.label='EPU roles need review'
      out.detail='Unconfirmed EPU places: '..table.concat(roles,', ')..'. Open slots do not automatically confirm anyone.'
    end
  end
  if not out.detail and own and own.status=='Confirmed' then
    out.reason='confirmed';out.label='Confirmed EPU place'
    out.detail='Your '..(ns.EVENT_ROLES[own.role] or own.role)..' place is confirmed in EPU for this exact response; this does not confirm a WoW calendar place.'
  elseif not out.detail and own and own.status=='Waitlist' then
    if (own.openRoleSlots or 0)>0 then
      out.reason='role-needed';out.label='Your EPU role is unconfirmed'
      out.detail=(ns.EVENT_ROLES[own.role] or own.role)..': '..own.openRoleSlots..' unconfirmed EPU place(s). You remain waitlisted until the organiser confirms you.'
    else out.detail='Your EPU response is waitlisted; you do not have a confirmed role place.' end
  elseif not out.detail then
    out.detail=reply and ('Your EPU response is '..reply.state..'; no confirmed role place is recorded.')
      or 'You follow this event; no EPU response is recorded.'
  end
  if native and reply and native.state~=reply.state then out.detail=out.detail..' Current WoW and EPU responses differ; review signup sources.' end
  out.text=event.title..' · '..out.minutes..' minutes. '..out.detail
  local snooze=Snooze(s,id,event)
  if snooze then out.snoozedUntil=snooze.untilAt;out.snoozed=snooze.untilAt>now end
  return out
end
function ns.EventReminderContext(id)
  local _,_,event=Data(id)
  return {owner=ns.me,character=ns.cdb,guild=ns.GuildKey(),id=id,starts=event and event.starts}
end
local function CurrentContext(id,context)
  if not context then return true end
  local current=ns.EventReminderContext(id)
  for _,key in ipairs({'owner','character','guild','id','starts'}) do if context[key]~=current[key] then return false end end
  return true
end
function ns.SnoozeEventReminder(id,minutes,context)
  if not CurrentContext(id,context) then return false end
  local g,s,event=Data(id)
  if not g or not s or not Future(event,ns.Now()) or type(minutes)~='number' or minutes%1~=0 or minutes<1 or minutes>120 then return false end
  s.eventReminderSnoozes=type(s.eventReminderSnoozes)=='table' and s.eventReminderSnoozes or {}
  local serial=tonumber(s.reminderSnoozeSerial) or 0
  if serial~=serial or serial<0 or serial>=1e9 then serial=0 end
  s.reminderSnoozeSerial=math.floor(serial)+1
  s.eventReminderSnoozes[id]={starts=event.starts,untilAt=ns.Now()+minutes*60,serial=s.reminderSnoozeSerial,
    repeatAfter=type(s.remindersSent)=='table' and s.remindersSent[id]==event.starts or false}
  ns.Changed();return true
end
function ns.CancelEventReminderSnooze(id,context)
  if not CurrentContext(id,context) then return false end
  local _,s=Data(id)
  if not s or type(s.eventReminderSnoozes)~='table' or not s.eventReminderSnoozes[id] then return false end
  s.eventReminderSnoozes[id]=nil;ns.Changed();return true
end
function ns.EventReminderStatus(id)
  local info=ns.EventReminderEvidence(id)
  if not info.eligible then return info.label end
  if info.snoozed then return 'Reminders paused until '..date('%H:%M',info.snoozedUntil)..' local (never after event start).' end
  local _,s,event=Data(id)
  if type(s.remindersSent)=='table' and s.remindersSent[id]==event.starts then return 'Starting-soon reminder already handled. Snooze requests one later reminder.' end
  return 'Starting-soon reminder: '..info.label..'. Your alert preferences still apply.'
end
function ns.CheckEventReminders()
  local g,s=Data(nil);if not g or not s then return end
  local now=ns.Now();local lead=tonumber(s.reminderMinutes) or 15
  if lead~=lead or lead<1 or lead>120 then lead=15 end
  s.remindersSent=type(s.remindersSent)=='table' and s.remindersSent or {}
  s.eventReminderSnoozes=type(s.eventReminderSnoozes)=='table' and s.eventReminderSnoozes or {}
  for id,start in pairs(s.remindersSent) do
    local event=g.guildEvents[id]
    if not Future(event,now) or event.starts~=start then s.remindersSent[id]=nil end
  end
  for id,pause in pairs(s.eventReminderSnoozes) do
    local event=g.guildEvents[id];local info=ns.EventReminderEvidence(id,now)
    if not Future(event,now) or type(pause)~='table' or pause.starts~=event.starts
      or info.reason=='declined' or info.reason=='native-declined' or info.reason=='organiser-left' then s.eventReminderSnoozes[id]=nil end
  end
  for id,event in pairs(g.guildEvents) do
    local info=Future(event,now) and event.starts-now<=lead*60 and ns.EventReminderEvidence(id,now)
    if info and info.eligible then
      local pause=Snooze(s,id,event)
      if not pause or pause.untilAt<=now then
        local again=pause and pause.repeatAfter
        local revision=info.revision
        if again then revision=revision..':snooze:'..pause.serial..':'..pause.untilAt end
        if again or s.remindersSent[id]~=event.starts then
          local policy=ns.NotificationPolicyDetails('reminders',id,'event')
          if policy.policy~='off' and policy.toastEnabled then
            s.remindersSent[id]=event.starts
            if pause then s.eventReminderSnoozes[id]=nil end
            ns.QueueCommunityNotice('reminders','event',id,(again and 'Snoozed reminder: ' or '')..info.label,info.text,revision)
          end
        elseif pause then s.eventReminderSnoozes[id]=nil end
      end
    end
  end
end

-- Apply per-event pause/eligibility to queued and alternate reminder producers,
-- without muting event updates, other events or future reload advice categories.
local policyDetails=ns.NotificationPolicyDetails
ns.NotificationPolicyDetails=function(category,key,kind)
  local result=policyDetails(category,key,kind)
  if result.policy=='off' or category~='reminders' or kind~='event' or not key then return result end
  local info=ns.EventReminderEvidence(key)
  if not info.eligible then
    result.policy='off';result.reason='event-reminder-inactive';result.message=info.label
  elseif info.snoozed then
    result.policy='off';result.reason='event-snoozed'
    result.message='This event reminder is snoozed until '..date('%H:%M',info.snoozedUntil)..' local.'
  end
  return result
end
local defer=ns.DeferQueuedNotice
ns.DeferQueuedNotice=function(notice)
  local c=notice.context
  if c and c.category=='reminders' and c.kind=='event' and c.key then
    local info=ns.EventReminderEvidence(c.key)
    if info.eligible then
      local again=type(c.revision)=='string' and c.revision:find(info.revision..':snooze:',1,true)==1
      -- A queued reminder for an older start time must not be relabelled as
      -- the rescheduled event's phase. Its new canonical phase is separate.
      local phaseStart=type(c.revision)=='string' and c.revision:match('^reminder:(%d+)')
      if phaseStart and tonumber(phaseStart)~=info.starts then return true end
      notice.title=(again and 'Snoozed reminder: ' or '')..info.label
      notice.text=info.text
    end
  end
  return defer(notice)
end
