"""A11 safe profile preview and selected apply, real controls and privacy boundaries."""
from simcore import *
A=Client('Chris Baker');B=Client('Tyler Baker');clients.update({A.name:A,B.name:B});tick(20)
A.ex('''
__ns.cdb.guides={saved={private='bookmark'}};__ns.cdb.accountLink='private link';__ns.cdb.helperSecret='secret value'
local s=__ns.CommunityState();s.mode='instant';s.sound=false;s.quietStart='22:00';s.quietEnd='07:00';s.muted.private=true
__ns.UI.state.recipes.online=false;__ns.UI.state.recipes.usable=false;__ns.UI.state.recipes.query='Private Person'
__ns.UI.state.recipes.level=nil;__ns.UI.state.activities.mine=true
__ns.SavePageFilters('recipes',__ns.UI.state.recipes);__ns.SavePageFilters('activities',__ns.UI.state.activities)
__before=__ns.Canonical(__ns.cdb)
__export=__ns.ExportSettingsProfile()
''')
text=A.ev('__export')
check('export contains only fixed safe setting IDs',text.startswith('EPU-UI-PROFILE:1\n') and all(line.split('=')[0] in {'recipes.online','recipes.designated','recipes.skillup','recipes.usable','recipes.showExcluded','recipes.level','activities.kind','activities.mine','activities.near','notices.mode','notices.sound','notices.reminderMinutes'} for line in text.splitlines()[1:]))
check('private identities notes bookmarks quiet hours and helper key are absent',not any(value in text for value in ['Private Person','private link','secret value','22:00','bookmark','market.']))
check('false notification sound remains false rather than defaulting on','notices.sound=false' in text)
check('export is read-only',A.ev('__ns.Canonical(__ns.cdb)==__before'))
A.ex('__member=__ns.SettingsProfilePreset("member");__report=__ns.PreviewSettingsProfile(__member)')
check('preview does not write saved or live settings',A.ev('__ns.Canonical(__ns.cdb)==__before and __ns.UI.state.recipes.usable==false'))
check('preview scope explicitly grants no permissions','do not grant' in A.ev('__report.scope'))
check('empty selection cannot apply anything',A.ev('(__ns.ApplySettingsProfile(__report,{}))') is False and A.ev('__ns.Canonical(__ns.cdb)==__before'))
check('unreviewed arbitrary setting cannot be selected',A.ev('(__ns.ApplySettingsProfile(__report,{helperSecret=true}))') is False)
A.ex('__report.rows[1].after="injected";__ok=__ns.ApplySettingsProfile(__report,{["recipes.usable"]=true})')
check('only explicitly selected reviewed value is applied',A.ev('__ok and __ns.UI.state.recipes.usable==true and __ns.UI.state.recipes.online==false'))
check('mutating public preview rows cannot inject settings',A.ev('__ns.UI.state.recipes.online') is False)
check('unselected activity and notification settings remain unchanged',A.ev('__ns.UI.state.activities.mine==true and __ns.CommunityState().mode=="instant" and __ns.CommunityState().sound==false'))
check('quiet hours mutes bookmarks and helper data are preserved',A.ev('__ns.CommunityState().quietStart=="22:00" and __ns.CommunityState().muted.private and __ns.cdb.guides.saved.private=="bookmark" and __ns.cdb.helperSecret=="secret value"'))
check('applied preview cannot be reused',A.ev('(__ns.ApplySettingsProfile(__report,{["recipes.online"]=true}))') is False)
A.ex('__report=__ns.PreviewSettingsProfile(__member);__ns.UI.state.recipes.online=true')
check('changed current settings invalidate preview',A.ev('(__ns.ApplySettingsProfile(__report,{["recipes.usable"]=true}))') is False)
A.ex('__ns.UI.state.recipes.online=false;__old=__ns.PreviewSettingsProfile(__member);__new=__ns.PreviewSettingsProfile(__member)')
check('new preview invalidates earlier callbacks',A.ev('(__ns.ApplySettingsProfile(__old,{["recipes.online"]=true}))') is False)
A.ex('__savedCharacter=__ns.cdb;__ns.cdb={}')
check('switching characters invalidates old preview',A.ev('(__ns.ApplySettingsProfile(__new,{["recipes.online"]=true}))') is False)
A.ex('__ns.cdb=__savedCharacter')
for payload in ['EPU-UI-PROFILE:99\nrecipes.online=true','EPU-UI-PROFILE:1\nhelperPermission=true','EPU-UI-PROFILE:1\nrecipes.prof=Private Person','EPU-UI-PROFILE:1\nrecipes.online=true\nrecipes.online=false','EPU-UI-PROFILE:1\nrecipes.online=yes','EPU-UI-PROFILE:1\nnotices.reminderMinutes=999','EPU-UI-PROFILE:1\nrecipes.level=999','return function() end','x'*4097]:
    A.rt.globals().payload=payload
    check('unsupported or invalid profile rejected '+payload[:45],A.ev('(__ns.PreviewSettingsProfile(payload))') is None)
A.ex('__before=__ns.Canonical(__ns.cdb);__pure=__ns.ValidatePageFilterValue("recipes","online",true)')
check('shared filter value validation is pure and rejects unsupported keys',A.ev('__pure and not __ns.ValidatePageFilterValue("recipes","helperSecret","private") and __ns.Canonical(__ns.cdb)==__before'))
A.ex('''
__ns.UI.state.recipes.level='mine'
__report=__ns.PreviewSettingsProfile(__ns.SettingsProfilePreset('officer'))
__ok=__ns.ApplySettingsProfile(__report,{['recipes.level']=true,['recipes.designated']=true,['recipes.online']=true})
''')
check('multi-setting apply preserves all selected values including clear-to-default',A.ev('__ok and __ns.UI.state.recipes.level==nil and __ns.UI.state.recipes.designated and __ns.UI.state.recipes.online==false'))
check('selected settings survive ordinary UI refresh persistence',A.ev('(function() __ns.UI:Refresh();local r={};__ns.LoadPageFilters("recipes",r);return r.level==nil and r.designated and r.online==false end)()'))
A.ex('__ns.cdb.pageFilters={version=99,pages={private="future"}};__future=__ns.Canonical(__ns.cdb.pageFilters)')
check('future filter format cannot be exported or overwritten',A.ev('(__ns.ExportSettingsProfile())') is None and A.ev('(__ns.PreviewSettingsProfile(__member))') is None and A.ev('__ns.Canonical(__ns.cdb.pageFilters)==__future'))
A.ex('__ns.cdb.pageFilters=nil;__ns.SavePageFilters("recipes",__ns.UI.state.recipes);__ns.SavePageFilters("activities",__ns.UI.state.activities)')
A.ex('''
__report=__ns.PreviewSettingsProfile(__member)
__savedFilters=__ns.cdb.pageFilters;__savedCanonical=__ns.Canonical(__savedFilters)
__save=__ns.SavePageFilters;__ns.SavePageFilters=function(page,values) if page=='activities' then return false end return __save(page,values) end
__ok=__ns.ApplySettingsProfile(__report,{['recipes.usable']=true,['activities.near']=true})
__ns.SavePageFilters=__save
''')
check('save failure restores original saved filter object',A.ev('__ok==false and __ns.cdb.pageFilters==__savedFilters and __ns.Canonical(__ns.cdb.pageFilters)==__savedCanonical'))
check('save failure does not apply selected live fields',A.ev('__ns.UI.state.activities.near') is not True)
A.ex('''
__ns.CommunityState().sound=true;__notificationFilters=__ns.cdb.pageFilters
SlashCmdList.EPUGUILD('profiles')
EPUGuildSettingsProfiles.helper:Click()
''')
check('actual helper preset opens a review with no settings selected',A.ev('EPUGuildSettingsProfiles:IsShown() and EPUGuildSettingsProfiles.report~=nil and not EPUGuildSettingsProfiles.apply:IsEnabled()'))
check('UI scope disclaims helper role grants','do not grant' in A.ev('EPUGuildSettingsProfiles.scope:GetText()'))
A.ex('''
for _,row in ipairs(EPUGuildSettingsProfiles.rows) do if row.button:IsShown() and row.button.settingID=='notices.sound' then row.button:Click() end end
''')
check('actual per-setting button enables selected apply',A.ev('EPUGuildSettingsProfiles.apply:IsEnabled()'))
A.ex('EPUGuildSettingsProfiles.apply:Click()')
check('actual Apply changes only selected sound preference',A.ev('__ns.CommunityState().sound==false and __ns.CommunityState().mode=="instant"'))
check('notification-only import preserves untouched saved filter object',A.ev('__ns.cdb.pageFilters==__notificationFilters'))
A.ex('EPUGuildSettingsProfiles.member:Click();__oldReport=EPUGuildSettingsProfiles.report;EPUGuildSettingsProfiles.input:SetText("changed text")')
check('editing pasted profile clears review and disables apply',A.ev('EPUGuildSettingsProfiles.report==nil and not EPUGuildSettingsProfiles.apply:IsEnabled()') and A.ev('(__ns.ApplySettingsProfile(__oldReport,{["recipes.usable"]=true}))') is False)
A.ex('EPUGuildSettingsProfiles.member:Click();__oldReport=EPUGuildSettingsProfiles.report;EPUGuildSettingsProfiles:Hide()')
check('closing profile window revokes stale apply callback',A.ev('(__ns.ApplySettingsProfile(__oldReport,{["recipes.usable"]=true}))') is False)
A.ex('''
__ns.ShowSettingsProfiles();EPUGuildSettingsProfiles.export:Click();EPUGuildSettingsProfiles.preview:Click()
EPUGuildSettingsProfiles.next:Click()
''')
check('exported profile preview is paged through real controls',A.ev('EPUGuildSettingsProfiles.page')==2)
A.ex('EPUGuildSettingsProfiles.previous:Click()')
check('previous preview page remains available',A.ev('EPUGuildSettingsProfiles.page')==1)
check('profile export/apply never changes guild grants or shared payload fields',A.ev('__ns.G().syncHelpers==nil or __ns.G().syncHelpers["Tyler Baker"]~=true') and B.ev('__ns.IsTrusted(__ns.me)') is False)
check('new profile controls cause no runtime errors',(A.ev('__errors') or 0)==0)
if check.failed:sys.exit(1)
