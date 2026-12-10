local ADDON, ns = ...

-- Character-only, versioned preferences. Never serialize the UI state itself:
-- it also contains people, drafts, selected rows and other transient/private data.
local VERSION = 1
local function Public(value) return not (issecretvalue and issecretvalue(value)) end
local function Bool(value) return Public(value) and type(value) == "boolean" end
local function Text(value)
  return Public(value) and type(value) == "string" and #value > 0 and #value <= 160
    and not value:find("[%c|]")
end
local function Choice(...)
  local values = {}; for i = 1, select("#", ...) do values[select(i, ...)] = true end
  return function(value) return Public(value) and (type(value) == "string" or type(value) == "number") and values[value] == true end
end
local function Profession(value)
  return Public(value) and type(value) == "number" and value > 0 and value <= 10000 and value % 1 == 0
end
local schemas = {
  recipes = {
    fields = {prof=Text, category=Text, level=Choice("mine", "soon", 1, 11, 21, 31, 41, 51),
      usable=Bool, showExcluded=Bool, online=Bool, designated=Bool, skillup=Bool},
    defaults = {usable=false, showExcluded=false, online=false, designated=false, skillup=false},
  },
  activities = {
    fields = {kind=Choice("all", "dungeons", "events", "help", "dungeon", "runs", "helpers", "kits"), mine=Bool, near=Bool},
    defaults = {kind="all", mine=false, near=false},
  },
  market = {
    fields = {source=Choice("ledger", "tsm", "auctionator"), craftMode=Bool, skillOnly=Bool,
      routeOrder=Bool, zoneOnly=Bool, buySort=Choice("opportunity", "volume", "profit", "roi", "price"),
      craftSort=Choice("profit", "skill"), professionFilter=Profession,
      gatherFilter=Choice(182, 186, 393, 356), guildScope=Bool, guildProfession=Text},
    defaults = {craftMode=false, skillOnly=true, routeOrder=false, zoneOnly=false, guildScope=false},
  },
}

local function Store(create)
  if type(ns.cdb) ~= "table" then return nil end
  local saved = ns.cdb.pageFilters
  -- A newer build may understand a different format. Do not overwrite it.
  if type(saved) == "table" and saved.version ~= VERSION then return nil end
  if type(saved) ~= "table" then
    if not create then return nil end
    saved = {version=VERSION, pages={}}; ns.cdb.pageFilters=saved
  end
  if type(saved.pages) ~= "table" then
    if not create then return nil end
    saved.pages={}
  end
  return saved.pages
end
local function Copy(page, state)
  local schema, out = schemas[page], {}
  if not schema or type(state) ~= "table" then return nil end
  for key, valid in pairs(schema.fields) do
    local value=state[key]
    if Public(value) and value ~= nil and valid(value) then out[key]=value
    elseif schema.defaults[key] ~= nil then out[key]=schema.defaults[key] end
  end
  return out
end

-- Returns false before SavedVariables are ready or for unknown formats/pages.
function ns.SavePageFilters(page, state)
  local snapshot=Copy(page,state)
  if not snapshot then return false end
  local pages=Store(true)
  if not pages then return false end
  pages[page]=snapshot
  return true
end
function ns.LoadPageFilters(page, state)
  if not schemas[page] or type(state) ~= "table" then return false end
  local pages=Store(false)
  if not pages or type(pages[page]) ~= "table" then return false end
  local snapshot=Copy(page,pages[page])
  for key in pairs(schemas[page].fields) do state[key]=snapshot[key] end
  return true
end
-- Clear the selected page only. Unrelated state (bookmarks, selected rows,
-- pending drafts) and every other character/page remain untouched.
function ns.ClearPageFilters(page, state)
  local schema=schemas[page]
  if not schema or type(state) ~= "table" then return false end
  local pages=Store(false)
  if type(ns.cdb)=="table" and type(ns.cdb.pageFilters)=="table" and ns.cdb.pageFilters.version~=VERSION then return false end
  for key in pairs(schema.fields) do state[key]=schema.defaults[key] end
  if pages then pages[page]=nil end
  return true
end

-- Pure validation for reviewed settings profiles. Nil means reset this one
-- known field to its schema default; no store/UI mutation is performed here.
function ns.ValidatePageFilterValue(page,key,value)
  local schema=schemas[page];local valid=schema and schema.fields[key]
  if not valid then return false end
  if value==nil then return true,schema.defaults[key] end
  if not Public(value) or not valid(value) then return false end
  return true,value
end
