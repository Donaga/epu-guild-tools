local ADDON,ns=...
local personal=ns.AddPersonalActions
ns.AddPersonalActions=function(kind,key,det)
  if personal then personal(kind,key,det) end
  if kind~='event' then return end
  local g=ns.CasualStore();local event=g and g.guildEvents[key]
  if not event or event.status~='scheduled' or event.starts<=ns.Now() then return end
  local context=ns.EventReminderContext(key)
  det:Section('Your event reminders')
  local status=det:Text(ns.EventReminderStatus(key))
  det:Text('Snooze affects this event reminder only, not signup, followed updates or other events. A snooze after a delivered reminder requests one later reminder if the event has not started. Quiet hours and mutes still apply.')
  local specs={}
  for _,minutes in ipairs({5,10,30}) do
    local value=minutes
    specs[#specs+1]={'Snooze '..value..'m',function()
      if ns.SnoozeEventReminder(key,value,context) then status:SetText(ns.EventReminderStatus(key)) else status:SetText('Event or character changed; reopen reminders.') end
    end}
  end
  specs[#specs+1]={'Cancel snooze',function() if ns.CancelEventReminderSnooze(key,context) then status:SetText(ns.EventReminderStatus(key)) else status:SetText('Snooze or context changed; reopen reminders.') end end}
  det:Buttons(specs)
end
