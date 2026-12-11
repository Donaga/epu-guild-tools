local ADDON,ns=...
local function Open() ns.UI:OpenDetails('noticerouting','all') end
local function Explain(category,key,kind)
  local d=ns.NotificationPolicyDetails(category,key,kind)
  local text=d.policy..': '..d.message
  if not d.toastEnabled then text=text..' The addon popup switch is Off; persistent badges/news use separate controls.' end
  if d.policy=='instant' and not d.sound then text=text..' Sound is muted.' end
  return text
end

-- The visible Organiser preset promises digest except instant event notices.
-- Apply that definition only when explicitly selected, never during login.
local preset=ns.ApplyNotificationPreset
ns.ApplyNotificationPreset=function(name)
  if name~='organiser' then return preset(name) end
  local s=ns.CommunityState();if not s then return false end
  s.mode='instant';s.categories=type(s.categories)=='table' and s.categories or {}
  for category in pairs(ns.NOTICE_CATEGORIES) do s.categories[category]='digest' end
  s.categories.events,s.categories.reminders='instant','instant'
  ns.Changed();return true
end

local fill=ns.FillCommunityDetails
ns.FillCommunityDetails=function(kind,key,det)
  if kind~='noticerouting' then return fill(kind,key,det) end
  det:Reset(nil,nil,'Why alerts go here','Read-only routing for this character and guild')
  det:Text('Instant = popup/chat, Digest = Catch-up, Off = suppressed. Permission and post mutes take precedence; global Off/Digest overrides category choices. This explains routing, not whether an unseen post exists.')
  det:Buttons({{'Notification settings',function() ns.UI:OpenDetails('noticeform','all') end},{'Refresh explanation',function() ns.UI:FillDetails() end}})
  local categories={}
  for category,label in pairs(ns.NOTICE_CATEGORIES) do categories[#categories+1]={category,label} end
  table.sort(categories,function(a,b) return a[2]<b[2] end)
  det:Section('Current routing')
  for _,entry in ipairs(categories) do
    det:Text(entry[2]..' — '..Explain(entry[1]))
  end
  det:Section('Recent routing decisions (this session only)')
  local history=ns.NotificationRoutingHistory()
  if #history==0 then det:Text('No decisions recorded this session. Messages blocked before personal routing may not appear here.') end
  for i=1,math.min(10,#history) do
    local r=history[i]
    det:Text(date('%H:%M',r.at)..' · '..(ns.NOTICE_CATEGORIES[r.category] or 'Alerts')..' · '..r.policy..' — '..r.message)
  end
  det:Text('This list contains no message bodies, player names or item/post identifiers. It is not shared or saved. Same-item revisions are deduplicated across feature sources; a distinct reminder or response revision remains separate.')
  return true
end
local personal=ns.AddPersonalActions
ns.AddPersonalActions=function(kind,key,det)
  if personal then personal(kind,key,det) end
  if kind=='noticeform' or kind=='noticepresets' then
    local category=kind=='noticeform' and key~='all' and key or 'requests'
    det:Text((category=='requests' and key=='all' and 'Example bank request right now: ' or 'Current routing: ')..Explain(category))
    det:Buttons({{'Why alerts go here',Open}})
  elseif kind=='postnotice' then
    local itemKind,id=key:match('^(.-)\031(.*)$')
    local category=({event='events',activity='activities',run='activities',project='projects',request='requests',news='news',guildinvite='invites'})[itemKind]
    if category then det:Text('Current routing: '..Explain(category,id,itemKind)) end
    det:Buttons({{'Why alerts go here',Open}})
  end
end
