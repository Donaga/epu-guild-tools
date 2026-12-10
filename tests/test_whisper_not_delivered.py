"""A whisper to someone who isn't online: the game says "No player named 'X'
is currently playing." and never confirms it. EPU's conversation shows the
line as not delivered instead of nothing (or a line that looks sent)."""
from simcore import *

A = Client('Chris Baker'); clients[A.name] = A
tick(30)
ERR = "No player named 'Rux Mix' is currently playing."
A.ex('__fire("CHAT_MSG_WHISPER","lf1m sunken temple","Rux Mix-Forever")')
# typed in EPU's own reply box: goes out through SendChatMessage
A.ex('__ns.ChatSend("w:Rux Mix-Forever", "Hey! Want to join Sunken Temple?")')
A.ex('__fire("CHAT_MSG_SYSTEM", %r)' % ERR)
log = A.ev('__ns.ChatLog("whisper")')
last = log[len(log)]
check('the failed whisper is kept in the conversation', last.msg == 'Hey! Want to join Sunken Temple?')
check('it is marked as not delivered', last.sys == 'fail')
check('it lands in the existing conversation with them', last.who == 'Rux Mix-Forever')
check('it counts as yours, not as unread', last.out is True)
blocks = A.ev('table.concat(__ns.ChatThreadBlocks("whisper", (__ns.ChatThreadLines("w:Rux Mix-Forever", 60))), "\\n")')
check('the conversation says it was not delivered', 'Not delivered' in blocks and "isn't online" in blocks and 'Hey! Want to join Sunken Temple?' in blocks)
check('the copy of the conversation says so too', 'Not delivered to Rux Mix' in A.ev('__ns.ChatConversationText("w:Rux Mix-Forever","plain")'))
check('a reload replay marks it as not delivered', 'Not delivered to' in A.ev('__ns.FormatChatLine("whisper", __ns.ChatLog("whisper")[#__ns.ChatLog("whisper")])'))

# a whisper that arrived is confirmed by the game: nothing extra
n = A.ev('#__ns.ChatLog("whisper")')
A.ex('SendChatMessage("you there?", "WHISPER", nil, "Tyler Baker")')
A.ex('__fire("CHAT_MSG_WHISPER_INFORM","you there?","Tyler Baker")')
A.ex('__fire("CHAT_MSG_SYSTEM", "No player named \'Tyler Baker\' is currently playing.")')
log = A.ev('__ns.ChatLog("whisper")')
check('a delivered whisper is not marked failed later', A.ev('#__ns.ChatLog("whisper")') == n + 1 and log[len(log)].sys is None)

# the error about someone you never whispered changes nothing
n = A.ev('#__ns.ChatLog("whisper")')
A.ex('__fire("CHAT_MSG_SYSTEM", "No player named \'Gillian Jet\' is currently playing.")')
check('no line for an error about someone you did not whisper', A.ev('#__ns.ChatLog("whisper")') == n)

# a whisper typed in WoW's own chat to someone new starts a conversation showing it failed
A.ex('SendChatMessage("hi", "WHISPER", nil, "Moxie")')
A.ex('__fire("CHAT_MSG_SYSTEM", "No player named \'Moxie\' is currently playing.")')
log = A.ev('__ns.ChatLog("whisper")')
check('a failed whisper typed in WoW chat shows too', log[len(log)].who == 'Moxie' and log[len(log)].sys == 'fail')
print('Whisper not delivered tests:', check.failed, 'failed')
sys.exit(1 if check.failed else 0)
