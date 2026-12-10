local ADDON,ns=...
local page=1
local function Open() ns.UI:Show();ns.UI:OpenDetails('mentors','all') end
ns.OpenMentorMatching=Open
local function Form() ns.UI:OpenDetails('mentorprofile','own') end
local function LabelClass(value) return value and ((LOCALIZED_CLASS_NAMES_MALE or {})[value] or value) or 'Unspecified' end
local fill=ns.FillCommunityDetails
ns.FillCommunityDetails=function(kind,key,det)
  if kind~='mentors' and kind~='mentorprofile' then return fill(kind,key,det) end
  if kind=='mentorprofile' then
    local own=ns.MentorProfile(ns.me);local context=ns.MentorOwnerContext()
    local mode=own and not own.off and own.mode or 'l'
    local class=own and own.class or select(2,UnitClass('player'))
    local profession=own and own.profession;local language=own and own.language
    det:Reset(nil,nil,'Mentor / learner opt-in','Shared with online guild addon users only after Publish')
    det.casualDraft=true
    det:Text('Choose topics you explicitly offer or seek. These are declarations, not verified skill levels. Existing helper notes, private notes, location and connection data are never copied.')
    local status=det:Text('Mode: '..({m='Mentor',l='Learner',b='Both'})[mode])
    local modes={}
    for _,entry in ipairs({{'Mentor','m'},{'Learner','l'},{'Both','b'}}) do
      local name,value=entry[1],entry[2]
      modes[#modes+1]={name,function() mode=value;status:SetText('Mode: '..name) end}
    end
    det:Buttons(modes)
    local topic=det:Text('Class topic: '..LabelClass(class))
    det:Buttons({{'Choose class topic',function(button)
      local options={{value=false,label='Unspecified'}}
      local keys={} for value in pairs(ns.GUIDE_SPECS) do keys[#keys+1]=value end;table.sort(keys)
      for _,value in ipairs(keys) do options[#options+1]={value=value,label=LabelClass(value)} end
      ns.OpenMenu(button,options,class or false,function(value) class=value or nil;topic:SetText('Class topic: '..LabelClass(class)) end)
    end}})
    local prof=det:Text('Profession topic: '..(ns.GUIDE_PROFESSIONS[profession] or 'Unspecified'))
    det:Buttons({{'Choose profession topic',function(button)
      local options={{value=false,label='Unspecified'}}
      for id,name in pairs(ns.GUIDE_PROFESSIONS) do options[#options+1]={value=id,label=name} end
      table.sort(options,function(a,b) if a.value==false then return b.value~=false end;if b.value==false then return false end;return a.label<b.label end)
      ns.OpenMenu(button,options,profession or false,function(value) profession=value or nil;prof:SetText('Profession topic: '..(ns.GUIDE_PROFESSIONS[profession] or 'Unspecified')) end)
    end}})
    local lang=det:Text('Preferred language: '..(ns.MENTOR_LANGUAGES[language] or 'Unspecified'))
    det:Buttons({{'Choose language',function(button)
      local options={{value=false,label='Unspecified'}}
      for code,name in pairs(ns.MENTOR_LANGUAGES) do options[#options+1]={value=code,label=name} end
      table.sort(options,function(a,b) if a.value==false then return b.value~=false end;if b.value==false then return false end;return a.label<b.label end)
      ns.OpenMenu(button,options,language or false,function(value) language=value or nil;lang:SetText('Preferred language: '..(ns.MENTOR_LANGUAGES[language] or 'Unspecified')) end)
    end}})
    local delay=det:Field('Starts in min','0',55,true)
    local duration=det:Field('Available min','60',55,true)
    det:Text('15–240 minutes total within the next four hours. Sharing ends at expiry and does not auto-renew after reload. Both people must opt in; a suggestion is not an agreement or invitation.')
    det:Buttons({{'Publish opt-in',function()
      local first,minutes=tonumber(delay:GetText()),tonumber(duration:GetText())
      if not first or not minutes then status:SetText('Enter whole start/duration minutes.');return end
      local ok,message=ns.SetMentorProfile({mode=mode,class=class,profession=profession,language=language,delay=first,minutes=minutes},context)
      if ok then det.casualDraft=nil;page=1;Open() else status:SetText(message) end
    end,accent=true},{'Cancel',function() det.casualDraft=nil;Open() end}})
    return true
  end
  det:Reset(nil,nil,'Mentors and learners','Optional, recent owner-declared availability')
  local own=ns.MentorProfile(ns.me);local context=ns.MentorOwnerContext()
  local summary=det:Text(ns.MentorMatchingUnavailable and 'Mentor addon channel is unavailable.' or own and own.active and ('Your opt-in expires '..date('%H:%M',own.expires)..' local. No expertise, attendance or delivery guarantee.') or 'You are not opted in. Publish your own consent and topics to see relevant suggestions.')
  det:Buttons({{'My opt-in',Form},{'Stop my opt-in',function() local ok,message=ns.StopMentoring(context);if ok then Open() else summary:SetText(message or 'Refresh before stopping.') end end},
    {'Refresh suggestions',function() ns.QueryMentors();Open() end}})
  local rows,total=ns.MentorMatches();local pages=math.max(1,math.ceil(#rows/10));page=math.min(math.max(1,page),pages)
  det:Text('Page '..page..'/'..pages..' · '..#rows..' shown in bounded pool / '..total..' current topic matches. Discovery is session-only and needs updated addons; missing ads are unknown, not proof nobody can help.')
  if #rows==0 then det:Text('A match needs complementary mentor/learner consent, at least one common explicitly declared class/profession topic, compatible stated language and at least one minute of availability overlap.') end
  for i=(page-1)*10+1,math.min(page*10,#rows) do
    local row=rows[i];local who,token=row.who,row.context
    det:Section(who)
    det:Text('Overlap '..date('%H:%M',row.starts)..'–'..date('%H:%M',row.expires)..' local. '..table.concat(row.criteria,' '))
    det:Text(table.concat(row.unknown,' '))
    local result=det:Text('No contact sent. Prepare a whisper only when you choose.')
    det:Buttons({{'Prepare whisper',function() local _,message=ns.PrepareMentorContact(who,token);result:SetText(message) end},
      {'Hide for 24h',function() if ns.MuteMentor(who,1440,token) then Open() else result:SetText('Suggestion changed or expired; refresh first.') end end}})
  end
  if pages>1 then det:Buttons({{'Previous',function() page=math.max(1,page-1);Open() end},{'Next',function() page=math.min(pages,page+1);Open() end}}) end
  local muted=ns.MentorMutes()
  if #muted>0 then
    det:Section('Your private hidden suggestions')
    for i=1,math.min(20,#muted) do local row=muted[i];local who,untilAt=row.who,row.untilAt
      det:Text(who..' hidden until '..date('%m-%d %H:%M',untilAt)..' local.')
      det:Buttons({{'Unhide '..who,function() if ns.UnmuteMentor(who,untilAt,context) then Open() end end}})
    end
  end
  return true
end
local personal=ns.AddPersonalActions
ns.AddPersonalActions=function(kind,key,det)
  if personal then personal(kind,key,det) end
  if kind=='helper' or kind=='helperform' then det:Buttons({{'Mentor / learner matching',Open}}) end
end
local slash=SlashCmdList.EPUGUILD
SlashCmdList.EPUGUILD=function(text)
  if type(text)=='string' and text:lower():match('^%s*mentors%s*$') then return Open() end
  return slash(text)
end
