-- EPU Guild Tools: guild bank gear that fits you.
-- Looks through what the guild bank and the bank alts hold for weapons and
-- armor this character can use: the required level is yours or a few levels
-- ahead, the armor type is the one your class wears (plate and mail once
-- your class learns them at 40), and the weapon type is one your class can
-- train. Each item says whether it beats what you wear in that slot, by item
-- level, and gets the same one button as needed mats in the bank:
--   Pull      take it straight out of the open guild bank, where your rank
--             may withdraw from that tab
--   Request   file a bank request the bank managers see
--   Requested you already have an open request for it
-- Open it from the Gear for you button on the main window's Bank page, the
-- Bank gear for you tile in Member tools, or /epu bankgear.
local ADDON, ns = ...

-- looked up on each call, so a client that swaps in its item API later still works
local function GetItemInfo(x) return ((C_Item and C_Item.GetItemInfo) or _G.GetItemInfo)(x) end

ns.BANK_GEAR_AHEAD = 5    -- gear you can wear within this many levels
ns.BANK_GEAR_BEHIND = 10  -- gear further below your level shows only when it's an upgrade

-- Armor types by class, best first, with the level the class learns each.
-- Subclasses: 1 cloth, 2 leather, 3 mail, 4 plate.
local ARMOR = {
  WARRIOR = { { 4, 40 }, { 3, 1 } }, PALADIN = { { 4, 40 }, { 3, 1 } },
  HUNTER = { { 3, 40 }, { 2, 1 } }, SHAMAN = { { 3, 40 }, { 2, 1 } },
  ROGUE = { { 2, 1 } }, DRUID = { { 2, 1 } },
  PRIEST = { { 1, 1 } }, MAGE = { { 1, 1 } }, WARLOCK = { { 1, 1 } },
}
-- Shields (6) and relics: librams (7), idols (8), totems (9).
local ARMOR_EXTRA = {
  [6] = { WARRIOR = true, PALADIN = true, SHAMAN = true },
  [7] = { PALADIN = true }, [8] = { DRUID = true }, [9] = { SHAMAN = true },
}
-- Weapon types each class can train. 0/1 axes, 2 bows, 3 guns, 4/5 maces,
-- 6 polearms, 7/8 swords, 10 staves, 13 fist, 14 miscellaneous, 15 daggers,
-- 16 thrown, 18 crossbows, 19 wands.
local function Set(list) local t = {} for _, v in ipairs(list) do t[v] = true end return t end
local WEAPONS = {
  WARRIOR = Set({ 0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 13, 14, 15, 16, 18 }),
  PALADIN = Set({ 0, 1, 4, 5, 6, 7, 8, 14 }),
  HUNTER = Set({ 0, 1, 2, 3, 6, 7, 8, 10, 13, 14, 15, 16, 18 }),
  ROGUE = Set({ 2, 3, 4, 7, 13, 14, 15, 16, 18 }),
  PRIEST = Set({ 4, 10, 14, 15, 19 }),
  SHAMAN = Set({ 0, 1, 4, 5, 10, 13, 14, 15 }),
  MAGE = Set({ 7, 10, 14, 15, 19 }),
  WARLOCK = Set({ 7, 10, 14, 15, 19 }),
  DRUID = Set({ 4, 5, 10, 13, 14, 15 }),
}
local DUAL_WIELD = { WARRIOR = true, ROGUE = true, HUNTER = true }

-- Equipment slots each kind of item goes in, and what to call it.
local SLOTS = {
  INVTYPE_HEAD = { { 1 }, "Head" }, INVTYPE_NECK = { { 2 }, "Neck" }, INVTYPE_SHOULDER = { { 3 }, "Shoulder" },
  INVTYPE_CHEST = { { 5 }, "Chest" }, INVTYPE_ROBE = { { 5 }, "Chest" }, INVTYPE_WAIST = { { 6 }, "Waist" },
  INVTYPE_LEGS = { { 7 }, "Legs" }, INVTYPE_FEET = { { 8 }, "Feet" }, INVTYPE_WRIST = { { 9 }, "Wrist" },
  INVTYPE_HAND = { { 10 }, "Hands" }, INVTYPE_FINGER = { { 11, 12 }, "Finger" }, INVTYPE_TRINKET = { { 13, 14 }, "Trinket" },
  INVTYPE_CLOAK = { { 15 }, "Back" }, INVTYPE_WEAPON = { { 16 }, "One-hand" }, INVTYPE_2HWEAPON = { { 16 }, "Two-hand" },
  INVTYPE_WEAPONMAINHAND = { { 16 }, "Main hand" }, INVTYPE_WEAPONOFFHAND = { { 17 }, "Off hand" },
  INVTYPE_SHIELD = { { 17 }, "Shield" }, INVTYPE_HOLDABLE = { { 17 }, "Held in off hand" },
  INVTYPE_RANGED = { { 18 }, "Ranged" }, INVTYPE_RANGEDRIGHT = { { 18 }, "Ranged" }, INVTYPE_THROWN = { { 18 }, "Thrown" },
  INVTYPE_RELIC = { { 18 }, "Relic" },
}

-- The armor type a class wears at a level: 1 cloth .. 4 plate.
function ns.BankGearArmorType(class, level)
  for _, a in ipairs(ARMOR[class] or {}) do
    if level >= a[2] then return a[1] end
  end
  return 1
end

-- Can a character of `class` at `level` use this item, now or within
-- BANK_GEAR_AHEAD levels? info = { classID, subclassID, equipLoc, reqLevel }.
-- Returns false, or "now" / "soon".
function ns.BankGearFits(info, class, level)
  if not info or not class or not level or not SLOTS[info.equipLoc] then return false end
  local req = tonumber(info.reqLevel) or 0
  if req > level + ns.BANK_GEAR_AHEAD then return false end
  local at = math.max(level, req)   -- the level you'd wear it at
  local sub = info.subclassID
  if info.classID == 4 then
    if sub == 0 or info.equipLoc == "INVTYPE_CLOAK" then
      -- rings, necks, trinkets, off-hand frills and cloaks: anyone
    elseif sub >= 1 and sub <= 4 then
      if sub ~= ns.BankGearArmorType(class, at) then return false end
    elseif not (ARMOR_EXTRA[sub] and ARMOR_EXTRA[sub][class]) then
      return false
    end
  elseif info.classID == 2 then
    if not (WEAPONS[class] and WEAPONS[class][sub]) then return false end
  else
    return false
  end
  return req <= level and "now" or "soon"
end

local function ItemLevelOf(link)
  if not link then return nil end
  local name, _, _, ilvl = GetItemInfo(link)
  if not name then return nil end   -- not loaded yet
  return tonumber(ilvl) or 0, name
end

-- What you wear where this item would go: the weakest of the slots it can
-- take, by item level (0 for an empty slot), and that item's name.
function ns.BankGearEquipped(equipLoc, class)
  local s = SLOTS[equipLoc]
  if not s or not GetInventoryItemLink then return nil end
  local slots = s[1]
  if equipLoc == "INVTYPE_WEAPON" and DUAL_WIELD[class] then slots = { 16, 17 } end
  local best, bestName
  for _, slot in ipairs(slots) do
    local link = GetInventoryItemLink("player", slot)
    -- an off hand next to a two-hander is measured against the two-hander
    if not link and slot == 17 then
      local main = GetInventoryItemLink("player", 16)
      if main and select(9, GetItemInfo(main)) == "INVTYPE_2HWEAPON" then link = main end
    end
    local ilvl, name = ItemLevelOf(link)
    if link and not ilvl then return nil end   -- can't compare until it loads
    ilvl = ilvl or 0
    if not best or ilvl < best then best, bestName = ilvl, name end
  end
  return best, bestName
end

local function MyClass()
  if not UnitClass then return nil end
  local _, class = UnitClass("player")
  return class
end

-- Default weights for quick gear comparisons. These weights
-- encode playstyle preferences rather than measuring DPS, healing or survival.
local statFields = {
  str = {"ITEM_MOD_STRENGTH_SHORT"}, agi = {"ITEM_MOD_AGILITY_SHORT"},
  sta = {"ITEM_MOD_STAMINA_SHORT"}, int = {"ITEM_MOD_INTELLECT_SHORT"},
  spi = {"ITEM_MOD_SPIRIT_SHORT"}, ap = {"ITEM_MOD_ATTACK_POWER_SHORT"},
  rap = {"ITEM_MOD_RANGED_ATTACK_POWER_SHORT"}, armor = {"RESISTANCE0_NAME"},
  spell = {"ITEM_MOD_SPELL_POWER_SHORT", "ITEM_MOD_SPELL_DAMAGE_DONE_SHORT"},
  heal = {"ITEM_MOD_HEALING_DONE_SHORT", "ITEM_MOD_SPELL_HEALING_DONE_SHORT", "ITEM_MOD_SPELL_POWER_SHORT"},
  mp5 = {"ITEM_MOD_MANA_REGENERATION_SHORT", "ITEM_MOD_MANA_REGENERATION", "ITEM_MOD_POWER_REGEN0_SHORT"},
  hp5 = {"ITEM_MOD_HEALTH_REGEN_SHORT"}, health = {"ITEM_MOD_HEALTH_SHORT"}, mana = {"ITEM_MOD_MANA_SHORT"},
  fireResist = {"RESISTANCE2_NAME"}, natureResist = {"RESISTANCE3_NAME"}, frostResist = {"RESISTANCE4_NAME"},
  shadowResist = {"RESISTANCE5_NAME"}, arcaneResist = {"RESISTANCE6_NAME"},
  fireSpell = {"ITEM_MOD_FIRE_DAMAGE_DONE_SHORT"}, natureSpell = {"ITEM_MOD_NATURE_DAMAGE_DONE_SHORT"},
  frostSpell = {"ITEM_MOD_FROST_DAMAGE_DONE_SHORT"}, shadowSpell = {"ITEM_MOD_SHADOW_DAMAGE_DONE_SHORT"},
  arcaneSpell = {"ITEM_MOD_ARCANE_DAMAGE_DONE_SHORT"}, holySpell = {"ITEM_MOD_HOLY_DAMAGE_DONE_SHORT"},
  defense = {"ITEM_MOD_DEFENSE_SKILL_RATING_SHORT", "ITEM_MOD_DEFENSE_SKILL_RATING"},
  hit = {"ITEM_MOD_HIT_RATING_SHORT"}, crit = {"ITEM_MOD_CRIT_RATING_SHORT"},
  haste = {"ITEM_MOD_HASTE_RATING_SHORT"}, expertise = {"ITEM_MOD_EXPERTISE_RATING_SHORT"},
  dodge = {"ITEM_MOD_DODGE_RATING_SHORT"}, parry = {"ITEM_MOD_PARRY_RATING_SHORT"},
  block = {"ITEM_MOD_BLOCK_RATING_SHORT"}, blockValue = {"ITEM_MOD_BLOCK_VALUE_SHORT"},
  feral = {"ITEM_MOD_FERAL_ATTACK_POWER_SHORT"}, armorPen = {"ITEM_MOD_ARMOR_PENETRATION_RATING_SHORT"},
  spellPen = {"ITEM_MOD_SPELL_PENETRATION_SHORT"}, power = {"ITEM_MOD_SPELL_POWER_SHORT"},
}
local baseWeights = {
  healer = {heal=1, int=.65, spi=.4, mp5=1.5, sta=.15, crit=.15, haste=.25, rangedDps=.5},
  caster = {spell=1, int=.5, spi=.2, mp5=.5, sta=.15, hit=.55, crit=.35, haste=.4, rangedDps=.75},
  melee = {str=1, agi=.8, ap=.5, sta=.15, hit=.55, crit=.4, haste=.35, expertise=.35, mainDps=7, offDps=3.5},
  ranged = {agi=1, ap=.4, rap=.4, int=.35, sta=.15, hit=.55, crit=.4, haste=.35, rangedDps=5.6},
  tank = {sta=1, armor=.03, defense=1.25, agi=.45, str=.4, hit=.3, dodge=.45, parry=.45, block=.3, blockValue=.2, mainDps=2.8},
}
-- The default melee Ret scale expresses raw weapon DPS in the same units
-- as AP: 14 AP per weapon DPS at .5 points per AP. It is a marginal stat
-- comparison for a melee build. An imported scale overrides these weights.
local specWeights = {
  DRUID = {Balance={"caster"}, Feral={"melee", {agi=1.2, sta=.45, armor=.01, feral=.5}}, Restoration={"healer", {spi=.65}}},
  HUNTER = {["Beast Mastery"]={"ranged", {sta=.3}}, Marksmanship={"ranged", {rap=.6}}, Survival={"ranged", {agi=1.3}}},
  MAGE = {Arcane={"caster", {int=.8}}, Fire={"caster", {spell=1.2}}, Frost={"caster", {sta=.25}}},
  PALADIN = {Holy={"healer", {int=1, spi=.1}}, Protection={"tank", {spell=.8, int=.45}}, Retribution={"melee", {str=1.2, spell=.35, int=.25, mainDps=7}}},
  PRIEST = {Discipline={"healer", {int=.85}}, Holy={"healer", {spi=.65}}, Shadow={"caster", {spi=.35}}},
  ROGUE = {Assassination={"melee", {agi=1.15}}, Combat={"melee", {ap=.65}}, Subtlety={"melee", {agi=1.25}}},
  SHAMAN = {Elemental={"caster", {spell=1.2}}, Enhancement={"melee", {str=1.15, int=.3}}, Restoration={"healer", {mp5=2, spi=.1}}},
  WARLOCK = {Affliction={"caster", {spell=1.2}}, Demonology={"caster", {sta=.4}}, Destruction={"caster", {int=.65}}},
  WARRIOR = {Arms={"melee", {str=1.15}}, Fury={"melee", {agi=1, ap=.6}}, Protection={"tank"}},
}
local pawnStats = {
  Strength="str", Agility="agi", Stamina="sta", Intellect="int", Spirit="spi",
  Ap="ap", RangedAp="rap", Armor="armor", SpellPower="power", SpellDamage="spell",
  Healing="heal", Mp5="mp5", DefenseRating="defense", HitRating="hit", CritRating="crit",
  HasteRating="haste", ExpertiseRating="expertise", DodgeRating="dodge", ParryRating="parry",
  BlockRating="block", BlockValue="blockValue", FeralAp="feral", ArmorPenetration="armorPen",
  SpellPenetration="spellPen", MeleeDps="mainDps", OffHandDps="offDps", RangedDps="rangedDps",
  Hp5="hp5", Health="health", Mana="mana", FireResist="fireResist", NatureResist="natureResist",
  FrostResist="frostResist", ShadowResist="shadowResist", ArcaneResist="arcaneResist",
  FireSpellDamage="fireSpell", NatureSpellDamage="natureSpell", FrostSpellDamage="frostSpell",
  ShadowSpellDamage="shadowSpell", ArcaneSpellDamage="arcaneSpell", HolySpellDamage="holySpell",
  Speed="speed", MainHandSpeed="mainSpeed", OffHandSpeed="offSpeed", RangedSpeed="rangedSpeed",
  MeleeSpeed="meleeSpeed", OneHandSpeed="oneHandSpeed", TwoHandSpeed="twoHandSpeed",
}
local function CharacterSpecs()
  local class = MyClass()
  if ns.IsReadableString(class) and specWeights[class] then return class, ns.GUIDE_SPECS[class] end
end
function ns.GearComparisonSpecs()
  local _, specs = CharacterSpecs()
  return specs or {}
end
function ns.GearComparisonProfile(spec)
  local class = CharacterSpecs()
  if not ns.cdb or not class or not specWeights[class][spec] then return end
  return (ns.cdb.gearComparisonProfiles or {})[spec]
end
local function PublicNumber(value)
  if issecretvalue and issecretvalue(value) then return end
  if type(value) == "number" and value == value and math.abs(value) < math.huge then return value end
end
-- Follow the active Forever loadout used by Blizzard's class talent frame.
-- A tied or empty tree does not identify one spec.
local function ReadDominantTree(specs)
  local specialization, traits = C_SpecializationInfo, C_Traits
  if not (specialization and specialization.GetActiveSpecGroup and specialization.GetCombatConfigIDForSpecGroup
    and traits and traits.GetConfigInfo and traits.GetGroupDisplayInfoByTreeID and traits.GetGroupCurrencyInfo) then return end
  local active = PublicNumber(specialization.GetActiveSpecGroup())
  local configID = active and PublicNumber(specialization.GetCombatConfigIDForSpecGroup(active))
  local config = configID and traits.GetConfigInfo(configID)
  local tree = config and config.treeIDs and PublicNumber(config.treeIDs[1])
  if not tree then return end
  local groups, ids, names = traits.GetGroupDisplayInfoByTreeID(tree), {}, {}
  for _, group in ipairs(groups or {}) do
    local id = PublicNumber(group.groupID)
    if id and ns.IsReadableString(group.displayName) then
      ids[#ids + 1], names[id] = id, group.displayName
    end
  end
  if #ids ~= #specs then return end
  local top, highest, seen = nil, 0, {}
  for _, group in ipairs(traits.GetGroupCurrencyInfo(configID, ids) or {}) do
    local id = PublicNumber(group.traitNodeGroupID)
    local currency = group.currencyInfos and group.currencyInfos[1]
    local spent = currency and (PublicNumber(currency.spent) or PublicNumber(currency.spentInTree))
    if not id or not names[id] or seen[id] or not spent then return end
    seen[id] = true
    if spent > highest then top, highest = names[id], spent
    elseif spent == highest then top = nil end
  end
  for _, id in ipairs(ids) do if not seen[id] then return end end
  for _, spec in ipairs(specs) do if spec == top then return spec end end
end

function ns.GearActiveSpec()
  local _, specs = CharacterSpecs()
  if specs then
    local ok, spec = pcall(ReadDominantTree, specs)
    if ok then return spec end
  end
end

-- Pawn exports are data. Their supported numeric fields are read directly
-- and the text never enters a Lua evaluator or the guild database.
function ns.SaveGearComparisonProfile(spec, export, capText)
  local class = CharacterSpecs()
  if not ns.cdb or not class or not specWeights[class][spec] then return false, "Choose a spec for your class." end
  if not ns.IsReadableString(export) or #export > 4096 or not ns.IsReadableString(capText) then
    return false, "Paste a Pawn v1 scale of up to 4096 characters."
  end
  local cap
  if capText:find("%S") then
    cap = PublicNumber(tonumber(capText))
    if not cap or cap < 0 or cap > 10000 then return false, "Enter a gear hit rating limit from 0 to 10000." end
  end
  local profile = {hitCap=cap}
  if export:find("%S") then
    local title, fields = export:match('^%s*%(%s*Pawn:%s*v1:%s*"([^"%c]+)"%s*:%s*(.-)%s*%)%s*$')
    if not fields then return false, "Paste the entire Pawn v1 export." end
    local weights, seen, nonzero = {}, {}, false
    for entry in (fields .. ","):gmatch("(.-),") do
      local key, value = entry:match("^%s*([%a][%w]*)%s*=%s*(.-)%s*$")
      if not key or seen[key] then return false, "Malformed or duplicate scale field." end
      seen[key] = true
      if key == "Class" then
        if value:upper() ~= class then return false, "This scale is for a different class." end
      elseif key ~= "Spec" then
        local number = PublicNumber(tonumber(value))
        if not number or math.abs(number) > 10000 then return false, "Invalid weight for " .. key .. "." end
        local stat = pawnStats[key]
        if key == "SpeedBaseline" then
          profile.speedBaseline = number
        elseif stat then
          weights[stat] = number
          nonzero = nonzero or number ~= 0
        elseif number ~= 0 then
          return false, "Unsupported scale stat: " .. key .. "."
        end
      end
    end
    if not nonzero then return false, "The scale has no usable nonzero weights." end
    profile.weights, profile.export, profile.name = weights, export, title
  end
  ns.cdb.gearComparisonProfiles = ns.cdb.gearComparisonProfiles or {}
  ns.cdb.gearComparisonProfiles[spec] = profile
  return true
end

local function GearStatValues(link)
  local get = C_Item and C_Item.GetItemStats or GetItemStats
  if not get then return end
  local ok, stats = pcall(get, link)
  if not ok or (issecretvalue and issecretvalue(stats)) or type(stats) ~= "table" then return end
  local values = {}
  for stat, fields in pairs(statFields) do
    for _, field in ipairs(fields) do
      local value = stats[field]
      if issecretvalue and issecretvalue(value) then return end
      local number = PublicNumber(value)
      if number and (values[stat] == nil or number > values[stat]) then
        values[stat] = number
      end
    end
  end
  if values.power == nil and values.spell and values.spell == values.heal then
    values.power = values.spell
  end
  return values
end
local function Weight(stat, standard, custom)
  if custom and custom.weights then return custom.weights[stat] or 0 end
  local overrides = standard[2] or {}
  return overrides[stat] or baseWeights[standard[1]][stat] or 0
end

local function DPSLine(text)
  local function FromFormat(format)
    if not ns.IsReadableString(format) then return end
    local prefix, suffix = format:match("^(.-)%%[%d.$]*[fsg](.-)$")
    if not prefix or suffix == "" or text:sub(1, #prefix) ~= prefix or text:sub(-#suffix) ~= suffix then return end
    local number = text:sub(#prefix + 1, #text - #suffix)
    if not number:match("^%s*%d+[.,]?%d*%s*$") then return end
    local dps = PublicNumber(tonumber((number:gsub(",", "."))))
    if dps and dps > 0 then return dps end
  end
  local dps = FromFormat(DPS_TEMPLATE)
  if dps then return dps end
  local locale = GetLocale and GetLocale()
  if locale == "enUS" or locale == "enGB" then
    return FromFormat("(%s damage per second)")
  end
end

local function SpeedLine(text, english)
  if not text then return end
  local label = ns.IsReadableString(WEAPON_SPEED) and WEAPON_SPEED or (english and "Speed")
  if not label or text:sub(1, #label) ~= label then return end
  local raw = text:sub(#label + 1):match("^%s*:?%s*(%d+[.,]?%d*)%s*$")
  local speed = raw and PublicNumber(tonumber((raw:gsub(",", "."))))
  if speed and speed > 0 then return speed end
end

local function TooltipText(value)
  if ns.IsReadableString(value) then
    return value:gsub("|c%x%x%x%x%x%x%x%x", ""):gsub("|r", ""):match("^%s*(.-)%s*$")
  end
end

-- Forever can display separate healing and damage bonuses in one Equip
-- line even when the item stat API doesn't include both amounts.
local function ReadSpellBonus(text)
  local healing, damage = text:match("^Increases healing done by up to (%d+) and damage done by up to (%d+) for all magical spells and effects%.?$")
  if healing then return tonumber(healing), tonumber(damage) end
  local shared = tonumber(text:match("^Increases damage and healing done by magical spells and effects by up to (%d+)%.?$"))
  if shared then return shared, shared, shared end
end

local schoolSpells = {
  Arcane="arcaneSpell", Fire="fireSpell", Frost="frostSpell",
  Holy="holySpell", Nature="natureSpell", Shadow="shadowSpell",
}

local function ReadGearTooltip(item, data)
  if (issecretvalue and issecretvalue(data)) or type(data) ~= "table" then return end
  local lines = data.lines
  if (issecretvalue and issecretvalue(lines)) or type(lines) ~= "table" then return end
  local locale = GetLocale and GetLocale()
  local english = locale == "enUS" or locale == "enGB"
  local procFormat = ITEM_SPELL_TRIGGER_ONPROC or "Chance on hit:"
  local procPrefix = (procFormat:match("^(.-)%%") or procFormat):match("^%s*(.-)%s*$")
  local prefixes = {ITEM_SPELL_TRIGGER_ONEQUIP or "Equip:", ITEM_SPELL_TRIGGER_ONUSE or "Use:"}
  for _, line in ipairs(lines) do
    local left, right = TooltipText(line.leftText), TooltipText(line.rightText)
    if item.class == 2 then
      if not item.dps then item.dps = (left and DPSLine(left)) or (right and DPSLine(right)) end
      if not item.speed then item.speed = SpeedLine(right, english) or SpeedLine(left, english) end
    end
    if left then
      if procPrefix ~= "" and left:sub(1, #procPrefix) == procPrefix then
        local effect = left:sub(#procPrefix + 1):match("^%s*(.-)%s*$")
        if effect ~= "" then
          item.procs = item.procs or {}
          local found = false
          for _, proc in ipairs(item.procs) do if proc == effect then found = true; break end end
          if not found then item.procs[#item.procs + 1] = effect end
        end
      end
      if item.set and english then
        local count, effect = left:match("^%((%d+)%)%s*Set%s*:%s*(.+)$")
        if count then
          item.setBonuses = item.setBonuses or {}
          item.setBonuses[effect] = tonumber(count)
        end
      end
      for index, format in ipairs(prefixes) do
        local prefix = (format:match("^(.-)%%") or format):match("^%s*(.-)%s*$")
        if prefix ~= "" and left:sub(1, #prefix) == prefix then
          if english and index == 1 then
            local text = left:sub(#prefix + 1):match("^%s*(.-)%s*$")
            local healing, damage, shared = ReadSpellBonus(text)
            if healing then
              -- These values can appear in multiple tooltip payloads and in
              -- the stat API. Use them to fill gaps without adding them twice.
              local stats = item.stats
              stats.heal = math.max(stats.heal or 0, healing)
              stats.spell = math.max(stats.spell or 0, damage)
              if shared then stats.power = math.max(stats.power or 0, shared) end
            else
              local school, amount = text:match("^Increases damage done by (%a+) spells and effects by up to (%d+)%.?$")
              local stat = schoolSpells[school]
              if stat then item.stats[stat] = math.max(item.stats[stat] or 0, tonumber(amount)) end
            end
          end
          item.effects = item.effects or {}
          -- Keep the original text so the tooltip can explain effects the
          -- stat API does not model, such as attack power against Undead.
          local conditional = english and left:lower():find(" against ", 1, true) ~= nil
          item.effects[left] = index == 2 or conditional
          break
        end
      end
    end
  end
end

local function ReadGear(link, index, displayed, equipped)
  if link == nil then return {stats={}, empty=true} end
  if not ns.IsReadableString(link) then return end
  local ok, name, _, _, _, req, _, _, _, loc, _, _, classID, subclass, _, _, setID = pcall(GetItemInfo, link)
  if not ok or not ns.IsReadableString(name) or not ns.IsReadableString(loc) then return end
  setID = PublicNumber(setID)
  if setID == 0 then setID = nil end
  local stats = GearStatValues(link)
  if not stats then
    if loc ~= "INVTYPE_TRINKET" and loc ~= "INVTYPE_RELIC" then return end
    stats = {}
  end
  local item = {link=link, name=name, stats=stats, location=loc, class=PublicNumber(classID),
    subclass=PublicNumber(subclass), required=PublicNumber(req), set=setID}
  ReadGearTooltip(item, displayed)
  if C_TooltipInfo and (not displayed or item.class == 2 and (not item.dps or not item.speed or not item.procs)
    or item.set and not item.setBonuses) then
    if equipped and type(C_TooltipInfo.GetInventoryItem) == "function" then
      local success, data = pcall(C_TooltipInfo.GetInventoryItem, "player", index)
      if success then ReadGearTooltip(item, data) end
    end
    if type(C_TooltipInfo.GetHyperlink) == "function"
      and (not equipped or not item.dps or not item.speed or not item.procs or not item.effects or item.set and not item.setBonuses) then
      local success, data = pcall(C_TooltipInfo.GetHyperlink, link)
      if success then ReadGearTooltip(item, data) end
    end
  end
  if item.class == 2 then
    item.weaponStat = index == 18 and "rangedDps" or index == 17 and "offDps" or "mainDps"
    if item.dps then stats[item.weaponStat] = item.dps end
  end
  return item
end

local function EnchantID(link)
  return link and tonumber(link:match("item:%d+:(%d+)")) or 0
end

local function HasRandomSuffix(link)
  local suffix = link and tonumber(link:match("item:%d+:[^:|]*:[^:|]*:[^:|]*:[^:|]*:[^:|]*:(%-?%d+)"))
  return suffix and suffix ~= 0
end

local function ReadTridentContext(level)
  if not (UnitExists and UnitExists("target") and UnitCanAttack and UnitCanAttack("player", "target")
    and UnitIsPlayer and not UnitIsPlayer("target") and UnitCreatureType) then return end
  local name, id = UnitCreatureType("target")
  id = PublicNumber(id)
  name = ns.IsReadableString(name) and name
  if not id and not name then return end
  local target = id == 1 or name == "Beast"
  local undead = id == 6 or name == "Undead"
  local targetLevel = PublicNumber(UnitLevel("target"))
  if not targetLevel or targetLevel == 0 then return end
  -- A skull NPC uses the standard boss advantage. The table is run on a
  -- level-60 reference build at the same level difference as the live pair.
  local modelLevel = targetLevel == -1 and 63 or 60 + targetLevel - level
  local bonus = GetCombatRatingBonus and CR_HIT_MELEE and PublicNumber(GetCombatRatingBonus(CR_HIT_MELEE))
  local modifier = GetHitModifier and PublicNumber(GetHitModifier())
  if not bonus or not modifier or bonus + modifier < 0 then return end
  return {hit=bonus + modifier, target=target and "beast" or undead and "undead" or "other",
    targetName=target and "Beast" or undead and "Undead" or "Other NPC", modelLevel=modelLevel}
end

local function TridentReference(data, level, swap)
  if not data or swap.slot ~= 16 or swap.same or swap.offhand or HasRandomSuffix(swap.candidate.link)
    or HasRandomSuffix(swap.worn.link) then return end
  local candidate, equipped = ns.ItemID(swap.candidate.link), ns.ItemID(swap.worn.link)
  local forward = candidate == data.trident and equipped == data.scarlet
  local reverse = candidate == data.scarlet and equipped == data.trident
  if not (forward or reverse) then return end
  local ok, context = pcall(ReadTridentContext, level)
  if not ok or not context then return nil, true end
  local rows = data.targets[context.target][context.modelLevel]
  if not rows then return nil, true end
  local scarletHit = math.max(0, context.hit - (reverse and data.tridentHit or 0))
  local bands = data.hitBands
  local last = #bands
  if scarletHit > bands[last] then return nil, true end
  local value, margin = rows[last][1], rows[last][2]
  -- Interpolate between neighboring hit bands. Use the larger simulated
  -- comparison margin when judging a result between two samples.
  for i = 2, last do
    if scarletHit <= bands[i] then
      local earlier, later = rows[i - 1], rows[i]
      local portion = (scarletHit - bands[i - 1]) / (bands[i] - bands[i - 1])
      value = earlier[1] + (later[1] - earlier[1]) * portion
      margin = math.max(earlier[2], later[2])
      break
    end
  end
  return {metric="dps", delta=forward and value or -value, close=math.abs(value) <= margin,
    liveTarget=context.targetName, modelLevel=context.modelLevel,
    hitBefore=context.hit, hitAfter=forward and (scarletHit + data.tridentHit) or scarletHit}
end

local function ReferenceGearSwap(profile, swap)
  if not profile or swap.same or swap.offhand or HasRandomSuffix(swap.candidate.link)
    or HasRandomSuffix(swap.worn.link) then return end
  local candidate, equipped = ns.ItemID(swap.candidate.link), ns.ItemID(swap.worn.link)
  if not candidate or not equipped or candidate == equipped then return end
  for _, group in ipairs(profile.groups) do
    local nextItem, currentItem = group.items[candidate], group.items[equipped]
    if group.slot == swap.slot and nextItem and currentItem then
      local set = swap.sets[1]
      local compatible
      if group.setID == 0 then
        compatible = not set
      elseif #swap.sets == 1 and set.id == group.setID and set.before then
        local otherPieces = set.before - (swap.worn.set == group.setID and 1 or 0)
        compatible = otherPieces == group.otherPieces
      end
      if compatible then
        local delta = nextItem[1] - currentItem[1]
        local margin = 2 * math.sqrt(nextItem[2]^2 + currentItem[2]^2)
        return {metric=profile.metric, delta=delta, close=math.abs(delta) <= margin,
          secondary=nextItem[3] and nextItem[3] - currentItem[3], label=profile.label,
          candidateEffect=nextItem.effect, equippedEffect=currentItem.effect, partner=group.partner,
          setName=set and (set.name or group.setName), setBefore=set and set.before, setAfter=set and set.after}
      end
    end
  end
end

local function RemovesOffhand(item)
  return item.location == "INVTYPE_2HWEAPON"
end

local function StatDelta(candidate, worn, offhand)
  local changes = {}
  for stat, value in pairs(candidate.stats) do changes[stat] = value end
  for stat, value in pairs(worn.stats) do changes[stat] = (changes[stat] or 0) - value end
  if offhand then
    for stat, value in pairs(offhand.stats) do changes[stat] = (changes[stat] or 0) - value end
  end
  for _, piece in pairs({candidate, worn, offhand}) do
    if piece.weaponStat and not piece.dps then changes[piece.weaponStat] = nil end
  end
  return changes
end

-- Raw swing time has no universal value. Apply it only when the imported
-- scale gives that weapon/hand an explicit speed weight.
local function SpeedChange(swap, custom, contributions)
  if not custom or not custom.weights then return 0, false end
  local delta, missing = 0, false
  local function Add(piece, direction)
    if not piece or not piece.weaponStat then return end
    local hand = piece.weaponStat
    local fields = {"speed"}
    if hand == "rangedDps" then
      fields[#fields + 1] = "rangedSpeed"
    else
      fields[#fields + 1] = "meleeSpeed"
      fields[#fields + 1] = hand == "offDps" and "offSpeed" or "mainSpeed"
      fields[#fields + 1] = RemovesOffhand(piece) and "twoHandSpeed" or "oneHandSpeed"
    end
    for _, field in ipairs(fields) do
      local weight = custom.weights[field]
      if weight and weight ~= 0 then
        if piece.speed then
          local value = direction * (piece.speed - (custom.speedBaseline or 0))
          local contribution = contributions[field] or {value=0, points=0}
          contribution.value = contribution.value + value
          contribution.points = contribution.points + value * weight
          contributions[field] = contribution
          delta = delta + value * weight
        else
          missing = true
        end
      end
    end
  end
  Add(swap.candidate, 1)
  Add(swap.worn, -1)
  Add(swap.offhand, -1)
  return delta, missing
end

local function ScoreChange(changes, standard, custom, hitLimitDelta)
  local total = 0
  local contributions = {}
  for stat, value in pairs(changes) do
    if stat == "hit" and hitLimitDelta ~= nil then
      value = hitLimitDelta
    elseif custom and custom.weights and custom.weights.power and (stat == "spell" or stat == "heal") then
      -- The API can expose a general spell-power bonus under legacy aliases.
      -- Score the general bonus once on a scale that explicitly weighs it.
      value = value - (changes.power or 0)
    end
    local points = Weight(stat, standard, custom) * value
    total = total + points
    if points ~= 0 then contributions[stat] = {points=points, value=value} end
  end
  return total, contributions
end

function ns.GearSpecComparisons(link, displayed)
  if not ns.IsReadableString(link) or not GetInventoryItemLink or not UnitLevel then return end
  local class, specs = CharacterSpecs()
  local level = PublicNumber(UnitLevel("player"))
  if not class or not level or level < 1 then return end
  local ok, _, _, _, _, _, _, _, _, loc = pcall(GetItemInfo, link)
  if not ok or not ns.IsReadableString(loc) or not SLOTS[loc] then return end
  local slot = SLOTS[loc][1]
  local item = ReadGear(link, slot[1], displayed)
  if not item or not item.required or item.required > level then return end
  local id = ns.ItemID(link)
  if not id or (ns.BankGearRestrictions and not ns.BankGearRestrictions(id, class)) then return end
  if item.class == 4 then
    if not item.subclass or item.subclass < 0 then return end
    if item.subclass > ns.BankGearArmorType(class, level)
      and not (ARMOR_EXTRA[item.subclass] and ARMOR_EXTRA[item.subclass][class]) then return end
  elseif item.class ~= 2 or not WEAPONS[class][item.subclass] then return end
  local wornBySlot = {}
  local function Worn(index)
    if wornBySlot[index] == nil then
      wornBySlot[index] = ReadGear(GetInventoryItemLink("player", index), index, nil, true) or false
    end
    return wornBySlot[index] or nil
  end
  if slot[1] == 17 then
    local main = Worn(16)
    if not main then return nil, "Equipped main-hand data unavailable." end
    if RemovesOffhand(main) then return nil, "Compare this off-hand item with a one-handed weapon equipped." end
  end
  local offhand = RemovesOffhand(item) and Worn(17) or nil
  if RemovesOffhand(item) and not offhand then return end
  if offhand and offhand.empty then offhand = nil end

  local counts
  local function EquippedSets()
    if counts ~= nil then return counts or nil end
    counts = {}
    for index = 1, 19 do
      local current = GetInventoryItemLink("player", index)
      if issecretvalue and issecretvalue(current) then counts = false; return end
      if current then
        local ok, name, _, _, _, _, _, _, _, _, _, _, _, _, _, _, setID = pcall(GetItemInfo, current)
        if not ok or not ns.IsReadableString(name) then counts = false; return end
        setID = PublicNumber(setID)
        if setID and setID > 0 then counts[setID] = (counts[setID] or 0) + 1 end
      end
    end
    return counts
  end

  local function SetChanges(worn)
    local changes = {}
    local function Add(piece, delta)
      if not piece or not piece.set then return end
      local change = changes[piece.set]
      if not change then
        change = {id=piece.set, delta=0, bonuses={}}
        changes[piece.set] = change
      end
      change.delta = change.delta + delta
      for effect, needed in pairs(piece.setBonuses or {}) do change.bonuses[effect] = needed end
    end
    Add(item, 1)
    Add(worn, -1)
    Add(offhand, -1)
    local result = {}
    for id, change in pairs(changes) do
      if change.delta ~= 0 then
        local getName = C_Item and C_Item.GetItemSetInfo or GetItemSetInfo
        if getName then
          local ok, name = pcall(getName, id)
          if ok and ns.IsReadableString(name) and name ~= "" then change.name = name end
        end
        local equippedSets = EquippedSets()
        if equippedSets then
          change.before = equippedSets[id] or 0
          change.after = change.before + change.delta
        end
        result[#result + 1] = change
      end
    end
    table.sort(result, function(a, b) return a.id < b.id end)
    return result
  end

  local alternatives = {}
  local offhandWeapon = loc == "INVTYPE_WEAPON" and Worn(17)
  if offhandWeapon and offhandWeapon.class == 2 then slot = {16, 17} end
  for _, index in ipairs(slot) do
    local worn = Worn(index)
    if not worn then return end
    local same = worn.link == link
    local sets = same and {} or SetChanges(worn)
    local candidate = item
    if loc == "INVTYPE_WEAPON" and index == 17 then
      candidate = {}
      for key, value in pairs(item) do candidate[key] = value end
      candidate.stats = {}
      for key, value in pairs(item.stats) do candidate.stats[key] = value end
      candidate.weaponStat = "offDps"
      candidate.stats.offDps, candidate.stats.mainDps = item.dps, nil
    end
    alternatives[#alternatives + 1] = {slot=index, candidate=candidate, worn=worn, same=same,
      changes=StatDelta(candidate, worn, offhand),
      effectReview=loc == "INVTYPE_TRINKET" or item.effects ~= nil or worn.effects ~= nil or offhand and offhand.effects ~= nil,
      sets=sets, setReview=#sets > 0,
      offhand=offhand}
  end
  local totalHit
  local function EquippedHit()
    if totalHit ~= nil then return totalHit or nil end
    local total = 0
    for index = 1, 18 do
      if index ~= 4 then
        local wornLink = GetInventoryItemLink("player", index)
        if issecretvalue and issecretvalue(wornLink) then totalHit = false; return end
        if wornLink then
          local stats = GearStatValues(wornLink)
          if not stats then totalHit = false; return end
          total = total + (stats.hit or 0)
        end
      end
    end
    totalHit = total
    return totalHit
  end
  local rows = {}
  local active = ns.GearActiveSpec()
  local catalog = ns.WoWSimsGear
  for _, spec in ipairs(specs) do
    local canPreview = class == "PALADIN" and spec == "Retribution" and level < 60
    local profile = catalog and (level == 60 or canPreview) and catalog.profiles[class .. ":" .. spec]
    local standard = specWeights[class][spec]
    local custom = ns.GearComparisonProfile(spec)
    local best
    for _, swap in ipairs(alternatives) do
      local hitDelta, hitUnknown
      local rawHit = swap.changes.hit or 0
      if custom and custom.hitCap and rawHit ~= 0 then
        local currentHit = EquippedHit()
        if currentHit then
          hitDelta = math.min(currentHit + rawHit, custom.hitCap) - math.min(currentHit, custom.hitCap)
        else
          hitUnknown = true
        end
      end
      local retWeapon = class == "PALADIN" and spec == "Retribution" and swap.candidate.weaponStat == "mainDps"
      local delta, contributions = ScoreChange(swap.changes, standard, custom, hitDelta)
      local speedDelta, speedUnknown = SpeedChange(swap, custom, contributions)
      delta = delta + speedDelta
      local weaponDPSUnknown, weaponWeightMissing = false, false
      for _, piece in pairs({swap.candidate, swap.worn, swap.offhand}) do
        local stat = piece.weaponStat
        if stat then
          local weight = Weight(stat, standard, custom)
          if weight ~= 0 and not piece.dps then weaponDPSUnknown = true end
          if custom and custom.weights and custom.weights[stat] == nil and Weight(stat, standard, nil) ~= 0
            and (not piece.dps or math.abs(swap.changes[stat] or 0) >= .05) then
            weaponWeightMissing = true
          end
        end
      end
      local liveReference, missingContext
      if retWeapon and catalog then
        liveReference, missingContext = TridentReference(catalog.retTrident, level, swap)
      end
      local row = {spec=spec, delta=delta, slot=swap.slot, empty=swap.worn.empty, equipped=swap.same,
        changes=swap.changes, source=custom and custom.name, weapon=item.class == 2,
        effectReview=swap.effectReview, setReview=swap.setReview, sets=swap.sets,
        weaponDPSUnknown=weaponDPSUnknown, weaponWeightMissing=weaponWeightMissing,
        candidateDPS=item.dps, equippedDPS=swap.worn.dps,
        candidateSpeed=item.speed, equippedSpeed=swap.worn.speed,
        removedOffhandSpeed=swap.offhand and swap.offhand.speed, speedUnknown=speedUnknown,
        differentEnchant=EnchantID(item.link) ~= EnchantID(swap.worn.link)
          or swap.offhand and EnchantID(swap.offhand.link) ~= 0,
        candidateProcs=item.procs, equippedProcs=swap.worn.procs, offhandProcs=swap.offhand and swap.offhand.procs,
        candidateEffects=item.effects, equippedEffects=swap.worn.effects, offhandEffects=swap.offhand and swap.offhand.effects,
        retWeapon=retWeapon, contributions=contributions,
        healingBefore=(swap.worn.stats.heal or 0) + (swap.offhand and swap.offhand.stats.heal or 0),
        healingAfter=item.stats.heal or 0,
        spellBefore=(swap.worn.stats.spell or 0) + (swap.offhand and swap.offhand.stats.spell or 0),
        spellAfter=item.stats.spell or 0,
        candidateName=item.name, equippedName=swap.worn.name, active=active == spec,
        reference=liveReference or ReferenceGearSwap(profile, swap), referencePreview=canPreview,
        missingReferenceContext=missingContext,
        opensOffhand=swap.candidate.weaponStat == "mainDps" and not RemovesOffhand(item) and RemovesOffhand(swap.worn),
        hitDelta=hitDelta, hitUnknown=hitUnknown, offhand=swap.offhand ~= nil,
        review=weaponDPSUnknown or weaponWeightMissing or hitUnknown or speedUnknown}
      if swap.same then best = row; break end
      if best and row.reference and best.reference and row.reference.metric == "dps" then
        if row.reference.delta > best.reference.delta then best = row end
      elseif not best or best.review and not row.review or best.review == row.review and delta > best.delta then
        best = row
      end
    end
    if active == spec then table.insert(rows, 1, best) else rows[#rows + 1] = best end
  end
  return rows
end

-- Every bank item id held right now (guild bank and bank alts).
local function HeldIDs()
  local ids, g = {}, ns.G()
  for _, s in pairs((g and g.bank) or {}) do
    if not s.retired and type(s.items) == "table" then
      for id, n in pairs(s.items) do
        id = tonumber(id)
        if id and (tonumber(n) or 0) > 0 then ids[id] = true end
      end
    end
  end
  return ids
end

-- What the button does: "pull", "request", "requested" or nil.
local function Action(e)
  if e.request then return "requested" end
  local open = ns.GuildBankIsOpen and ns.GuildBankIsOpen()
  if open and ns.PlanGuildBankPull and #(ns.PlanGuildBankPull(e.id, 1)) > 0 then return "pull" end
  if ns.CanBankRequest and not ns.CanBankRequest(e.id) then return nil end
  return "request"
end

local function Opt()
  if not ns.cdb then return {} end
  ns.cdb.bankGear = ns.cdb.bankGear or {}
  return ns.cdb.bankGear
end
function ns.BankGearUpgradesOnly() return Opt().upgradesOnly == true end
function ns.SetBankGearUpgradesOnly(on)
  Opt().upgradesOnly = on and true or nil
  if ns.RefreshBankGear then ns.RefreshBankGear() end
end

-- Bank gear for this character, upgrades first, then what you can wear now:
--   { id, name, quality, ilvl, reqLevel, equipLoc, slot, fit ("now"/"soon"),
--     yours (item level you wear there, 0 = empty), yoursName, upgrade,
--     held, where, request, requestStatus, action }
-- Also returns how many bank items are still loading their item info.
function ns.BankGearForMe()
  local list, loading = {}, 0
  if not ns.G() then return list, 0 end
  local class, level = MyClass(), tonumber(UnitLevel and UnitLevel("player")) or 1
  if not class then return list, 0 end
  local upgradesOnly = ns.BankGearUpgradesOnly()
  for id in pairs(HeldIDs()) do
    local name, _, quality, ilvl, reqLevel, _, _, _, equipLoc, _, _, classID, subclassID = GetItemInfo(id)
    if not name then
      local c
      if GetItemInfoInstant then c = select(6, GetItemInfoInstant(id)) end
      if c == nil or c == 2 or c == 4 then
        loading = loading + 1
        if C_Item and C_Item.RequestLoadItemDataByID then pcall(C_Item.RequestLoadItemDataByID, id) end
      end
    elseif classID == 2 or classID == 4 then
      local info = { classID = classID, subclassID = subclassID, equipLoc = equipLoc, reqLevel = reqLevel }
      local fit = ns.BankGearFits(info, class, level)
      if fit and ns.BankGearRestrictions and not ns.BankGearRestrictions(id,class) then fit=false end
      if fit then
        ilvl = tonumber(ilvl) or 0
        local yours, yoursName = ns.BankGearEquipped(equipLoc, class)
        local score,baseline
        if ns.BankGearRoleComparison then score,baseline=ns.BankGearRoleComparison(id,equipLoc,class) end
        local upgrade = yours ~= nil and ilvl > yours
        if score and baseline then upgrade=score>baseline end
        local tooLow = (tonumber(reqLevel) or 0) < level - ns.BANK_GEAR_BEHIND
        if (upgrade or not (tooLow or upgradesOnly)) then
          local where, held = ns.BankHoldings(id)
          if held > 0 then
            local e = { id = id, name = name, quality = quality, ilvl = ilvl, reqLevel = tonumber(reqLevel) or 0,
              equipLoc = equipLoc, slot = SLOTS[equipLoc][2], fit = fit, yours = yours, yoursName = yoursName,
              upgrade = upgrade, held = held, where = where, score=score, baseline=baseline }
            local rid, r
            if ns.OpenBankRequest then rid, r = ns.OpenBankRequest(ns.me, id) end
            e.request, e.requestStatus = rid, r and r.status
            e.action = Action(e)
            list[#list + 1] = e
          end
        end
      end
    end
  end
  table.sort(list, function(a, b)
    if a.upgrade ~= b.upgrade then return a.upgrade end
    if (a.fit == "now") ~= (b.fit == "now") then return a.fit == "now" end
    if a.ilvl ~= b.ilvl then return a.ilvl > b.ilvl end
    return a.name < b.name
  end)
  return list, loading
end

-- "Upgrade over your Ring of Foo (item level 18)"
function ns.BankGearCompareText(e)
  if e.score and e.baseline then return string.format("Role stat estimate: %.1f vs %.1f equipped (not a simulation)",e.score,e.baseline) end
  if not e.yours then return nil end
  if e.yours == 0 then return "Upgrade: your " .. e.slot:lower() .. " slot is empty" end
  local yours = (e.yoursName and ("your " .. e.yoursName) or "yours") .. " (item level " .. e.yours .. ")"
  if e.upgrade then return "Upgrade over " .. yours .. " (item-level comparison)" end
  return "Not an upgrade over " .. yours .. " (item-level comparison)"
end

local function Find(id)
  for _, e in ipairs((ns.BankGearForMe())) do
    if e.id == id then return e end
  end
end

-- The one-click button: pull it at the open guild bank, or ask for it.
function ns.TakeBankGear(id)
  id = tonumber(id)
  local e = id and Find(id)
  if not e then return ns.Print("The bank doesn't hold that item, or it doesn't fit this character.") end
  local link = ns.ItemLink(id)
  local Refresh = function() if ns.RefreshBankGear then ns.RefreshBankGear() end end
  if e.action == "requested" then
    return ns.Print("You already asked the bank for " .. link .. ". A bank manager will send it.")
  elseif e.action == "pull" then
    return ns.PullFromGuildBank(id, 1, function(moved)
      if moved > 0 then ns.Print("Took " .. link .. " from the guild bank.")
      else ns.Print("Nothing moved from the guild bank. Check your withdrawal limit for today, then try again.") end
      Refresh()
    end)
  elseif e.action == "request" then
    local rid = ns.NewRequest(id, 1, "Bank gear")
    if rid then Refresh() end
    return rid
  end
  ns.Print("That item can't be requested right now.")
end

---------------------------------------------------------------------------
-- Window: /epu bankgear, Gear for you on the Bank page, or the Member tools tile
---------------------------------------------------------------------------
local LABEL = { pull = "Pull", request = "Request", requested = "Requested" }
local win

local function Build_Window()
  local K, C = ns.UIKit, ns.InterfaceColors
  win = ns.InterfaceWindow("EPUGuildBankGear", UIParent, "Bank gear for you", 540, 480)

  local hint = K.Font(win, 11, C.muted)
  hint:SetPoint("TOPLEFT", 14, -46)
  hint:SetWidth(380)
  hint:SetWordWrap(true)
  win.hint = hint

  local toggle = K.Btn(win, "Upgrades only", 112, 22)
  toggle:SetPoint("TOPRIGHT", -14, -44)
  toggle:SetScript("OnClick", function() ns.SetBankGearUpgradesOnly(not ns.BankGearUpgradesOnly()); win:Refresh() end)
  toggle.tip = "Show only items with a higher item level than what you wear in that slot."
  win.toggle = toggle

  local scroll = CreateFrame("ScrollFrame", nil, win)
  local role=K.Btn(win,"Compare: item level",190,22)
  role:SetPoint("TOPLEFT",14,-72)
  role:SetScript("OnClick",function(self)
    local choices={{label="Item level",value="ilvl"},{label="Tank",value="tank"},{label="Healer",value="healer"},{label="Physical DPS",value="physical"},{label="Spell DPS",value="caster"}}
    ns.OpenMenu(self,choices,Opt().profile or "ilvl",function(v) Opt().profile=v; self:SetLabel("Compare: "..v); win:Refresh() end)
  end)
  win.role=role
  scroll:SetPoint("TOPLEFT", 14, -104)
  scroll:SetPoint("BOTTOMRIGHT", -14, 12)
  scroll:EnableMouseWheel(true)
  local child = CreateFrame("Frame", nil, scroll)
  child:SetWidth(512); child:SetHeight(380)
  scroll:SetScrollChild(child)
  scroll:SetScript("OnMouseWheel", function(self, delta)
    local maxV = math.max(0, child:GetHeight() - self:GetHeight())
    self:SetVerticalScroll(math.min(maxV, math.max(0, self:GetVerticalScroll() - delta * 36)))
  end)
  win.child = child
  win.pool = ns.NewWidgetPool(child)

  function win:Refresh()
    local pool = self.pool
    pool:ReleaseAll()
    self.texts, self.buttons = {}, {}
    local upgradesOnly = ns.BankGearUpgradesOnly()
    self.toggle.text:SetText(upgradesOnly and "Show all" or "Upgrades only")
    self.role:SetLabel("Compare: "..(Opt().profile or "ilvl"))
    local level = tonumber(UnitLevel and UnitLevel("player")) or 1
    local open = ns.GuildBankIsOpen and ns.GuildBankIsOpen()
    self.hint:SetText("Weapons and armor in the bank you can use at level " .. level .. " or within "
      .. ns.BANK_GEAR_AHEAD .. " levels. Upgrades compare item level with what you wear. "
      .. (open and "Pull takes it into your bags." or "Open the guild bank to Pull, or Request it from the bank managers."))
    local y = -2
    local list, loading = ns.BankGearForMe()
    if #list == 0 then
      local fs = pool:Font(12, C.muted)
      fs:SetPoint("TOPLEFT", 4, y - 4)
      fs:SetWidth(500)
      fs:SetWordWrap(true)
      fs:SetText(upgradesOnly and "No upgrades for you in the bank right now. Press Show all to see everything that fits."
        or "The bank holds no weapons or armor that fit you right now.")
      self.texts[#self.texts + 1] = fs:GetText()
      y = y - 40
    end
    for i = 1, math.min(80, #list) do
      local e = list[i]
      local text = ns.ItemLink(e.id) .. "  |cffa3afc2" .. e.slot .. " · item level " .. e.ilvl .. "|r"
      local when = e.fit == "now" and "Wear it now" or ("|cfff2c14eWear it at level " .. e.reqLevel .. "|r")
      local cmp = ns.BankGearCompareText(e)
      if cmp then cmp = (e.upgrade and "|cff4ade80" or "|cffa3afc2") .. cmp .. "|r" end
      local sub = when .. (cmp and ("  ·  " .. cmp) or "")
      local sub2 = "In the bank: " .. ns.BankHoldingsText(e.where)
        .. (e.request and ("  |cfff2c14e" .. (e.requestStatus == "approved" and "approved request" or "request waiting") .. "|r") or "")
      local fs = pool:Font(12, C.text, "row")
      fs:SetPoint("TOPLEFT", 4, y - 2)
      fs:SetWidth(410)
      fs:SetText(text)
      local s = pool:Font(11, C.muted, "sub")
      s:SetPoint("TOPLEFT", 4, y - 18)
      s:SetWidth(410)
      s:SetText(sub)
      local s2 = pool:Font(11, C.muted, "sub2")
      s2:SetPoint("TOPLEFT", 4, y - 32)
      s2:SetWidth(410)
      s2:SetText(sub2)
      self.texts[#self.texts + 1] = text
      self.texts[#self.texts + 1] = sub
      self.texts[#self.texts + 1] = sub2
      if e.action then
        local b = pool:Button(LABEL[e.action], 84, 20)
        b:SetPoint("TOPRIGHT", 0, y - 6)
        b:SetScript("OnClick", function() ns.TakeBankGear(e.id) end)
        if ns.BankStockEvidence then b.tip=table.concat(ns.BankStockEvidence(e.id),"\n") end
        b.action, b.item = e.action, e.id
        self.buttons[#self.buttons + 1] = b
      end
      y = y - 52
    end
    if #list > 80 or loading > 0 then
      local fs = pool:Font(11, C.muted)
      fs:SetPoint("TOPLEFT", 4, y - 2)
      fs:SetText((#list > 80 and ("+" .. (#list - 80) .. " more. ") or "")
        .. (loading > 0 and (loading .. " bank item" .. (loading == 1 and " is" or "s are") .. " still loading.") or ""))
      self.texts[#self.texts + 1] = fs:GetText()
      y = y - 22
    end
    child:SetHeight(math.max(380, -y + 10))
  end
  win:SetScript("OnShow", function(self) self:Refresh() end)
end

function ns.RefreshBankGear()
  if win and win:IsShown() then ns.Debounce("bankGearWindow", 0.3, function() win:Refresh() end) end
end

function ns.ShowBankGear()
  if not ns.G() then return ns.Print("You are not in a guild.") end
  if not win then Build_Window() end
  win:Show()
  win:Refresh()
  return win
end

for _, ev in ipairs({ "GUILDBANKFRAME_OPENED", "GUILDBANKFRAME_CLOSED", "GUILDBANKBAGSLOTS_CHANGED", "BAG_UPDATE_DELAYED",
                      "PLAYER_EQUIPMENT_CHANGED", "PLAYER_LEVEL_UP", "GET_ITEM_INFO_RECEIVED" }) do
  ns.On(ev, function() ns.RefreshBankGear() end)
end
