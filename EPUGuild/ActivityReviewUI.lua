-- Composed activity entry points through existing extension hooks, no shared UI edits.
local _,ns=...
local function Context() return {owner=ns.me,character=ns.cdb,guild=ns.GuildKey()} end
local function Current(c) return c.owner==ns.me and c.character==ns.cdb and c.guild==ns.GuildKey() end
local function Number(v) return not (issecretvalue and issecretvalue(v)) and type(v)=='number' and v==v and v>0 and v<math.huge end
local function Eligible(id)
  local g=ns.G();local event=g and g.guildEvents[id]
  if not event or event.status~='scheduled' or ns.Member(event.who)~=event.who or not Number(event.starts) or not Number(event.ends) or event.ends<=event.starts or event.ends<=ns.Now() then return end
  local level=ns.GetPlayerLevel and ns.GetPlayerLevel()
  local relevant=event.who==ns.me or Number(level) and Number(event.minLevel) and Number(event.maxLevel) and level>=event.minLevel and level<=event.maxLevel
  for _,reply in ipairs(ns.EventResponses(id)) do if reply.who==ns.me then
    if reply.state=='declined' and event.who~=ns.me then return end
    if reply.state=='going' or reply.state=='tentative' then relevant=true end
  end end
  if not relevant then return end
  local prep=ns.EventPreparation(id);return prep.supported and event
end
function ns.ShowActivityPreparation()
  local g=ns.G();local options={};local context=Context()
  for id in pairs(g and g.guildEvents or {}) do
    local e=Eligible(id)
    if e then options[#options+1]={value=id,label=e.title..' — '..date('%m-%d %H:%M',e.starts),revision=e.t,starts=e.starts} end
  end
  table.sort(options,function(a,b) if a.starts~=b.starts then return a.starts<b.starts end return a.value<b.value end)
  ns.UI:Show()
  if #options==0 then
    ns.ShowGroups('events');ns.Print('No relevant scheduled activity with a supported dungeon. Open or create an event before preparing.');return false
  end
  ns.OpenMenu(ns.UI,options,nil,function(id)
    if not Current(context) then ns.Print('Character or guild changed; choose an activity again.');return end
    local event=Eligible(id)
    for _,choice in ipairs(options) do if choice.value==id and event and event.t==choice.revision and event.starts==choice.starts then
      ns.UI:OpenDetails('runprep',id);return
    end end
    ns.Print('Activity changed or is no longer relevant; choose it again.')
  end)
  return true
end
local personal=ns.AddPersonalActions
ns.AddPersonalActions=function(kind,key,det)
  if personal then personal(kind,key,det) end
  if kind~='event' and kind~='activity' and kind~='runprep' then return end
  local context=Context();local buttons={}
  local function Add(label,fn)
    if fn then buttons[#buttons+1]={label,function() if Current(context) then fn() else ns.Print('Character or guild changed; reopen this activity.') end end} end
  end
  Add('Availability polls',ns.OpenActivityPolls)
  Add('Plan a casual session',ns.ShowSessionPlanner)
  Add('Mentors / learners',ns.OpenMentorMatching)
  Add('Choose activity preparation',ns.ShowActivityPreparation)
  det:Section('Activity tools');det:Buttons(buttons)
end
local slash=SlashCmdList.EPUGUILD
SlashCmdList.EPUGUILD=function(text)
  if ns.IsReadableString(text) and text:lower():match('^%s*preparation%s*$') then return ns.ShowActivityPreparation() end
  return slash(text)
end
