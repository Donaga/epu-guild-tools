"""Snapshot-bound delivery preparation and explicit actual-draft review."""
from simcore import *

def setup():
    c=Client('Chris Baker')
    c.ex('''__advance(120); MailFrame._shown=true; __ns.cdb.bankAlt=true
__money=100000
GetSendMailMoney=function() return __mailMoney or 0 end
GetSendMailCOD=function() return __mailCOD or 0 end
GetSendMailPrice=function() local n=0 for _ in pairs(__mailSlots) do n=n+1 end return n*30 end
__ns.G().requests={
 a={who='Tyler Baker',item=2589,qty=5,delivered=2,status='approved',t=__now-3,u=__now},
 b={who='Tyler Baker',item=4306,qty=4,status='approved',t=__now-2,u=__now},
 c={who='Tyler Baker',item=2589,qty=2,status='approved',t=__now-1,u=__now}}
__bags[0]={{2589,20},{4306,20}}
function __attached() local n=0 for _,v in pairs(__mailSlots) do n=n+v[2] end return n end
function __has(report,needle) for _,b in ipairs(report.blockers) do if b:find(needle,1,true) then return true end end return false end
__preview=__ns.MemberMailPreflight('Tyler Baker')
''')
    return c

A=setup()
check('preview groups exact remaining quantities without mutating draft',A.ev('__preview.totalReady==9 and __preview.totalMissing==0 and __preview.items[1].ready==5 and __preview.items[2].ready==4 and __attached()==0 and __bags[0][1][2]==20'))
check('preparation preview is recipient-specific and copies request records',A.ev('__preview.recipient=="Tyler Baker" and __preview.rows[1].r~=__ns.G().requests.a'))
check('postage is not guessed before a game draft exists',A.ev('not __preview.postageKnown and __preview.postage==nil and __preview.attachmentSlots==2'))
A.ex("__total,__review=__ns.MailMemberRequests('Tyler Baker',__preview)")
check('approved current preview prepares exact draft',A.ev('__total==9 and __attached()==9 and __review.canSend and __review.postageKnown and __review.postage==60'))
check('preparing never marks request delivered',A.ev('__ns.G().requests.a.delivered==2 and __ns.G().requests.b.delivered==nil'))
A.ex("SendMailNameEditBox:SetText('Pip Baker'); __review=__ns.ValidateMemberMailDraft(__preview)")
check('recipient changes are caught on explicit draft review',A.ev('not __review.canSend and __has(__review,"Recipient changed")'))
A.ex("SendMailNameEditBox:SetText('Tyler'); __review=__ns.ValidateMemberMailDraft(__preview)")
check('short aliases are not accepted in place of reviewed full recipient',A.ev('not __review.canSend and __has(__review,"Recipient changed")'))
A.ex("SendMailNameEditBox:SetText('Tyler Baker'); __ns.G().requests.a.delivered=4; __review=__ns.ValidateMemberMailDraft(__preview)")
check('post-prepare request revisions require review with current remaining quantity',A.ev('not __review.canSend and __has(__review,"Requests changed") and __review.items[1].remaining==3'))

B=setup(); B.ex("__bags[0][1][2]=4; __total,__fresh,__why=__ns.MailMemberRequests('Tyler Baker',__preview)")
check('changed bag quantity invalidates old preview before touching draft',B.ev('__total==nil and __why=="stale" and __fresh.totalReady==8 and __attached()==0'))
C=setup(); C.ex("__ns.G().requests.a.u=__now+1; __total,__fresh,__why=__ns.MailMemberRequests('Tyler Baker',__preview)")
check('request revision invalidates preview even if quantity unchanged',C.ev('__total==nil and __why=="stale" and __attached()==0'))
D=setup(); D.ex("__total,__fresh,__why=__ns.MailMemberRequests('Pip Baker',__preview)")
check('recipient parameter change cannot reuse an earlier preview',D.ev('__total==nil and __why=="stale" and __attached()==0'))
E=setup(); E.ex("__mailSlots[1]={14047,2}; __total,__fresh,__why=__ns.MailMemberRequests('Tyler Baker',__preview)")
check('preexisting attachments block without destroying draft',E.ev('__total==nil and __why=="blocked" and __attached()==2'))
F=setup(); F.ex("__mailMoney=10; __total,__fresh,__why=__ns.MailMemberRequests('Tyler Baker',__preview)")
check('preexisting gold blocks preparation',F.ev('__total==nil and __why=="blocked" and __mailMoney==10 and __attached()==0'))
G=setup(); G.ex("__bags[0]={{2589,4}}; __preview=__ns.MemberMailPreflight('Tyler Baker'); __total,__review=__ns.MailMemberRequests('Tyler Baker',__preview)")
check('partial inventory produces honest missing quantities and usable draft',G.ev('__preview.totalReady==4 and __preview.totalMissing==5 and __total==4 and __review.canSend and __review.totalMissing==5'))
G.ex("local after=C_Timer.After; C_Timer.After=function(d,fn) if d~=0.1 then after(d,fn) end end; SendMail('Tyler Baker'); C_Timer.After=after; __fire('MAIL_FAILED'); __advance(1)")
check('failed mail preserves draft snapshot and does not deliver requests',G.ev('__ns.MemberMailDraftSnapshot()~=nil and __ns.G().requests.a.delivered==2 and __ns.G().requests.c.delivered==nil'))
G.ex("__review=__ns.ValidateMemberMailDraft(); SendMail('Tyler Baker'); __advance(1)")
check('successful partial retry counts only actual quantities and clears review',G.ev('__ns.G().requests.a.delivered==5 and __ns.G().requests.c.delivered==1 and __ns.G().requests.b.delivered==nil and __ns.MemberMailDraftSnapshot()==nil'))
H=setup(); H.ex("__ns.MailMemberRequests('Tyler Baker',__preview); __mailSlots[3]={14047,1}; __review=__ns.ValidateMemberMailDraft()")
check('unrequested attachments are identified explicitly',H.ev('not __review.canSend and __has(__review,"unrequested item")'))
I=setup(); I.ex("__ns.MailMemberRequests('Tyler Baker',__preview); GetSendMailPrice=nil; __review=__ns.ValidateMemberMailDraft()")
check('missing postage API remains unknown',I.ev('not __review.postageKnown and not __review.canSend and __has(__review,"Postage is unavailable")'))
J=setup(); J.ex("__ns.MailMemberRequests('Tyler Baker',__preview); __money=0; __review=__ns.ValidateMemberMailDraft()")
check('insufficient postage balance is visible',J.ev('not __review.canSend and __has(__review,"Not enough gold")'))
K=setup(); K.ex("__ns.MailMemberRequests('Tyler Baker',__preview); __fire('MAIL_CLOSED')")
check('mailbox closure discards stale active review state',K.ev('__ns.MemberMailDraftSnapshot()==nil'))
L=setup(); L.ex("__ns.MailMemberRequests('Tyler Baker',__preview); __ns.BeginBankMailReview('Pip Baker')")
check('starting another bank-mail workflow clears the old combined snapshot',L.ev('__ns.MemberMailDraftSnapshot()==nil'))
check('no runtime errors',all((c.ev('__errors') or 0)==0 for c in (A,B,C,D,E,F,G,H,I,J,K,L)))
sys.exit(1 if check.failed else 0)
