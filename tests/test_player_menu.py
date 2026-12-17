"""Right-click a player name in EPU (chat lines, party and whisper lists,
guildmates): a popup with their online status and the game's chat menu
choices (whisper, invite, add friend, ignore, who), not a jump to the tell
window."""
from simcore import *

A = Client('Chris Baker'); clients[A.name] = A
tick(30)
A.ex('''function __labels(name) local t={} for _,it in ipairs(__ns.PlayerMenuItems(name)) do t[#t+1]=(it.value or "head")..":"..it.label..":"..(it.right or "") end return table.concat(t,"\\n") end
__calls={}
C_PartyInfo={InviteUnit=function(n) __calls[#__calls+1]="invite "..n end}
__friends={}
__ignored={}
C_FriendList={GetFriendInfo=function(n) return __friends[n] end,
  AddFriend=function(n) __calls[#__calls+1]="friend "..n end,
  IsIgnored=function(n) return __ignored[n] end,
  AddIgnore=function(n) __calls[#__calls+1]="ignore "..n end,
  DelIgnore=function(n) __calls[#__calls+1]="unignore "..n end,
  SendWho=function(q) __calls[#__calls+1]="who "..q end}
ChatFrame_SendTell=function() error("Blizzard chat must not take focus from this click") end
GetCursorPosition=function() return 400, 300 end''')

# a guildmate: online status with zone, whisper, invite, friend, ignore, who
A.ex('__ns.roster["Tyler Baker"].online=true; __ns.roster["Tyler Baker"].zone="Elwynn Forest"')
items = A.ev('__labels("Tyler Baker")')
check('the menu opens on their name and online status', items.split('\n')[0].startswith('head:Tyler Baker:') and 'Online' in items.split('\n')[0] and 'Elwynn Forest' in items.split('\n')[0])
for v in ['whisper', 'invite', 'friend', 'ignore', 'who', 'details', 'copy', 'wow']:
    check('guildmate menu offers ' + v, ('\n' + v + ':') in items)
A.ex('__ns.roster["Tyler Baker"].online=false')
items = A.ev('__labels("Tyler Baker")')
check('an offline player shows as offline', 'Offline' in items.split('\n')[0])
check('no invite for someone offline', '\ninvite:' not in items)

# someone outside the guild: status from the friends list, else unknown
items = A.ev('__labels("Grimble-OtherRealm")')
check('a stranger shows "use Who" when EPU can\'t tell', 'Use Who' in items.split('\n')[0])
check('a stranger can still be invited and whispered', '\ninvite:' in items and '\nwhisper:' in items)
check('no guild-only choices for a stranger', '\ndetails:' not in items)
A.ex('__friends["Grimble"]={connected=true, area="Ironforge"}')
items = A.ev('__labels("Grimble-OtherRealm")')
check('a friend\'s status and zone come from the friends list', 'Online' in items.split('\n')[0] and 'Ironforge' in items.split('\n')[0])
check('no "Add friend" for someone already a friend', '\nfriend:' not in items)
A.ex('__ignored["Grimble"]=true')
check('an ignored player offers Stop ignoring', '\nunignore:' in A.ev('__labels("Grimble")'))

# party members outside the guild: online from the group
A.ex('GetNumGroupMembers=function() return 2 end; IsInRaid=function() return false end; UnitName=function(u) if u=="party1" then return "Moxie" end return "Chris Baker" end; UnitIsConnected=function(u) return u~="party1" end')
check('a party member who disconnected shows offline', 'Offline' in A.ev('__labels("Moxie")').split('\n')[0])

A.ex('__ns.PlayerMenuPick("Tyler Baker", "whisper")')
check('the menu opens an EPU whisper to the full name', A.ev('EPUGuildMessenger:IsShown() and EPUGuildMessenger:Key()') == 'w:Tyler Baker')

# Other picks still use the original game actions.
for v, want in [('invite', 'invite Tyler Baker'), ('friend', 'friend Tyler Baker'), ('ignore', 'ignore Tyler Baker'), ('who', 'who n-"Tyler Baker"')]:
    A.ex('__calls={}; __ns.PlayerMenuPick("Tyler Baker", "%s")' % v)
    check('%s does the same as the game menu' % v, A.ev('__calls[1]') == want)

# right-clicking a name in EPU chat opens the menu; left-click still opens the conversation
A.ex('__opened=nil; __menu=nil; __realMenu=__ns.PlayerMenu; __ns.PlayerMenu=function(a,n) __menu=n end')
A.ex('__ns.ChatLinkClick(nil, "player:Tyler Baker-Forever", "[Tyler]", "RightButton", function(n) __opened=n end)')
check('right-clicking a name in chat opens the player menu', A.ev('__menu') == 'Tyler Baker-Forever')
check('right-clicking a name no longer jumps to the tell window', A.ev('__opened') is None)
A.ex('__ns.ChatLinkClick(nil, "player:Tyler Baker-Forever:42:PARTY", "[Tyler]", "LeftButton", function(n) __opened=n end)')
check('left-clicking a name still opens the conversation', A.ev('__opened') == 'Tyler Baker-Forever')

# the real menu opens at the mouse; the name row is only a label
A.ex('__ns.PlayerMenu=__realMenu')
A.ex('__calls={}; __ns.roster["Tyler Baker"].online=true; __ns.PlayerMenu(nil, "Tyler Baker")')
check('the popup is shown', A.ev('EPUGuildMenu:IsShown()') is True)
check('a guild list right-click opens the same menu', A.ev('__ns.GuildmateMenu ~= nil'))
A.ex('local r=EPUGuildMenu.rows[1]; r:GetScript("OnClick")(r)')
check('clicking the name row does nothing and keeps the menu open', A.ev('#__calls') == 0 and A.ev('EPUGuildMenu:IsShown()') is True)
A.ex('for _,r in ipairs(EPUGuildMenu.rows) do if r:IsShown() and r.value=="invite" then r:GetScript("OnClick")(r) end end')
check('picking Invite invites them and closes the menu', A.ev('__calls[1]') == 'invite Tyler Baker' and A.ev('EPUGuildMenu:IsShown()') is False)
print('Player menu tests:', check.failed, 'failed')
sys.exit(1 if check.failed else 0)
