"""Shared registry consumers: actual registry when composed, optional pinned source locally."""
from simcore import *
import os
from pathlib import Path
A=Client('Chris Baker')
source=os.environ.get('EPU_TEST_REGISTRY_SOURCE')
if source:
    A.ex('(function(...) '+Path(source).read_text(encoding='utf-8')+' end)("EPUGuild",__ns)')
if not A.ev('type(__ns.RegisterOptionalAddonCapability)=="function"'):
    check('older base retains guarded fallback',A.ev('type(__ns.ReadPersonalSaleEvidence)=="function"'))
    sys.exit(bool(check.failed))
A.ex("""
__calls=0
GetItemInfo=function() return 'Fixture' end
C_AddOns.IsAddOnLoaded=function() return true end
C_AddOns.GetAddOnMetadata=function() return '173' end
Journalator={API={v1={GetRealmSuccessCountByItemName=function() __calls=__calls+1; return 3 end,GetRealmFailureCountByItemName=function() return 2 end,GetRealmLastSoldByItemName=function() return nil end}}}
__ns.ShowPersonalSaleEvidence(2447); __ns.PersonalSaleEvidenceCapability()
""")
check('registration and opening never query personal data',A.ev('__calls==0'))
A.ex('EPUGuildPersonalSaleEvidence.read:Click()')
check('actual shared contract is tested on explicit read',A.ev('__calls==1 and __ns.OptionalAddonCapability("journalator.sold").tested and EPUGuildPersonalSaleEvidence.snapshot.soldUnits==3'))
A.ex('Journalator.API.v1.GetRealmSuccessCountByItemName=function() __calls=__calls+1; error("PRIVATE") end; EPUGuildPersonalSaleEvidence.read:Click(); EPUGuildPersonalSaleEvidence.read:Click()')
check('failed operation is quarantined across reads',A.ev('__calls==2 and __ns.OptionalAddonCapability("journalator.sold").status=="disabled"'))
check('quarantine uses fixed error and clears old outcome',A.ev('EPUGuildPersonalSaleEvidence.snapshot.soldUnits==nil and not EPUGuildPersonalSaleEvidence.result:GetText():find("PRIVATE",1,true)'))
A.ex('Journalator.API.v1.GetRealmSuccessCountByItemName=function() __calls=__calls+1; return .5 end; EPUGuildPersonalSaleEvidence.read:Click(); EPUGuildPersonalSaleEvidence.read:Click()')
check('field-level fractional counts quarantine without repeated calls',A.ev('__calls==3 and __ns.OptionalAddonCapability("journalator.sold").status=="disabled"'))
A.ex('Journalator.API.v1.GetRealmSuccessCountByItemName=function() __calls=__calls+1; return 4 end; EPUGuildPersonalSaleEvidence.read:Click()')
check('replaced callable recovers without resetting other contracts',A.ev('__calls==4 and EPUGuildPersonalSaleEvidence.snapshot.soldUnits==4 and __ns.OptionalAddonCapability("journalator.failed").status=="available"'))
A.ex('C_AddOns.GetAddOnMetadata=function() return "174" end; EPUGuildPersonalSaleEvidence.read:Click()')
check('strict installed version guard precedes shared calls',A.ev('__calls==4 and EPUGuildPersonalSaleEvidence.snapshot.status=="version-unverified"'))
check('no runtime errors',A.ev('(__errors or 0)==0'))
sys.exit(bool(check.failed))
