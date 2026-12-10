"""New adapters use the shared quarantine without overwriting existing contracts."""
from simcore import *
A=Client('Chris Baker');clients[A.name]=A
A.ex('''__spec={id='fixture.ready',addon='Fixture adapter',path={'FixtureAPI','Ready'},returns='boolean',contractVersion=1}
__calls=0;FixtureAPI={Ready=function() __calls=__calls+1;return true end}
__ok=__ns.RegisterOptionalAddonCapability(__spec)
''')
check('trusted descriptor registers without invoking API',A.ev('__ok and __calls==0 and not __ns.OptionalAddonCapability("fixture.ready").tested'))
A.ex("__spec.path[2]='Changed';__spec.id='changed';__ok,__ready=__ns.CallOptionalAddon('fixture.ready')")
check('descriptor is copied and guarded boolean result retained',A.ev('__ok and __ready==true and __calls==1'))
A.ex("__ok,__reason=__ns.RegisterOptionalAddonCapability({id='ledger.price',addon='Overwrite',path={'FixtureAPI','Ready'}})")
check('registration cannot replace a sibling contract',A.ev('not __ok and __reason=="duplicate-contract" and __ns.OptionalAddonCapability("ledger.price").addon=="AHledger"'))
A.ex("__ok=__ns.RegisterOptionalAddonCapability({id='fixture.secret',addon='Fixture',path={'FixtureAPI','PrivatePath'},returns='boolean',callback=function() error('never') end})")
check('executable or unknown descriptor fields rejected',not A.ev('__ok'))
A.ex("__ok=__ns.RegisterOptionalAddonCapability({id='fixture.future',addon='Fixture',path={'FixtureAPI','Ready'},contractVersion=2})")
check('unsupported future contract versions rejected',not A.ev('__ok'))
A.ex("__ok=__ns.RegisterOptionalAddonCapability({id='fixture.path',addon='Fixture',path={'FixtureAPI','../private'}})")
check('paths are API identifiers only',not A.ev('__ok'))
A.ex("__ok=__ns.RegisterOptionalAddonCapability({id='fixture.sparse',addon='Fixture',path={[1]='FixtureAPI',[3]='Ready'}})")
check('sparse argument paths rejected',not A.ev('__ok'))
A.ex("__ok=__ns.RegisterOptionalAddonCapability(setmetatable({}, {__index=function() error('PRIVATE PATH TOKEN') end}))")
check('malformed descriptor lookup is redacted and inert',not A.ev('__ok'))
A.ex("FixtureAPI.Ready=function() error('PRIVATE KEY') end;__ok,__reason=__ns.CallOptionalAddon('fixture.ready')")
check('registered API failures use existing quarantine and safe reason',A.ev('not __ok and __reason=="api-error" and __ns.OptionalAddonCapability("fixture.ready").status=="disabled"'))
A.ex("FixtureAPI.Ready=function() return false end;__ok,__ready=__ns.CallOptionalAddon('fixture.ready')")
check('replacement API recovery and legitimate false result work',A.ev('__ok and __ready==false'))
check('no runtime error from extended registry',A.ev('(__errors or 0)==0'))
sys.exit(1 if check.failed else 0)
