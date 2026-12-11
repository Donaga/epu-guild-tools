-- Connected player workflows. All actions that send, invite or move an item stay user initiated.
local _,ns=...
local function Safe(v) return ns.IsReadableString and ns.IsReadableString(v) end
local function Open(kind,key) ns.UI:Show(); ns.UI:OpenDetails(kind,key) end
local function View(view) ns.UI:Show(); ns.UI.search:SetText(""); ns.UI:SetView(view) end
local function Ago(t)
  if not tonumber(t) or t<=0 then return "age unknown" end
  local n=math.max(0,ns.Now()-t)
  return n<60 and "just now" or n<3600 and (math.floor(n/60).." min ago") or (math.floor(n/3600).." h ago")
end

-- Confidence means evidence quality, never a promise of profit.
function ns.MarketConfidence(row)
  local age=type(row.updated)=="number" and math.max(0,ns.Now()-row.updated) or row.ageDays and row.ageDays*86400
  if row.snapshot then return "Low","bundled snapshot" end
  if age and age>86400 then return "Low","prices more than a day old" end
  if row.basis=="unlisted" then return "Low","no current listing; median fallback" end
  if not age then return "Unknown","price timestamp unavailable" end
  if not row.volume or row.volume<=0 then return "Limited","no positive sales/day evidence" end
  if not row.rate then return "Moderate","recent prices and estimated demand; sell-through unavailable" end
  return "Stronger","recent prices, demand and sell-through estimates; verify at the auction house"
end

-- Provenance follows each holder, rather than treating an open bank as proof about bank alts.
function ns.BankStockEvidence(item)
  local g=ns.G(); local out={}
  for _,w in ipairs((ns.BankHoldings(item))) do
    local s=(g.bank or {})[w.holder] or {}
    local live=false
    if w.holder==ns.GB_KEY and ns.GuildBankIsOpen() then
      local stacks,tabs=ns.GuildBankLiveStacks(); local n=0
      for _,st in ipairs(stacks) do if st.id==item and (not w.tab or st.tab==w.tab) then n=n+st.n end end
      live=n==w.n and ((w.tab and tabs[w.tab] and tabs[w.tab].loaded) or not w.tab)
    end
    local t=w.tab and g.gbTabs and g.gbTabs[w.tab] and g.gbTabs[w.tab].t or s.bankTime or (type(s.v)=="number" and s.v or type(s.v)=="table" and s.v.t)
    out[#out+1]=w.holder..(w.tabName and (" / "..w.tabName) or "")..": "..w.n.." - "..(live and "checked at this open bank" or "recorded stock, "..Ago(t))
  end
  if #out==0 then out[1]="No recorded stock. A historical item can wait for restock." end
  return out
end

function ns.RequestBlockers(id)
  local g=ns.G(); local r=g and g.requests[id]; local out={}
  if not r then return {"Request no longer exists"} end
  local target=r.to or r.who
  if not ns.Member(target) then out[#out+1]="Recipient needs checking" end
  if r.status~="approved" then out[#out+1]="Waiting for bank approval" end
  local remaining=ns.Remaining(r)
  if r.crafter then return {"Crafting request: use the crafter's materials and delivery workflow"} end
  local carried=ns.BagCount and ns.BagCount(r.item) or (GetItemCount and GetItemCount(r.item,false)) or 0
  if carried>=remaining then out[#out+1]="In your bags: prepare mail at a mailbox"; return out end
  local holders=ns.BankHoldings(r.item)
  local elsewhere={}; local bank=0
  for _,w in ipairs(holders) do if w.holder==ns.GB_KEY then bank=bank+w.n elseif w.holder~=ns.me then elsewhere[w.holder]=true end end
  local names={} for name in pairs(elsewhere) do names[#names+1]=name end; table.sort(names)
  if #names>0 then out[#out+1]="Stock on bank alt: "..table.concat(names,", ") end
  if bank>0 then
    if not ns.GuildBankIsOpen() then out[#out+1]="Open the guild bank to check withdrawals"
    else
      local steps,taken,held,limited=ns.PlanGuildBankPull(r.item,math.max(0,remaining-carried))
      if limited then out[#out+1]="Withdrawal limit prevents taking the full amount" end
      if (taken or 0)==0 then out[#out+1]="No accessible stack: tabs may be loading, locked or restricted" else out[#out+1]="Pull available stock from the guild bank" end
    end
  end
  local shortage,reason=ns.RequestRestock(id)
  if shortage==nil then out[#out+1]=Safe(reason) and reason or "Restock demand is unknown; review craft output and material evidence."
  elseif shortage>0 then out[#out+1]="Waiting for restock: "..shortage.." after earlier reservations" end
  if #out==0 then out[1]="Check bag stock, bank access and delivery address" end
  return out
end

-- The same deposit planner is used by the preview and the actual drop operation.
function ns.GuildVaultDepositPreview(id)
  if not ns.GuildBankIsOpen() then return nil,nil,"Open the guild bank before depositing" end
  if not id then local kind; kind,id=GetCursorInfo(); if kind~="item" then return end end
  local stacks,tabs,pending=ns.GuildBankLiveStacks()
  local plan=ns.GuildBankTabPlan() or {}; local home=(plan.home or {})[ns.ItemCategory(id)]
  local maxStack=select(8,GetItemInfo(id))
  local tab,slot,why=ns.GuildVaultDepositSpot(id,1,tabs,stacks,home,GetCurrentGuildBankTab and GetCurrentGuildBankTab(),tonumber(maxStack))
  if not tab then return nil,nil,pending>0 and "Wait for bank tabs to load" or "No room in a tab you may deposit into" end
  return tab,slot,"Drop into "..(tabs[tab].name or ("tab "..tab))..", slot "..slot..(why=="stack" and " (top up stack)" or " (empty slot)")
end
local function DepositHint()
  local w=_G.EPUGuildVault
  if w and w:IsShown() and w.status then
    local _,_,text=ns.GuildVaultDepositPreview()
    if text then w.status:SetText(text) end
  end
end
ns.On("CURSOR_CHANGED",DepositHint)

function ns.LatestFailedWhisper(who)
  if not Safe(who) then return end
  local rows=ns.ChatLog("whisper") or {}
  for i=#rows,1,-1 do
    local e=rows[i]
    if Safe(e.who) and ns.Short(e.who)==ns.Short(who) and e.out then return e.sys=="fail" and e or nil end
  end
end
function ns.ShowFailedWhisper(who) return Open("failedwhisper",who) end
function ns.RetryFailedWhisper(who)
  local e=ns.LatestFailedWhisper(who)
  if not e or not Safe(e.msg) or not Safe(e.who) then return false end
  if InCombatLockdown and InCombatLockdown() then ns.Print("Prepare the retry after combat."); return false end
  -- Prepare only. Enter is a separate player action, and no offline send queue is kept.
  if ChatFrame_OpenChat then ChatFrame_OpenChat("/w "..e.who.." "..e.msg); return true end
  return false
end

function ns.MissingPartyRoles(desired)
  desired=desired or {tank=1,healer=1,dps=3}
  local have={tank=0,healer=0,dps=0}; local map={TANK="tank",HEALER="healer",DAMAGER="dps"}
  local units={"player"}; local n=GetNumGroupMembers and GetNumGroupMembers() or 0; local raid=IsInRaid and IsInRaid()
  if raid then units={} end
  for i=1,(raid and n or math.max(0,n-1)) do units[#units+1]=(raid and "raid" or "party")..i end
  for _,u in ipairs(units) do
    local r=UnitGroupRolesAssigned and UnitGroupRolesAssigned(u)
    if not (issecretvalue and issecretvalue(r)) and map[r] then have[map[r]]=have[map[r]]+1 end
  end
  local filters={}; local missing={}
  for _,r in ipairs({"tank","healer","dps"}) do missing[r]=math.max(0,(desired[r] or 0)-have[r]); if missing[r]>0 then filters[r]=true end end
  return filters,missing
end
function ns.FindMissingPlayers()
  local roles=ns.MissingPartyRoles(); ns.SetLFGWorkflowFilter("",roles)
  ns.Print("Filtered for unfilled party roles. Search in WoW's Group Finder to update results; unassigned roles may need manual adjustment.")
end
function ns.FindEventPlayers(id)
  local r=(ns.G() or {}).guildEvents and ns.G().guildEvents[id]; if not r then return end
  local places=r.places or {t=1,h=1,d=math.max(0,(r.slots or 5)-2)}
  local roles,missing=ns.MissingPartyRoles({tank=places.t,healer=places.h,dps=places.d})
  local query=r.dungeon or r.title
  ns.SetLFGWorkflowFilter(query,roles)
  ns.Print("Showing matching results from your last search for "..query..". Open WoW's Group Finder and select that activity for fresh results. Roles use your current party, not future signups.")
end

-- Item restrictions come from structured tooltip lines, not guessed item names.
function ns.BankGearRestrictions(id,class)
  local api=C_TooltipInfo and C_TooltipInfo.GetItemByID
  if not api then return true,"Restriction data unavailable; read tooltip" end
  local ok,data=pcall(api,id); if not ok or type(data)~="table" then return true,"Restriction data unavailable; read tooltip" end
  local className=(LOCALIZED_CLASS_NAMES_MALE or {})[class] or (LOCALIZED_CLASS_NAMES_FEMALE or {})[class]
  local format=ITEM_CLASSES_ALLOWED
  local prefix=Safe(format) and format:match("^(.-)%%s")
  for _,line in ipairs(data.lines or {}) do
    local text=line.leftText
    if Safe(text) then
      text=text:gsub("|c%x%x%x%x%x%x%x%x",""):gsub("|r","")
      if prefix and prefix~="" and text:sub(1,#prefix)==prefix and className then
        local allowed=false
        for token in text:sub(#prefix+1):gmatch("[^,]+") do if token:match("^%s*(.-)%s*$")==className then allowed=true end end
        if not allowed then return false,"Class restricted" end
      end
      if ITEM_UNIQUE_EQUIPPABLE and text==ITEM_UNIQUE_EQUIPPABLE and GetInventoryItemID then
        for slot=1,19 do if GetInventoryItemID("player",slot)==id then return false,"Unique-equipped item already worn" end end
      end
    end
  end
  return true
end
local weights={
 tank={ITEM_MOD_STAMINA_SHORT=1,ITEM_MOD_AGILITY_SHORT=.5,ITEM_MOD_STRENGTH_SHORT=.3,RESISTANCE0_NAME=.03,ITEM_MOD_DEFENSE_SKILL_RATING_SHORT=2},
 healer={ITEM_MOD_INTELLECT_SHORT=1,ITEM_MOD_SPIRIT_SHORT=.7,ITEM_MOD_HEALING_DONE_SHORT=1,ITEM_MOD_MANA_REGENERATION_SHORT=2},
 physical={ITEM_MOD_STRENGTH_SHORT=1,ITEM_MOD_AGILITY_SHORT=1,ITEM_MOD_ATTACK_POWER_SHORT=.5},
 caster={ITEM_MOD_INTELLECT_SHORT=1,ITEM_MOD_SPIRIT_SHORT=.2,ITEM_MOD_SPELL_POWER_SHORT=1,ITEM_MOD_SPELL_DAMAGE_DONE_SHORT=1},
}
local function Score(link,w)
  if not link then return 0 end
  local f=(C_Item and C_Item.GetItemStats) or GetItemStats
  if not f then return end
  if type(link)=="number" then link=ns.ItemLink(link) end
  local ok,stats=pcall(f,link); if not ok or type(stats)~="table" then return end
  local sum=0
  for stat,weight in pairs(w) do if type(stats[stat])=="number" and not (issecretvalue and issecretvalue(stats[stat])) then sum=sum+stats[stat]*weight end end
  return sum
end
function ns.BankGearRoleComparison(id,loc,class)
  local profile=ns.cdb.bankGear and ns.cdb.bankGear.profile; local w=weights[profile]; if not w then return end
  local slot={INVTYPE_HEAD=1,INVTYPE_NECK=2,INVTYPE_SHOULDER=3,INVTYPE_CHEST=5,INVTYPE_ROBE=5,INVTYPE_WAIST=6,INVTYPE_LEGS=7,INVTYPE_FEET=8,INVTYPE_WRIST=9,INVTYPE_HAND=10,INVTYPE_CLOAK=15,INVTYPE_RANGED=18,INVTYPE_RANGEDRIGHT=18,INVTYPE_RELIC=18}
  -- Weapons/trinkets and paired slots need proc, DPS and set modelling: retain item-level comparison.
  if not slot[loc] or not GetInventoryItemLink then return end
  local a,b=Score(id,w),Score(GetInventoryItemLink("player",slot[loc]),w)
  if a and b and (a>0 or b>0) then return a,b end
end

function ns.SignupReconciliation(id)
  local g=ns.G() or {}; local by={}; local snap=ns.CalendarSignupSnapshot(id)
  local evidence=ns.CalendarSignupEvidence and ns.CalendarSignupEvidence(id) or {state=snap and "fresh" or "missing"}
  for _,r in ipairs(ns.AddonEventResponses(id)) do
    by[r.who]={who=r.who,epu=r.state,role=r.role,source=r.via=="discord" and "Discord imported" or "In game",t=r.t}
  end
  -- Older records identify their event in the map key.
  for key,r in pairs(g.eventResponses or {}) do
    if type(key)=="string" and key:sub(1,#id+1)==id.."\030" and ns.Member(r.who) then
      by[r.who]=by[r.who] or {who=r.who,epu=r.state,role=r.role,source=r.via=="discord" and "Discord imported" or "In game"}
    end
  end
  if snap then for who,r in pairs(snap.rows) do
    by[who]=by[who] or {who=who}; by[who].calendar=r.state; by[who].conflict=by[who].epu and by[who].epu~=r.state or false
  end end
  if evidence.state=="expired" then
    for who,r in pairs(evidence.rows or {}) do
      by[who]=by[who] or {who=who}; by[who].lastCalendar=r.state
    end
  end
  if ns.IsTrusted(ns.me) or ns.IsSyncHelper(ns.me) then
    for _,e in ipairs(ns.InboxEntries() or {}) do
      local guild=ns.GuildKey(); local validGuild=type(e.guild)=="string" and (e.guild==guild or guild:sub(1,#e.guild+3)==e.guild.." - ")
      if e.kind=="event_response" and e.event==id and Safe(e.who) and ns.Member(e.who) and not ((ns.db.inboxDone or {})[e.id])
        and ({going=true,tentative=true,declined=true})[e.state] and validGuild and type(e.t)=="number" and e.t<=ns.Now()+300 and ns.Now()-e.t<7*86400 then
        local row=by[e.who] or {who=e.who};by[e.who]=row
        local revision=type(e.revision)=="number" and e.revision or 0
        local pendingKey=type(e.id)=="string" and e.id or ""
        -- Deterministic newest staged entry. Inbox order is not a timestamp.
        if not row.pendingAt or e.t>row.pendingAt or (e.t==row.pendingAt and (revision>(row.pendingRevision or 0)
          or (revision==(row.pendingRevision or 0) and pendingKey>(row.pendingKey or "")))) then
          row.pending=e.state;row.pendingAt=e.t;row.pendingRevision=revision;row.pendingKey=pendingKey
        end
      end
    end
  end
  local rows={}
  for _,r in pairs(by) do
    r.effectiveState=r.calendar or r.epu
    r.effectiveSource=r.calendar and "WoW calendar" or r.source
    r.nativeStatus=evidence.state;r.nativeAgeSeconds=evidence.ageSeconds;r.nativeExpiresInSeconds=evidence.expiresInSeconds
    r.observedConflict=r.lastCalendar and r.epu and r.lastCalendar~=r.epu or false
    r.roleSource=r.role and r.source or nil
    rows[#rows+1]=r
  end
  table.sort(rows,function(a,b) return a.who<b.who end)
  return rows,snap,evidence
end
function ns.SignupEvidenceText(row)
  local labels={going="Going",tentative="Tentative",declined="Can't make it"}
  local text
  if row.effectiveState then
    text=(row.effectiveSource or "EPU").." wins: "..(labels[row.effectiveState] or row.effectiveState).."."
  else text="No current response counted." end
  if row.conflict then
    text=text.." Disagrees with "..(row.source or "EPU").." "..(labels[row.epu] or row.epu).."."
  end
  if row.nativeStatus=="fresh" then
    text=text.." WoW snapshot "..(row.nativeAgeSeconds or 0).."s old; expires in "..(row.nativeExpiresInSeconds or 0).."s."
    if row.roleSource then text=text.." Role/note from "..row.roleSource.."." end
  elseif row.nativeStatus=="expired" then
    text=text.." WoW snapshot expired ("..(row.nativeAgeSeconds or 0).."s old); refresh attendees."
    if row.lastCalendar then text=text.." Last observed WoW: "..(labels[row.lastCalendar] or row.lastCalendar).."; not counted." end
  elseif row.nativeStatus=="mismatch" then
    text=text.." WoW snapshot belongs to an earlier title/start; refresh the matching event."
  else text=text.." No WoW attendee snapshot read here this session." end
  if row.pending then text=text.." Discord "..(labels[row.pending] or row.pending).." awaiting import; not counted." end
  return text
end
function ns.RunPreparation(id)
  local g=ns.G() or {}; local event=(g.guildEvents or {})[id]; local dungeon
  local name=event and (event.dungeon or event.title) or id
  for _,d in ipairs(ns.DUNGEON_READINESS or {}) do if d.id==name or d.name==name or d.name:gsub(" %(Forever%)","")==name then dungeon=d; break end end
  local out={}; if not dungeon then return {{title="Choose a supported dungeon",text="No exact dungeon match. Edit the event's dungeon selector before using its preparation checklist."}} end
  out[#out+1]={title=dungeon.name,text="Suggested levels "..dungeon.levelRange[1].."-"..dungeon.levelRange[2].."; meet in "..dungeon.zone}
  local completed,needed=ns.GetGuildReadiness(dungeon); local ready={}
  for _,r in ipairs(completed or {}) do ready[r.name]=true end
  local responses=event and ns.EventResponses(id) or {{who=ns.me,state="going"}}
  for _,r in ipairs(responses) do if r.state=="going" then
    local text=dungeon.key=="None" and "No key required" or ready[r.who] and "Key / attunement recorded" or "Key / attunement not confirmed: "..(dungeon.key or "check Readiness")
    local level=(ns.roster[r.who] or {}).level
    text=text..(level and ("; level "..level..(level<dungeon.levelRange[1] and " below suggested range" or "")) or "; level unknown")
    out[#out+1]={title=r.who,text=text}
  end end
  local personal=ns.db.personalTrackers or {}; local realm=GetRealmName and GetRealmName() or ""; local record=((personal.lockouts or {})[realm] or {})[ns.me]
  local matched=false
  for _,lock in ipairs(record and record.items or {}) do if lock.name==dungeon.name and lock.expires>ns.Now() then matched=true; out[#out+1]={title="Your saved lockout",text=lock.name.." resets "..date("%b %d %H:%M",lock.expires).." (recorded "..Ago(record.updated)..")"} end end
  if not matched then out[#out+1]={title="Your lockouts",text=record and ("No matching saved lockout; recorded "..Ago(record.updated)..". Check Personal trackers before travelling.") or "Not scanned yet. Open Personal trackers and check your lockouts."} end
  for _,item in ipairs(personal.consumables or {}) do
    local n=GetItemCount and GetItemCount(item.id,false) or 0
    out[#out+1]={title=item.name or ns.ItemName(item.id),text=n.." / "..item.target.." in your bags"}
  end
  if #(personal.consumables or {})==0 then out[#out+1]={title="Consumables",text="Choose your personal consumable targets in Personal trackers."} end
  return out
end

local commands={
 {"Home","Guild overview and shortcuts","open:home"}, {"Guildmates","Online roster and profiles","open:roster"},
 {"Chat","Guild party raid and whispers","chat"}, {"News","Guild announcements and milestones","open:news"},
 {"Bank needs","Restock targets and donations needed","open:needs"}, {"Shopping","Approved requests shopping list","open:shopping"},
 {"Donations","Guild donation history","open:donations"}, {"Crafters","Guild profession directory","open:crafters"},
 {"Recipes","Guild crafting recipes and materials","open:recipes"}, {"Projects","Guild material projects","open:projects"},
 {"Settings","Addon preferences and options","open:settings"}, {"Getting started","Member onboarding checklist","open:onboarding"},
 {"Reputation","Faction reputation categories standing goals favorites history rep per hour","rep"},
 {"Quest progress","Quest completion evidence Questie Attune current character","questprogress"},
 {"XP history","Experience sources daily weekly monthly and leveling rates","xp"},
 {"Gold and budget","Spending income and weekly budget","gold"}, {"Rate bar","XP gold and profession session rates","bar settings"},
 {"Flight timer","Travel timer preview position and settings","flight"}, {"Chat and log windows","Pop-out chat XP loot and server logs","logs"},
 {"Zone guide","Dungeon entrances trainers and vendors","zone"}, {"Leveling advisor","Suggested zones dungeons and milestones","leveling"},
 {"Readiness","Dungeon keys and attunements","dungeons"}, {"Raid preparation","Raid status and squads","raidprep"},
 {"Dungeon runs","Guild attendance and run history","runs"}, {"Leveling board","Weekly guild leveling progress","levelboard"},
 {"Rested XP","Rested experience across alts","rested"}, {"Camping","Camping stations and blueprints","camping"},
 {"Writs and crates","Waylaid supplies profession turn-ins","writs"}, {"Groups","Guild quick groups and help","groups"},

 {"Bank","Browse recorded bank stock and request items","bank"}, {"Guild bank view","Vault categories, tabs and placement","vault"},
 {"Gear for you","Weapons, armor and role comparisons","bankgear"}, {"Requests","Bank deliveries and approval","requests"},
 {"Fulfillment","Why a delivery is blocked","fulfilhelp"}, {"Group Finder players","Roles, classes and zones","lfglist"},
 {"Find missing roles","Filter for your current party","missingroles"}, {"Guild activities","Calendar events signups and per-event reminder snooze","calendar"},
 {"Preparation","Dungeon keys, consumables and lockouts","preparation"}, {"Guides","Leveling talents professions fishing","guides"},
 {"Market","Crafting gathering profit and auction evidence","market"}, {"Mail tools","Collect mail and AH gold","mailtools"},
 {"Personal trackers","Lockouts cooldowns consumables sessions","trackers"}, {"Spell ranks","Update trained spell ranks","ranks"},
 {"Guild invites","Discord recruitment requests","invites"}, {"Needed materials","Your profession shopping list","neededmats"},
 {"Quests","Find guildmates on your quests","quests"}, {"Map","Guild positions and minimap button","map"},
 {"Notification presets","Quiet, social or organiser alerts","noticepresets"}, {"Sync status","Addon versions and last guild sync","syncoverview"},
 {"Today","Your active requests events materials and spell ranks","today"},
 {"UI profiles","Review safe member officer helper UI settings","profiles"},
 {"Reading text","Main window and Gold Tracker reading text size","readability"},
 {"Why alerts go here","Explain quiet hours mutes and notification routing","alertswhy"},
 {"Walkthroughs","Step-by-step request delivery and signup instructions","walkthrough"},
 {"Plan a session","Choose useful activities for your available time","sessionplan"},
 {"Availability polls","Suggest event times and record availability separately from signups","polls"},
 {"Mentor matching","Opt into private helper or learner preferences","mentors"},
 {"Deliveries","Recipient queue fresh mail review and recovery","deliveries"},
 {"Recipe wishlist","Private missing recipes and observed source evidence","wishlist"},
 {"Training plan","Review observed trainer costs and optional estimates","training"},
 {"My other inventory","Explicit optional Syndicator item review across known characters","inventory"},
 {"Personal sales","Compare your optional Journalator evidence with market estimates","sales"},
 {"Sync save advice","Recorded pending-work advice and safe manual reload information","reloadadvice"},
 {"Private sync timeline","Loaded current-character importer observations and receipt limits","timeline"},
 {"Reusable kits","Review missing kit items and explicit pending requests","kits"},
 {"My kit progress","Track current kit child requests and recorded deliveries","kitprogress"},
 {"Restock targets","Officer review of private stock proposals and history limits","restock"},
 {"Supply contracts","Opt-in quantity commitments deadlines and officer receipt review","supplies"},
 {"Route exchange","Review export and explicitly save private EPU route text","routexchange"},
}
function ns.WorkflowCommands(query)
  query=(query or ""):lower(); local out={}
  for _,r in ipairs(commands) do if (r[1].." "..r[2].." "..r[3]):lower():find(query,1,true) then out[#out+1]=r end end
  return out
end
-- Favorites contain only a bounded allowlist of existing tool IDs. They live
-- in the current character record, never in shared guild or helper payloads.
local favoriteCommands={}
for _,command in ipairs(commands) do favoriteCommands[command[3]]=command end
local FAVORITE_LIMIT=12
local function KnownFavorite(id)
  return ns.IsReadableString(id) and favoriteCommands[id]~=nil
end
function ns.ToolFavoriteIds()
  local saved=ns.cdb and ns.cdb.toolFavorites
  local result,seen={},{}
  if type(saved)~="table" or saved.version~=1 or type(saved.ids)~="table" then return result end
  for index,id in ipairs(saved.ids) do
    if index>128 then break end
    if KnownFavorite(id) and not seen[id] then
      result[#result+1]=id;seen[id]=true
      if #result>=FAVORITE_LIMIT then break end
    end
  end
  return result
end
function ns.IsToolFavorite(id)
  if not KnownFavorite(id) then return false end
  for _,value in ipairs(ns.ToolFavoriteIds()) do if value==id then return true end end
  return false
end
function ns.SetToolFavorite(id,on)
  if type(ns.cdb)~="table" or not KnownFavorite(id) or type(on)~="boolean" then return false,"Choose an existing tool." end
  local saved=ns.cdb.toolFavorites
  if type(saved)=="table" and saved.version~=1 then return false,"These favorites were saved by a different format; update the addon first." end
  local ids,found={},false
  for _,value in ipairs(ns.ToolFavoriteIds()) do
    if value==id then found=true;if on then ids[#ids+1]=value end
    else ids[#ids+1]=value end
  end
  if on and not found then
    if #ids>=FAVORITE_LIMIT then return false,"You can pin up to 12 tools. Unpin one first." end
    ids[#ids+1]=id
  end
  ns.cdb.toolFavorites={version=1,ids=ids}
  return true
end
function ns.ToolLauncherCommands(query,favoritesOnly)
  local favorites={};for index,id in ipairs(ns.ToolFavoriteIds()) do favorites[id]=index end
  local indexed={}
  for index,command in ipairs(ns.WorkflowCommands(query)) do
    if not favoritesOnly or favorites[command[3]] then indexed[#indexed+1]={command=command,index=index,rank=favorites[command[3]] or math.huge} end
  end
  table.sort(indexed,function(a,b) if a.rank~=b.rank then return a.rank<b.rank end return a.index<b.index end)
  local result={};for _,entry in ipairs(indexed) do result[#result+1]=entry.command end
  return result
end
local launcher
function ns.ShowToolLauncher()
  if not launcher then
    local w=ns.InterfaceWindow("EPUGuildToolLauncher",UIParent,"Find a tool",540,440); launcher=w
    w.search=ns.InterfaceInput(w,500,"Search tools: mail, talents, fishing..."); w.search:SetPoint("TOPLEFT",20,-42)
    w.buttons={};w.pinButtons={};w.page=1;w.favoritesOnly=false
    function w:Refresh()
      if self.favoriteCharacter~=ns.cdb then self.favoriteCharacter=ns.cdb;self.favoritesOnly=false;self.page=1 end
      local rows=ns.ToolLauncherCommands(self.search:GetText(),self.favoritesOnly)
      local count=math.max(1,math.ceil(#rows/9)); self.page=math.max(1,math.min(self.page,count))
      self.favorites:SetLabel(self.favoritesOnly and "Favorites: On" or "Favorites: Off")
      self.favorites:SetOn(self.favoritesOnly)
      for i=1,9 do
        local b=self.buttons[i];local pin=self.pinButtons[i]
        if not b then
          b=ns.InterfaceButton(self,"",440,30);b:SetPoint("TOPLEFT",20,-106-(i-1)*33);self.buttons[i]=b
          pin=ns.InterfaceButton(self,"Pin",55,30);pin:SetPoint("TOPLEFT",465,-106-(i-1)*33);self.pinButtons[i]=pin
        end
        local r=rows[(self.page-1)*9+i];b:SetShown(r~=nil);pin:SetShown(r~=nil)
        b.toolID=r and r[3];pin.toolID=r and r[3]
        if r then
          local cmd=r[3];local favorite=ns.IsToolFavorite(cmd)
          b:SetLabel(r[1].." - "..r[2]);b:SetScript("OnClick",function() w:Hide();SlashCmdList.EPUGUILD(cmd) end)
          pin:SetLabel(favorite and "Unpin" or "Pin");pin:SetOn(favorite)
          pin:SetScript("OnClick",function()
            local ok,reason=ns.SetToolFavorite(cmd,not ns.IsToolFavorite(cmd))
            if not ok then ns.Print(reason) end
            w:Refresh()
          end)
        else b:SetScript("OnClick",nil);pin:SetScript("OnClick",nil) end
      end
      self.counter:SetText(self.page.." / "..count.." pages - "..#rows..(self.favoritesOnly and " favorites" or " tools"))
      self.empty:SetShown(#rows==0)
      self.empty:SetText(self.favoritesOnly and "No matching favorites. Turn Favorites off and pin a tool." or "No matching tools. Try another search.")
    end
    w.favorites=ns.InterfaceButton(w,"Favorites: Off",130,22);w.favorites:SetPoint("TOPLEFT",20,-76)
    w.favorites:SetScript("OnClick",function() w.favoritesOnly=not w.favoritesOnly;w.page=1;w:Refresh() end)
    w.hint=ns.InterfaceFont(w,11,ns.InterfaceColors.muted);w.hint:SetPoint("TOPLEFT",160,-81);w.hint:SetText("Pin up to 12 tools to keep them first.")
    w.empty=ns.InterfaceFont(w,12,ns.InterfaceColors.muted);w.empty:SetPoint("TOPLEFT",20,-112);w.empty:SetWidth(500)
    w.counter=ns.InterfaceFont(w,11,ns.InterfaceColors.muted);w.counter:SetPoint("BOTTOM",0,15)
    w.previous=ns.InterfaceButton(w,"Previous",80,22);w.previous:SetPoint("BOTTOMLEFT",20,12);w.previous:SetScript("OnClick",function() w.page=math.max(1,w.page-1);w:Refresh() end)
    w.next=ns.InterfaceButton(w,"Next",80,22);w.next:SetPoint("BOTTOMRIGHT",-20,12);w.next:SetScript("OnClick",function() if w.page*9<#ns.ToolLauncherCommands(w.search:GetText(),w.favoritesOnly) then w.page=w.page+1 end;w:Refresh() end)
    w.search.onChange=function() w.page=1;w:Refresh() end
    w.search.onEnter=function() local rows=ns.ToolLauncherCommands(w.search:GetText(),w.favoritesOnly);if #rows==1 then w:Hide();SlashCmdList.EPUGUILD(rows[1][3]) end end
  end
  launcher:Show();launcher:Refresh();launcher.search:SetFocus()
end

function ns.ApplyNotificationPreset(name)
  local s=ns.CommunityState(); local p={quiet={mode="digest"},social={mode="instant"},organiser={mode="digest",events="instant"}}
  local profile=p[name]; if not profile then return false end
  s.mode=profile.mode; s.categories=s.categories or {}; s.categories.events=profile.events; s.categories.reminders=profile.events
  -- Only this preset's routing is changed. Keep quiet hours, mutes, bookmarks and sharing preferences.
  ns.Changed(); return true
end
function ns.FillWorkflowDetails(kind,key,det)
  if kind=="failedwhisper" then
    local e=ns.LatestFailedWhisper(key); det:Reset(nil,nil,"Whisper recovery",key)
    if not e then det:Text("No latest failed whisper to recover."); return true end
    det:Text("Not delivered. Copy the text, or prepare a retry and press Enter in WoW chat.")
    local box=det:Field("Copy message",e.msg,180)
    det:Buttons({{"Copy message",function() box:SetFocus(); box:HighlightText() end},{"Prepare retry",function() ns.RetryFailedWhisper(key) end}})
    return true
  elseif kind=="signupreview" then
    local r=(ns.G() or {}).guildEvents[key]; if not r then return false end
    det:Reset(nil,nil,"Signup sources",r.title)
    local rows,snap=ns.SignupReconciliation(key)
    det:Text(snap and ("WoW calendar snapshot "..math.floor(GetTime()-snap.at).."s old; native response wins in the normal signup list.") or "No fresh WoW calendar snapshot. Open the linked event and refresh attendees.")
    det:Text("Discord responses still on the internet are not visible until a helper imports them. Imported responses and any locally staged responses awaiting import are identified below. This is a snapshot, not a live Discord queue.")
    for _,v in ipairs(rows) do det:Text(v.who..": "..(v.source or "Calendar only").." "..(v.epu or "no EPU response").." / WoW "..(v.calendar or "unknown")..(v.conflict and " - CONFLICT: review both sources" or "")..(v.pending and (" - awaiting import: "..v.pending) or "")) end
    if #rows==0 then det:Text("No imported signups yet.") end
    det:Buttons({{"WoW calendar",function() Open("eventcalendar",key) end},{"Refresh open event",function() ns.ReadOpenCalendarSignups(); ns.UI:FillDetails() end}})
    return true
  elseif kind=="runprep" then
    det:Reset(nil,nil,"Dungeon preparation",key)
    local preparation=ns.EventPreparation(key)
    det:Section("Your preparation")
    for _,step in ipairs(preparation.steps) do
      det:Section(step.title.." · "..step.state)
      det:Text(step.text)
      det:Text("Source: "..tostring(step.source).." · observed "..(step.observedAt and (date("%Y-%m-%d %H:%M",step.observedAt).." your local time") or "time unknown"))
      if step.bank then
        if step.bank.uncertain then
          det:Text("Bank snapshot: "..step.bank.physical.." physical; "..step.bank.requested.." known request deductions; available unknown because craft requirements are unresolved. Not allocated to you.")
        else det:Text("Bank snapshot: "..step.bank.physical.." physical - "..step.bank.requested.." requested = "..step.bank.available.." available. Not allocated to you.") end
        if not step.bank.reconciled then det:Text("Bank accounting needs review before acting.") end
        for _,text in ipairs(step.bank.evidence or {}) do det:Text(text) end
      end
      for _,expires in ipairs(step.expires or {}) do
        det:Text("Recorded lockout reset: "..date("%Y-%m-%d %H:%M",expires).." local; event: "..date("%Y-%m-%d %H:%M",step.eventStarts).." local.")
      end
      local actions={}
      for _,action in ipairs(step.actions) do
        local stepID,actionID=step.id,action.id
        actions[#actions+1]={action.label,function()
          if not ns.OpenEventPreparationAction(key,stepID,actionID) then ns.Print("That preparation action changed. Refresh the activity.") end
        end}
      end
      if #actions>0 then det:Buttons(actions) end
    end
    det:Section("Group overview")
    for _,r in ipairs(ns.RunPreparation(key)) do det:Section(r.title); det:Text(r.text) end
    det:Buttons({{"Readiness",function() SlashCmdList.EPUGUILD("dungeons") end},{"Personal trackers",function() SlashCmdList.EPUGUILD("trackers") end}})
    return true
  elseif kind=="fulfilhelp" then
    if not ns.IsBankTrusted(ns.me) then det:Reset(nil,nil,"Bank fulfilment","Bank managers only"); return true end
    det:Reset(nil,nil,"Delivery blockers","Review each request before mailing")
    local ids={} for id,r in pairs((ns.G() or {}).requests or {}) do if not r.crafter and ns.IsActiveRequest(r) then ids[#ids+1]=id end end; table.sort(ids)
    for _,id in ipairs(ids) do
      local r=ns.G().requests[id]; det:Section((r.to or r.who).." - "..ns.ItemName(r.item))
      for _,text in ipairs(ns.RequestBlockers(id)) do det:Text(text) end
      local rid=id; det:Buttons({{"Open request",function() Open("request",rid) end}})
    end
    if #ids==0 then det:Text("No active bank requests.") end
    return true
  elseif kind=="noticepresets" then
    det:Reset(nil,nil,"Notification presets","Changes only your alert routing")
    det:Text("Quiet: digest. Social: instant. Organiser: digest except instant event notices. Existing quiet hours and mutes still apply.")
    for _,v in ipairs({"quiet","social","organiser"}) do local name=v; det:Buttons({{name,function() ns.ApplyNotificationPreset(name); ns.Print("Notification preset: "..name) end}}) end
    det:Buttons({{"Fine tune",function() SlashCmdList.EPUGUILD("notifications"); Open("noticeform","all") end}})
    return true
  end
  return false
end
local personal=ns.AddPersonalActions
ns.AddPersonalActions=function(kind,key,det)
  if personal then personal(kind,key,det) end
  if kind=="item" or kind=="request" then
    local r=kind=="request" and (ns.G().requests or {})[key]; local item=r and r.item or tonumber(key)
    if item and not (det.stockEvidenceShown and det.stockEvidenceShown[item]) then det:Section("Stock confidence"); for _,text in ipairs(ns.BankStockEvidence(item)) do det:Text(text) end end
    if r and not r.crafter and ns.IsBankTrusted(ns.me) then det:Section("Delivery blockers"); for _,text in ipairs(ns.RequestBlockers(key)) do det:Text(text) end end
  elseif kind=="fulfillment" then det:Buttons({{"Explain blockers",function() Open("fulfilhelp","all") end}})
  elseif kind=="noticeform" then det:Buttons({{"Use a preset",function() Open("noticepresets","all") end}}) end
end
local slash=SlashCmdList.EPUGUILD
SlashCmdList.EPUGUILD=function(text)
  local cmd,rest=(text or ""):match("^(%S+)%s*(.-)$")
  if cmd then cmd=cmd:lower() end
  local view=cmd and cmd:match("^open:(%w+)$")
  local allowed={home=true,roster=true,news=true,needs=true,shopping=true,donations=true,crafters=true,recipes=true,projects=true,settings=true,onboarding=true}
  if view and allowed[view] then return View(view)
  elseif cmd=="bank" or cmd=="requests" then return View(cmd)
  elseif cmd=="syncoverview" then return View("sync")
  elseif cmd=="readability" and ns.OpenReadabilitySettings then return ns.OpenReadabilitySettings()
  elseif cmd=="alertswhy" then return Open("noticerouting","all")
  elseif cmd=="training" and ns.OpenTrainingPlanner then return ns.OpenTrainingPlanner()
  elseif cmd=="inventory" and ns.OpenPersonalInventory then return ns.OpenPersonalInventory()
  elseif cmd=="tools" or cmd=="findtool" then return ns.ShowToolLauncher()
  elseif cmd=="missingroles" then return ns.FindMissingPlayers()
  elseif cmd=="fulfilhelp" then return Open("fulfilhelp","all")
  elseif cmd=="noticepresets" then return Open("noticepresets","all")
  elseif cmd=="preparation" then
    ns.UI:Show()
    local choices={}; for _,d in ipairs(ns.DUNGEON_READINESS or {}) do choices[#choices+1]={label=d.name,value=d.id} end
    return ns.OpenMenu(ns.UI,choices,nil,function(id) Open("runprep",id) end)
  end
  return slash(text)
end
