import lupa.lua51 as L, sys
import os
HERE = os.path.dirname(os.path.abspath(__file__))
ADDON = os.path.join(HERE, "..", "EPUGuild").replace(os.sep, "/")
ROSTER = [("Chris Baker","Officer",1),("Tyler Baker","Member",3),("Epu Bank","Bank",4),("Newbie Stone","Initiate",4),("Chris Stone","Member",3),("Pip Baker","Member",3)]

class Client:
    def __init__(self, name, setup=None):
        self.rt = L.LuaRuntime(unpack_returned_tuples=True)
        self.name = name
        self.rt.execute(open(os.path.join(HERE, "stubs.lua")).read())
        rank = [r for r in ROSTER if r[0]==name][0]
        g = self.rt.globals()
        self.rt.execute('__name, __rankName, __rankIndex = "%s", "%s", %d' % (name, rank[1], rank[2]))
        self.rt.execute("__roster = {" + ",".join('{"%s","%s",%d}'%r for r in ROSTER) + "}")
        if setup:
            self.rt.execute(setup)
        self.rt.execute(f'__load("{ADDON}")')
        if os.environ.get("EPU_TEST_SEED"):
            self.rt.execute("math.randomseed(%d)" % int(os.environ["EPU_TEST_SEED"]))
    def ex(self, code): return self.rt.execute(code)
    def ev(self, code): return self.rt.eval(code)

clients = {}
def route():
    moved = True
    while moved:
        moved = False
        for c in list(clients.values()):
            out = c.ev("__out")
            msgs = [out[i] for i in range(1, len(out)+1)]
            c.ex("__out = {}")
            for m in msgs:
                moved = True
                p, msg, chan, tgt = m[1], m[2], m[3], m[4]
                for d in clients.values():
                    if d is c: continue
                    if chan == "WHISPER" and d.name != tgt: continue
                    # officer chat: only ranks that can read it (Officer and above here)
                    if chan == "OFFICER" and [r for r in ROSTER if r[0] == d.name][0][2] > 1: continue
                    d.rt.globals()["__fire"]("CHAT_MSG_ADDON", p, msg, chan, c.name)

def tick(sec, step=0.25):
    t = 0
    while t < sec:
        for c in clients.values(): c.ex(f"__advance({step})")
        route(); t += step

def check(label, cond):
    print(("PASS " if cond else "FAIL ") + label)
    if not cond: check.failed += 1
check.failed = 0

def tick_until(predicate, timeout=30, step=0.25):
    """Wait for an observable result while continuing paced network delivery."""
    elapsed = 0
    while not predicate() and elapsed < timeout:
        tick(step, step=step)
        elapsed += step
    return bool(predicate())



def fixed_output_fixture(client,who,profession,key,reagents,yield_count=1):
    """Install scoped synthetic observed evidence; never override the real planner."""
    client.ex("GetBuildInfo=function() return '1.60.1','60001','synthetic',16001 end;WOW_PROJECT_ID=1")
    pairs=','.join('["item:%s"]=%s'%(id,n) for id,n in reagents.items())
    client.ex("""local who,prof,key='%s','%s','%s';local g=__ns.G();local rec=g.recipes[who];local p=rec.profs[prof];p.at=__ns.Now()
p.outputEvidence={version=1,who=who,profession=prof,guild=__ns.GuildKey(),at=p.at,client=__ns.CraftClientContext(),recipes={[key]={key=key,state='fixed',source='trade',name='Synthetic observed recipe',quantity=%s,reagents={%s}}}}
__ns.db.gameClientContext=__ns.CraftClientContext()"""%(who,profession,key,yield_count,pairs))
