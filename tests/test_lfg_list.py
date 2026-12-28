"""Group Finder players: everyone in the game's last Group Finder search, one
line each, with the zone they're in, sortable and filterable by role and class.

The game gives addons each listed player's level, class, roles and (most of
the time) zone. A guildmate whose zone the game leaves out gets it from the
guild roster. The window opens from Member tools, /epu lfglist, or an
"EPU list" button on the game's Find a group tab, and can dock beside it.
"""
from simcore import *

A = Client('Chris Baker')
clients[A.name] = A
A.ex("""__rosterExtra={['Tyler Baker']={21,'Hunter','HUNTER','Stormwind City'}}; __fire('GUILD_ROSTER_UPDATE')""")
tick(60)

A.ex("""
-- Five listings: two solo players, a group of three, one delisted, and you.
__res = {
  [101] = { info = { numMembers = 1, leaderName = 'Ana Moss', activityIDs = { 7 }, age = 300, comment = 'LF Deadmines' },
            players = { { name = 'Ana Moss', level = 24, classFilename = 'MAGE', className = 'Mage', assignedRole = 'NONE',
                          lfgRoles = { tank = false, healer = false, dps = true }, areaName = 'Westfall', isLeader = true } } },
  [102] = { info = { numMembers = 1, leaderName = 'Bo Stone', activityIDs = { 7, 8 }, age = 900 },
            players = { { name = 'Bo Stone', level = 26, classFilename = 'WARRIOR', className = 'Warrior', assignedRole = 'NONE',
                          lfgRoles = { tank = true, healer = false, dps = true }, isLeader = true } } },
  [103] = { info = { numMembers = 3, leaderName = 'Cara Lin', activityIDs = { 7 }, age = 600 },
            players = {
              { name = 'Cara Lin', level = 25, classFilename = 'PRIEST', className = 'Priest', assignedRole = 'HEALER',
                lfgRoles = { healer = true }, areaName = 'Duskwood', isLeader = true },
              { name = 'Dan Ox', level = 24, classFilename = 'WARRIOR', className = 'Warrior', assignedRole = 'TANK',
                lfgRoles = { tank = true, dps = true }, areaName = 'Duskwood', isLeader = false },
              { name = 'Tyler Baker', level = 21, classFilename = 'HUNTER', className = 'Hunter', assignedRole = 'DAMAGER',
                lfgRoles = { dps = true }, isLeader = false } } },
  [104] = { info = { numMembers = 1, leaderName = 'Gone Away', activityIDs = { 7 }, isDelisted = true },
            players = { { name = 'Gone Away', level = 30, classFilename = 'ROGUE', className = 'Rogue', lfgRoles = { dps = true } } } },
  [105] = { info = { numMembers = 1, leaderName = 'Chris Baker', activityIDs = { 7 }, hasSelf = true },
            players = { { name = 'Chris Baker', level = 20, classFilename = 'PALADIN', className = 'Paladin',
                          lfgRoles = { healer = true }, areaName = 'Elwynn Forest', isLeader = true } } },
}
__order = { 102, 101, 103, 104, 105 }
C_LFGList = {
  GetFilteredSearchResults = function() return #__order, __order end,
  GetSearchResultInfo = function(id) local r = __res[id]; if r then r.info.searchResultID = id; return r.info end end,
  GetSearchResultPlayerInfo = function(id, i) local r = __res[id]; return r and r.players[i] end,
  GetActivityInfoTable = function(id) return ({ [7] = { fullName = 'The Deadmines' }, [8] = { fullName = 'Wailing Caverns' } })[id] end,
}
__whispered, __invited = nil, nil
function ChatFrame_SendTell() error("Blizzard chat must not take focus from this click") end
C_PartyInfo = { InviteUnit = function(n) __invited = n end }
function IsInGroup() return false end
function __names(rows) local t = {} for _, r in ipairs(rows) do t[#t + 1] = r.name end return table.concat(t, ',') end
function __find(rows, n) for _, r in ipairs(rows) do if r.name == n then return r end end end
""")

# --- what the game gives (pure-ish) ---
A.ex("__rows, __ok = __ns.LFGPlayers()")
check('every listed player gets a line, delisted listings left out', A.ev("#__rows") == 6 and A.ev("__ok"))
check('group members each get their own line', A.ev("__find(__rows,'Dan Ox').groupSize") == 3
      and A.ev("__find(__rows,'Dan Ox').leaderName") == 'Cara Lin')
check('the zone comes from the Group Finder', A.ev("__find(__rows,'Ana Moss').zone") == 'Westfall'
      and A.ev("__find(__rows,'Ana Moss').zoneFrom") == 'lfg')
check('a guildmate the game gives no zone for gets it from the guild roster',
      A.ev("__find(__rows,'Tyler Baker').zone") == 'Stormwind City' and A.ev("__find(__rows,'Tyler Baker').zoneFrom") == 'roster')
check('anyone else with no zone stays unknown', A.ev("__find(__rows,'Bo Stone').zone") is None)
check('a solo player keeps every role they listed', A.ev("__ns.LFGRoleText(__find(__rows,'Bo Stone'))") == 'Tank, DPS')
check('a group member shows their role in the group', A.ev("__ns.LFGRoleText(__find(__rows,'Dan Ox'))") == 'Tank')
check('one activity shows by name, several as a count', A.ev("__find(__rows,'Ana Moss').activity") == 'The Deadmines'
      and A.ev("__find(__rows,'Bo Stone').activity") == '2 activities')

# --- sorting and filters (pure) ---
A.ex("__s, __c = __ns.LFGFilterSort(__rows, { sort = 'role' })")
check('by role: tanks, then healers, then DPS, class order inside a role',
      A.ev("__names(__s)") == 'Bo Stone,Dan Ox,Chris Baker,Cara Lin,Tyler Baker,Ana Moss')
check('role counts count each role a player can fill', A.ev("__c.roles.tank") == 2 and A.ev("__c.roles.healer") == 2
      and A.ev("__c.roles.dps") == 3)
A.ex("__s = __ns.LFGFilterSort(__rows, { sort = 'role', desc = true })")
check('clicking again reverses the order', A.ev("__names(__s)") == 'Ana Moss,Tyler Baker,Cara Lin,Chris Baker,Dan Ox,Bo Stone')
A.ex("__s, __c = __ns.LFGFilterSort(__rows, { sort = 'class' })")
check('by class: the game\'s class order, warriors first',
      A.ev("__names(__s)") == 'Bo Stone,Dan Ox,Chris Baker,Tyler Baker,Cara Lin,Ana Moss')
check('class counts', A.ev("__c.classes.WARRIOR") == 2 and A.ev("__c.classes.MAGE") == 1)
A.ex("__s = __ns.LFGFilterSort(__rows, { sort = 'zone' })")
check('by zone: A to Z, unknown zones last', A.ev("__names(__s)") == 'Cara Lin,Dan Ox,Chris Baker,Tyler Baker,Ana Moss,Bo Stone')
A.ex("__s = __ns.LFGFilterSort(__rows, { sort = 'level' })")
check('by level: highest first', A.ev("__s[1].name") == 'Bo Stone' and A.ev("__s[#__s].name") == 'Chris Baker')
A.ex("__s = __ns.LFGFilterSort(__rows, { sort = 'list' })")
check('listed: the order the Group Finder gives', A.ev("__names(__s)") == 'Bo Stone,Ana Moss,Cara Lin,Dan Ox,Tyler Baker,Chris Baker')
A.ex("__s, __c = __ns.LFGFilterSort(__rows, { roles = { tank = true } })")
check('only tanks: a player who listed tank and DPS still shows', A.ev("__names(__s)") == 'Bo Stone,Dan Ox')
check('class buttons count only the players the role filter lets through', A.ev("__c.classes.WARRIOR") == 2 and A.ev("__c.classes.MAGE") is None)
A.ex("__s = __ns.LFGFilterSort(__rows, { roles = { tank = true, healer = true } })")
check('two roles show players with either', A.ev("#__s") == 4)
A.ex("__s, __c = __ns.LFGFilterSort(__rows, { class = 'WARRIOR' })")
check('one class only', A.ev("__names(__s)") == 'Bo Stone,Dan Ox')
check('role buttons count only that class', A.ev("__c.roles.tank") == 2 and A.ev("__c.roles.healer") == 0 and A.ev("__c.roles.dps") == 1)
A.ex("__s = __ns.LFGFilterSort(__rows, { who = 'solo' })")
check('solo players only', A.ev("__names(__s)") == 'Bo Stone,Chris Baker,Ana Moss')
A.ex("__s = __ns.LFGFilterSort(__rows, { who = 'group' })")
check('players in groups only', A.ev("#__s") == 3)
A.ex("__s = __ns.LFGFilterSort(__rows, { query = 'duskwood' })")
check('search matches the zone', A.ev("__names(__s)") == 'Dan Ox,Cara Lin')

# --- the window ---
A.ex("__ns.UI:Show(); __ns.UI.nav.membertools:Click()")
A.ex('''function __rowKeys() local t={} for _,r in ipairs(__ns.UI.rows) do if r:IsShown() and r.data and r.data.key then t[#t+1]=r.data.key end end return table.concat(t,",") end
function __clickRow(key) for _,r in ipairs(__ns.UI.rows) do if r:IsShown() and r.data and r.data.key==key then r:GetScript("OnClick")(r); return true end end error("Missing row "..key) end''')
check('Member tools has a Group Finder players tile', 'lfglist' in A.ev('__rowKeys()').split(','))
A.ex('__clickRow("lfglist")')
check('the tile opens the window', A.ev("EPUGuildLFGList:IsShown()"))
check('it lists everyone from the last search, by role', A.ev("__names(EPUGuildLFGList.shown)") == 'Bo Stone,Dan Ox,Chris Baker,Cara Lin,Tyler Baker,Ana Moss')
check('the status line counts them and the missing zones', 'The game didn\'t give the zone for 1' in A.ev("EPUGuildLFGList.statusText"))
A.ex("EPUGuildLFGList.roleButtons.healer:Click()")
check('a role button filters and is remembered', A.ev("#EPUGuildLFGList.shown") == 2 and A.ev("__ns.db.lfgList.roles.healer") == True)
A.ex("EPUGuildLFGList.roleButtons.healer:Click()")
check('clicking it again shows everyone', A.ev("#EPUGuildLFGList.shown") == 6)
A.ex("EPUGuildLFGList.classButtons.WARRIOR:Click()")
check('a class button shows that class', A.ev("__names(EPUGuildLFGList.shown)") == 'Bo Stone,Dan Ox')
A.ex("EPUGuildLFGList.classButtons.WARRIOR:Click()")
check('and again shows every class', A.ev("#EPUGuildLFGList.shown") == 6)
A.ex("EPUGuildLFGList.head_zone:Click()")
check('a column heading sorts by it', A.ev("__ns.db.lfgList.sort") == 'zone' and A.ev("EPUGuildLFGList.shown[1].name") == 'Cara Lin')
A.ex("EPUGuildLFGList.head_zone:Click()")
check('the same heading again reverses it', A.ev("__ns.db.lfgList.desc") == True and A.ev("EPUGuildLFGList.shown[1].name") == 'Bo Stone')
A.ex("EPUGuildLFGList.head_role:Click()")
A.ex("EPUGuildLFGList.whoButton:Click()")
check('the who button switches to solo players', A.ev("__ns.db.lfgList.who") == 'solo' and A.ev("#EPUGuildLFGList.shown") == 3)
A.ex("EPUGuildLFGList.whoButton:Click(); EPUGuildLFGList.whoButton:Click()")
check('and round to everyone', A.ev("__ns.db.lfgList.who") is None)

A.ex("""function __line(n) for _, b in ipairs(EPUGuildLFGList.rowPool.used) do if b.row and b.row.name == n then return b end end end""")
A.ex("__ns.PlayerMenu=function(anchor,name) __menuName=name; __menuAnchor=anchor end; __line('Ana Moss'):GetScript('OnClick')(__line('Ana Moss'), 'LeftButton')")
check('clicking a row opens a draft for the exact player', A.ev("EPUGuildMessenger:IsShown() and EPUGuildMessenger:Key()") == 'w:Ana Moss')
A.ex("EPUGuildMessenger.box:SetText('Unsent draft'); __line('Dan Ox'):GetScript('OnClick')(__line('Dan Ox'), 'LeftButton')")
check('a different player cannot inherit an unsent draft', A.ev("EPUGuildMessenger:Key()") == 'w:Ana Moss' and A.ev("EPUGuildMessenger.box:GetText()") == 'Unsent draft')
A.ex("EPUGuildMessenger.box:SetText(''); __line('Dan Ox'):GetScript('OnClick')(__line('Dan Ox'), 'LeftButton')")
check('an empty draft can switch to a different player', A.ev("EPUGuildMessenger:Key()") == 'w:Dan Ox')
A.ex("__line('Ana Moss'):GetScript('OnClick')(__line('Ana Moss'), 'RightButton')")
check('right-clicking a solo player opens the shared menu without inviting', A.ev("__invited") is None and A.ev("__menuName")=='Ana Moss')
check('the menu anchors at the pointer instead of taking the full row width', A.ev("__menuAnchor") is None)
A.ex("""local row=__line('Ana Moss')
row:GetScript('OnEnter')(row)
row:GetScript('OnClick')(row,'RightButton')""")
check('opening the menu dismisses the player hover tooltip',
      A.ev('EPUGuildLFGTooltip and not EPUGuildLFGTooltip:IsShown()'))
A.ex("__invited=nil; __line('Dan Ox'):GetScript('OnClick')(__line('Dan Ox'), 'RightButton')")
check('group members open the same menu', A.ev("__invited") is None and A.ev("__menuName")=='Dan Ox')
check('the zone column says when it came from the roster', '(roster)' in A.ev("__line('Tyler Baker').cells[5]:GetText()"))
check('an unknown zone says Unknown', 'Unknown' in A.ev("__line('Bo Stone').cells[5]:GetText()"))

# New search results redraw an open window.
A.ex("__order = { 101 }; __fire('LFG_LIST_SEARCH_RESULTS_RECEIVED')")
tick(1)
check('a new search redraws the open window', A.ev("#EPUGuildLFGList.shown") == 1)
A.ex("__order = { 102, 101, 103, 104, 105 }; __fire('LFG_LIST_SEARCH_RESULTS_RECEIVED')")
tick(1)

# The window doesn't grow when redrawn.
A.ex('''__made = 0
local M = getmetatable(UIParent)
local fs, tex = M.CreateFontString, M.CreateTexture
M.CreateFontString = function(...) __made = __made + 1; return fs(...) end
M.CreateTexture = function(...) __made = __made + 1; return tex(...) end
local cf = CreateFrame
CreateFrame = function(...) __made = __made + 1; return cf(...) end
__ns.RefreshLFGList(); __ns.RefreshLFGList()
__before = __made
for i = 1, 20 do __ns.RefreshLFGList() end''')
check('redrawing makes no new widgets', A.ev("__made") == A.ev("__before"))

# --- the game's Group Finder ---
A.ex("""EPUGuildLFGList:Hide()
LFGParentFrame = CreateFrame('Frame', 'LFGParentFrame', UIParent)
LFGBrowseFrame = CreateFrame('Frame', 'LFGBrowseFrame', LFGParentFrame)
LFGBrowseFrame:Hide(); LFGParentFrame:Hide()
__drawn = 0
function LFGBrowseSearchEntry_Update(entry) __drawn = __drawn + 1; entry.ActivityName:SetText(entry.baseText) end
__fire('ADDON_LOADED', 'Blizzard_GroupFinder_VanillaStyle')""")
check('the Find a group tab gets an EPU list button', A.ev("__ns.lfgListBlizzButton ~= nil"))
A.ex("__ns.lfgListBlizzButton:Click()")
check('the button opens the window', A.ev("EPUGuildLFGList:IsShown()"))
check('while the window is open the button steps aside', not A.ev("__ns.lfgListBlizzButton:IsShown()"))
A.ex("EPUGuildLFGList:Hide(); EPUGuildLFGList:GetScript('OnHide')(EPUGuildLFGList)")
check('it comes back when the window closes', A.ev("__ns.lfgListBlizzButton:IsShown()"))

A.ex("LFGParentFrame:Show(); LFGBrowseFrame:Show()")
check('it stays shut with the Group Finder unless asked', not A.ev("EPUGuildLFGList:IsShown()"))
A.ex("SlashCmdList.EPUGUILD('lfglist auto on'); LFGBrowseFrame:Hide(); LFGBrowseFrame:Show()")
check('with auto on it opens beside the Group Finder', A.ev("EPUGuildLFGList:IsShown()") and A.ev("EPUGuildLFGList.docked"))
A.ex("SlashCmdList.EPUGUILD('lfglist auto off'); SlashCmdList.EPUGUILD('lfglist')")
check('/epu lfglist closes an open window', not A.ev("EPUGuildLFGList:IsShown()"))
A.ex("SlashCmdList.EPUGUILD('lfglist')")
check('/epu lfglist opens it', A.ev("EPUGuildLFGList:IsShown()"))
check('auto is off again', A.ev("__ns.db.lfgList.auto") is None)

# The zone goes on solo players' lines in the game's list.
A.ex("""__entry = CreateFrame('Button'); __entry.ActivityName = __entry:CreateFontString()
__entry.resultID = 101; __entry.baseText = 'The Deadmines'; LFGBrowseSearchEntry_Update(__entry)""")
check('a solo player\'s line in the game list gets their zone', A.ev("__entry.ActivityName:GetText()") == 'The Deadmines  |cff8fb0d0Westfall|r')
A.ex("__entry.resultID = 103; LFGBrowseSearchEntry_Update(__entry)")
check('group lines are left as the game drew them', A.ev("__entry.ActivityName:GetText()") == 'The Deadmines')
A.ex("__entry.resultID = 102; LFGBrowseSearchEntry_Update(__entry)")
check('no zone: the line is left alone', A.ev("__entry.ActivityName:GetText()") == 'The Deadmines')
A.ex("SlashCmdList.EPUGUILD('lfglist zones off'); __entry.resultID = 101; LFGBrowseSearchEntry_Update(__entry)")
check('zones off leaves the game list alone', A.ev("__entry.ActivityName:GetText()") == 'The Deadmines')
A.ex("SlashCmdList.EPUGUILD('lfglist zones on')")

# A client with no Group Finder for addons says so.
A.ex("C_LFGList = nil; __ns.RefreshLFGList()")
check('no Group Finder: the window says so', 'doesn\'t share' in A.ev("EPUGuildLFGList.statusText"))

check('no runtime errors', (A.ev('__errors') or 0) == 0)
print('LFG list tests: %d failed' % check.failed)
sys.exit(1 if check.failed else 0)
