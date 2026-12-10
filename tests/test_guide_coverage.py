"""C08 coverage gaps, evidence labels, real board rendering and catalog churn."""
from simcore import *

A=Client('Chris Baker'); clients[A.name]=A; tick(120)
A.ex("""
UnitClass=function() return 'Mage','MAGE' end; UnitLevel=function() return 20 end
GetProfessions=nil; GetProfessionInfo=nil; GetNumSkillLines=function() return 0 end
C_SkillInfo={GetSkillLineInfoByID=function(id) if id==171 then return {skillID=id,name='Alchimie',rank=100} end end}
__ns.SetGuideFocus('Fire')
__original=__ns.GUIDE_CATALOG
__class={id='fixture-class',title='Class',class='MAGE',topics={'class'},group='class',status='reviewed',minLevel=1,maxLevel=60,reviewed='2026-12-01',reviewEpoch=1796083200}
__prof={id='fixture-prof',title='Profession',profession=171,topics={'profession'},group='prof',status='reviewed',minSkill=1,maxSkill=150,minLevel=1,maxLevel=60}
__spec={id='fixture-spec',title='Fire',class='MAGE',spec='Fire',topics={'talents'},group='spec',status='beta',minLevel=1,maxLevel=60}
__ns.GUIDE_CATALOG={__class,__prof,__spec}
function __gap(key) for _,g in ipairs(__ns.GuideCoverage()) do if g.key==key then return g.message end end end
""")
check('matching class spec and profession have no coverage gaps',A.ev('#__ns.GuideCoverage()')==0)
A.ex('__ns.GUIDE_CATALOG={__prof,__spec}')
check('missing class coverage explained', 'No source is cataloged' in A.ev('__gap("class")'))
A.ex('__ns.GUIDE_CATALOG={__class,__prof}')
check('generic reference does not claim spec coverage', 'Class-wide references' in A.ev('__gap("spec")'))
A.ex('__ns.GUIDE_CATALOG={__class,__prof,__spec}; __spec.minLevel=30')
check('spec level gap explained', 'current level (20)' in A.ev('__gap("spec")'))
A.ex('__spec.minLevel=1; __prof.maxSkill=99')
check('profession skill gap explained', 'skill bracket' in A.ev('__gap("profession:171")'))
A.ex('__prof.maxSkill=150; __prof.status="needs_review"')
check('withheld matching sources explain review gap', 'awaiting review' in A.ev('__gap("profession:171")'))
check('withheld source cannot be opened',A.ev('__ns.PersonalGuide("fixture-prof")') is None)
A.ex('__prof.status="reviewed"; __class.maxLevel=19')
check('class level gap explained', 'current level (20)' in A.ev('__gap("class")'))
A.ex('__class.maxLevel=60; __ns.GUIDE_CATALOG={__class,__spec}')
check('missing learned profession is named locally',A.ev('__ns.GuideCoverage()[1].title')=='Alchimie (skill 100) coverage')
A.ex('__other={class="WARRIOR",topics={"class"},status="reviewed"}; __ns.GUIDE_CATALOG={__other}')
check('other class cannot fill current class gap','No source is cataloged' in A.ev('__gap("class")'))
check('other class never offered',A.ev('#__ns.GuideChoices()')==0)
A.ex('UnitLevel=function() return -1 end')
check('unknown profile differs from missing catalog',A.ev('__ns.GuideCoverage()[1].key')=='profile')
A.ex('UnitLevel=function() return 20 end; C_SkillInfo=nil')
check('empty professions avoid claiming none are learned','may be unavailable' in A.ev('__ns.GuideCoverage(nil,true)[1].message'))
check('profession scope omits class gaps',A.ev('#__ns.GuideCoverage(nil,true)')==1)
for status,expected in [('reviewed','live advice at review'),('beta','Beta-derived'),('prelaunch','Pre-launch'),('needs_review','Needs review'),('unavailable','Unavailable'),('future','unknown')]:
    A.rt.globals()['__status']=status
    check('source label '+status,expected in A.ev('__ns.GuideReviewLabel({status=__status})'))
check('missing review date stays unknown','review date unknown' in A.ev('__ns.GuideReviewLabel({status="reviewed"})'))
check('old review visibly due','review due' in A.ev('__ns.GuideReviewLabel({status="reviewed",reviewed="2020-01-01",reviewEpoch=1577836800})'))
A.ex("""
__ns.GUIDE_CATALOG=__original; __ns.SetGuideFocus('Frost')
__ns.SetGuideSaved('moba-mage',true); __ns.SaveGuideProgress('moba-mage',true,'Private retained note')
__before=__ns.Serialize(__ns.GuideState()); __ns.GUIDE_CATALOG={}
__ns.GuideCoverage(); __ns.GuideChoices()
SlashCmdList.EPUGUILD('guides')
__rows=__ns.CommunityRows(__ns.G(),'',{kind='guides'})
""")
check('catalog removal preserves bookmark and notes',A.ev('__before==__ns.Serialize(__ns.GuideState())'))
check('actual board explains class gap',A.ev('__rows[2].key')=='guide:coverage:class')
A.ex("__rows[2].onClick()")
check('coverage opens readable explanation without an irrelevant source link',A.ev('__ns.UI.details.kind')=='guidecoverage')
check('full coverage explanation reaches real detail text', 'No source is cataloged' in A.ev('__ns.UI.details.pools.text[1]:GetText()'))
A.ex('__rows=__ns.CommunityRows(__ns.G(),"no-match",{kind="guides"})')
check('search empty state distinct from catalog coverage',A.ev('__rows[#__rows].key')=='guide:none' and 'Clear the search' in A.ev('__rows[#__rows].sub'))
A.ex('__ns.GuideState().savedOnly=true; __rows=__ns.CommunityRows(__ns.G(),"",{kind="guides"})')
check('Saved empty state retains coverage explanation',A.ev('__rows[2].key')=='guide:coverage:class' and A.ev('__rows[#__rows].title')=='No saved guides match')
A.ex('__ns.GUIDE_CATALOG=__original')
check('restored source recovers saved choice',A.ev('__ns.GuideChoices(true)[1].recommended.id')=='moba-mage')
check('restored source retains exact note',A.ev('__ns.GuideState().progress["moba-mage"].note')=='Private retained note')
check('coverage does not publish private state','Private retained note' not in A.ev('__ns.Serialize(__ns.G())'))
A.ex("__ns.UI:OpenDetails('guidechoice','leveling')")
check('recommendation shows live-at-review label', 'live advice at review' in A.ev('__ns.UI.details.pools.text[2]:GetText()'))
check('recommendation disclaims live client validation', 'not live client validation' in A.ev('__ns.UI.details.pools.text[3]:GetText()'))
check('real UI no runtime errors' ,(A.ev('__errors') or 0)==0)
print('Guide coverage checks:',check.failed,'failed')
sys.exit(bool(check.failed))
