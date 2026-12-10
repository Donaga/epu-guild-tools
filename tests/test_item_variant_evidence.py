"""B08: reproduce base-ID loss; report unsupported identities without schema changes."""
from simcore import *
A=Client('Chris Baker')
A.ex("""
__advance(120)
__a='|cff1eff00|Hitem:15210:0:0:0:0:0:1182:0|h[Sword of Strength]|h|r'
__b='|cff1eff00|Hitem:15210:0:0:0:0:0:1183:0|h[Sword of Stamina]|h|r'
__negative='item:15210:0:0:0:0:0:-18:0'
__ea=__ns.ItemIdentityEvidence(__a); __eb=__ns.ItemIdentityEvidence(__b)
""")
check('audit: random suffix links collapse to one current numeric ID',A.ev('__ns.ItemID(__a)==__ns.ItemID(__b)'))
check('variant payloads remain distinct opaque observations',A.ev('__ea.item==15210 and __ea.payload~=__eb.payload'))
check('same ID never verifies an exact modifier-bearing item',A.ev('__ea.scope=="unsupported_variant" and not __ea.exact and not __eb.variantSupported'))
check('linking character level alone is not reported as a modifier',A.ev('__ns.ItemIdentityEvidence("item:15210::::::::20:::::").scope=="unverified_link"'))
check('negative random suffix is also unsupported',A.ev('__ns.ItemIdentityEvidence(__negative).scope=="unsupported_variant"'))
for value in ['15210', '"15210"', '"item:15210"']:
    check('base item explicitly declines variant identity: '+value,A.ev('__ns.ItemIdentityEvidence('+value+').scope=="base_item" and not __ns.ItemIdentityEvidence('+value+').exact'))
check('all-zero full payload does not imply exact identity',A.ev('__ns.ItemIdentityEvidence("item:15210:0:0:0:0:0:0:0").scope=="unverified_link"'))
for value in ['nil','{}','0','-1','"item:0"','"item:15210:--3"','"item:15210:garbage"','"Sword"','string.rep("1",1025)']:
    check('invalid identity stays unknown: '+value,A.ev('__ns.ItemIdentityEvidence('+value+').scope=="unknown"'))
A.ex('issecretvalue=function(v) return v==__a end')
check('unavailable identity stays unknown',A.ev('__ns.ItemIdentityEvidence(__a).scope=="unknown"'))
A.ex('issecretvalue=nil')

# Actual native draft review, including the original ID aggregation failure.
A.ex("""
MailFrame._shown=true;SendMailFrame._shown=true
__mailSlots={{15210,1},{15210,2}}
GetSendMailItemLink=function(i) if i==1 then return __a elseif i==2 then return __b end end
SendMailNameEditBox:SetText('Tyler Baker')
__before=__ns.Canonical(__ns.G())
__draft=__ns.ReadBankMailDraft(); __ns.BeginBankMailReview('Tyler Baker')
""")
check('audit: draft total combines suffixes into three base items',A.ev('__draft.items[15210]==3 and #__draft.order==1'))
check('draft states base-item count scope with separate slot evidence',A.ev('__draft.identityScope=="base_item" and not __draft.exactVariants and #__draft.identityEvidence==2'))
check('slot evidence preserves each link and count',A.ev('__draft.identityEvidence[1].identity.payload~=__draft.identityEvidence[2].identity.payload and __draft.identityEvidence[2].count==2'))
check('actual native mail review warns about exact variants',A.ev('EPUGuildBankMailReview.warning:GetText():find("exact variants are not verified",1,true)~=nil'))
check('review never changes saved requests or counts',A.ev('__before==__ns.Canonical(__ns.G()) and __mailSlots[1][2]==1 and __mailSlots[2][2]==2'))
A.ex("SendMailNameEditBox:SetText('Pip Baker'); __fire('MAIL_SEND_INFO_UPDATE')")
check('variant warning does not erase recipient warning',A.ev('EPUGuildBankMailReview.warning:GetText():find("Recipient changed",1,true)~=nil and EPUGuildBankMailReview.warning:GetText():find("exact variants",1,true)~=nil'))
A.ex("GetSendMailItemLink=function(i) if i==1 then return 'item:15210' end end; __mailSlots[2]=nil; __fire('MAIL_SEND_INFO_UPDATE')")
check('stale modifier warning disappears when attachment changes',A.ev('not EPUGuildBankMailReview.warning:GetText():find("exact variants",1,true)'))

A.ex("""
local g=__ns.G()
g.recipes={['Chris Baker']={t=100,profs={Alchemy={at=90,items={118},m=1,mq={[118]=2}}}},
 ['Tyler Baker']={t=110,profs={Alchemy={at=95,items={118},m=1,mq={[118]=2}}}}}
__entry={key='item:118',item=118,prof='Alchemy',crafters={{who='Chris Baker',prof='Alchemy'},{who='Tyler Baker',prof='Alchemy'}}}
__before=__ns.Canonical(g)
__out=__ns.RecipeOutputEvidence(__entry)
""")
check('consistent fixed reports expose per-craft yield',A.ev('__out.quantityStatus=="reported_fixed" and __out.quantity==2 and __out.fixedReports==2'))
check('fixed output never promises an exact item variant',A.ev('__out.identityScope=="base_item" and not __out.exact and not __out.variantSupported'))
check('evidence includes observation time without claiming freshness',A.ev('__out.observations[1].at==90'))
check('recipe evidence does not mutate shared records',A.ev('__before==__ns.Canonical(__ns.G())'))
A.ex('__ns.G().recipes["Tyler Baker"].profs.Alchemy.mq[118]=3; __out=__ns.RecipeOutputEvidence(__entry)')
check('different fixed yields stay conflicting without a guessed total',A.ev('__out.quantityStatus=="conflicting" and __out.quantity==nil'))
check('selected crafter scopes fixed-yield evidence',A.ev('__ns.RecipeOutputEvidence(__entry,"Chris Baker").quantity==2'))
check('missing selected crafter remains unknown',A.ev('__ns.RecipeOutputEvidence(__entry,"Pip Baker").quantityStatus=="unknown"'))
for change in ['p.m=nil','p.nm={118}','p.mq={[118]=0}','p.mq={[118]=false}','p.mq="bad"','p.nm="bad"','p.items={}']:
    A.ex('local p=__ns.G().recipes["Chris Baker"].profs.Alchemy; p.m=1;p.items={118};p.nm=nil;p.mq={[118]=2}; '+change+'; __out=__ns.RecipeOutputEvidence(__entry,"Chris Baker")')
    check('unknown/excluded data never assumes one output: '+change,A.ev('__out.quantityStatus=="unknown" and __out.quantity==nil'))
A.ex('local p=__ns.G().recipes["Chris Baker"].profs.Alchemy;p.m=1;p.items={118};p.nm=nil;p.mq=nil;__out=__ns.RecipeOutputEvidence(__entry,"Chris Baker")')
check('omitted quantity means one only under explicit fixed marker',A.ev('__out.quantity==1 and __out.quantityStatus=="reported_fixed"'))
A.ex('local p=__ns.G().recipes["Tyler Baker"].profs.Alchemy;p.m=nil;__out=__ns.RecipeOutputEvidence(__entry)')
check('a known and unknown crafter do not become a unanimous yield',A.ev('__out.quantityStatus=="unknown" and __out.quantity==nil and __out.fixedReports==1 and __out.unknownReports==1'))
A.ex("""
__ns.G().recipes={['Chris Baker']={t=100,profs={Enchanting={spells={'Enhance'}},Training={spells={'Enhance'}}}}}
__ns.recipeIndex=nil; __catalog=__ns.RecipeIndex(); __service=__ns.RecipeOutputEvidence(__catalog[1])
""")
check('audit: same-name services share a directory key across professions',A.ev('#__catalog==1 and #__catalog[1].crafters==2'))
check('service evidence cannot be mistaken for item quantity',A.ev('__service.kind=="service" and __service.quantityStatus=="not_applicable" and __service.quantity==nil and __service.identityScope=="service_name"'))
A.ex('__report=__ns.RecipeExclusionReview({},"")')
check('B05 review exposes B08 service evidence without changing visibility',A.ev('__report.entries[1].output.kind=="service" and __report.visible==1'))
# Real scanner -> publisher -> index path: variable and service evidence survive honestly.
B=Client('Chris Baker')
B.ex("""
__advance(120)
GetTradeSkillLine=function() return 'Tailoring',40 end
GetNumTradeSkills=function() return 3 end
GetTradeSkillInfo=function(i) return 'Output '..i,'optimal' end
GetTradeSkillItemLink=function(i) if i<3 then return 'item:'..(2995+i) end end
GetTradeSkillNumReagents=function() return 1 end
GetTradeSkillReagentInfo=function() return 'Cloth',nil,3 end
GetTradeSkillReagentItemLink=function() return 'item:2589' end
GetTradeSkillNumMade=function(i) return 2,i==2 and 4 or 2 end
__ns.IsBoP=function() return false end
__fire('TRADE_SKILL_SHOW');__advance(4);__ns.PublishRecipes(true)
__fixed=__ns.RecipeOutputEvidence(__ns.RecipeFor('item:2996'))
__variable=__ns.RecipeOutputEvidence(__ns.RecipeFor('item:2997'))
__service=__ns.RecipeOutputEvidence(__ns.RecipeFor('spell:Output 3'))
""")
check('scanner fixed output becomes a reported yield of two',B.ev('__fixed.quantityStatus=="reported_fixed" and __fixed.quantity==2'))
check('scanner variable range is not misreported as one output',B.ev('__variable.quantityStatus=="unknown" and __variable.quantity==nil and __variable.observations[1].status=="excluded_or_ambiguous"'))
check('scanner service remains non-item output',B.ev('__service.kind=="service" and __service.quantity==nil'))
check('no Lua errors',all((c.ev('__errors') or 0)==0 for c in (A,B)))
sys.exit(1 if check.failed else 0)
