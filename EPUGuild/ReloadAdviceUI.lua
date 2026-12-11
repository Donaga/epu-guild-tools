local ADDON,ns=...
local function Open()
  if ns.UI then ns.UI:Show();ns.UI:OpenDetails('reloadadvice','current') end
end
local openNotice=ns.OpenPersonalNotice
ns.OpenPersonalNotice=function(context)
  if context and context.kind=='reloadadvice' then Open();return true end
  return openNotice(context)
end
local fill=ns.FillCommunityDetails
ns.FillCommunityDetails=function(kind,key,det)
  if kind~='reloadadvice' then return fill(kind,key,det) end
  local snapshot=ns.ReloadAdviceSnapshot()
  det:Reset(nil,nil,'Sync save/reload advice','Recorded state only; no disk or Discord visibility')
  det:Text(snapshot.detail)
  if snapshot.eligible then
    det:Text('Observed records: '..snapshot.records..' · handled receipts: '..snapshot.receipts..' · loaded unhandled entries: '..snapshot.pending..(snapshot.more and ' · additional changes are uncounted' or ''))
    det:Text('Oldest observation: '..math.floor(snapshot.age/60)..' minutes. This is not message age, disk-save age or a cloud-delivery check.')
    det:Text('Unknown: new inbox files written since login, companion running state, cloud transfer and Discord delivery. Saving does not prove any of those stages completed.')
    local status=det:Text(snapshot.paused and 'Advice paused this session.' or snapshot.snoozedUntil and snapshot.snoozedUntil>ns.Now() and 'Advice snoozed until '..date('%H:%M',snapshot.snoozedUntil)..' local.' or 'Advice uses your alert preferences; at most once per session unless you explicitly snooze/resume.')
    det:Buttons({{'Snooze advice 10m',function() if ns.SnoozeReloadAdvice(10) then status:SetText('Advice snoozed for 10 minutes.') end end},
      {'Snooze advice 30m',function() if ns.SnoozeReloadAdvice(30) then status:SetText('Advice snoozed for 30 minutes.') end end}})
    det:Buttons({{'Pause for session',function() if ns.PauseReloadAdvice(true) then status:SetText('Advice paused for this session.') end end},
      {'Resume advice',function() if ns.PauseReloadAdvice(false) then status:SetText('Advice resumed; normal age and alert rules apply.') end end}})
    det:Text('When safe and convenient, type /reload yourself, or log out normally. This page never reloads the game, retries imports or changes your connection.')
    det:Copy('/reload')
  end
  return true
end
local personal=ns.AddPersonalActions
ns.AddPersonalActions=function(kind,key,det)
  if personal then personal(kind,key,det) end
  if kind=='noticeform' or kind=='noticerouting' then det:Buttons({{'Sync save/reload advice',Open}}) end
end
local slash=SlashCmdList.EPUGUILD
SlashCmdList.EPUGUILD=function(text)
  if type(text)=='string' and text:lower():match('^%s*reloadadvice%s*$') then return Open() end
  return slash(text)
end
