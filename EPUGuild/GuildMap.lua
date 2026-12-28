-- Guild positions are live and session-only. Never sync or save them.
local ADDON, ns = ...
local locations, markers, pool = {}, {}, {}
local TTL, INTERVAL, HEARTBEAT = 120, 30, 60
local last, lastSent, guild, panel
local ref = "EPUGuildLocations"
ns.guildLocations = locations

-- One reset requested for the guild's rollout. Thereafter preserve individual
-- choices, including explicit opt-outs, across reloads and future updates.
function ns.ApplyGuildMapDefaults()
  local s=ns.db and ns.db.settings; if not s then return false end
  local reset=(tonumber(s.guildMapSetup) or 0)<1
  for _,key in ipairs({'shareLocation','guildWorldMap','guildMinimap','guildClassIcons'}) do
    if reset or s[key]==nil then s[key]=true end
  end
  if reset then s.guildMapSetup=1 end
  return reset
end
local circle='Interface\\CharacterFrame\\TempPortraitAlphaMask'

local function Setting(key) return ns.db and ns.db.settings[key] end
local function Number(n,lo,hi)
  if issecretvalue and issecretvalue(n) then return false end
  return type(n)=="number" and n==n and n>=lo and n<=hi
end
local function MapInfo(id)
  if not Number(id,1,1000000) or id%1~=0 or not C_Map or not C_Map.GetMapInfo then return end
  local ok,info=pcall(C_Map.GetMapInfo,id)
  if ok then return info end
end
local function Pins()
  return LibStub and LibStub("HereBeDragons-Pins-2.0",true)
end

---------------------------------------------------------------------------
-- Layers. Forever runs several copies ("layers") of each zone. The client
-- has no API for it, but every NPC's GUID carries the copy's zone UID
-- (Creature-0-server-instance-zoneUID-npc-spawn). We read it from NPCs you
-- target, mouse over or see nameplates for, and share it alongside the
-- location (same opt-in). IDs only compare within one zone, and a reading
-- goes stale after a few minutes.
---------------------------------------------------------------------------
local FRESH=300
local layer
local function ZoneOf(map)
  -- Caves and city sub-maps share their zone's layer: climb to the zone.
  for _=1,6 do
    local info=MapInfo(map)
    if not info then return end
    if not info.mapType or info.mapType<=3 or not info.parentMapID or info.parentMapID==0 then return map end
    map=info.parentMapID
  end
  return map
end
local function ParseLayer(guid)
  if type(guid)~="string" or (issecretvalue and issecretvalue(guid)) then return end
  local kind,_,_,_,zoneUID=strsplit("-",guid)
  if kind~="Creature" and kind~="Vehicle" then return end
  zoneUID=tonumber(zoneUID)
  if Number(zoneUID,1,4294967295) and zoneUID%1==0 then return zoneUID end
end
local function SeeUnit(unit)
  if (IsInInstance and IsInInstance()) or not C_Map or not C_Map.GetBestMapForUnit then return end
  local ok,guid=pcall(UnitGUID,unit)
  local id=ok and ParseLayer(guid)
  if not id then return end
  local okm,map=pcall(C_Map.GetBestMapForUnit,"player")
  local zone=okm and ZoneOf(map)
  if not zone then return end
  local changed=not layer or layer.id~=id or layer.zone~=zone
  layer={zone=zone,id=id,at=GetTime()}
  -- Tell guildmates within ~10 s instead of waiting for the next heartbeat.
  if changed and lastSent then lastSent=math.min(lastSent,GetTime()-INTERVAL+10) end
end
ns.SeeLayerUnit=SeeUnit
-- Your current layer, if you've seen an NPC in this zone recently.
function ns.MyLayer()
  if not layer or GetTime()-layer.at>FRESH or (IsInInstance and IsInInstance()) then return end
  local ok,map=pcall(C_Map.GetBestMapForUnit,"player")
  if not ok or ZoneOf(map)~=layer.zone then return end
  return layer
end
-- "same", "other", or nil when unknown (not sharing, other zone, stale).
function ns.LayerOf(name)
  local me,p=ns.MyLayer(),locations[name]
  if not me or not p or not p.l or not p.lat or GetTime()-p.lat>FRESH then return end
  if ZoneOf(p.map)~=me.zone then return end
  return p.l==me.id and "same" or "other"
end
ns.On("PLAYER_TARGET_CHANGED",function() SeeUnit("target") end)
ns.On("UPDATE_MOUSEOVER_UNIT",function() SeeUnit("mouseover") end)
ns.On("NAME_PLATE_UNIT_ADDED",function(unit) SeeUnit(unit) end)
ns.On("ZONE_CHANGED_NEW_AREA",function() layer=nil end)
local function Remove(name)
  local pair=markers[name]
  if not pair then return end
  local pins=Pins()
  if pins then
    pins:RemoveWorldMapIcon(ref,pair.world)
    pins:RemoveMinimapIcon(ref,pair.mini)
  end
  pair.world:Hide(); pair.mini:Hide()
  pair.key=nil
  markers[name]=nil
  pool[#pool+1]=pair
end
local function Clear()
  for name in pairs(markers) do Remove(name) end
  wipe(locations)
end
local function Tooltip(self)
  local name=self.member
  local p=locations[name]
  if not p then return end
  local r=ns.roster[name] or {}
  local info=MapInfo(p.map)
  GameTooltip:SetOwner(self,"ANCHOR_RIGHT")
  GameTooltip:SetText(name)
  GameTooltip:AddLine("Level "..tostring(r.level or "?").." "..(r.class or ""),1,1,1)
  GameTooltip:AddLine((info and info.name or "Unknown zone")..string.format(" (%.1f, %.1f)",p.x*100,p.y*100),1,1,1)
  GameTooltip:AddLine("Updated "..math.floor(GetTime()-p.at).."s ago",0.7,0.7,0.7)
  local where=ns.LayerOf(name)
  if where then GameTooltip:AddLine(where=="same" and "Same layer as you" or "On another layer",where=="same" and 0.3 or 1,where=="same" and 0.87 or 0.7,where=="same" and 0.5 or 0.28) end
  GameTooltip:AddLine("Click to whisper, right-click for more",1,0.82,0)
  GameTooltip:AddLine("Players may be in another layer or phase.",0.7,0.7,0.7)
  GameTooltip:Show()
end
local function Icon(size)
  local f=CreateFrame("Button",nil,UIParent)
  f:SetSize(size,size)
  f.rim=f:CreateTexture(nil,'BACKGROUND')
  f.rim:SetAllPoints(); f.rim:SetTexture(circle); f.rim:SetVertexColor(0.05,0.05,0.05,1)
  f.dot=f:CreateTexture(nil,"ARTWORK")
  f.dot:SetPoint('CENTER'); f.dot:SetSize(size-2,size-2)
  f:SetScript("OnEnter",Tooltip)
  f:SetScript("OnLeave",function() GameTooltip:Hide() end)
  f:RegisterForClicks("LeftButtonUp","RightButtonUp")
  f:SetScript("OnClick",function(self,button)
    if button=="RightButton" then return ns.PlayerMenu(nil,self.member) end
    if ChatFrame_SendTell then ChatFrame_SendTell(self.member) end
  end)
  f:Hide()
  return f
end
function ns.RefreshGuildMap()
  local pins=Pins()
  for name,p in pairs(locations) do
    local r=ns.roster[name]
    if GetTime()-p.at>=TTL or not r or not r.online or not IsInGuild() then
      locations[name]=nil; Remove(name)
    elseif not pins or (Setting("guildWorldMap")==false and Setting("guildMinimap")==false) then
      Remove(name)
    else
      local pair=markers[name]
      if not pair then
        pair=table.remove(pool) or {world=Icon(20),mini=Icon(18)}
        markers[name]=pair
        pair.world.member=name; pair.mini.member=name
      end
      -- Re-register only on movement/settings change, not each expiry tick.
      local key=p.map..":"..p.x..":"..p.y..":"..tostring(Setting("guildWorldMap"))..":"..tostring(Setting("guildMinimap"))..':'..tostring(Setting('guildClassIcons'))..':'..tostring(r.classFile)
      if pair.key~=key then
        pins:RemoveWorldMapIcon(ref,pair.world); pins:RemoveMinimapIcon(ref,pair.mini)
        local color=RAID_CLASS_COLORS and RAID_CLASS_COLORS[r.classFile]
        local texture,coords=ns.ClassIcon(r.classFile)
        for _,f in ipairs({pair.world,pair.mini}) do
          if Setting('guildClassIcons')~=false and texture then
            f.dot:SetTexture(texture); f.dot:SetTexCoord(unpack(coords)); f.dot:SetVertexColor(1,1,1,1)
          else
            f.dot:SetTexture(circle); f.dot:SetTexCoord(0,1,0,1)
            f.dot:SetVertexColor(color and color.r or 0.3,color and color.g or 1,color and color.b or 0.4,1)
          end
        end
        if Setting("guildWorldMap")~=false then pins:AddWorldMapIconMap(ref,pair.world,p.map,p.x,p.y,HBD_PINS_WORLDMAP_SHOW_WORLD or 3) end
        if Setting("guildMinimap")~=false then pins:AddMinimapIconMap(ref,pair.mini,p.map,p.x,p.y,true,false) end
        pair.key=key
      end
    end
  end
end
local function ResetGuild()
  local key=ns.GuildKey()
  if key~=guild then
    guild=key; last=nil; lastSent=nil
    ns.CancelEphemeral("L"); Clear()
  end
end
ns.comm.L=function(sender,data,channel)
  ResetGuild()
  if not guild or channel~="GUILD" or sender==ns.me or not ns.roster[sender] or not ns.roster[sender].online or type(data)~="table" then return end
  if data.off==true then locations[sender]=nil; Remove(sender); return end
  if not MapInfo(data.map) or not Number(data.x,0,1) or not Number(data.y,0,1) then return end
  local prev=locations[sender]
  if prev and GetTime()-prev.at<5 and prev.l==data.l then return end
  local l=Number(data.l,1,4294967295) and data.l%1==0 and data.l or nil
  locations[sender]={map=data.map,x=data.x,y=data.y,at=GetTime(),l=l,lat=l and GetTime() or nil}
  ns.RefreshGuildMap()
end
local function Position()
  if IsInInstance and IsInInstance() then return end
  if not C_Map or not C_Map.GetBestMapForUnit or not C_Map.GetPlayerMapPosition then return end
  local id=C_Map.GetBestMapForUnit("player")
  if not MapInfo(id) then return end
  local pos=C_Map.GetPlayerMapPosition(id,"player")
  if not pos then return end
  local x,y=pos:GetXY()
  if not Number(x,0,1) or not Number(y,0,1) or (x==0 and y==0) then return end
  return {map=id,x=math.floor(x*10000+0.5)/10000,y=math.floor(y*10000+0.5)/10000}
end
local function Withdraw()
  ns.CancelEphemeral("L")
  local key=guild
  ns.SendEphemeral("L",{off=true},TTL,function() return IsInGuild() and ns.GuildKey()==key end)
  last=nil
end
function ns.SetLocationSharing(on)
  ns.db.settings.shareLocation=on==true
  ResetGuild()
  if not on then Withdraw() else lastSent=nil end
  ns.Print("Guild location sharing "..(on and "on. Your outdoor location is visible to guildmates using EPU." or "off."))
  if ns.RefreshGuildMapSettings then ns.RefreshGuildMapSettings() end
end
function ns.UpdateGuildLocation()
  ResetGuild()
  ns.RefreshGuildMap()
  if not guild or not Setting("shareLocation") then return end
  local now=GetTime()
  if lastSent and now-lastSent<INTERVAL then return end
  -- Coordinates can be unavailable/restricted. Never attempt to work around it.
  local ok,p=pcall(Position)
  if not ok or not p then
    if last then Withdraw(); lastSent=now end
    return
  end
  local mine=ns.MyLayer()
  if mine and ZoneOf(p.map)==mine.zone then p.l=mine.id end
  if last and last.map==p.map and last.l==p.l and math.abs(last.x-p.x)<0.001 and math.abs(last.y-p.y)<0.001 and now-(lastSent or 0)<HEARTBEAT then return end
  local net=ns.NetworkStatus()
  if net.queued>0 or net.pause>0 then return end
  local key=guild
  if ns.SendEphemeral("L",p,15,function()
    return Setting("shareLocation")==true and IsInGuild() and ns.GuildKey()==key and not (IsInInstance and IsInInstance())
  end) then last=p; lastSent=now end
end
function ns.RefreshGuildMapSettings()
  if not panel then return end
  panel.share:SetChecked(Setting("shareLocation")==true)
  panel.world:SetChecked(Setting("guildWorldMap")~=false)
  panel.mini:SetChecked(Setting("guildMinimap")~=false)
  panel.icons:SetChecked(Setting('guildClassIcons')~=false)
  local n=0
  for _ in pairs(locations) do n=n+1 end
  local mine=ns.MyLayer()
  panel.status:SetText(n.." guildmate(s) sharing recently. "..(Pins() and "" or "Map library unavailable. ").."Markers expire after two minutes. "
    ..(mine and "Your layer was detected "..math.floor(GetTime()-mine.at).."s ago; the Roster shows who shares it." or "Target or mouse over any NPC to detect your layer."))
end
function ns.ShowGuildMapSettings()
  if not panel then
    panel=ns.InterfaceWindow("EPUGuildMapSettings",UIParent,"Guild map",380,344)
    panel:SetMovable(true); panel:EnableMouse(true); panel:RegisterForDrag("LeftButton")
    panel:SetScript("OnDragStart",panel.StartMoving); panel:SetScript("OnDragStop",panel.StopMovingOrSizing)
    local function Check(key,label,y,callback)
      local b=ns.InterfaceButton(panel,label,348,28)
      b:SetPoint("TOPLEFT",16,y)
      b.text:ClearAllPoints(); b.text:SetPoint("LEFT",10,0)
      function b:SetChecked(on)
        self.checked=on==true
        self:SetOn(self.checked)
        self:SetLabel(label.."  ·  "..(self.checked and "On" or "Off"))
      end
      function b:GetChecked() return self.checked end
      b:SetScript("OnClick",function(self) callback(not self:GetChecked()); ns.RefreshGuildMap(); ns.RefreshGuildMapSettings() end)
      panel[key]=b
    end
    Check("share","Share my outdoor location",-38,ns.SetLocationSharing)
    Check("world","Show guildmates on the world map",-76,function(on) ns.db.settings.guildWorldMap=on end)
    Check("mini","Show nearby guildmates on the minimap",-114,function(on) ns.db.settings.guildMinimap=on end)
    Check('icons','Use class icons (off = round dots)',-152,function(on) ns.db.settings.guildClassIcons=on end)
    panel.status=ns.InterfaceFont(panel,12)
    panel.status:SetPoint("TOPLEFT",20,-198); panel.status:SetWidth(340); panel.status:SetJustifyH("LEFT")
    panel.status:SetWordWrap(true)
    panel.buttonSettings=ns.InterfaceButton(panel,"Move minimap button",180,24)
    panel.buttonSettings:SetPoint("BOTTOMLEFT",20,52)
    panel.buttonSettings:SetScript("OnClick",function() ns.ShowMinimapButtonSettings() end)
    local hint=ns.InterfaceFont(panel,11,{.64,.69,.76})
    hint:SetPoint("BOTTOMLEFT",20,18); hint:SetWidth(340)
    hint:SetWordWrap(true)
    hint:SetText("Both players need EPU 0.11+ (0.22.3+ for layers). No location history is saved. Click a marker to whisper.")
  end
  ns.RefreshGuildMapSettings(); panel:Show()
end
ns.On("GUILD_ROSTER_UPDATE",function() ResetGuild(); ns.RefreshGuildMap() end)
ns.On("PLAYER_GUILD_UPDATE",function() ResetGuild(); ns.RefreshGuildMap() end)
ns.On("PLAYER_ENTERING_WORLD",function()
  ResetGuild()
  if IsInInstance and IsInInstance() and last then Withdraw() end
end)
ns.On("PLAYER_LOGOUT",function() ns.CancelEphemeral("L"); Clear() end)
ns.On("PLAYER_LOGIN",function()
  ResetGuild()
  if ns.guildMapReset then
    ns.Print('Guild map enabled: your outdoor location is shared with guildmates. Use /epu map to change sharing, displays and icons.')
    ns.guildMapReset=nil
  end
  local function Tick()
    ns.UpdateGuildLocation(); ns.RefreshGuildMapSettings()
    C_Timer.After(5,Tick)
  end
  C_Timer.After(10+math.random()*20,Tick)
end)

---------------------------------------------------------------------------
-- Live status for the Guildmates list: "looking for a partner" and the size
-- of your group. Ephemeral like locations: nothing is saved, and it is only
-- sent while there is something to say (or once to clear it).
---------------------------------------------------------------------------
local status, lookingSince = {}, nil
local STATUS_TTL, STATUS_BEAT = 200, 90
local lastStatus, lastStatusAt
local function GroupSize()
  local n = GetNumGroupMembers and GetNumGroupMembers() or 0
  return n > 1 and n or 1
end
local function SendStatus(force)
  if not IsInGuild or not IsInGuild() then return end
  local looking = lookingSince ~= nil
  local g = GroupSize()
  local sig = (looking and "L" or "-") .. g
  local now = GetTime()
  local idle = not looking and g <= 1
  if not force and sig == lastStatus and (idle or now - (lastStatusAt or 0) < STATUS_BEAT) then return end
  if idle and (lastStatus == nil or lastStatus == "-1") and not force then lastStatus = sig; return end
  lastStatus, lastStatusAt = sig, now
  ns.SendEphemeral("P", { lf = looking or nil, g = g }, 20)
end
ns.comm.P = function(sender, data, channel)
  if channel ~= "GUILD" or type(data) ~= "table" or sender == ns.me or not ns.roster[sender] then return end
  local g = tonumber(data.g)
  status[sender] = { lf = data.lf == true, g = (g and g >= 1 and g <= 40 and g % 1 == 0) and g or nil, at = GetTime() }
  ns.Changed()
end
function ns.GuildmateStatus(name)
  if name == ns.me then return { lf = lookingSince ~= nil, g = GroupSize() } end
  local s = status[name]
  if not s or GetTime() - s.at > STATUS_TTL then return nil end
  return s
end
function ns.LookingForPartner() return lookingSince ~= nil end
function ns.SetLookingForPartner(on)
  lookingSince = on and GetTime() or nil
  SendStatus(true)
  ns.Print(on and "Guildmates now see you're looking for a partner (until you untick it or log off)." or "No longer looking for a partner.")
end
ns.On("GROUP_ROSTER_UPDATE", function() if ns.Debounce then ns.Debounce("guildStatus", 2, SendStatus) else SendStatus() end end)
ns.On("PLAYER_LOGIN", function()
  if C_Timer and C_Timer.NewTicker then C_Timer.NewTicker(30, function() pcall(SendStatus) end) end
end)

-- Is a player online? true, false, or nil when EPU can't tell. Checks the
-- guild roster, your friends list, then your party or raid. Also returns
-- their zone when it's known.
function ns.PlayerOnline(who)
  if not ns.IsReadableString(who) or who == "" then return nil end
  local short = ns.Short(who)
  if short == ns.me then return true, GetRealZoneText and GetRealZoneText() or nil, "You" end
  -- Live unit connection state takes priority over a cached roster/friends result.
  local n = GetNumGroupMembers and GetNumGroupMembers() or 0
  local raid = IsInRaid and IsInRaid()
  for i=1,(raid and n or math.max(0,n-1)) do
    local unit=(raid and "raid" or "party")..i
    local ok,name=pcall(ns.UnitFullName or UnitName,unit)
    if ok and ns.IsReadableString(name) and ns.Short(name)==short then
      local okc,on=pcall(UnitIsConnected,unit)
      if okc and not (issecretvalue and issecretvalue(on)) then return on and true or false,nil,"Current group" end
    end
  end
  local r=ns.roster and ns.roster[short]
  if r then return r.online and true or false,r.online and r.zone or nil,"Guild roster" end
  if C_FriendList and C_FriendList.GetFriendInfo then
    local ok,info=pcall(C_FriendList.GetFriendInfo,short)
    if ok and type(info)=="table" and not (issecretvalue and issecretvalue(info.connected)) then
      return info.connected and true or false,info.connected and info.area or nil,"Friends list"
    end
  end
  return nil,nil,"No current presence source"
end

local function IsFriend(short)
  if not (C_FriendList and C_FriendList.GetFriendInfo) then return false end
  local ok, info = pcall(C_FriendList.GetFriendInfo, short)
  return ok and type(info) == "table"
end
local function IsIgnoredName(short)
  local f = C_FriendList and C_FriendList.IsIgnored or IsIgnored
  if not f then return false end
  local ok, on = pcall(f, short)
  return ok and on and true or false
end
local function InGroupWith(short)
  if UnitInParty and pcall(UnitInParty, short) and UnitInParty(short) then return true end
  if UnitInRaid and pcall(UnitInRaid, short) and UnitInRaid(short) then return true end
  return false
end

-- The game's own player menu (Report, Target and the rest of what it offers),
-- for the few things EPU's menu can't do itself.
local function GamePlayerMenu(name, online)
  if FriendsFrame_ShowDropdown and pcall(FriendsFrame_ShowDropdown, name, online ~= false, nil, nil, DEFAULT_CHAT_FRAME) then return true end
  if SetItemRef then return pcall(SetItemRef, "player:" .. name, "[" .. name .. "]", "RightButton", DEFAULT_CHAT_FRAME) end
  return false
end

-- A menu opened from a name in a block of text sits at the mouse.
local cursorAnchor
local function CursorAnchor()
  if not cursorAnchor then
    cursorAnchor = CreateFrame("Frame", nil, UIParent)
    cursorAnchor:SetSize(1, 1)
  end
  local x, y = 0, 0
  if GetCursorPosition then x, y = GetCursorPosition() end
  local s = (UIParent.GetEffectiveScale and UIParent:GetEffectiveScale()) or 1
  cursorAnchor:ClearAllPoints()
  cursorAnchor:SetPoint("TOPLEFT", UIParent, "BOTTOMLEFT", (x or 0) / s, (y or 0) / s)
  return cursorAnchor
end

-- Right-click a player anywhere in EPU (chat names, guildmates, party,
-- whisper lists): whether they're online, then the same choices as the
-- game's chat menu (whisper, invite, add friend, ignore, who), guildmate
-- extras, and the game's own menu for the rest.
function ns.PlayerMenuItems(name)
  local short = ns.Short and ns.Short(name) or name
  local first = short:match("^(%S+)") or short
  local online, zone = ns.PlayerOnline(name)
  local r = ns.roster and ns.roster[short]
  local items = {}
  local status = online == true and ("|cff4ade80Online|r" .. (zone and zone ~= "" and ("|cff888888 · " .. zone .. "|r") or ""))
    or online == false and "|cff888888Offline|r" or "|cff888888Online? Use Who|r"
  items[#items + 1] = { header = true, label = short, right = status,
    icon = online == true and "Interface\\COMMON\\Indicator-Green" or online == false and "Interface\\COMMON\\Indicator-Gray" or "Interface\\COMMON\\Indicator-Yellow" }
  if short ~= ns.me then
    items[#items + 1] = { label = "Whisper " .. first, value = "whisper", icon = "Interface\\Icons\\INV_Letter_15" }
    if online ~= false and not InGroupWith(short) then items[#items + 1] = { label = "Invite to group", value = "invite", icon = "Interface\\Icons\\Spell_Holy_PrayerOfSpirit" } end
    if not IsFriend(short) then items[#items + 1] = { label = "Add friend", value = "friend", icon = "Interface\\Icons\\INV_Misc_GroupNeedMore" } end
    if IsIgnoredName(short) then items[#items + 1] = { label = "Stop ignoring", value = "unignore", icon = "Interface\\Icons\\Spell_Holy_Silence" }
    else items[#items + 1] = { label = "Ignore", value = "ignore", icon = "Interface\\Icons\\Spell_Holy_Silence" } end
    items[#items + 1] = { label = "Who is this?", value = "who", icon = "Interface\\Icons\\INV_Misc_Spyglass_02" }
    if r then
      local p = locations[short]
      if p and GetTime() - p.at < TTL then items[#items + 1] = { label = "Set a waypoint to them", value = "waypoint", icon = "Interface\\Icons\\INV_Misc_Map_01" } end
      if ns.LayerOf and ns.LayerOf(short) == "other" then items[#items + 1] = { label = "Ask to join their layer", value = "layer", icon = "Interface\\Icons\\Spell_Arcane_PortalDalaran" } end
    end
  end
  if r then items[#items + 1] = { label = "Guildmate details", value = "details", icon = "Interface\\Icons\\INV_Misc_Note_01" } end
  items[#items + 1] = { label = "Copy name", value = "copy", icon = "Interface\\Icons\\INV_Inscription_Papyrus" }
  if short ~= ns.me then items[#items + 1] = { label = "More WoW options", value = "wow", right = "Report, Target", icon = "Interface\\Icons\\INV_Misc_QuestionMark" } end
  return items
end

function ns.PlayerMenuPick(name, v)
  local short = ns.Short and ns.Short(name) or name
  local r = ns.roster and ns.roster[short] or {}
  if v == "whisper" then ns.OpenPlayerWhisper(name)
  elseif v == "invite" then
    if C_PartyInfo and C_PartyInfo.InviteUnit then C_PartyInfo.InviteUnit(name) elseif InviteUnit then InviteUnit(name) end
  elseif v == "friend" then
    if C_FriendList and C_FriendList.AddFriend then C_FriendList.AddFriend(short) elseif AddFriend then AddFriend(short) end
  elseif v == "ignore" then
    if C_FriendList and C_FriendList.AddIgnore then C_FriendList.AddIgnore(short) elseif AddIgnore then AddIgnore(short) end
  elseif v == "unignore" then
    if C_FriendList and C_FriendList.DelIgnore then C_FriendList.DelIgnore(short) elseif DelIgnore then DelIgnore(short) end
  elseif v == "who" then
    local q = 'n-"' .. short .. '"'
    if C_FriendList and C_FriendList.SendWho then C_FriendList.SendWho(q) elseif SendWho then SendWho(q) end
  elseif v == "waypoint" then ns.WaypointTo(short)
  elseif v == "layer" then
    if ChatFrame_OpenChat then ChatFrame_OpenChat("/w " .. name .. " Could you invite me to a group so I can join your layer in "
      .. (r.zone or "this zone") .. "? I'll accept the world refresh and leave the group after.") end
  elseif v == "details" then ns.UI:OpenDetails("member", short)
  elseif v == "copy" then if ns.ShowCopy then ns.ShowCopy(short, "Name") end
  elseif v == "wow" then GamePlayerMenu(name, (ns.PlayerOnline(name)))
  end
end

-- anchor: the row or button clicked, or nil to open at the mouse.
function ns.PlayerMenu(anchor, name)
  if type(name) ~= "string" or name == "" then return end
  ns.OpenMenu(anchor or CursorAnchor(), ns.PlayerMenuItems(name), nil, function(v)
    if v then ns.PlayerMenuPick(name, v) end
  end)
end
-- Older name for the same menu: every guildmate list right-clicks into it.
function ns.GuildmateMenu(anchor, name) return ns.PlayerMenu(anchor, name) end
function ns.WaypointTo(name)
  local p = locations[name]
  if not p then return ns.Print(name .. " isn't sharing a location right now.") end
  if C_Map and C_Map.SetUserWaypoint and UiMapPoint and UiMapPoint.CreateFromCoordinates then
    local ok = pcall(C_Map.SetUserWaypoint, UiMapPoint.CreateFromCoordinates(p.map, p.x, p.y))
    if ok then
      if C_SuperTrack and C_SuperTrack.SetSuperTrackedUserWaypoint then pcall(C_SuperTrack.SetSuperTrackedUserWaypoint, true) end
      return ns.Print("Waypoint set to " .. name .. "'s last shared position.")
    end
  end
  if TomTom and TomTom.AddWaypoint then
    TomTom:AddWaypoint(p.map, p.x, p.y, { title = name })
    return ns.Print("TomTom waypoint set to " .. name .. ".")
  end
  ns.Print("This client can't place map waypoints. " .. name .. " is at " .. math.floor(p.x * 1000) / 10 .. ", " .. math.floor(p.y * 1000) / 10 .. ".")
end

-- Guildmate tooltips: who's looking for a partner.
local function TooltipStatus(tt)
  if not tt or not tt.GetUnit then return end
  local ok, _, unit = pcall(tt.GetUnit, tt)
  if not ok or not unit or not UnitIsPlayer or not UnitIsPlayer(unit) then return end
  local okn, n = pcall(UnitName, unit)
  if not okn or type(n) ~= "string" or (issecretvalue and issecretvalue(n)) then return end
  local s = ns.roster[n] and ns.GuildmateStatus(n)
  if s and s.lf then tt:AddLine("Looking for a partner (EPU)", 0.95, 0.76, 0.31) end
  if ns.roster[n] and ns.SharedQuestIDs then
    local shared = ns.SharedQuestIDs(n)
    if #shared > 0 then tt:AddLine("On " .. #shared .. (#shared == 1 and " of your quests" or " of your quests") .. " (EPU)", 0.29, 0.87, 0.50) end
  end
end
if TooltipDataProcessor and TooltipDataProcessor.AddTooltipPostCall and Enum and Enum.TooltipDataType and Enum.TooltipDataType.Unit then
  TooltipDataProcessor.AddTooltipPostCall(Enum.TooltipDataType.Unit, function(tt) pcall(TooltipStatus, tt) end)
elseif GameTooltip and GameTooltip.HookScript then
  pcall(GameTooltip.HookScript, GameTooltip, "OnTooltipSetUnit", function(tt) pcall(TooltipStatus, tt) end)
end


---------------------------------------------------------------------------
-- Chat history: whispers (and optionally guild and officer chat) saved on
-- this PC only, so they survive /reload and logging out. Never shared.
---------------------------------------------------------------------------
local CHAT_KEEP = 200            -- lines kept per channel
local CHAT_MAX_AGE = 7 * 86400   -- and nothing older than a week
local REPLAY_WINDOW = 3600       -- after a reload, show the last hour
local REPLAY_LINES = 15
local CHANNELS = {
  whisper = { label = "Whispers", group = "WHISPER", info = "WHISPER" },
  guild = { label = "Guild chat", group = "GUILD", info = "GUILD" },
  officer = { label = "Officer chat", group = "OFFICER", info = "OFFICER" },
  party = { label = "Party chat", group = "PARTY", info = "PARTY", short = "Party", send = "PARTY", color = "|cffaaaaff",
    icon = "Interface\\Icons\\INV_Misc_GroupNeedMore" },
  raid = { label = "Raid chat", group = "RAID", info = "RAID", short = "Raid", send = "RAID", color = "|cffff7f00",
    icon = "Interface\\Icons\\INV_Misc_Head_Dragon_01" },
  general = { label = "General chat", group = "CHANNEL", info = "CHANNEL1", short = "General", channelBase = "General", color = "|cffffc0c0",
    icon = "Interface\\Icons\\INV_Misc_Note_01" },
  trade = { label = "Trade chat", group = "CHANNEL", info = "CHANNEL2", short = "Trade", channelBase = "Trade", color = "|cffffa07a",
    icon = "Interface\\Icons\\INV_Misc_Coin_01" },
  lfg = { label = "LookingForGroup", group = "CHANNEL", info = "CHANNEL4", short = "LFG", channelBase = "LookingForGroup", color = "|cffffd280",
    icon = "Interface\\Icons\\INV_Misc_GroupNeedMore" },
  defense = { label = "LocalDefense", group = "CHANNEL", info = "CHANNEL3", short = "Defense", channelBase = "LocalDefense", color = "|cffff8080",
    icon = "Interface\\Icons\\INV_Shield_04" },
  say = { label = "Say", group = "SAY", info = "SAY", short = "Say", send = "SAY", color = "|cffffffff",
    icon = "Interface\\Icons\\Spell_Shadow_SoothingKiss" },
  yell = { label = "Yell", group = "YELL", info = "YELL", short = "Yell", send = "YELL", color = "|cffff4040",
    icon = "Interface\\Icons\\Ability_Warrior_BattleShout" },
  instance = { label = "Instance / BG", group = "INSTANCE_CHAT", info = "INSTANCE_CHAT", short = "Instance", send = "INSTANCE_CHAT", color = "|cffff7f00",
    icon = "Interface\\Icons\\INV_BannerPVP_02" },
  worlddefense = { label = "WorldDefense", group = "CHANNEL", info = "CHANNEL5", short = "WorldDef", channelBase = "WorldDefense", color = "|cffff6060",
    icon = "Interface\\Icons\\INV_Shield_06" },
}
CHANNELS.guild.short, CHANNELS.guild.send, CHANNELS.guild.color = "Guild", "GUILD", "|cff40ff40"
CHANNELS.guild.icon = "Interface\\Icons\\INV_Shirt_GuildTabard_01"
CHANNELS.officer.short, CHANNELS.officer.send, CHANNELS.officer.color = "Officer", "OFFICER", "|cff40c040"
CHANNELS.officer.icon = "Interface\\Icons\\INV_Misc_Key_03"
local CHANNEL_ORDER = { "whisper", "guild", "officer", "party", "raid", "instance", "say", "yell", "general", "trade", "lfg", "defense", "worlddefense" }
-- the group chats, shown pinned above whispers
local GROUP_CHANNELS = { "guild", "officer", "party", "raid", "instance", "say", "yell", "general", "trade", "lfg", "defense", "worlddefense" }
ns.CHAT_GROUP_CHANNELS = GROUP_CHANNELS

-- Chat is shared by all characters on this account (and still only on this
-- PC): whispers, party and raid in one place, guild and officer chat per guild.
local MigrateChat
local function ChatDB()
  local db = ns.db
  if not db then return nil end
  db.chat = db.chat or {}
  local c = db.chat
  c.chatlog = c.chatlog or {}
  c.guilds = c.guilds or {}
  c.chatkeep = c.chatkeep or { whisper = true, guild = false, officer = false, replay = true }
  -- party and raid chat are kept unless turned off
  if c.chatkeep.party == nil then c.chatkeep.party = true end
  if c.chatkeep.raid == nil then c.chatkeep.raid = true end
  for _, k in ipairs({ "whisper", "party", "raid" }) do c.chatlog[k] = c.chatlog[k] or {} end
  -- Guild chat is kept by default since 0.28 (the game keeps it on its server
  -- anyway); only a choice someone made themselves is left alone.
  if not c.guildKeepDefault then
    c.guildKeepDefault = true
    if not c.guildKeepChosen then c.chatkeep.guild = true end
  end
  if ns.cdb and ns.cdb.chatlog and MigrateChat then MigrateChat(c, ns.cdb) end
  return c
end
local function LogTable(c, channel)
  if channel == "guild" or channel == "officer" then
    local gk = (ns.GuildKey and ns.GuildKey()) or "none"
    c.guilds[gk] = c.guilds[gk] or {}
    c.guilds[gk][channel] = c.guilds[gk][channel] or {}
    return c.guilds[gk][channel]
  end
  c.chatlog[channel] = c.chatlog[channel] or {}
  return c.chatlog[channel]
end
local chatSeq = 0
local function NextSeq()
  chatSeq = chatSeq + 1
  return chatSeq
end
local function StableSortByTime(list, desc)
  local order = {}
  for i, item in ipairs(list) do order[item] = i end
  table.sort(list, function(a, b)
    local ta, tb = a.t or 0, b.t or 0
    if ta ~= tb then
      if desc then return ta > tb end
      return ta < tb
    end
    local sa, sb = a.seq, b.seq
    if sa and sb and sa ~= sb then
      if desc then return sa > sb end
      return sa < sb
    end
    local ia, ib = type(a.id) == "number" and a.id or nil, type(b.id) == "number" and b.id or nil
    if ia and ib and ia ~= ib then
      if desc then return ia > ib end
      return ia < ib
    end
    return (order[a] or 0) < (order[b] or 0)
  end)
end
local function NameColorHex(who, isOut)
  local cf
  if isOut and UnitClass then
    local _, file = UnitClass("player")
    cf = file
  end
  if not cf and ns.IsReadableString(who) then
    local short = ns.Short and ns.Short(who) or who
    local r = ns.roster and ns.roster[short]
    cf = r and r.classFile
    if not cf and ns.MainOf then
      local main = ns.MainOf(short)
      r = main and ns.roster and ns.roster[main]
      cf = r and r.classFile
    end
  end
  local c = cf and RAID_CLASS_COLORS and RAID_CLASS_COLORS[cf]
  if c then
    if c.colorStr then return "|c" .. c.colorStr end
    return string.format("|cff%02x%02x%02x", math.floor((c.r or 1) * 255 + 0.5), math.floor((c.g or 1) * 255 + 0.5), math.floor((c.b or 1) * 255 + 0.5))
  end
  return isOut and "|cff9fb4c8" or "|cffffffff"
end
-- One-time move of a character's chat from before 0.28 into the shared store.
MigrateChat = function(c, cdb)
  if not (ns.GuildKey and ns.GuildKey()) and (next(cdb.chatlog.guild or {}) or next(cdb.chatlog.officer or {})) then return end
  for ch, lines in pairs(cdb.chatlog) do
    if type(lines) == "table" and CHANNELS[ch] then
      local dest = LogTable(c, ch)
      for _, e in ipairs(lines) do
        if type(e) == "table" and e.t then
          e.me = e.me or (ch == "whisper" and ns.me or nil)
          dest[#dest + 1] = e
        end
      end
      StableSortByTime(dest)
      while #dest > CHAT_KEEP do table.remove(dest, 1) end
    end
  end
  for k, v in pairs(cdb.chatkeep or {}) do if v == true then c.chatkeep[k] = true end end
  if cdb.chatkeep and cdb.chatkeep.replay == false then c.chatkeep.replay = false end
  c.chatOpts = c.chatOpts or cdb.chatOpts
  c.chatColors = c.chatColors or cdb.chatColors
  c.messenger = c.messenger or cdb.messenger
  c.chatSeen = c.chatSeen or {}
  for k, t in pairs(cdb.chatSeen or {}) do if (c.chatSeen[k] or 0) < t then c.chatSeen[k] = t end end
  c.chatSeenAt = math.max(c.chatSeenAt or 0, cdb.chatSeenAt or 0)
  cdb.chatlog, cdb.chatkeep, cdb.chatOpts, cdb.chatColors, cdb.messenger, cdb.chatSeen, cdb.chatSeenAt = nil
end
local function CanOfficerChat()
  if C_GuildInfo and C_GuildInfo.CanSpeakInOfficerChat then
    local ok, v = pcall(C_GuildInfo.CanSpeakInOfficerChat)
    if ok and v ~= nil then return v and true or false end
  end
  return ns.IsTrusted and ns.IsTrusted(ns.me) or false
end
ns.CanOfficerChat = CanOfficerChat
function ns.ChatKeep(channel)
  local c = ChatDB()
  if not c then return false end
  if channel == "officer" and not CanOfficerChat() then return false end
  return c.chatkeep[channel] == true
end
function ns.SetChatKeep(channel, on)
  local c = ChatDB()
  if c then
    c.chatkeep[channel] = on and true or false
    if channel == "guild" then c.guildKeepChosen = true end
    if on and (channel == "guild" or channel == "officer") and ns.PullGuildHistory then ns.PullGuildHistory() end
  end
end
local function Plain(v)
  if v == nil or (issecretvalue and issecretvalue(v)) then return nil end
  if type(v) ~= "string" then return nil end
  return v
end
-- protected server text and this session's copy of it (see MergeHistory)
local function Protected(msg) return type(msg) == "string" and msg:find("|K", 1, true) ~= nil end
ns.ChatProtected = Protected
local session = { guild = {}, officer = {} }
ns.chatSessionHistory = session
-- The same person: "Luna Graceclaw", "Luna Graceclaw-Forever" and "Luna"
-- (the server sometimes gives only the first name).
local function SameWho(a, b)
  a = ns.Short and ns.Short(a or "") or (a or "")
  b = ns.Short and ns.Short(b or "") or (b or "")
  if a == "" or b == "" then return false end
  return a == b or a == b:match("^(%S+)") or b == a:match("^(%S+)")
end
ns.ChatSameWho = SameWho
local function SameAuthorTime(x, e, secs)
  return SameWho(x.who, e.who) and math.abs((x.t or 0) - (e.t or 0)) <= (secs or 3) and not x.sys
end
function ns.LogChat(channel, who, msg, out, sys)
  if not ns.ChatKeep(channel) then return end
  who = Plain(who)
  if not who or who == "" then return end
  local text = Plain(msg) or "(the game hid this message)"
  local log = LogTable(ChatDB(), channel)
  -- The server copy of a guild message can arrive before the live one: if
  -- so, this live line is that message, not a new one.
  local fromServer
  if (channel == "guild" or channel == "officer") and not sys and session[channel] then
    for id, e in pairs(session[channel]) do
      if SameAuthorTime(e, { who = who, t = time() }, 3) then
        session[channel][id] = nil
        if type(id) == "number" then fromServer = id end
        break
      end
    end
  end
  -- The game sometimes also hands over a hidden copy of a live guild line
  -- ("|Kw123|k"). It can't be kept, so it's shown this session only, and
  -- skipped when the readable line is already here.
  if (channel == "guild" or channel == "officer") and not sys and Protected(text) then
    local log = LogTable(ChatDB(), channel)
    for i = #log, math.max(1, #log - 20), -1 do
      local x = log[i]
      if not Protected(x.msg) and SameAuthorTime(x, { who = who, t = time() }, 3) then return end
    end
    local id = fromServer or ("l" .. tostring(GetTime and GetTime() or time()))
    session[channel][id] = { t = time(), seq = NextSeq(), id = id, who = who, msg = text, out = out and true or nil }
    if ns.MessengerChanged then ns.MessengerChanged(channel, who, not out) end
    return
  end
  if (channel == "guild" or channel == "officer") and not sys then
    local short = ns.Short and ns.Short(who) or who
    for i = #log, math.max(1, #log - 40), -1 do
      local x = log[i]
      if time() - (x.t or 0) > 180 then break end
      if x.id and not x.live and x.msg == text and (ns.Short and ns.Short(x.who or "") or x.who) == short then
        x.live = true
        return
      end
    end
  end
  -- sys: "on" / "off" for a guildmate coming online or going offline, "fail"
  -- for a whisper of yours that didn't arrive; these never count as unread
  log[#log + 1] = { t = time(), seq = NextSeq(), who = who, msg = text, out = (out or sys) and true or nil, sys = sys,
    me = channel == "whisper" and ns.me or nil, id = fromServer, live = fromServer and true or nil }
  local cutoff = time() - CHAT_MAX_AGE
  local drop = 0
  while drop < #log and (#log - drop > CHAT_KEEP or (log[drop + 1].t or 0) < cutoff) do drop = drop + 1 end
  if drop > 0 then
    for i = 1, #log - drop do log[i] = log[i + drop] end
    for i = #log, #log - drop + 1, -1 do log[i] = nil end
  end
  if ns.MessengerChanged then ns.MessengerChanged(channel, who, not out) end
  local UI = ns.UI
  if UI and UI:IsShown() then
    if UI.view == "chat" then ns.Changed() end
    local d = UI.details
    if d and d:IsShown() and d.kind == "chatwith" and (d.key == channel or d.key == "w:" .. who) then
      ns.Debounce("chatThread", 0.2, function() if d.kind == "chatwith" then UI:FillDetails() end end)
    end
  end
end
function ns.ChatLog(channel)
  local c = ChatDB()
  return c and LogTable(c, channel) or {}
end
-- Never save hidden server text: it turns into "Unknown" after a reload.
ns.On("PLAYER_LOGOUT", function()
  local c = ChatDB()
  for _, g in pairs(c and c.guilds or {}) do
    for _, log in pairs(g) do
      if type(log) == "table" then
        for i = #log, 1, -1 do if Protected(log[i].msg) then table.remove(log, i) end end
      end
    end
  end
end)
ns.On("CHAT_MSG_WHISPER", function(msg, sender) ns.LogChat("whisper", sender, msg, false); if ns.ChatIncoming then ns.ChatIncoming("whisper", sender, msg) end end)
-- A whisper that never arrived: the game prints "No player named 'X' is
-- currently playing." and sends no confirmation, so the conversation would
-- show nothing. Keep what was typed and show it as not delivered.
local pendingWhisper = {}
local function WhisperKey(n)
  return type(n) == "string" and (n:gsub("%-.*$", "")):lower() or ""
end
local function NoteWhisper(text, chatType, _, target)
  if chatType ~= "WHISPER" or type(text) ~= "string" or type(target) ~= "string" then return end
  if issecretvalue and (issecretvalue(text) or issecretvalue(target)) then return end
  pendingWhisper[WhisperKey(target)] = { at = GetTime(), text = text, target = target }
end
if hooksecurefunc then
  if type(SendChatMessage) == "function" then hooksecurefunc("SendChatMessage", NoteWhisper) end
  if C_ChatInfo and type(C_ChatInfo.SendChatMessage) == "function" then hooksecurefunc(C_ChatInfo, "SendChatMessage", NoteWhisper) end
end
-- the name a conversation with them is already saved under (with or without realm)
local function ThreadWho(name)
  local key = WhisperKey(name)
  local log = ns.ChatLog("whisper")
  for i = #log, math.max(1, #log - 300), -1 do
    if WhisperKey(log[i].who) == key then return log[i].who end
  end
  return name
end
ns.On("CHAT_MSG_SYSTEM", function(msg)
  local name = ns.WhisperNotFoundName and ns.WhisperNotFoundName(msg)
  if not name then return end
  local key = WhisperKey(name)
  local p = pendingWhisper[key]
  pendingWhisper[key] = nil
  if not p or GetTime() - p.at > 15 then return end
  ns.LogChat("whisper", ThreadWho(p.target), p.text, true, "fail")
end)
ns.On("CHAT_MSG_WHISPER_INFORM", function(msg, target)
  pendingWhisper[WhisperKey(target)] = nil
  ns.LogChat("whisper", target, msg, true)
end)
local function Mine(sender)
  sender = Plain(sender)
  return sender ~= nil and ns.Short and ns.Short(sender) == ns.me
end
local function Group(channel)
  return function(msg, sender)
    local mine = Mine(sender)
    ns.LogChat(channel, sender, msg, mine)
    if not mine and ns.ChatIncoming then ns.ChatIncoming(channel, sender, msg) end
  end
end
ns.On("CHAT_MSG_GUILD", Group("guild"))
-- Messages from the guild's linked Discord channel come in as community-channel
-- chat on the guild's club. Readable ones are saved like guild chat and marked
-- "Discord"; protected ones are shown for this session only.
ns.On("CHAT_MSG_COMMUNITIES_CHANNEL", function(msg, sender, _, channelName, _, _, _, _, channelBase, _, lineID)
  if not ns.ChatKeep("guild") or not (C_Club and C_Club.GetGuildClubId) then return end
  local ok, gid = pcall(C_Club.GetGuildClubId)
  if not ok or not gid then return end
  local tag = Plain(channelName) or Plain(channelBase) or ""
  local club = tonumber(tag:match("Community:(%d+)") or "")
  if club ~= gid then return end
  local who = Plain(sender)
  local text = Plain(msg)
  if not who or who == "" then who = "Discord" end
  if text and not Protected(text) then
    ns.LogChat("guild", who, text, false)
    local log = LogTable(ChatDB(), "guild")
    if log[#log] and log[#log].msg == text then log[#log].discord = true end
    if ns.ChatIncoming then ns.ChatIncoming("guild", who, text) end
  elseif msg ~= nil then
    local id = "d" .. tostring(lineID or GetTime())
    session.guild[id] = { t = time(), id = id, who = who, msg = msg, discord = true }
    if ns.MessengerChanged then ns.MessengerChanged("guild", nil, false) end
  end
end)
ns.On("CHAT_MSG_OFFICER", Group("officer"))
for _, ev in ipairs({ "CHAT_MSG_PARTY", "CHAT_MSG_PARTY_LEADER" }) do ns.On(ev, Group("party")) end
ns.On("CHAT_MSG_SAY", function(msg, sender) if ns.ChatKeep("say") then Group("say")(msg, sender) end end)
ns.On("CHAT_MSG_YELL", function(msg, sender) if ns.ChatKeep("yell") then Group("yell")(msg, sender) end end)
for _, ev in ipairs({ "CHAT_MSG_INSTANCE_CHAT", "CHAT_MSG_INSTANCE_CHAT_LEADER" }) do
  ns.On(ev, function(msg, sender) if ns.ChatKeep("instance") then Group("instance")(msg, sender) end end)
end
local PUBLIC_BASES = {
  general = "general",
  trade = "trade",
  lookingforgroup = "lfg",
  localdefense = "defense",
  worlddefense = "worlddefense",
}
ns.On("CHAT_MSG_CHANNEL", function(msg, sender, _, channelName, _, _, _, _, channelBaseName)
  local base = Plain(channelBaseName) or Plain(channelName) or ""
  base = base:gsub("^%d+%.%s*", ""):gsub("%s*%-.*$", ""):lower()
  local ch = PUBLIC_BASES[base]
  if not ch or not ns.ChatKeep(ch) then return end
  Group(ch)(msg, sender)
end)
-- Guild chat history from the game's server. The Guild & Communities window
-- keeps guild (and officer) chat from before you logged in; EPU reads the same
-- history so its Guild chat has it too. Lines it already has are skipped.
local function Readable(v)
  if v == nil or (issecretvalue and issecretvalue(v)) then return nil end
  return v
end
-- Live chat gives names with the realm ("Name-Realm"), the server history
-- without, so compare short names.
local function SameLine(x, e)
  -- two server copies 2 seconds or more apart are a real repeat
  if type(x.id) == "number" and type(e.id) == "number" and math.abs(x.id - e.id) >= 2000000 then return false end
  if ns.ChatDiscordTwin(x, e) or ns.ChatDiscordTwin(e, x) then return true end
  local a = ns.Short and ns.Short(x.who or "") or x.who
  local b = ns.Short and ns.Short(e.who or "") or e.who
  return a == b and x.msg == e.msg and (x.sys or false) == (e.sys or false) and math.abs((x.t or 0) - (e.t or 0)) <= 180
end
-- Remove repeats of the same line from the same person a moment apart.
local function DedupeLog(log)
  local out, removed = {}, 0
  for _, e in ipairs(log) do
    local dup = false
    for i = #out, math.max(1, #out - 60), -1 do
      if SameLine(out[i], e) then dup = true; break end
      if (e.t or 0) - (out[i].t or 0) > 180 then break end
    end
    if dup then removed = removed + 1 else out[#out + 1] = e end
  end
  if removed > 0 then
    for i = 1, #out do log[i] = out[i] end
    for i = #log, #out + 1, -1 do log[i] = nil end
  end
  return removed
end
ns.ChatDedupe = DedupeLog
-- Every guild message has its own server time stamp (to the microsecond),
-- kept as e.id. A line EPU saw live gets the id of the matching server
-- message, so the same line is never added twice and a real repeat ("nn",
-- "nn") stays as two lines.
-- The game hands addons the server's guild history as protected text
-- ("|Kw123|k"): it shows the real words on screen during this session but
-- can't be read or kept, and turns into "Unknown" after a reload. So those
-- lines are only shown, never saved: a line EPU also saw live is matched by
-- who said it and when (within 3 seconds); the rest stay in this session's
-- memory so you can still read what was said before you logged in.
local function MergeProtected(channel, e)
  local log = LogTable(ChatDB(), channel)
  for i = #log, math.max(1, #log - 200), -1 do
    local x = log[i]
    if (not x.id or x.id == e.id or (type(x.id) == "number" and type(e.id) == "number" and math.abs(x.id - e.id) < 3000000)) and not Protected(x.msg) and SameAuthorTime(x, e) then
      x.id = e.id; x.live = true
      session[channel][e.id] = nil
      return false
    end
  end
  if not session[channel][e.id] then session[channel][e.id] = e; return true end
  session[channel][e.id].msg = e.msg   -- a fresh token for the same message
  return false
end
local function MergeHistory(channel, entries)
  if #entries == 0 or not ns.ChatKeep(channel) then return 0 end
  local shown = 0
  local plain = {}
  for _, e in ipairs(entries) do
    if Protected(e.msg) then
      if MergeProtected(channel, e) then shown = shown + 1 end
    else
      plain[#plain + 1] = e
    end
  end
  entries = plain
  if #entries == 0 then return shown end
  local log = LogTable(ChatDB(), channel)
  local added = 0
  local ids = {}
  for _, x in ipairs(log) do if x.id then ids[x.id] = x end end
  for _, e in ipairs(entries) do
    local dup = e.id and ids[e.id] ~= nil
    if not dup then
      -- the same message under a slightly different server stamp
      for i = #log, math.max(1, #log - 400), -1 do
        local x = log[i]
        if x.id and SameLine(x, e) then dup = true; break end
      end
    end
    if not dup then
      -- the closest live line without an id that says the same thing
      local best, bestGap
      for i = #log, math.max(1, #log - 400), -1 do
        local x = log[i]
        if not x.id and SameLine(x, e) then
          local gap = math.abs((x.t or 0) - e.t)
          if not best or gap < bestGap then best, bestGap = x, gap end
        end
      end
      if best then
        best.id = e.id; best.t = e.t; best.live = true   -- the server's time is the exact one
        if e.id then ids[e.id] = best end
        dup = true
      end
    end
    if not dup and time() - e.t < CHAT_MAX_AGE then
      log[#log + 1] = e; added = added + 1
      if e.id then ids[e.id] = e end
    end
  end
  if added > 0 then
    StableSortByTime(log)
    while #log > CHAT_KEEP do table.remove(log, 1) end
    -- history from before now isn't "new": don't let it flood the unread counts
    local c = ChatDB()
    c.chatSeen = c.chatSeen or {}
    local newest = 0
    for _, e in ipairs(entries) do newest = math.max(newest, e.t) end
    if (c.chatSeen[channel] or 0) == 0 then c.chatSeen[channel] = newest end
  end
  return added + shown
end
function ns.PullGuildHistory()
  local c = ChatDB()
  local cleaned = false
  if c and not c.dedupedV3 then
    cleaned = true
    c.dedupedV1, c.dedupedV2, c.dedupedV3 = true, true, true
    -- clean up after the first versions: drop "Unknown" placeholders and lines
    -- that were saved twice (once live, once from the server)
    for _, g in pairs(c.guilds or {}) do
      for _, log in pairs(g) do
        if type(log) == "table" then
          for i = #log, 1, -1 do
            if log[i].id and (log[i].msg == "Unknown" or log[i].msg == UNKNOWN) then table.remove(log, i) end
          end
          local keep = {}
          for _, e in ipairs(log) do
            local twin
            for j = #keep, math.max(1, #keep - 60), -1 do
              local x = keep[j]
              if (not x.id or not e.id) and (ns.Short and ns.Short(x.who or "") or x.who) == (ns.Short and ns.Short(e.who or "") or e.who)
                and x.msg == e.msg and (x.sys or false) == (e.sys or false) and math.abs((x.t or 0) - (e.t or 0)) <= 180 then twin = x; break end
            end
            if twin then
              if e.id and not twin.id then twin.id, twin.t = e.id, e.t end
            else
              keep[#keep + 1] = e
            end
          end
          for i = 1, #keep do log[i] = keep[i] end
          for i = #log, #keep + 1, -1 do log[i] = nil end
        end
      end
    end
  end
  if c then
    for _, g in pairs(c.guilds or {}) do
      for _, log in pairs(g) do
        if type(log) == "table" then
          for i = #log, 1, -1 do
            if log[i].msg == "Unknown" or log[i].msg == UNKNOWN or Protected(log[i].msg) then table.remove(log, i); cleaned = true end
          end
        end
      end
    end
  end
  if not (C_Club and C_Club.GetGuildClubId and C_Club.GetStreams and C_Club.GetMessageRanges and C_Club.GetMessagesInRange) then return 0 end
  local ok, clubId = pcall(C_Club.GetGuildClubId)
  if not ok or not clubId then return 0 end
  local okS, streams = pcall(C_Club.GetStreams, clubId)
  if not okS or type(streams) ~= "table" then return 0 end
  local total = 0
  for _, st in ipairs(streams) do
    local kind = Enum and Enum.ClubStreamType and ((st.streamType == Enum.ClubStreamType.Guild and "guild") or (st.streamType == Enum.ClubStreamType.Officer and "officer")) or nil
    if not kind and type(st.name) == "string" then kind = (st.name == (GUILD or "Guild") and "guild") or (st.name == (OFFICER or "Officer") and "officer") or nil end
    if kind and (kind ~= "officer" or CanOfficerChat()) and ns.ChatKeep(kind) then
      local entries = {}
      local okR, ranges = pcall(C_Club.GetMessageRanges, clubId, st.streamId)
      for _, r in ipairs(okR and type(ranges) == "table" and ranges or {}) do
        local okM, msgs = pcall(C_Club.GetMessagesInRange, clubId, st.streamId, r.oldestMessageId, r.newestMessageId)
        for _, m in ipairs(okM and type(msgs) == "table" and msgs or {}) do
          local author = m.author and Readable(m.author.name)
          local content = Readable(m.content)
          local epoch = m.messageId and Readable(m.messageId.epoch)
          -- a message the game hasn't finished loading reads "Unknown"; skip it,
          -- it's picked up properly on a later pass
          local placeholder = content == (UNKNOWN or "Unknown") or content == "Unknown" or author == (UNKNOWN or "Unknown")
            or author == (UNKNOWNOBJECT or "Unknown")
          if type(author) == "string" and type(content) == "string" and content ~= "" and not placeholder and type(epoch) == "number" and not m.destroyed then
            local short = ns.Short and ns.Short(author) or author
            entries[#entries + 1] = { t = math.floor(epoch / 1000000), id = epoch, who = short, msg = content, out = short == ns.me or nil }
          end
        end
      end
      total = total + MergeHistory(kind, entries)
      -- ask the server for a bit more history the first time
      if C_Club.RequestMoreMessagesBefore and not ns.chatHistoryAsked then
        pcall(C_Club.RequestMoreMessagesBefore, clubId, st.streamId, nil, 50)
      end
    end
  end
  ns.chatHistoryAsked = true
  if total > 0 or cleaned then
    if ns.MessengerChanged then ns.MessengerChanged("guild", nil, false) end
    if ns.UI and ns.UI:IsShown() and ns.UI.view == "chat" then ns.Changed() end
  end
  return total
end
ns.On("CLUB_MESSAGE_ADDED", function(clubId, streamId, messageId)
  if not (C_Club and C_Club.GetGuildClubId and C_Club.GetMessageInfo) then return end
  local ok, gid = pcall(C_Club.GetGuildClubId)
  if not ok or gid ~= clubId then return end
  ns.Debounce("guildHistory", 1, ns.PullGuildHistory)
end)
---------------------------------------------------------------------------
-- Guild chat shared between EPU users. The game won't let addons read the
-- older history, but everyone running EPU saves what they see live. When you
-- log in, EPU asks guildmates who use it for the guild chat you missed
-- (up to a day) and fills it in. Only guild chat; officer chat is never sent.
---------------------------------------------------------------------------
local SHARE_HOURS, SHARE_MAX = 24, 150
local shareAsked, shareAnswered = false, {}
local function ShareOn() local o = ns.ChatOptions and ns.ChatOptions() or {}; return o.shareGuild ~= false and ns.ChatKeep("guild") end
function ns.AskGuildChat()
  if not ShareOn() or not IsInGuild or not IsInGuild() or not ns.SendEphemeral then return false end
  local log = ns.ChatLog("guild")
  local newest = 0
  for i = #log, 1, -1 do if not log[i].sys and not log[i].shared then newest = log[i].t or 0; break end end
  local since = math.max(newest, time() - SHARE_HOURS * 3600)
  -- chat is shared by your characters, so switching alts doesn't need to ask again
  local c = ChatDB()
  if c and c.sharedAskAt and time() - c.sharedAskAt < 900 and time() >= c.sharedAskAt then return false end
  if c then c.sharedAskAt = time() end
  shareAsked = true
  return ns.SendEphemeral("G", { since = since }, 30, nil, "guildchatask")
end
ns.comm.G = function(sender, d, channel)
  if channel ~= "GUILD" or type(d) ~= "table" or sender == ns.me or not ShareOn() or not ns.roster[sender] then return end
  local since = tonumber(d.since)
  if not since then return end
  since = math.max(since, time() - SHARE_HOURS * 3600)
  if shareAnswered[sender] and GetTime() - shareAnswered[sender] < 300 then return end
  local log = ns.ChatLog("guild")
  local out = {}
  for i = #log, 1, -1 do
    local e = log[i]
    if (e.t or 0) <= since then break end
    if not e.sys and type(e.msg) == "string" and not Protected(e.msg) and e.msg ~= "Unknown" then
      table.insert(out, 1, { t = e.t, w = ns.Short and ns.Short(e.who) or e.who, m = e.msg:sub(1, 255) })
      if #out >= SHARE_MAX then break end
    end
  end
  if #out == 0 then return end
  shareAnswered[sender] = GetTime()
  -- a short random wait so not everyone answers at once
  C_Timer.After(1 + math.random() * 4, function()
    if ns.roster[sender] and ns.roster[sender].online then ns.Send("J", { lines = out }, "WHISPER", sender) end
  end)
end
function ns.MergeSharedGuildChat(from, lines)
  if not ShareOn() or type(lines) ~= "table" then return 0 end
  local log = ns.ChatLog("guild")
  local added, newest = 0, 0
  local cutoff = time() - SHARE_HOURS * 3600
  local before = #log   -- compare only with what we had, so real repeats in the batch stay
  for i, l in ipairs(lines) do
    if i > SHARE_MAX then break end
    local t, w, m = tonumber(l.t), l.w, l.m
    if t and type(w) == "string" and #w <= 48 and type(m) == "string" and #m <= 255 and m ~= "" and not Protected(m)
      and t >= cutoff and t <= time() + 60 then
      local e = { t = t, who = w, msg = m, shared = from }
      local dup = false
      for j = before, math.max(1, before - 400), -1 do
        local x = log[j]
        if ns.ChatSameText(x.msg, m) and SameWho(x.who, w) and math.abs((x.t or 0) - t) <= 180 then dup = true; break end
      end
      if not dup then log[#log + 1] = e; added = added + 1; newest = math.max(newest, t) end
    end
  end
  if added > 0 then
    StableSortByTime(log)
    while #log > CHAT_KEEP do table.remove(log, 1) end
    -- what you missed isn't "new"
    local c = ChatDB()
    c.chatSeen = c.chatSeen or {}
    if (c.chatSeen.guild or 0) < newest then c.chatSeen.guild = newest end
    if ns.MessengerChanged then ns.MessengerChanged("guild", nil, false) end
    if ns.UI and ns.UI:IsShown() and ns.UI.view == "chat" then ns.Changed() end
  end
  return added
end
ns.comm.J = function(sender, d, channel)
  if channel ~= "WHISPER" or type(d) ~= "table" or not shareAsked then return end
  ns.MergeSharedGuildChat(sender, d.lines)
end
ns.On("PLAYER_LOGIN", function()
  if C_Timer then C_Timer.After(20, function() ns.AskGuildChat() end) end
end)

-- Guild chat from the guild's linked Discord channel. The EPU Discord bot
-- writes the last day of it into its inbox (ns.InboxChat); at login
-- EPU adds the lines it missed while you were offline. Discord shows the
-- person, not the character, so a line names their main (or their Discord
-- name) and lists their linked characters in `chars` for matching.
function ns.ChatDiscordTwin(d, o)
  if type(d) ~= "table" or type(o) ~= "table" or not d.fromDiscord or o.fromDiscord or o.sys then return false end
  local gap = math.abs((d.t or 0) - (o.t or 0))
  local s = ns.Short and ns.Short(o.who or "") or o.who
  local same = SameWho(o.who, d.who)
  for _, ch in ipairs(d.chars or {}) do if ch == s then same = true end end
  if Protected(o.msg) then return gap <= 10 and same end
  -- unlinked people can only be matched by what they said and when
  return ns.ChatSameText(o.msg, d.msg) and gap <= 120 and (same or o.discord or not d.chars)
end
local function DiscordGuildOk(g)
  local key = ns.GuildKey and ns.GuildKey()
  return type(g) == "string" and key ~= nil and (key == g or key:sub(1, #g + 3) == g .. " - ")
end
function ns.MergeDiscordChat(list)
  list = list or (ns.InboxChat and ns.InboxChat()) or EPUGuildDiscordChat
  if type(list) ~= "table" or not ns.ChatKeep("guild") then return 0 end
  local c = ChatDB()
  if not c then return 0 end
  c.discordSeen = c.discordSeen or {}
  local seen, now = c.discordSeen, time()
  for id, t in pairs(seen) do if type(t) ~= "number" or now - t > 3 * 86400 then seen[id] = nil end end
  local log = LogTable(c, "guild")
  local before = #log   -- compare only with what we had, so real repeats in the list stay
  local claimed, added, newest = {}, 0, 0
  for i, d in ipairs(list) do
    if i > 400 then break end
    local t = type(d) == "table" and tonumber(d.t)
    if t and type(d.id) == "string" and #d.id <= 32 and not seen[d.id] and type(d.who) == "string" and d.who ~= "" and #d.who <= 48
      and type(d.msg) == "string" and d.msg ~= "" and #d.msg <= 255 and not Protected(d.msg)
      and t > now - 86400 and t <= now + 120 and DiscordGuildOk(d.guild) then
      seen[d.id] = t
      local chars = {}
      if type(d.chars) == "table" then
        for _, ch in ipairs(d.chars) do
          if type(ch) == "string" and ch ~= "" and #ch <= 48 and #chars < 12 then chars[#chars + 1] = ns.Short and ns.Short(ch) or ch end
        end
      end
      local e = { t = t, who = d.who, msg = d.msg, fromDiscord = true, discord = d.game ~= true or nil, chars = #chars > 0 and chars or nil }
      local dup = false
      for j = before, math.max(1, before - 400), -1 do
        local x = log[j]
        if not claimed[x] and ns.ChatDiscordTwin(e, x) then claimed[x] = true; dup = true; break end
      end
      if not dup then log[#log + 1] = e; added = added + 1; newest = math.max(newest, t) end
    end
  end
  if added > 0 then
    StableSortByTime(log)
    while #log > CHAT_KEEP do table.remove(log, 1) end
    -- what you missed isn't "new"
    c.chatSeen = c.chatSeen or {}
    if (c.chatSeen.guild or 0) < newest then c.chatSeen.guild = newest end
    if ns.MessengerChanged then ns.MessengerChanged("guild", nil, false) end
    if ns.UI and ns.UI:IsShown() and ns.UI.view == "chat" then ns.Changed() end
  end
  return added
end
ns.On("PLAYER_LOGIN", function()
  if not C_Timer then return end
  -- the guild name can take a few seconds to arrive
  C_Timer.After(6, function() pcall(ns.MergeDiscordChat) end)
  C_Timer.After(30, function() pcall(ns.MergeDiscordChat) end)
end)

-- /epu chatdebug: the last guild lines as EPU saved them, next to what the
-- game's server history says, to track down doubled lines.
function ns.ChatDebug()
  local out = { "EPU guild chat, newest last:" }
  local log = ns.ChatLog("guild")
  for i = math.max(1, #log - 14), #log do
    local e = log[i]
    out[#out + 1] = string.format("%s id=%s live=%s who=%q msg=%q", date("%H:%M:%S", e.t or 0), tostring(e.id), tostring(e.live), tostring(e.who), tostring(e.msg))
  end
  out[#out + 1] = ""
  out[#out + 1] = "Server history, newest last:"
  if C_Club and C_Club.GetGuildClubId then
    local ok, clubId = pcall(C_Club.GetGuildClubId)
    local okS, streams = pcall(C_Club.GetStreams, clubId)
    for _, st in ipairs(okS and streams or {}) do
      out[#out + 1] = "stream " .. tostring(st.streamId) .. " type=" .. tostring(st.streamType) .. " name=" .. tostring(st.name)
      local okR, ranges = pcall(C_Club.GetMessageRanges, clubId, st.streamId)
      for _, r in ipairs(okR and ranges or {}) do
        local okM, msgs = pcall(C_Club.GetMessagesInRange, clubId, st.streamId, r.oldestMessageId, r.newestMessageId)
        msgs = okM and msgs or {}
        for i = math.max(1, #msgs - 9), #msgs do
          local m = msgs[i]
          local epoch = m.messageId and m.messageId.epoch
          out[#out + 1] = string.format("  %s epoch=%s pos=%s who=%q msg=%q", epoch and date("%H:%M:%S", math.floor(epoch / 1000000)) or "?",
            tostring(epoch), tostring(m.messageId and m.messageId.position), tostring(m.author and m.author.name), tostring(m.content))
        end
      end
    end
  else
    out[#out + 1] = "(no server history on this client)"
  end
  out[#out + 1] = "PC clock: " .. date("%H:%M:%S") .. " time()=" .. time()
  out[#out + 1] = "UNKNOWN=" .. string.format("%q", tostring(UNKNOWN)) .. " secret=" .. tostring(issecretvalue ~= nil)
  for i = math.max(1, #log - 14), #log do
    local m = log[i].msg
    if type(m) == "string" and m:lower():find("unknown") then
      local b = {}
      for k = 1, math.min(#m, 24) do b[#b + 1] = m:byte(k) end
      out[#out + 1] = "odd line " .. i .. " len=" .. #m .. " bytes=" .. table.concat(b, ",") .. " id=" .. tostring(log[i].id)
    end
  end
  local text = table.concat(out, "\n")
  for line in text:gmatch("[^\n]+") do if DEFAULT_CHAT_FRAME then DEFAULT_CHAT_FRAME:AddMessage("|cff4fc3f7EPU debug|r " .. (line:gsub("|", "||"))) end end
  ns.ShowCopy(text, "Chat debug")
end
-- The protected copies only stay readable for a few minutes, so while guild
-- or officer chat is on screen, fetch fresh ones every minute.
local function GuildChatOnScreen()
  for _, w in pairs(ns.ChatWindows or {}) do
    local k = w:IsShown() and w.Key and w:Key()
    if k == "guild" or k == "officer" then return true end
  end
  local d = ns.UI and ns.UI.details
  return d and d:IsShown() and d.kind == "chatwith" and (d.key == "guild" or d.key == "officer") or false
end
local function RefreshTicker()
  if C_Timer and C_Timer.After then
    C_Timer.After(60, function()
      if next(session.guild) or next(session.officer) then
        if GuildChatOnScreen() then ns.PullGuildHistory(); ns.MessengerChanged("guild", nil, false)
          local d = ns.UI and ns.UI.details
          if d and d:IsShown() and d.kind == "chatwith" then ns.UI:FillDetails() end
        end
      end
      RefreshTicker()
    end)
  end
end
ns.On("PLAYER_LOGIN", RefreshTicker)
ns.On("CLUB_MESSAGE_HISTORY_RECEIVED", function() ns.Debounce("guildHistory", 1, ns.PullGuildHistory) end)
ns.On("PLAYER_LOGIN", function() if C_Timer then C_Timer.After(8, ns.PullGuildHistory) end end)
ns.On("PLAYER_GUILD_UPDATE", function() ns.Debounce("guildHistory", 5, ns.PullGuildHistory) end)

-- Guildmates coming online and going offline, shown in Guild chat. The game
-- announces both as system messages; only guild members are kept.
local function SystemPattern(fmt)
  if type(fmt) ~= "string" then return nil end
  fmt = fmt:gsub("([%(%)%.%%%+%-%*%?%[%]%^%$])", "%%%1"):gsub("%%%%s", "(.-)"):gsub("%%%%d", "%%d+")
  return "^" .. fmt .. "$"
end
ns.On("CHAT_MSG_SYSTEM", function(msg)
  msg = Plain(msg)
  if not msg or not ns.ChatKeep("guild") or (ns.ChatOptions and ns.ChatOptions().presence == false) then return end
  local on = SystemPattern(ERR_FRIEND_ONLINE_SS or "|Hplayer:%s|h[%s]|h has come online.")
  local off = SystemPattern(ERR_FRIEND_OFFLINE_S or "%s has gone offline.")
  local name, state = on and msg:match(on), "on"
  if not name and off then name = msg:match(off); state = "off" end
  if not name then return end
  local short = ns.Short and ns.Short(name) or name
  if not ns.roster[short] or short == ns.me then return end
  ns.LogChat("guild", short, state == "on" and "came online" or "went offline", true, state)
end)
for _, ev in ipairs({ "CHAT_MSG_RAID", "CHAT_MSG_RAID_LEADER", "CHAT_MSG_RAID_WARNING" }) do ns.On(ev, Group("raid")) end

local function Hex(info)
  local t = ChatTypeInfo and ChatTypeInfo[info]
  if not t then return "|cffffffff" end
  return string.format("|cff%02x%02x%02x", (t.r or 1) * 255, (t.g or 1) * 255, (t.b or 1) * 255)
end
-- Colors follow the game's own chat colors (Chat settings in the game), unless
-- you pick your own for a chat in EPU's Chat settings. Sent whispers use the
-- game's "whisper sent" color.
local FALLBACK = { whisper = { 1, 0.5, 1 }, whisperOut = { 1, 0.5, 1 }, guild = { 0.25, 1, 0.25 },
  officer = { 0.25, 0.75, 0.25 }, party = { 0.67, 0.67, 1 }, raid = { 1, 0.5, 0 } }
local function ColorKey(channel, out) return (channel == "whisper" and out) and "whisperOut" or channel end
local MENTION_DEFAULT = { 1, 0.82, 0 }   -- gold: stands out from guild, party, raid and officer colors
function ns.ChatColorRGB(channel, out, who)
  local key = ColorKey(channel, out)
  local colors = (ChatDB() or {}).chatColors
  if channel == "mention" then
    local m = colors and colors.mention
    if type(m) == "table" and type(m[1]) == "number" then return m[1], m[2], m[3], true end
    return MENTION_DEFAULT[1], MENTION_DEFAULT[2], MENTION_DEFAULT[3], false
  end
  -- a color picked for one person wins for their whispers to you
  local person = colors and channel == "whisper" and not out and who and colors["w:" .. who]
  if type(person) == "table" and type(person[1]) == "number" then return person[1], person[2], person[3], true end
  local c = colors and colors[key]
  if type(c) == "table" and type(c[1]) == "number" then return c[1], c[2], c[3], true end
  local info = key == "whisperOut" and "WHISPER_INFORM" or CHANNELS[channel].info
  local t = ChatTypeInfo and ChatTypeInfo[info]
  if t and t.r then return t.r, t.g, t.b, false end
  local f = FALLBACK[key] or { 1, 1, 1 }
  return f[1], f[2], f[3], false
end
local function ChatColor(channel, out, who)
  local r, g, b = ns.ChatColorRGB(channel, out, who)
  return string.format("|cff%02x%02x%02x", math.floor(r * 255 + 0.5), math.floor(g * 255 + 0.5), math.floor(b * 255 + 0.5))
end
ns.ChatColor = ChatColor
local function PlayerLink(who)
  return "|Hplayer:" .. who .. "|h[" .. (ns.Short and ns.Short(who) or who) .. "]|h"
end
local function FormatLine(channel, e)
  local stamp = date("%H:%M", e.t)
  local color = ChatColor(channel, e.out, e.who)
  local body
  if channel == "whisper" then
    if e.sys == "fail" then body = "Not delivered to " .. PlayerLink(e.who) .. " (not online): " .. e.msg
    else body = e.out and ("To " .. PlayerLink(e.who) .. ": " .. e.msg) or (PlayerLink(e.who) .. " whispers: " .. e.msg) end
  else
    body = "[" .. (CHANNELS[channel].short or channel) .. "] " .. PlayerLink(e.who) .. (e.sys and " " or ": ") .. e.msg
  end
  return color .. "[" .. stamp .. "] " .. body .. "|r"
end
ns.FormatChatLine = FormatLine
local function FramesFor(group)
  local out = {}
  for i = 1, (NUM_CHAT_WINDOWS or 1) do
    local f = _G["ChatFrame" .. i]
    if f and f.AddMessage and ChatFrame_ContainsMessageGroup and ChatFrame_ContainsMessageGroup(f, group) then out[#out + 1] = f end
  end
  if #out == 0 and DEFAULT_CHAT_FRAME then out[1] = DEFAULT_CHAT_FRAME end
  return out
end
-- After a reload (or a fresh login) put the last hour back into the chat
-- windows that show that kind of chat, greyed so it reads as history.
function ns.ReplayChat()
  local c = ChatDB()
  if not c or c.chatkeep.replay == false then return 0 end
  local since, shown = time() - REPLAY_WINDOW, 0
  for _, channel in ipairs(CHANNEL_ORDER) do
    if ns.ChatKeep(channel) then
      local log, lines = LogTable(c, channel), {}
      for i = #log, 1, -1 do
        local e = log[i]
        if (e.t or 0) < since or #lines >= REPLAY_LINES then break end
        table.insert(lines, 1, e)
      end
      if #lines > 0 then
        for _, f in ipairs(FramesFor(CHANNELS[channel].group)) do
          f:AddMessage("|cff888888EPU: " .. CHANNELS[channel].label:lower() .. " from before the reload (/epu chat for more)|r")
          for _, e in ipairs(lines) do f:AddMessage(FormatLine(channel, e)) end
        end
        shown = shown + #lines
      end
    end
  end
  return shown
end
ns.On("PLAYER_ENTERING_WORLD", function(initial, reloading)
  if not (initial or reloading) or ns.chatReplayed then return end
  ns.chatReplayed = true
  if C_Timer and C_Timer.After then C_Timer.After(2, ns.ReplayChat) else ns.ReplayChat() end
end)

function ns.ShowChatHistory(channel)
  local UI = ns.UI
  UI:Show()
  UI:CloseDetails()
  if channel == "guild" or channel == "officer" then UI:SetView("chat"); return UI:OpenDetails("chatwith", channel) end
  local v = ns.ChatView
  if v and v.onSelect then v.onSelect() else UI:SetView("chat") end
end
ns.CHAT_CHANNELS, ns.CHAT_ORDER = CHANNELS, CHANNEL_ORDER
ns.ChatDB = ChatDB
-- Unread is kept per conversation: "w:<name>", "guild" or "officer".
local function SeenAt(key)
  local c = ChatDB()
  if not c then return 0 end
  c.chatSeen = c.chatSeen or {}
  return c.chatSeen[key] or c.chatSeenAt or 0
end
function ns.ChatUnreadFor(key)
  local c = ChatDB()
  if not c then return 0 end
  local channel = key:sub(1, 2) == "w:" and "whisper" or key
  if channel ~= "whisper" and not ns.ChatKeep(channel) then return 0 end
  local who = channel == "whisper" and key:sub(3) or nil
  local seen, n = SeenAt(key), 0
  local log = LogTable(c, channel)
  for i = #log, 1, -1 do
    local e = log[i]
    if (e.t or 0) <= seen then break end
    if not e.out and (not who or e.who == who) then n = n + 1 end
  end
  return n
end
-- all unread whispers, across people
function ns.ChatUnread()
  local n = 0
  for _, conv in ipairs(ns.ChatConversations()) do n = n + conv.unread end
  return n
end
-- unread guild (and, for officers who keep it, officer) messages
function ns.ChatUnreadGuild()
  return ns.ChatUnreadFor("guild") + (CanOfficerChat() and ns.ChatUnreadFor("officer") or 0)
end
function ns.MarkChatSeen(key)
  local c = ChatDB()
  if not c or not key then return end
  c.chatSeen = c.chatSeen or {}
  c.chatSeen[key] = time()
end
-- One row per person you whispered with, newest conversation first.
function ns.ChatConversations()
  local log, seen, out = ns.ChatLog("whisper"), {}, {}
  for i = #log, 1, -1 do
    local e = log[i]
    local c = seen[e.who]
    if not c then
      c = { who = e.who, last = e, n = 0, unread = 0, since = SeenAt("w:" .. e.who) }
      seen[e.who] = c; out[#out + 1] = c
    end
    c.n = c.n + 1
    if not e.out and (e.t or 0) > c.since then c.unread = c.unread + 1 end
  end
  local chatOpts = ChatDB() and ChatDB().chatOpts
  if chatOpts and chatOpts.convOldestFirst then
    for i = 1, math.floor(#out / 2) do
      out[i], out[#out - i + 1] = out[#out - i + 1], out[i]
    end
  end
  return out
end
local function Ago(t)
  local d = time() - (t or 0)
  if d < 60 then return "just now" end
  if d < 3600 then return math.floor(d / 60) .. "m ago" end
  if d < 86400 then return math.floor(d / 3600) .. "h ago" end
  return math.floor(d / 86400) .. "d ago"
end
ns.ChatAgo = Ago
-- One conversation in the side panel: the thread, newest at the bottom, and a
-- reply box. key is "w:<name>" for whispers, or "guild" / "officer".
local function ResolvePublicChannelID(baseName)
  if not baseName then return nil end
  if GetChannelList then
    local list = { GetChannelList() }
    for i = 1, #list, 3 do
      local id, name = list[i], list[i + 1]
      if type(name) == "string" and name:lower():find(baseName:lower(), 1, true) then
        return id
      end
    end
  end
  if GetChannelName then
    local id = GetChannelName(baseName)
    if type(id) == "number" and id > 0 then return id end
  end
  return nil
end

local function Send(key, text)
  if type(text) ~= "string" or text:gsub("%s", "") == "" or not SendChatMessage then return false end
  -- A slash command (/inv, /dance, /epu) goes to WoW's own chat box instead
  -- of being posted as text; pressing Enter there runs it as usual.
  if text:match("^%s*/") then
    if ChatFrame_OpenChat then ChatFrame_OpenChat((text:gsub("^%s+", ""))) end
    return true
  end
  text = text:sub(1, 255)
  if CHANNELS[key] and CHANNELS[key].channelBase then
    local cid = ResolvePublicChannelID(CHANNELS[key].channelBase)
    if not cid then
      ns.Print("You are not currently in " .. CHANNELS[key].label .. ".")
      return false
    end
    SendChatMessage(text, "CHANNEL", nil, cid)
  elseif CHANNELS[key] and CHANNELS[key].send then
    SendChatMessage(text, CHANNELS[key].send)
  else
    SendChatMessage(text, "WHISPER", nil, key:sub(3))
  end
  return true
end
local function ThreadKey(key)
  if not (CHANNELS[key] and key ~= "whisper") and key:sub(1, 2) ~= "w:" and key:sub(1, 7) ~= "custom:" then key = "w:" .. key end
  return key
end
-- Lines of a conversation, newest first.
local function ThreadLines(key, max)
  local channel = key:sub(1, 2) == "w:" and "whisper" or key
  local who = channel == "whisper" and key:sub(3) or nil
  local log, lines = ns.ChatLog(channel), {}
  local group = channel == "guild" or channel == "officer"
  if group and session[channel] and next(session[channel]) then
    local merged = {}
    for _, e in ipairs(log) do merged[#merged + 1] = e end
    for _, e in pairs(session[channel]) do merged[#merged + 1] = e end
    StableSortByTime(merged)
    log = merged
  end
  local function Twin(a, b)
    if ns.ChatDiscordTwin(a, b) or ns.ChatDiscordTwin(b, a) then return true end
    -- a hidden server copy next to the readable line: same person, same moment
    if Protected(a.msg) ~= Protected(b.msg) and not a.sys and not b.sys and SameAuthorTime(a, b, 3) then return true end
    -- the same message seen twice (live and from the server); two server
    -- copies with different time stamps are a real repeat
    if type(a.id) == "number" and type(b.id) == "number" and math.abs(a.id - b.id) >= 2000000 then return false end
    return (a.sys or false) == (b.sys or false) and ns.ChatSameText(a.msg, b.msg) and math.abs((a.t or 0) - (b.t or 0)) <= 180
      and SameWho(a.who, b.who)
  end
  for i = #log, 1, -1 do
    local e = log[i]
    local skip = false
    if group then
      for j = #lines, math.max(1, #lines - 30), -1 do
        if Twin(lines[j], e) then
          -- keep the readable copy over a hidden one
          if Protected(lines[j].msg) and not Protected(e.msg) then lines[j] = e end
          skip = true; break
        end
      end
      if e.msg == "Unknown" or e.msg == UNKNOWN then skip = true end
      if Protected(e.msg) and not session[channel][e.id or 0] then skip = true end   -- an old saved token
    end
    if not skip and (not who or e.who == who) then lines[#lines + 1] = e end
    if #lines >= (max or 60) then break end
  end
  local chatOpts = ChatDB() and ChatDB().chatOpts
  if chatOpts and chatOpts.oldestFirst then
    for i = 1, math.floor(#lines / 2) do
      lines[i], lines[#lines - i + 1] = lines[#lines - i + 1], lines[i]
    end
  end
  return lines, channel, who
end
local function LineText(channel, e)
  local speaker = e.out and "|cff9fb4c8You|r" or ("|cffffffff" .. (ns.Short and ns.Short(e.who) or e.who) .. "|r")
  local color = ChatColor(channel, e.out)
  return "|cff888888" .. date("%H:%M", e.t) .. "|r  " .. speaker .. "\n" .. color .. e.msg .. "|r"
end
-- Group a thread (newest first) for display: a gold day header, then the
-- speaker's name and time once, with their messages under it, the way chat
-- apps group consecutive messages.
-- Chat options, saved per character.
local function Opt()
  local c = ChatDB()
  if not c then return {} end
  c.chatOpts = c.chatOpts or {}
  local o = c.chatOpts
  if o.windows == nil then o.windows = "tabs" end      -- "tabs" or "separate"
  if o.pop == nil then o.pop = false end                -- open a window when a whisper arrives
  if o.combat == nil then o.combat = true end           -- tuck chat windows away in combat
  if o.fade == nil then o.fade = false end              -- fade when the mouse is elsewhere
  if o.mentions == nil then o.mentions = true end       -- alert when your name comes up
  if o.mentionColor == nil then o.mentionColor = true end  -- color messages that mention you
  if o.mentionGame == nil then o.mentionGame = true end    -- ...in the game's chat windows too
  if o.enterToAddon == nil then o.enterToAddon = false end -- pressing Enter opens EPU Messenger instead of default chat
  if o.boxBottom == nil then o.boxBottom = false end       -- pop-out messenger: typing box at the bottom instead of the top
  o.popTabs = o.popTabs or {}                           -- per-channel visibility in pop-out messenger (nil/true = show)
  o.customTabs = o.customTabs or {}                     -- user-created pop-out tabs: { { id="c1", label="Loot", sources={system=true,...} } }
  -- The Combat Log source is gone (it never had any lines); a tab that used it keeps its other sources.
  for _, ct in ipairs(o.customTabs) do if type(ct) == "table" and type(ct.sources) == "table" then ct.sources.combat = nil end end
  o.words = o.words or {}
  o.sounds = o.sounds or {}
  if o.sounds.mention == nil then o.sounds.mention = 3081 end
  if o.typing == nil then o.typing = true end
  if o.lineTimes == nil then o.lineTimes = true end     -- time on every message
  return o
end
ns.ChatOptions = Opt
-- Where the pop-out messenger's typing box goes (Chat settings > Typing box).
function ns.ChatBoxAtBottom() return Opt().boxBottom == true end
function ns.SetChatBoxAtBottom(on)
  Opt().boxBottom = on and true or false
  for _, w in pairs(ns.ChatWindows or {}) do
    if w and w.PlaceBox then w:PlaceBox() end
    if w and w.Update and w:IsShown() then w:Update() end
  end
end
-- Reading font for chat: which font, size and outline (Chat settings > Text).
ns.CHAT_FONTS = {
  { label = "EPU (Inter)", value = "epu" },
  { label = "EPU Bold (Inter SemiBold)", value = "epu_bold", path = "Interface\\AddOns\\EPUGuild\\Media\\Fonts\\Inter-SemiBold.ttf" },
  { label = "Game (Friz Quadrata)", value = "friz", path = "Fonts\\FRIZQT__.TTF" },
  { label = "Chat (Arial Narrow)", value = "arial", path = "Fonts\\ARIALN.TTF" },
  { label = "2002 (Clean Sans)", value = "2002", path = "Fonts\\2002.TTF" },
  { label = "2002 Bold", value = "2002b", path = "Fonts\\2002B.TTF" },
  { label = "Skurri", value = "skurri", path = "Fonts\\skurri.ttf" },
  { label = "Morpheus", value = "morpheus", path = "Fonts\\MORPHEUS.TTF" },
}
function ns.ChatFont()
  local o = Opt()
  local path
  for _, f in ipairs(ns.CHAT_FONTS) do if f.value == (o.font or "epu") then path = f.path end end
  if not path then path = ns.UIKit and ns.UIKit.FONT or STANDARD_TEXT_FONT end
  local size = math.max(9, math.min(22, tonumber(o.size) or 12))
  return path, size, o.outline and "OUTLINE" or ""
end
local function ApplyFont(fs, base)
  local path, size, flags = ns.ChatFont()
  size = size + (base or 0)
  if fs:SetFont(path, size, flags) == false then fs:SetFont(ns.UIKit and ns.UIKit.FallbackFont or STANDARD_TEXT_FONT, size, flags) end
end
ns.ApplyChatFont = ApplyFont
-- Strip colors, links and icons for copying.
local function PlainText(msg)
  msg = tostring(msg or "")
  msg = msg:gsub("|c%x%x%x%x%x%x%x%x", ""):gsub("|cn[^:|]*:", ""):gsub("|r", "")
  msg = msg:gsub("|H.-|h(.-)|h", "%1"):gsub("|T.-|t", ""):gsub("|K.-|k", "(the game doesn't let addons copy this line)"):gsub("||", "|")
  return msg
end
ns.ChatPlainText = PlainText
-- the same words, whatever the links, colors and spacing
function ns.ChatSameText(a, b)
  if a == b then return true end
  if type(a) ~= "string" or type(b) ~= "string" then return false end
  local function N(m) return (PlainText(m):gsub("%s+", " "):gsub("^ ", ""):gsub(" $", ""):lower()) end
  return N(a) == N(b)
end
-- Web addresses become clickable links (click to copy).
local function Linkify(msg, color)
  local function L(url) return "|cff66b8ff|Hepuurl:" .. url .. "|h" .. url .. "|h|r" .. (color or "") end
  msg = msg:gsub("(https?://[%w%-%._~:/%?#@!%$&%*%+,;=%%]+)", L)
  msg = msg:gsub("(%f[%w]www%.[%w%-%.]+%.[%a][%w%-%._~:/%?#@!%$&%*%+,;=%%]*)", function(url)
    return L(url)
  end)
  return msg
end
ns.ChatLinkify = Linkify
-- "Alt (Main)" when EPU knows the main.
local function Display(who)
  local short = ns.Short and ns.Short(who) or who
  local main = ns.MainOf and ns.MainOf(short)
  if main and main ~= short then return short .. " |cff888888(" .. main .. ")|r", short end
  return short, short
end
ns.ChatDisplayName = Display
-- Typing indicators from guildmates who use EPU.
local typingAt = {}
function ns.ChatTyping(who)
  local short = ns.Short and ns.Short(who) or who
  local at = typingAt[short]
  return at ~= nil and GetTime() - at < 6
end
-- Search words in a message, marked in a bright color (plain text only, so
-- links and color codes are never cut).
local function Highlight(msg, q, color)
  if type(q) ~= "string" or #q < 2 or msg:find("|", 1, true) then return msg end
  local low, out, i = msg:lower(), {}, 1
  while true do
    local a, b = low:find(q, i, true)
    if not a then break end
    out[#out + 1] = msg:sub(i, a - 1) .. "|cffffffff" .. msg:sub(a, b) .. "|r" .. color
    i = b + 1
  end
  if #out == 0 then return msg end
  return table.concat(out) .. msg:sub(i)
end
local function ThreadBlocks(channel, lines, plains, hl)
  local blocks, lastDay, cur = {}, nil, nil
  for _, e in ipairs(lines) do
    local day = date("%A %d %B", e.t)
    if day ~= lastDay then blocks[#blocks + 1] = { day = "|cfff2c14e" .. day .. "|r" }; lastDay = day; cur = nil end
    local speaker = e.out and "You" or (ns.Short and ns.Short(e.who) or e.who)
    if e.sys == "fail" then
      blocks[#blocks + 1] = { line = "|cff888888" .. date("%H:%M", e.t) .. "  |r|TInterface\\RAIDFRAME\\ReadyCheck-NotReady:12:12|t "
        .. "|cffff6b6bNot delivered|r |cffaaaaaa(" .. Display(e.who) .. " isn't online):|r |cff999999" .. e.msg .. "|r" }
      cur = nil
      speaker = nil
    elseif e.sys then
      local who = Display(e.who)
      blocks[#blocks + 1] = { line = "|cff888888" .. date("%H:%M", e.t) .. "  |r" .. (e.sys == "on" and "|TInterface\\COMMON\\Indicator-Green:12:12|t " or "|TInterface\\COMMON\\Indicator-Gray:12:12|t ")
        .. "|cffaaaaaa" .. who .. (e.sys == "on" and " came online" or " went offline") .. "|r" }
      cur = nil
      speaker = nil
    end
    if not speaker then
    elseif not cur or cur.speaker ~= speaker or cur.me ~= e.me or math.abs((cur.t or 0) - (e.t or 0)) > 600 then
      cur = { speaker = speaker, who = e.who, t = e.t, out = e.out, me = e.me, discord = e.discord, msgs = {}, plain = {} }
      blocks[#blocks + 1] = cur
    end
    if speaker then
      local color = ChatColor(channel, e.out, e.who)
      if channel ~= "whisper" and not e.out and Opt().mentionColor and ns.ChatMentions(e.msg) then color = ChatColor("mention") end
      local stamp = Opt().lineTimes and ("|cff777777" .. date("%H:%M", e.t) .. "|r  ") or ""
      local text = Highlight(e.msg, hl, color)
      if hl and text ~= e.msg then stamp = "|cffffd100>|r " .. stamp end
      table.insert(cur.msgs, 1, stamp .. color .. Linkify(text, color) .. "|r")
      table.insert(cur.plain, 1, "[" .. date("%H:%M", e.t) .. "] " .. (e.out and (ns.me or "You") or speaker) .. ": " .. PlainText(e.msg))
    end
  end
  local out = {}
  for _, b in ipairs(blocks) do
    if b.day then out[#out + 1] = b.day
    elseif b.line then out[#out + 1] = b.line
    else
      local n = 1
      if plains then plains[#plains + 1] = table.concat(b.plain, "\n"); n = #plains end
      local name = b.out and (NameColorHex(b.who, true) .. "You|r") or (NameColorHex(b.who, false) .. "|Hplayer:" .. b.who .. "|h" .. Display(b.who) .. "|h|r")
      local stamp = plains and ("|cff888888|Hepublock:" .. n .. "|h" .. date("%H:%M", b.t) .. "|h|r") or ("|cff888888" .. date("%H:%M", b.t) .. "|r")
      -- messages inside a block are oldest first, like normal chat; blocks are newest first
      local on = (b.me and b.me ~= ns.me) and ("  |cff888888on " .. b.me .. "|r") or ""
      if b.discord then on = on .. "  |cff8a9cffDiscord|r" end
      out[#out + 1] = name .. "  " .. stamp .. on .. "\n" .. table.concat(b.msgs, "\n")
    end
  end
  return out
end
ns.ChatThreadKey, ns.ChatThreadLines, ns.ChatLineText, ns.ChatSend, ns.ChatThreadBlocks = ThreadKey, ThreadLines, LineText, Send, ThreadBlocks

-- A whole conversation as text: plain, Discord (Markdown) or BBCode, oldest first.
function ns.ChatConversationText(key, fmt)
  if type(key) == "string" and key:sub(1, 7) == "custom:" then return "" end
  local lines, channel = ThreadLines(key, 300)
  local out = {}
  for i = #lines, 1, -1 do
    local e = lines[i]
    local who = (e.out and not e.sys) and (ns.me or "You") or (ns.Short and ns.Short(e.who) or e.who)
    local msg = PlainText(e.msg)
    local stamp = date("%Y-%m-%d %H:%M", e.t)
    if e.sys == "fail" then
      out[#out + 1] = "[" .. stamp .. "] Not delivered to " .. who .. " (not online): " .. msg
    elseif e.sys then
      out[#out + 1] = (fmt == "discord" and ("_" .. who .. " " .. msg .. "_ `" .. date("%H:%M", e.t) .. "`")) or ("[" .. stamp .. "] " .. who .. " " .. msg)
    elseif fmt == "discord" then
      out[#out + 1] = "**" .. who .. "** `" .. date("%H:%M", e.t) .. "` " .. msg
    elseif fmt == "bbcode" then
      msg = msg:gsub("(https?://%S+)", "[url]%1[/url]")
      out[#out + 1] = "[color=#888888]" .. stamp .. "[/color] [b]" .. who .. "[/b]: " .. msg
    else
      out[#out + 1] = "[" .. stamp .. "] " .. who .. ": " .. msg
    end
  end
  local title = channel == "whisper" and ("Whispers with " .. (ns.Short and ns.Short(key:sub(3)) or key:sub(3))) or CHANNELS[channel].label
  if fmt == "discord" then table.insert(out, 1, "__" .. title .. "__") elseif fmt == "bbcode" then table.insert(out, 1, "[b]" .. title .. "[/b]") end
  return table.concat(out, "\n")
end
-- Copy window: text selected, ready for Ctrl+C.
local Copy
function ns.ShowCopy(text, title, key)
  local K = ns.UIKit
  if not K then return end
  if not Copy then
    local C = K.C
    Copy = CreateFrame("Frame", "EPUGuildCopy", UIParent)
    Copy:SetSize(460, 280)
    Copy:SetPoint("CENTER")
    Copy:SetFrameStrata("DIALOG")
    Copy:SetToplevel(true)
    Copy:EnableMouse(true)
    Copy:SetMovable(true)
    Copy:RegisterForDrag("LeftButton")
    Copy:SetScript("OnDragStart", Copy.StartMoving)
    Copy:SetScript("OnDragStop", Copy.StopMovingOrSizing)
    local bg = K.Tex(Copy, "BACKGROUND", C.bg or C.panel); bg:SetAllPoints()
    local edge = K.Tex(Copy, "BORDER", C.gold); edge:SetPoint("TOPLEFT"); edge:SetPoint("TOPRIGHT"); edge:SetHeight(2)
    Copy.title = K.Font(Copy, 13, C.gold)
    Copy.title:SetPoint("TOPLEFT", 12, -10)
    Copy.hint = K.Font(Copy, 11, C.muted)
    Copy.hint:SetPoint("TOPLEFT", Copy.title, "BOTTOMLEFT", 0, -3)
    Copy.hint:SetText("Press Ctrl+C to copy, then Esc to close.")
    Copy.close = K.Btn(Copy, "x", 22, 20)
    Copy.close:SetPoint("TOPRIGHT", -8, -8)
    Copy.close:SetScript("OnClick", function() Copy:Hide() end)
    Copy.scroll = CreateFrame("ScrollFrame", nil, Copy)
    Copy.scroll:SetPoint("TOPLEFT", 12, -48)
    Copy.scroll:SetPoint("BOTTOMRIGHT", -12, 40)
    Copy.edit = CreateFrame("EditBox", nil, Copy.scroll)
    Copy.edit:SetMultiLine(true)
    Copy.edit:SetAutoFocus(true)
    Copy.edit:SetFontObject(ChatFontNormal or GameFontHighlightSmall)
    Copy.edit:SetWidth(430)
    Copy.edit:SetHeight(200)            -- a multi-line box shows nothing without a height
    if Copy.edit.SetMaxLetters then Copy.edit:SetMaxLetters(0) end
    if Copy.edit.SetTextInsets then Copy.edit:SetTextInsets(2, 2, 2, 2) end
    Copy.edit:SetTextColor(1, 1, 1)
    Copy.edit:SetScript("OnEscapePressed", function() Copy:Hide() end)
    Copy.scroll:SetScrollChild(Copy.edit)
    Copy.scroll:EnableMouseWheel(true)
    Copy.scroll:SetScript("OnMouseWheel", function(self, d)
      self:SetVerticalScroll(math.max(0, math.min(self:GetVerticalScrollRange() or 0, self:GetVerticalScroll() - d * 40)))
    end)
    Copy.formats = {}
    for i, f in ipairs({ { "plain", "Plain text" }, { "discord", "Discord" }, { "bbcode", "BBCode" } }) do
      local b = K.Btn(Copy, f[2], 90, 22)
      b:SetPoint("BOTTOMLEFT", 12 + (i - 1) * 96, 10)
      b:SetScript("OnClick", function()
        if Copy.key then ns.ShowCopy(ns.ChatConversationText(Copy.key, f[1]), Copy.title:GetText(), Copy.key); Copy.fmt = f[1] end
      end)
      b.fmt = f[1]
      Copy.formats[i] = b
    end
  end
  Copy.key = key
  Copy.title:SetText(title or "Copy")
  for _, b in ipairs(Copy.formats) do b:SetShown(key ~= nil); b:SetOn((Copy.fmt or "plain") == b.fmt) end
  Copy.edit:SetText(text or "")
  -- grow the box with the text so it all scrolls
  local lines = 1
  for _ in tostring(text or ""):gmatch("\n") do lines = lines + 1 end
  Copy.edit:SetHeight(math.max(200, lines * 15 + 20))
  Copy:Show()
  Copy.edit:SetFocus()
  Copy.edit:HighlightText()
end
-- Clicks on links inside EPU's chat: web addresses and time stamps copy,
-- names open the conversation, items show their tooltip as usual.
function ns.ChatLinkClick(owner, link, text, button, openName)
  if type(link) ~= "string" then return end
  local kind, rest = link:match("^(%w+):(.*)$")
  if kind == "epuurl" then return ns.ShowCopy(rest, "Link") end
  if kind == "epublock" then
    local t = owner and owner.blockPlain and owner.blockPlain[tonumber(rest)]
    if t then return ns.ShowCopy(t, "Messages") end
    return
  end
  if kind == "player" then
    local name = rest:match("^([^:]+)")
    if name and button == "RightButton" then return ns.PlayerMenu(nil, name) end
    if name and openName then return openName(name) end
  end
  if SetItemRef then pcall(SetItemRef, link, text, button) end
end
-- Search across everything saved: whispers and the guild, officer, party
-- and raid chat you keep. Newest first.
local chatFocus = nil
function ns.SearchChat(q, max)
  q = type(q) == "string" and q:lower():gsub("^%s+", ""):gsub("%s+$", "") or ""
  if #q < 2 then return {} end
  max = max or 100
  local found = {}
  local function Scan(channel)
    for _, e in ipairs(ns.ChatLog(channel)) do
      if not e.sys and type(e.msg) == "string" and not Protected(e.msg) then
        local who = ns.Short and ns.Short(e.who or "") or (e.who or "")
        if PlainText(e.msg):lower():find(q, 1, true) or who:lower():find(q, 1, true) then
          found[#found + 1] = { channel = channel, key = channel == "whisper" and ("w:" .. e.who) or channel, e = e }
        end
      end
    end
  end
  Scan("whisper")
  for _, ch in ipairs(GROUP_CHANNELS) do
    if ns.ChatKeep(ch) and (ch ~= "officer" or CanOfficerChat()) then Scan(ch) end
  end
  table.sort(found, function(a, b) return (a.e.t or 0) > (b.e.t or 0) end)
  while #found > max do table.remove(found) end
  return found
end
-- the hour either side of a moment in a conversation (newest first)
function ns.ChatLinesAround(key, t)
  local out = {}
  for _, e in ipairs(ThreadLines(key, 2000)) do
    if math.abs((e.t or 0) - t) <= 3600 and #out < 120 then out[#out + 1] = e end
  end
  return out
end
-- open a conversation at a search result (nil: back to the latest)
function ns.ChatFocus(key, t, q)
  chatFocus = key and { key = ThreadKey(key), t = t, q = (q or ""):lower() } or nil
end
local function FillChatWith(det, key)
  local UI = ns.UI
  key = ThreadKey(key)
  if (key == "guild" or key == "officer") and not det.epuHistoryPulled then
    det.epuHistoryPulled = true
    ns.PullGuildHistory()
  end
  if key == "officer" and not CanOfficerChat() then UI:CloseDetails(); return true end
  local lines, channel, who = ThreadLines(key, 60)
  -- opened from a search result: the hour either side of that message
  local focus = chatFocus
  if focus and focus.key ~= key then chatFocus, focus = nil, nil end
  if focus then lines = ns.ChatLinesAround(key, focus.t) end
  local short = who and (ns.Short and ns.Short(who) or who)
  local member = who and ns.roster[short]
  det:Reset(channel == "whisper" and ((member and ns.ClassIcon(member.classFile)) or "Interface\\Icons\\INV_Letter_15")
      or CHANNELS[channel].icon,
    nil, who and Display(who) or CHANNELS[channel].label, who and ((ns.ChatTyping(who) and "|cff4ade80typing...|r · " or "") .. (member and ((member.online and "Online" or "Offline") .. (member.zone and member.online and (" · " .. member.zone) or "")
      .. " · level " .. (member.level or "?")) or "Whispers")) or "Saved on this PC")
  -- links in the thread: web addresses copy, names open their conversation
  local body = det.body
  if body and body.SetHyperlinksEnabled and not body.epuLinks then
    body.epuLinks = true
    body:SetHyperlinksEnabled(true)
    body:SetScript("OnHyperlinkClick", function(self, link, text, button)
      ns.ChatLinkClick(self, link, text, button, function(name) UI:OpenDetails("chatwith", "w:" .. name) end)
    end)
  end
  if body then body.blockPlain = {} end
  det.textFont = { ns.ChatFont() }
  -- reply first, newest messages right under it
  local box = det:Field(who and "Reply" or "Say", "", math.max(160, det.panelWidth - 110))
  local function Go()
    if Send(key, box:GetText()) then
      box:SetText("")
      chatFocus = nil
      C_Timer.After(0.3, function() if UI.details.kind == "chatwith" and UI.details.key == key then UI:FillDetails() end end)
    end
  end
  box.onEnter = Go
  box.onChange = function(self) ns.ChatTypingPing(key, self:GetText()); ns.MentionSuggest(self) end
  local buttons = { { "Send", Go, accent = true, tip = "Or press Enter. Type @ to mention someone." } }
  if who then
    buttons[#buttons + 1] = { "Invite", function() local invite = (C_PartyInfo and C_PartyInfo.InviteUnit) or InviteUnit; if invite then invite(who) end end }
    if ns.ShowFailedWhisper and ns.LatestFailedWhisper and ns.LatestFailedWhisper(who) then
      buttons[#buttons+1]={"Retry / copy failed",function() ns.ShowFailedWhisper(who) end}
    end
    buttons[#buttons + 1] = { "More", function(self) ns.PlayerMenu(self, who) end, tip = "Online status, add friend, ignore, who and more" }
  end
  buttons[#buttons + 1] = { "Pop out", function() ns.OpenMessenger(key) end, tip = "Open this conversation in a small window you can move and minimize" }
  if who then
    buttons[#buttons + 1] = { ChatColor("whisper", false, who) .. "Color|r", function() ns.PickChatColor("whisper", false, who) end,
      tip = "Give " .. short .. "'s whispers their own color" .. (ns.HasPersonColor(who) and " (right now their own; pick again or use Chat settings to reset)" or "") }
  end
  buttons[#buttons + 1] = { "Copy", function() ns.ShowCopy(ns.ChatConversationText(key, "plain"), who and ("Whispers with " .. short) or CHANNELS[channel].label, key) end,
    tip = "Copy the conversation as plain text, Discord or BBCode. Click a time to copy just those messages." }
  det:Buttons(buttons)
  det:Gap(4)
  if focus then
    det:Text("|cffffd100Search:|r \"" .. focus.q .. "\" · messages from an hour either side of " .. date("%a %d %b %H:%M", focus.t), nil)
    det:Buttons({ { "Show the latest", function() chatFocus = nil; UI:FillDetails() end, tip = "Back to the newest messages" } })
  end
  if #lines == 0 then det:Text(who and ("No saved whispers with " .. short .. " yet.") or "Nothing saved yet.", nil) end
  for _, block in ipairs(ThreadBlocks(channel, lines, body and body.blockPlain, focus and focus.q)) do det:Text(block) end
  ns.MarkChatSeen(key)
  if not focus and det.scroll and det.scroll.SetVerticalScroll and det.body then
    if Opt().oldestFirst then
      local maxV = math.max(0, (det.body:GetHeight() or 0) - (det.scroll:GetHeight() or 0))
      det.scroll:SetVerticalScroll(maxV)
    else
      det.scroll:SetVerticalScroll(0)
    end
  end
  return true
end

---------------------------------------------------------------------------
-- Pop-out messenger: a small window of its own that you can move, resize and
-- minimize to a title bar. Newest messages on top, reply box at the top
-- (or at the bottom: Chat settings > Typing box).
---------------------------------------------------------------------------
local Mgr, Bub
local function MState()
  local c = ChatDB()
  if not c then return {} end
  c.messenger = c.messenger or {}
  return c.messenger
end
local function IsContactOnline(who)
  return (ns.PlayerOnline(who))
end
local function OnlineTag(who)
  local on = IsContactOnline(who)
  if on == true then return "|cff4ade80[On]|r " end
  if on == false then return "|cff888888[Off]|r " end
  return ""
end
local function ConversationItems(whispersOnly)
  local items = {}
  if not whispersOnly then
    for _, ch in ipairs(GROUP_CHANNELS) do
      if ns.ChatKeep(ch) and (ch ~= "officer" or CanOfficerChat()) then
        local n = ns.ChatUnreadFor(ch)
        items[#items + 1] = { label = CHANNELS[ch].label .. (n > 0 and (" (" .. n .. " new)") or ""), value = ch }
      end
    end
  end
  local convs = {}
  for _, c in ipairs(ns.ChatConversations()) do convs[#convs + 1] = c end
  table.sort(convs, function(a, b)
    return (a.last and a.last.t or 0) > (b.last and b.last.t or 0)
  end)
  for _, c in ipairs(convs) do
    local short = ns.Short and ns.Short(c.who) or c.who
    local unread = c.unread > 0 and (" |cff4ade80(" .. c.unread .. " new)|r") or ""
    local ago = (c.last and c.last.t) and (" |cff888888(" .. Ago(c.last.t) .. ")|r") or ""
    items[#items + 1] = { label = OnlineTag(c.who) .. short .. unread .. ago, value = "w:" .. c.who }
  end
  if not whispersOnly then
    for _, ct in ipairs(Opt().customTabs or {}) do
      items[#items + 1] = { label = "Tab: " .. ct.label, value = "custom:" .. ct.id }
    end
  end
  return items
end
-- Windows: "main" is the tabbed messenger; "w:<name>" are per-person windows
-- (Chat settings > Windows: one per person).
local Windows = {}
ns.ChatWindows = Windows
local function WState(id)
  local m = MState()
  if id == "main" then return m end
  m.people = m.people or {}
  m.people[id] = m.people[id] or {}
  return m.people[id]
end
local function SavePoint(f)
  local p, _, rp, x, y = f:GetPoint()
  if p then WState(f.id).point = { p, rp, x, y } end
end
local function BuildWindow(id)
  local K = ns.UIKit
  if Windows[id] or not K then return Windows[id] end
  local C = K.C
  local single = id ~= "main"
  local f = CreateFrame("Frame", (not single) and "EPUGuildMessenger" or nil, UIParent)
  Windows[id] = f
  if not single then Mgr = f end
  f.id, f.single = id, single
  f:SetSize(340, 400)
  f:SetFrameStrata("MEDIUM")
  f:SetToplevel(true)
  f:SetClampedToScreen(true)
  f:SetMovable(true)
  f:SetResizable(true)
  if f.SetResizeBounds then f:SetResizeBounds(240, 160, 900, 1000) elseif f.SetMinResize then f:SetMinResize(240, 160) end
  f:EnableMouse(true)
  -- drag from anywhere that isn't a button or the text box
  f:RegisterForDrag("LeftButton")
  f:SetScript("OnDragStart", function(self) self:StartMoving() end)
  f:SetScript("OnDragStop", function(self) self:StopMovingOrSizing(); SavePoint(self) end)
  local function Draggable(w)
    w:RegisterForDrag("LeftButton")
    w:SetScript("OnDragStart", function() f:StartMoving() end)
    w:SetScript("OnDragStop", function() f:StopMovingOrSizing(); SavePoint(f) end)
  end
  local bg = K.Tex(f, "BACKGROUND", C.bg or C.panel)
  bg:SetAllPoints()
  for _, side in ipairs({ { "TOPLEFT", "TOPRIGHT", true }, { "BOTTOMLEFT", "BOTTOMRIGHT", true }, { "TOPLEFT", "BOTTOMLEFT" }, { "TOPRIGHT", "BOTTOMRIGHT" } }) do
    local t = K.Tex(f, "BORDER", C.line)
    t:SetPoint(side[1]); t:SetPoint(side[2])
    if side[3] then t:SetHeight(1) else t:SetWidth(1) end
  end
  local bar = CreateFrame("Frame", nil, f)
  bar:SetPoint("TOPLEFT"); bar:SetPoint("TOPRIGHT"); bar:SetHeight(28)
  bar:EnableMouse(true)
  Draggable(bar)
  f.bar = bar
  local barBg = K.Tex(bar, "BACKGROUND", C.panel2 or C.panel)
  barBg:SetAllPoints()
  f.pick = K.Btn(bar, "", 200, 20)
  f.pick:SetPoint("LEFT", 6, 0)
  Draggable(f.pick)
  if not single and K.AddDropdownArrow then K.AddDropdownArrow(f.pick) end
  f.pick.tip = single and "Drag to move. Click for online status, whisper, invite and more." or "Switch conversation (drag to move)"
  f.pick:SetScript("OnClick", function(self)
    if single then
      local short = ns.Short and ns.Short(id:sub(3)) or id:sub(3)
      ns.PlayerMenu(self, id:sub(3))
      return
    end
    local cur = MState().key
    local whispersOnly = type(cur) == "string" and cur:sub(1, 2) == "w:"
    K.OpenMenu(self, ConversationItems(whispersOnly), cur, function(v)
      if v then MState().key = v; f.searching, f.focus = false, nil; f:Update() end
    end)
  end)
  f.close = K.Btn(bar, "x", 22, 20)
  f.close:SetPoint("RIGHT", -4, 0)
  f.close.tip = "Close"
  f.close:SetScript("OnClick", function() ns.CloseMessenger(id) end)
  f.min = K.Btn(bar, "-", 22, 20)
  f.min:SetPoint("RIGHT", f.close, "LEFT", -3, 0)
  f.min.tip = single and "Minimize to the chat bubble" or "Minimize to a small bubble"
  f.min:SetScript("OnClick", function() ns.MinimizeMessenger(true, id) end)
  f.copy = K.Btn(bar, "Copy", 44, 20)
  f.copy:SetPoint("RIGHT", f.min, "LEFT", -3, 0)
  f.copy.tip = "Copy this conversation (plain text, Discord or BBCode)"
  f.copy:SetScript("OnClick", function()
    local key = f:Key()
    if key then ns.ShowCopy(ns.ChatConversationText(key, "plain"), f.pick.text:GetText(), key) end
  end)
  f.findBtn = K.Btn(bar, "Find", 40, 20)
  f.findBtn:SetPoint("RIGHT", f.copy, "LEFT", -3, 0)
  f.findBtn.tip = single and "Search this conversation" or "Search all your saved chat"
  f.findBtn:SetScript("OnClick", function()
    f.searching, f.focus = not f.searching, nil
    f:Update()
    if f.searching then f.find:SetFocus() end
  end)
  f.full = K.Btn(bar, "Open", 44, 20)
  f.full:SetPoint("RIGHT", f.findBtn, "LEFT", -3, 0)
  f.full.tip = "Open the Chat page"
  f.full:SetScript("OnClick", function() ns.ShowChatHistory() end)
  f.settings = K.Btn(bar, "Opts", 40, 20)
  f.settings:SetPoint("RIGHT", f.full, "LEFT", -3, 0)
  f.settings.tip = "Open Chat settings popup (channels, pop-out tabs, sort order)"
  f.settings:SetScript("OnClick", function()
    if ns.OpenPopoutChatSettings then ns.OpenPopoutChatSettings() end
  end)
  f.pick:SetPoint("RIGHT", f.settings, "LEFT", -4, 0)
  f.body = CreateFrame("Frame", nil, f)
  f.body:SetPoint("TOPLEFT", bar, "BOTTOMLEFT", 0, 0)
  f.body:SetPoint("BOTTOMRIGHT")
  f.body:EnableMouse(true)
  Draggable(f.body)
  f.tabs = {}
  f.box = K.Box(f.body, 200, "Type a message, Enter to send")
  f.send = K.Btn(f.body, "Send", 50, 22, "accent")
  local function Go()
    local key = f:Key()
    if key and Send(key, f.box:GetText()) then
      f.box:SetText("")
      ns.ChatTypingPing(key, "")
    end
    f.box:SetFocus()
  end
  f.box.onEnter = Go
  f.box.onChange = function(self) local key = f:Key(); if key then ns.ChatTypingPing(key, self:GetText()) end; ns.MentionSuggest(self) end
  f.send:SetScript("OnClick", Go)
  f.find = K.Box(f.body, 200, single and "Search this conversation" or "Search chat (2+ letters)")
  f.find:Hide()
  f.find.onChange = function() f.focus = nil; f:Update() end
  f.scroll = CreateFrame("ScrollFrame", nil, f.body)
  -- The typing box (and the search box, which takes its place) sits at the
  -- top under the tabs, or at the bottom when Chat settings says so; the
  -- messages fill the rest.
  function f:PlaceBox()
    local bottom = ns.ChatBoxAtBottom()
    if self.boxAtBottom == bottom then return end
    self.boxAtBottom = bottom
    local top = single and -8 or -34
    for _, w in ipairs({ self.box, self.send, self.find, self.scroll }) do w:ClearAllPoints() end
    if bottom then
      -- Send stays clear of the resize grip in the bottom-right corner.
      self.box:SetPoint("BOTTOMLEFT", 10, 10)
      self.box:SetPoint("BOTTOMRIGHT", -74, 10)
      self.send:SetPoint("BOTTOMRIGHT", -20, 10)
      self.find:SetPoint("BOTTOMLEFT", 10, 10)
      self.find:SetPoint("BOTTOMRIGHT", -20, 10)
      self.scroll:SetPoint("TOPLEFT", 12, top)
      self.scroll:SetPoint("BOTTOMRIGHT", -12, 40)
    else
      self.box:SetPoint("TOPLEFT", 10, top)
      self.box:SetPoint("TOPRIGHT", -64, top)
      self.send:SetPoint("TOPRIGHT", -10, top)
      self.find:SetPoint("TOPLEFT", 10, top)
      self.find:SetPoint("TOPRIGHT", -10, top)
      self.scroll:SetPoint("TOPLEFT", 12, top - 32)
      self.scroll:SetPoint("BOTTOMRIGHT", -12, 16)
    end
  end
  f:PlaceBox()
  f.child = CreateFrame("Frame", nil, f.scroll)
  f.child:SetSize(300, 10)
  f.scroll:SetScrollChild(f.child)
  f.text = K.Font(f.child, 12, C.text)
  f.text:SetPoint("TOPLEFT", 2, 0)
  if f.text.SetSpacing then f.text:SetSpacing(2) end
  f.text:SetJustifyH("LEFT"); f.text:SetJustifyV("TOP")
  f.text:SetWordWrap(true)
  if f.child.SetHyperlinksEnabled then
    f.child:SetHyperlinksEnabled(true)
    f.child:SetScript("OnHyperlinkClick", function(self, link, text, button)
      local find = type(link) == "string" and link:match("^epufind:(%w+)")
      if find then
        if find == "back" then f.focus = nil
        elseif find == "latest" then f.focus, f.searching = nil, false; f.find:SetText("")
        else
          local h = f.hits and f.hits[tonumber(find)]
          if h then
            f.focus = { key = h.key, t = h.e.t, q = f.query }
            if not single then MState().key = h.key end
          end
        end
        f.scroll:SetVerticalScroll(0)
        return f:Update()
      end
      ns.ChatLinkClick(self, link, text, button, function(name)
        if single then return ns.OpenMessenger("w:" .. name) end
        MState().key = "w:" .. name; f:Update()
      end)
    end)
  end
  f.scroll:EnableMouseWheel(true)
  f.scroll:SetScript("OnMouseWheel", function(self, delta)
    local max = math.max(0, f.child:GetHeight() - self:GetHeight())
    self:SetVerticalScroll(math.min(max, math.max(0, self:GetVerticalScroll() - delta * 40)))
  end)
  f.grip = CreateFrame("Button", nil, f.body)
  f.grip:SetSize(16, 16)
  f.grip:SetPoint("BOTTOMRIGHT", -1, 1)
  f.grip:SetNormalTexture("Interface\\ChatFrame\\UI-ChatIM-SizeGrabber-Up")
  f.grip:SetHighlightTexture("Interface\\ChatFrame\\UI-ChatIM-SizeGrabber-Highlight")
  f.grip:SetScript("OnMouseDown", function() f:StartSizing("BOTTOMRIGHT") end)
  f.grip:SetScript("OnMouseUp", function()
    f:StopMovingOrSizing()
    local st = WState(id); st.w, st.h = math.floor(f:GetWidth()), math.floor(f:GetHeight())
    f:Update()
  end)
  f:SetScript("OnSizeChanged", function() if f.body:IsShown() then f:Layout() end end)
  -- fade when the mouse is elsewhere (Chat settings)
  local fadeT = 0
  f:SetScript("OnUpdate", function(self, el)
    fadeT = fadeT + (el or 0)
    if fadeT < 0.2 then return end
    fadeT = 0
    local o = Opt()
    local over = not o.fade or (MouseIsOver and MouseIsOver(self)) or self.box:HasFocus()
    self:SetAlpha(over and 1 or 0.35)
  end)
  function f:Key()
    if single then return id end
    return MState().key
  end
  function f:Layout()
    local w = math.max(200, (self:GetWidth() or 340) - 30)
    self.child:SetWidth(w)
    self.text:SetWidth(w - 6)
    self.pick:SetWidth(math.max(80, (self:GetWidth() or 340) - 4 - 22 - 3 - 22 - 3 - 44 - 3 - 40 - 3 - 44 - 3 - 40 - 12))
    self.child:SetHeight(math.max(10, math.ceil(self.text:GetStringHeight() or 10)))
  end
  function f:Update()
    local st = WState(id)
    -- Is the reader at the newest message right now (before the rebuild)?
    if self.scroll and self.scroll.GetVerticalScroll and self.child then
      local maxV = math.max(0, (self.child:GetHeight() or 0) - (self.scroll:GetHeight() or 0))
      local cur = self.scroll:GetVerticalScroll() or 0
      local oldest = Opt().oldestFirst and true or false
      self.wasAtNewest = self.scrollOldest ~= oldest or (oldest and cur >= maxV - 20) or (not oldest and cur <= 20)
      self.scrollOldest = oldest
    end
    if not single and not MState().key then
      local first = ns.ChatConversations()[1]
      MState().key = first and ("w:" .. first.who) or (ns.ChatKeep("guild") and "guild" or nil)
    end
    local key = self:Key()
    local label
    if not key then label = "Chat"
    elseif key:sub(1, 2) == "w:" then
      label = OnlineTag(key:sub(3)) .. Display(key:sub(3))
      if ns.ChatTyping(key:sub(3)) then label = label .. "  |cff4ade80typing...|r" end
    elseif key:sub(1, 7) == "custom:" then
      local cid = key:sub(8)
      label = "Custom"
      for _, ct in ipairs(Opt().customTabs or {}) do if ct.id == cid then label = ct.label; break end end
    else label = CHANNELS[key] and CHANNELS[key].label or key end
    self.pick:SetLabel(label)
    if st.min then
      self:Hide()
      ns.RefreshChatBubble()
      return
    end
    self:Show()
    self.body:Show()
    self:SetHeight(st.h or (single and 300 or 400))
    local out = {}
    self.child.blockPlain = {}
    local q = self.searching and (self.find:GetText() or ""):lower():gsub("^%s+", ""):gsub("%s+$", "") or ""
    self.query = q
    self:PlaceBox()
    local empty = "|cff888888No messages yet. Type " .. (self.boxAtBottom and "below" or "above") .. " to start.|r"
    if self.searching and self.focus then
      local fkey = self.focus.key
      local lines, channel = ns.ChatLinesAround(fkey, self.focus.t), ThreadKey(fkey):sub(1, 2) == "w:" and "whisper" or ThreadKey(fkey)
      out[1] = "|cff888888" .. date("%a %d %b %H:%M", self.focus.t) .. " · an hour either side|r   |cff66b8ff|Hepufind:back|h< Results|h|r   |cff66b8ff|Hepufind:latest|hShow the latest|h|r"
      for _, b in ipairs(ThreadBlocks(channel, lines, self.child.blockPlain, self.focus.q)) do out[#out + 1] = b end
    elseif self.searching then
      self.hits = {}
      if #q >= 2 then
        for _, h in ipairs(ns.SearchChat(q, single and 1000 or 80)) do
          if not single or ThreadKey(h.key) == id then self.hits[#self.hits + 1] = h end
          if #self.hits >= 80 then break end
        end
      end
      for i, h in ipairs(self.hits) do
        local e = h.e
        local who = e.out and "You" or (ns.Short and ns.Short(e.who) or e.who)
        local where = h.channel == "whisper" and (e.out and ("You to " .. (ns.Short and ns.Short(e.who) or e.who)) or who)
          or ("[" .. (CHANNELS[h.channel].short or h.channel) .. "] " .. who)
        local color = ChatColor(h.channel, e.out, e.who)
        out[#out + 1] = "|cff888888" .. date("%d %b %H:%M", e.t) .. "|r  |Hepufind:" .. i .. "|h|cffffffff" .. where .. ":|r " .. color
          .. Highlight(PlainText(e.msg), q, color) .. "|r|h"
      end
      empty = #q < 2 and "|cff888888Type at least two letters to search" .. (single and " this conversation." or " whispers and the chat you keep.") .. "|r"
        or "|cff888888Nothing found.|r"
    elseif key and key:sub(1, 7) == "custom:" then
      local cid = key:sub(8)
      local tabDef
      for _, ct in ipairs(Opt().customTabs or {}) do if ct.id == cid then tabDef = ct; break end end
      local merged = {}
      if tabDef and tabDef.sources then
        for src, on in pairs(tabDef.sources) do
          if on then
            if src == "xp" or src == "system" then
              for _, e in ipairs(ns.GetLogStreamLines and ns.GetLogStreamLines(src) or {}) do
                merged[#merged + 1] = { t = e.t, seq = e.seq, text = string.format("|cff888888%s|r %s%s|r", date("%H:%M", e.t or 0), e.color or "|cffffffff", e.msg or "") }
              end
            else
              for _, e in ipairs(ns.ChatLog(src)) do
                if type(e.msg) == "string" and not Protected(e.msg) then
                  local who = e.out and "You" or (ns.Short and ns.Short(e.who or "") or (e.who or "?"))
                  local nameCol = NameColorHex(e.who, e.out)
                  local col = ChatColor(src, e.out)
                  merged[#merged + 1] = { t = e.t or 0, seq = e.seq, id = e.id, text = string.format("|cff888888%s|r |cffffffff[%s]|r %s%s:|r %s%s|r", date("%H:%M", e.t or 0), CHANNELS[src] and CHANNELS[src].short or src, nameCol, who, col, e.msg) }
                end
              end
            end
          end
        end
      end
      -- Keep the newest 100, then show them in the chosen order.
      StableSortByTime(merged, true)
      for i = 1, math.min(100, #merged) do out[#out + 1] = merged[i].text end
      if Opt().oldestFirst then
        for i = 1, math.floor(#out / 2) do out[i], out[#out + 1 - i] = out[#out + 1 - i], out[i] end
      end
      empty = "|cff888888No messages in this custom tab yet. Pick channels in Opts -> Custom Pop-out Tabs.|r"
    elseif key then
      local lines, channel = ThreadLines(key, 100)
      out = ThreadBlocks(channel, lines, self.child.blockPlain)
      ns.MarkChatSeen(key)
    end
    ApplyFont(self.text)
    if self.box.SetFont then ApplyFont(self.box) end
    self.text:SetText(#out > 0 and table.concat(out, self.searching and not self.focus and "\n" or "\n\n") or empty)
    local isCustom = key and key:sub(1, 7) == "custom:"
    self.box:SetShown(key ~= nil and not self.searching and not isCustom)
    self.send:SetShown(key ~= nil and not self.searching and not isCustom)
    self.find:SetShown(self.searching and true or false)
    self.findBtn:SetOn(self.searching and true or false)
    self:Layout()
    -- Jump to the newest message only for a new conversation or when the
    -- reader was already there; otherwise a busy channel (Trade, General)
    -- keeps pulling them back while they scroll up to read.
    if not self.searching and self.scroll and self.scroll.SetVerticalScroll and self.child then
      local maxV = math.max(0, (self.child:GetHeight() or 0) - (self.scroll:GetHeight() or 0))
      local follow = self.scrollKey ~= key or self.wasAtNewest ~= false
      if follow then self.scroll:SetVerticalScroll(Opt().oldestFirst and maxV or 0) end
      self.scrollKey = key
    end
    if not single then self:Tabs() end
    ns.RefreshChatBubble()
  end
  function f:Tabs()
    local st = MState()
    if st.key and st.key:sub(1, 2) == "w:" then st.lastWhisper = st.key end
    local list = { { key = "tells", label = "Tells", n = ns.ChatUnread() } }
    local o = Opt()
    for _, ch in ipairs(GROUP_CHANNELS) do
      if ns.ChatKeep(ch) and (not o.popTabs or o.popTabs[ch] ~= false) then
        list[#list + 1] = { key = ch, label = CHANNELS[ch].short, n = ns.ChatUnreadFor(ch) }
      end
    end
    for _, ct in ipairs(o.customTabs or {}) do
      list[#list + 1] = { key = "custom:" .. ct.id, label = ct.label, n = 0 }
    end
    local width = (self:GetWidth() or 340) - 20
    local w = math.floor((width - (#list - 1) * 3) / #list)
    for i, t in ipairs(list) do
      local b = self.tabs[i]
      if not b then
        b = K.Btn(self.body, "", 60, 20)
        self.tabs[i] = b
      end
      b:ClearAllPoints()
      b:SetPoint("TOPLEFT", 10 + (i - 1) * (w + 3), -7)
      b:SetWidth(w)
      b:SetLabel(t.label .. (t.n > 0 and (" |cff4ade80" .. t.n .. "|r") or ""))
      local on = (t.key == "tells" and st.key and st.key:sub(1, 2) == "w:") or st.key == t.key
      b:SetOn(on and true or false)
      b.tip = t.key == "tells" and "Your whispers. Pick a person from the name at the top." or (CHANNELS[t.key] and (CHANNELS[t.key].label .. ": read and reply here") or (t.label .. ": custom tab"))
      b:SetScript("OnClick", function()
        self.searching, self.focus = false, nil
        if t.key == "tells" then
          local convs = {}
          for _, c in ipairs(ns.ChatConversations()) do convs[#convs + 1] = c end
          table.sort(convs, function(a, b) return (a.last and a.last.t or 0) > (b.last and b.last.t or 0) end)
          local first = convs[1]
          st.key = st.lastWhisper or (first and ("w:" .. first.who)) or st.key
        else
          st.key = t.key
        end
        self:Update()
      end)
      b:Show()
    end
    for i = #list + 1, #self.tabs do self.tabs[i]:Hide() end
  end
  return f
end
local function BuildMessenger() return BuildWindow("main") end
-- Minimized, the messenger becomes a round bubble like the Events bubble:
-- drag it anywhere, click to open, and a badge counts new whispers.
function ns.ChatBubble()
  if Bub then return Bub end
  local b = CreateFrame("Button", "EPUGuildChatBubble", UIParent)
  Bub = b
  b:SetSize(38, 38)
  b:SetFrameStrata("MEDIUM")
  b:SetClampedToScreen(true)
  b:SetMovable(true)
  b:RegisterForClicks("LeftButtonUp", "RightButtonUp")
  b:RegisterForDrag("LeftButton")
  local function Round(tex)
    if not b.CreateMaskTexture then return end
    local mask = b:CreateMaskTexture()
    if mask then
      mask:SetTexture("Interface\\CharacterFrame\\TempPortraitAlphaMask", "CLAMPTOBLACKADDITIVE", "CLAMPTOBLACKADDITIVE")
      mask:SetAllPoints(tex)
      tex:AddMaskTexture(mask)
    end
  end
  local ring = b:CreateTexture(nil, "BACKGROUND")
  ring:SetAllPoints()
  ring:SetColorTexture(0.82, 0.63, 0.26, 0.95)
  Round(ring)
  b.ring = ring
  local icon = b:CreateTexture(nil, "ARTWORK")
  icon:SetPoint("TOPLEFT", 3, -3); icon:SetPoint("BOTTOMRIGHT", -3, 3)
  icon:SetTexture("Interface\\Icons\\INV_Letter_15")
  Round(icon)
  b:SetHighlightTexture("Interface\\Minimap\\UI-Minimap-ZoomButton-Highlight")
  local badge = CreateFrame("Frame", nil, b)
  badge:SetPoint("TOPRIGHT", b, "TOPRIGHT", 5, 3)
  badge:SetSize(18, 16)
  local fill = badge:CreateTexture(nil, "BACKGROUND")
  fill:SetAllPoints()
  fill:SetColorTexture(0.29, 0.87, 0.50, 1)
  badge.text = ns.InterfaceFont and ns.InterfaceFont(badge, 11, { 0.05, 0.07, 0.09 }) or badge:CreateFontString(nil, "OVERLAY", "GameFontNormalSmall")
  badge.text:SetPoint("CENTER")
  b.badge = badge
  -- guild chat counter, bottom-right, in guild green-blue
  local gbadge = CreateFrame("Frame", nil, b)
  gbadge:SetPoint("BOTTOMRIGHT", b, "BOTTOMRIGHT", 5, -3)
  gbadge:SetSize(18, 16)
  local gfill = gbadge:CreateTexture(nil, "BACKGROUND")
  gfill:SetAllPoints()
  gfill:SetColorTexture(0.25, 0.55, 0.95, 1)
  gbadge.text = ns.InterfaceFont and ns.InterfaceFont(gbadge, 11, { 1, 1, 1 }) or gbadge:CreateFontString(nil, "OVERLAY", "GameFontNormalSmall")
  gbadge.text:SetPoint("CENTER")
  b.gbadge = gbadge
  b:SetScript("OnDragStart", function(self) self.dragging = true; self:StartMoving() end)
  b:SetScript("OnDragStop", function(self)
    self:StopMovingOrSizing()
    local x, y = self:GetCenter()
    local w, h = UIParent:GetWidth(), UIParent:GetHeight()
    if x and y and w and h and w > 0 and h > 0 then MState().bubble = { x / w, y / h } end
    C_Timer.After(0, function() self.dragging = nil end)
  end)
  b:SetScript("OnClick", function(self, button)
    if self.dragging then return end
    if button == "RightButton" then ns.ShowChatHistory() else ns.RestoreChatWindows() end
  end)
  b:SetScript("OnEnter", function(self)
    GameTooltip:SetOwner(self, "ANCHOR_LEFT")
    GameTooltip:SetText("Chat")
    local n, gn = ns.ChatUnread(), ns.ChatUnreadGuild()
    GameTooltip:AddLine(n == 0 and "No new whispers" or (n == 1 and "1 new whisper" or (n .. " new whispers")), 0.29, 0.87, 0.50)
    if ns.ChatKeep("guild") or ns.ChatKeep("officer") then
      GameTooltip:AddLine(gn == 0 and "No new guild messages" or (gn == 1 and "1 new guild message" or (gn .. " new guild messages")), 0.4, 0.65, 1)
    end
    local last = ns.ChatLog("whisper")
    last = last[#last]
    if last and not last.out then GameTooltip:AddLine((ns.Short and ns.Short(last.who) or last.who) .. ": " .. last.msg:sub(1, 80), 1, 0.5, 1, true) end
    GameTooltip:AddLine("Click to open. Right-click for the Chat page. Drag to move.", 0.7, 0.7, 0.7, true)
    GameTooltip:Show()
  end)
  b:SetScript("OnLeave", function() GameTooltip:Hide() end)
  function b:Place()
    self:ClearAllPoints()
    local p = MState().bubble
    if type(p) == "table" and type(p[1]) == "number" and type(p[2]) == "number" then
      self:SetPoint("CENTER", UIParent, "BOTTOMLEFT", p[1] * UIParent:GetWidth(), p[2] * UIParent:GetHeight())
    elseif Mgr and Mgr:GetRight() then
      self:SetPoint("CENTER", UIParent, "BOTTOMLEFT", Mgr:GetRight() - 20, Mgr:GetTop() - 20)
    else
      self:SetPoint("CENTER", UIParent, "CENTER", 320, -40)
    end
  end
  function b:Update()
    for badge, n in pairs({ [self.badge] = ns.ChatUnread(), [self.gbadge] = ns.ChatUnreadGuild() }) do
      badge:SetShown(n > 0)
      badge.text:SetText(n > 99 and "99+" or tostring(n))
      badge:SetWidth(math.max(18, (badge.text:GetStringWidth() or 8) + 8))
    end
  end
  b:Hide()
  return b
end

-- Open a conversation in a window. With "one window per person" on, a whisper
-- gets its own window; group chats use the tabbed window.
function ns.OpenMessenger(key, minimized)
  key = key and ThreadKey(key) or nil
  local id = "main"
  if key and key:sub(1, 2) == "w:" and Opt().windows == "separate" then id = key end
  local f = BuildWindow(id)
  if not f then return end
  local st = WState(id)
  if id == "main" and key then st.key = key end
  st.open, st.min = true, minimized and true or false
  f:ClearAllPoints()
  if st.point then f:SetPoint(st.point[1], UIParent, st.point[2], st.point[3], st.point[4])
  elseif id ~= "main" then
    local n = 0
    for _, w in pairs(Windows) do if w ~= f and w:IsShown() then n = n + 1 end end
    f:SetPoint("RIGHT", UIParent, "RIGHT", -80 - n * 24, 40 - n * 24)
  else f:SetPoint("RIGHT", UIParent, "RIGHT", -80, 40) end
  f:SetSize(st.w or 340, st.h or (id == "main" and 400 or 300))
  f:Show()
  f:Update()
  return f
end
-- Open a draft in EPU's own edit box. Activating Blizzard's chat edit
-- box from an addon click can read restricted values in UpdateHeader.
function ns.OpenPlayerWhisper(name)
  if not ns.IsReadableString(name) or not name:find("%S") or name:find("%c") then return end
  local key = "w:" .. name
  local id = Opt().windows == "separate" and key or "main"
  local window = Windows[id]
  if window and window:Key() ~= key then
    local draft = window.box:GetText()
    if not ns.IsReadableString(draft) or draft:find("%S") then
      ns.Print("Finish or clear your current EPU chat draft before switching conversations.")
      return
    end
  end
  window = ns.OpenMessenger(key)
  if not window then return end
  if window.searching then
    window.searching, window.focus = nil, nil
    window:Update()
  end
  if window.box:IsShown() then window.box:SetFocus() end
  return window
end

function ns.CloseMessenger(id)
  if id then
    WState(id).open = false
    if Windows[id] then Windows[id]:Hide() end
  else
    for wid, w in pairs(Windows) do WState(wid).open = false; w:Hide() end
  end
  ns.RefreshChatBubble()
end
-- on: minimize; id: one window (default every open one)
function ns.MinimizeMessenger(on, id)
  for wid, w in pairs(Windows) do
    if (not id or wid == id) and WState(wid).open then
      WState(wid).min = on and true or false
      w:Update()
    end
  end
  ns.RefreshChatBubble()
end
function ns.RestoreChatWindows()
  local any = false
  for wid, w in pairs(Windows) do
    local st = WState(wid)
    if st.open and st.min then st.min = false; w:Update(); any = true end
  end
  if not any then ns.OpenMessenger() end
  ns.RefreshChatBubble()
end
local function AnyOpen(minimized)
  for wid, w in pairs(Windows) do
    local st = WState(wid)
    if st.open and (minimized == nil or (st.min and true or false) == minimized) then return true end
  end
  return false
end
function ns.RefreshChatBubble()
  local b = ns.ChatBubble()
  if not b then return end
  if AnyOpen(true) then
    if not b:IsShown() then b:Place() end
    b:Show(); b:Update()
  else
    b:Hide()
  end
end
function ns.ToggleMessenger()
  if AnyOpen() then ns.CloseMessenger() else ns.OpenMessenger() end
end
function ns.MessengerChanged(channel, who, incoming)
  local o = Opt()
  -- a new whisper: follow it, or pop a window if that's switched on
  if incoming and channel == "whisper" then
    local key = "w:" .. who
    if o.windows == "separate" then
      local w = Windows[key]
      if (w and WState(key).open) or o.pop then
        if not (InCombatLockdown and InCombatLockdown() and o.combat) then ns.OpenMessenger(key, WState(key).min) end
      end
    else
      if not MState().key or (Bub and Bub:IsShown()) then MState().key = key end
      if o.pop and not AnyOpen() and not (InCombatLockdown and InCombatLockdown() and o.combat) then ns.OpenMessenger(key) end
    end
    if Bub and Bub:IsShown() and UIFrameFlash then pcall(UIFrameFlash, Bub.ring, 0.3, 0.3, 2.4, true, 0, 0) end
  end
  ns.Debounce("messenger", 0.2, function()
    for wid, w in pairs(Windows) do if w:IsShown() then w:Update() end end
    ns.RefreshChatBubble()
  end)
end
-- Combat: tuck every chat window into the bubble, bring them back after.
ns.On("PLAYER_REGEN_DISABLED", function()
  if not Opt().combat then return end
  for wid, w in pairs(Windows) do
    local st = WState(wid)
    if st.open and not st.min then st.min, st.combatMin = true, true; w:Hide() end
  end
  ns.RefreshChatBubble()
end)
ns.On("PLAYER_REGEN_ENABLED", function()
  for wid, w in pairs(Windows) do
    local st = WState(wid)
    if st.combatMin then st.combatMin = nil; st.min = false; w:Update() end
  end
  ns.RefreshChatBubble()
end)
ns.On("PLAYER_LOGIN", function()
  C_Timer.After(3, function()
    local st = MState()
    if st.open then ns.OpenMessenger(nil, st.min) end
    for wid, p in pairs(st.people or {}) do
      if p.open and Opt().windows == "separate" then ns.OpenMessenger(wid, p.min) end
    end
  end)
end)

---------------------------------------------------------------------------
-- Typing indicator between EPU users (whispers only).
---------------------------------------------------------------------------
local typingSent = {}
function ns.ChatTypingPing(key, text)
  if not Opt().typing or type(key) ~= "string" or key:sub(1, 2) ~= "w:" then return end
  local target = key:sub(3)
  local short = ns.Short and ns.Short(target) or target
  local r = ns.roster[short]
  if not r or not r.online or not ns.Send then return end
  local typing = type(text) == "string" and text ~= ""
  local last = typingSent[short]
  if typing then
    if not last or GetTime() - last > 4 then
      typingSent[short] = GetTime()
      ns.Send("T", { on = true }, "WHISPER", short)
    end
  elseif last then
    typingSent[short] = nil
    ns.Send("T", { on = false }, "WHISPER", short)
  end
end
ns.comm.T = function(sender, data, channel)
  if channel ~= "WHISPER" or type(data) ~= "table" then return end
  local short = ns.Short and ns.Short(sender) or sender
  typingAt[short] = data.on and GetTime() or nil
  local function Refresh()
    local key = "w:" .. sender
    for _, w in pairs(Windows) do if w:IsShown() and w:Key() and (w:Key() == key or w:Key() == "w:" .. short) then w:Update() end end
    local d = ns.UI and ns.UI.details
    if d and d:IsShown() and d.kind == "chatwith" and (d.key == key or d.key == "w:" .. short) then ns.UI:FillDetails() end
  end
  Refresh()
  if data.on and C_Timer then C_Timer.After(6.2, Refresh) end
end

---------------------------------------------------------------------------
-- Sounds per chat, and alerts when someone mentions you.
---------------------------------------------------------------------------
ns.CHAT_SOUNDS = {
  { label = "Off", value = false },
  { label = "Whisper bell", value = 3081 },
  { label = "Ping", value = 3175 },
  { label = "Ready check", value = 8960 },
  { label = "Raid warning", value = 8959 },
  { label = "Invite", value = 880 },
}
local soundAt = {}
local function PlayChatSound(id, slot)
  if not id or not PlaySound then return end
  if soundAt[slot] and GetTime() - soundAt[slot] < 2 then return end
  soundAt[slot] = GetTime()
  pcall(PlaySound, id, "Master")
end
local function MentionWords()
  local o, words = Opt(), {}
  for _, n in ipairs(ns.MyChars and ns.MyChars() or { ns.me }) do
    local first = (ns.Short and ns.Short(n) or n):match("^(%S+)")
    if first and #first >= 3 then words[#words + 1] = first:lower() end
  end
  for w in pairs(o.words) do words[#words + 1] = w end
  local prof = ns.ProfileOf and ns.ProfileOf(ns.me)
  if prof and type(prof.nick) == "string" and #prof.nick >= 2 then words[#words + 1] = prof.nick:lower() end
  return words
end

-- @mentions: type @ and the start of a name (or someone's "Call me" name)
-- in an EPU chat box to pick a guildmate. Tab takes the first suggestion.
local function MentionName(name)
  local main = ns.MainOf and ns.MainOf(name) or name
  local prof = ns.ProfileOf and ns.ProfileOf(main)
  local nick = prof and type(prof.nick) == "string" and #prof.nick >= 2 and prof.nick
  return nick or (main:match("^(%S+)") or main), nick
end
function ns.MentionCandidates(partial, max)
  partial = (partial or ""):lower()
  max = max or 6
  local people = {}
  for name, r in pairs(ns.roster or {}) do
    if name ~= ns.me and not (ns.IsMine and ns.IsMine(name)) then
      local main = ns.MainOf and ns.MainOf(name) or name
      local insert, nick = MentionName(name)
      local ok = partial == ""
      if not ok then
        for _, w in ipairs({ name, name:match("^(%S+)") or name, main, main:match("^(%S+)") or main, nick or "" }) do
          if w ~= "" and w:lower():sub(1, #partial) == partial then ok = true; break end
        end
      end
      local p = people[main]
      if ok and (not p or (r.online and not p.online)) then
        people[main] = { name = name, main = main, insert = insert, nick = nick, online = r.online and true or false }
      end
    end
  end
  local list = {}
  for _, p in pairs(people) do list[#list + 1] = p end
  table.sort(list, function(a, b)
    if a.online ~= b.online then return a.online end
    return a.main < b.main
  end)
  while #list > max do table.remove(list) end
  return list
end
local MentionPop
local function MentionToken(box)
  local text = box:GetText() or ""
  local before, partial = text:match("^(.-)@([%w%-_]*)$")
  if not before or (before ~= "" and not before:match("%s$")) then return nil end
  return before, partial
end
function ns.MentionPick(box, p)
  local before = MentionToken(box)
  if not before or not p then return false end
  box:SetText(before .. "@" .. p.insert .. " ")
  if box.SetCursorPosition then box:SetCursorPosition(#box:GetText()) end
  if MentionPop then MentionPop:Hide() end
  return true
end
function ns.MentionSuggest(box)
  local K = ns.UIKit
  local before, partial = MentionToken(box)
  local list = before and ns.MentionCandidates(partial, 6) or {}
  if #list == 0 or not K then if MentionPop then MentionPop:Hide() end; return list end
  if not MentionPop then
    local C = K.C
    MentionPop = CreateFrame("Frame", "EPUGuildMentionPop", UIParent)
    MentionPop:SetFrameStrata("DIALOG")
    MentionPop:SetToplevel(true)
    local bg = K.Tex(MentionPop, "BACKGROUND", C.panel2 or C.panel); bg:SetAllPoints()
    local edge = K.Tex(MentionPop, "BORDER", C.gold); edge:SetPoint("TOPLEFT"); edge:SetPoint("TOPRIGHT"); edge:SetHeight(1)
    MentionPop.rows = {}
  end
  local pop = MentionPop
  pop.box, pop.list = box, list
  for i, p in ipairs(list) do
    local b = pop.rows[i]
    if not b then
      b = K.Btn(pop, "", 200, 20)
      pop.rows[i] = b
    end
    b:ClearAllPoints()
    b:SetPoint("TOPLEFT", 3, -3 - (i - 1) * 22)
    b:SetPoint("TOPRIGHT", -3, -3 - (i - 1) * 22)
    local short = ns.Short and ns.Short(p.name) or p.name
    b:SetLabel((p.online and "|cff4ade80•|r " or "|cff666666•|r ") .. "@" .. p.insert .. "  |cff888888" .. (short ~= p.insert and short or "")
      .. (p.main ~= short and (" (" .. p.main .. ")") or "") .. "|r")
    b.tip = i == 1 and "Click, or press Tab" or nil
    b:SetScript("OnClick", function() ns.MentionPick(box, p); box:SetFocus() end)
    b:Show()
  end
  for i = #list + 1, #pop.rows do pop.rows[i]:Hide() end
  pop:SetSize(math.max(180, (box:GetWidth() or 200)), #list * 22 + 6)
  pop:ClearAllPoints()
  pop:SetPoint("BOTTOMLEFT", box, "TOPLEFT", 0, 2)
  pop:Show()
  if not box.epuMentionHooked then
    box.epuMentionHooked = true
    box:HookScript("OnTabPressed", function(self)
      if MentionPop and MentionPop:IsShown() and MentionPop.box == self and MentionPop.list[1] then ns.MentionPick(self, MentionPop.list[1]) end
    end)
    box:HookScript("OnEditFocusLost", function(self)
      if C_Timer then C_Timer.After(0.25, function()
        if MentionPop and MentionPop.box == self and not self:HasFocus() then MentionPop:Hide() end
      end) end
    end)
  end
  return list
end
function ns.ChatMentions(msg)
  msg = Plain(msg)
  if not msg then return false end
  local low = msg:lower()
  for _, w in ipairs(MentionWords()) do
    local pat = "%f[%w']" .. w:gsub("(%W)", "%%%1") .. "%f[^%w']"
    if low:find(pat) then return true end
  end
  return false
end
-- The same color in the game's own chat windows: only the message text
-- changes; the "[Guild] [Name]:" part keeps its usual color.
local function MentionFilter(_, _, msg, ...)
  local o = Opt()
  if not (o.mentionColor and o.mentionGame) or not ns.IsReadableString(msg) or msg:find("|K", 1, true) then return false end
  local author = ...
  if ns.IsReadableString(author) and ns.Short and ns.Short(author) == ns.me then return false end
  if not ns.ChatMentions(msg) then return false end
  local color = ChatColor("mention")
  return false, color .. msg:gsub("|r", "|r" .. color) .. "|r", ...
end
ns.ChatMentionFilter = MentionFilter
if ChatFrame_AddMessageEventFilter then
  for _, ev in ipairs({ "CHAT_MSG_GUILD", "CHAT_MSG_OFFICER", "CHAT_MSG_PARTY", "CHAT_MSG_PARTY_LEADER",
    "CHAT_MSG_RAID", "CHAT_MSG_RAID_LEADER", "CHAT_MSG_RAID_WARNING" }) do
    ChatFrame_AddMessageEventFilter(ev, MentionFilter)
  end
end
function ns.ChatIncoming(channel, sender, msg)
  local o = Opt()
  PlayChatSound(o.sounds[channel], channel)
  if channel ~= "whisper" and o.mentions and ns.ChatMentions(msg) then
    PlayChatSound(o.sounds.mention, "mention")
    local who = ns.Short and ns.Short(Plain(sender) or "?") or sender
    if ns.Notify then
      ns.Notify("Mentioned in " .. CHANNELS[channel].label:lower(), who .. ": " .. PlainText(Plain(msg) or ""),
        "Interface\\Icons\\INV_Letter_15", { category = "mentions", kind = "chatwith", key = channel, revision = tostring(time()) })
    end
  end
end

local function FillChatNew(det)
  det:Reset("Interface\\Icons\\INV_Letter_15", nil, "New message", "Whisper a guildmate")
  local online = {}
  for name, r in pairs(ns.roster) do if r.online and name ~= ns.me then online[#online + 1] = name end end
  table.sort(online)
  local box = det:Field("To", "", 160)
  local function Start(name)
    name = ns.Member and ns.Member(name) or name
    if not name or name == "" then return ns.Print("Type a character name.") end
    ns.UI:OpenDetails("chatwith", "w:" .. name)
  end
  box.onEnter = function() Start(box:GetText()) end
  det:Buttons({ { "Start", function() Start(box:GetText()) end, accent = true } })
  if #online > 0 then
    det:Section("Online guildmates")
    local row = {}
    for i, name in ipairs(online) do
      if i > 30 then break end
      row[#row + 1] = { ns.Short and ns.Short(name) or name, function() Start(name) end }
      if #row == 3 then det:Buttons(row); row = {} end
    end
    if #row > 0 then det:Buttons(row) end
  end
  return true
end
local popOptsWin
local UpdateEnterBinding
function ns.RefreshPopoutChatSettings()
  if popOptsWin and popOptsWin:IsShown() and popOptsWin.Refresh then popOptsWin:Refresh() end
end

function ns.OpenPopoutChatSettings()
  if not popOptsWin then
    local K = ns.UIKit
    local C2 = ns.InterfaceColors
    popOptsWin = ns.InterfaceWindow("EPUGuildChatOptsPopup", UIParent, "Chat Settings", 420, 480)
    popOptsWin:SetMovable(true)
    popOptsWin:RegisterForDrag("LeftButton")
    popOptsWin:SetScript("OnDragStart", popOptsWin.StartMoving)
    popOptsWin:SetScript("OnDragStop", popOptsWin.StopMovingOrSizing)

    local scroll = CreateFrame("ScrollFrame", nil, popOptsWin)
    scroll:SetPoint("TOPLEFT", 12, -42)
    scroll:SetPoint("BOTTOMRIGHT", -12, 12)
    scroll:EnableMouseWheel(true)
    local child = CreateFrame("Frame", nil, scroll)
    child:SetWidth(388); child:SetHeight(200)
    scroll:SetScrollChild(child)
    scroll:SetScript("OnMouseWheel", function(self, delta)
      local maxV = math.max(0, child:GetHeight() - self:GetHeight())
      self:SetVerticalScroll(math.min(maxV, math.max(0, self:GetVerticalScroll() - delta * 36)))
    end)
    popOptsWin.scroll = scroll
    popOptsWin.child = child
    popOptsWin.pool = ns.NewWidgetPool(child)

    function popOptsWin:Refresh()
      local curScroll = self.scroll:GetVerticalScroll() or 0
      local pool = self.pool
      pool:ReleaseAll()

      local o = Opt()
      local c = ChatDB()
      local y = -4
      local function Check(on, text) return (on and "[x] " or "[ ] ") .. text end
      local function SyncUI()
        for _, w in pairs(Windows) do
          if w and w.Tabs then w:Tabs() end
          if w and w.Update then w:Update() end
        end
        if ns.RefreshChatBubble then ns.RefreshChatBubble() end
        if ns.UI and ns.UI:IsShown() then
          if ns.UI.details and ns.UI.details.kind == "chatsettings" then ns.UI:FillDetails() end
          ns.UI:Refresh()
        end
        self:Refresh()
      end
      local function Heading(text)
        y = y - 6
        local h = pool:Font(12, C2.gold)
        h:SetPoint("TOPLEFT", 4, y); h:SetText(text)
        y = y - 20
      end
      local function Row(btns)
        local x = 4
        for _, spec in ipairs(btns) do
          local b = pool:Button(spec[1], spec[2] or 180, 22)
          b:SetPoint("TOPLEFT", x, y)
          b:SetScript("OnClick", spec[3])
          x = x + (spec[2] or 180) + 6
        end
        y = y - 26
      end

      Heading("Sort Order")
      Row({
        { o.oldestFirst and "Messages: Oldest on top" or "Messages: Newest on top", 186, function()
          o.oldestFirst = not o.oldestFirst; ns.ChatColorsChanged(); SyncUI()
        end },
        { o.convOldestFirst and "Chats: Oldest first" or "Chats: Newest first", 186, function()
          o.convOldestFirst = not o.convOldestFirst; SyncUI()
        end },
      })

      Heading("Window & Behavior")
      Row({
        { "Tabs in one window", 186, function() o.windows = "tabs"; SyncUI() end },
        { "One window per person", 186, function() o.windows = "separate"; SyncUI() end },
      })
      Row({
        { Check(o.pop, "Open on whisper"), 186, function() o.pop = not o.pop; SyncUI() end },
        { Check(o.combat, "Tuck in combat"), 186, function() o.combat = not o.combat; SyncUI() end },
      })
      Row({
        { ns.ChatBoxAtBottom() and "Typing box: Bottom" or "Typing box: Top", 186, function()
          ns.SetChatBoxAtBottom(not ns.ChatBoxAtBottom()); SyncUI()
        end },
      })
      Row({
        { Check(o.fade, "Fade when idle"), 186, function() o.fade = not o.fade; SyncUI() end },
        { Check(o.typing, "Show/send typing..."), 186, function() o.typing = not o.typing; SyncUI() end },
      })
      Row({
        { Check(o.lineTimes, "Time on every line"), 186, function() o.lineTimes = not o.lineTimes; ns.ChatColorsChanged(); SyncUI() end },
        { Check(o.presence ~= false, "Guild online/offline"), 186, function() o.presence = o.presence == false; SyncUI() end },
      })
      Row({
        { Check(o.shareGuild ~= false, "Fill in missed guild chat from guildmates"), 378, function() o.shareGuild = o.shareGuild == false; SyncUI() end },
      })
      Row({
        { Check(o.enterToAddon, "Enter key -> EPU chat"), 240, function() o.enterToAddon = not o.enterToAddon; UpdateEnterBinding(); SyncUI() end },
      })

      Heading("Text")
      local fontLabel = "EPU (Inter)"
      for _, f in ipairs(ns.CHAT_FONTS or {}) do if f.value == (o.font or "epu") then fontLabel = f.label end end
      local _, fsize = ns.ChatFont()
      Row({
        { "Font: " .. fontLabel, 170, function(self)
          K.OpenMenu(self, ns.CHAT_FONTS, o.font or "epu", function(v) o.font = v or "epu"; ns.ChatColorsChanged(); SyncUI() end)
        end },
        { "A-", 40, function() o.size = math.max(9, fsize - 1); ns.ChatColorsChanged(); SyncUI() end },
        { "Size " .. fsize, 70, function() o.size = 12; ns.ChatColorsChanged(); SyncUI() end },
        { "A+", 40, function() o.size = math.min(22, fsize + 1); ns.ChatColorsChanged(); SyncUI() end },
      })
      Row({
        { Check(o.outline, "Outline"), 120, function() o.outline = not o.outline; ns.ChatColorsChanged(); SyncUI() end },
      })

      Heading("Channels (Keep, Pop-out, Color, Sound, Clear)")
      for _, k in ipairs(CHANNEL_ORDER) do
        if k ~= "officer" or CanOfficerChat() then
          local keep = ns.ChatKeep(k)
          local lbl = CHANNELS[k].short or "Whispers"
          local sndLbl = "Sound: Off"
          for _, snd in ipairs(ns.CHAT_SOUNDS or {}) do if snd.value == (o.sounds[k] or false) then sndLbl = "Snd: " .. snd.label end end
          local btns = {
            { Check(keep, lbl), 120, function() ns.SetChatKeep(k, not keep); SyncUI() end },
            { ChatColor(k, false) .. "Color|r", 54, function() ns.PickChatColor(k, false) end },
          }
          if k == "whisper" then
            btns[#btns + 1] = { ChatColor(k, true) .. "Sent|r", 50, function() ns.PickChatColor(k, true) end }
          elseif keep then
            local inPop = o.popTabs[k] ~= false
            btns[#btns + 1] = { Check(inPop, "Pop"), 74, function() o.popTabs[k] = not inPop; SyncUI() end }
          end
          btns[#btns + 1] = { sndLbl, 84, function(self)
            K.OpenMenu(self, ns.CHAT_SOUNDS, o.sounds[k] or false, function(v)
              o.sounds[k] = v or nil
              if v and PlaySound then pcall(PlaySound, v, "Master") end
              SyncUI()
            end)
          end }
          if #ns.ChatLog(k) > 0 then
            btns[#btns + 1] = { "Clr", 34, function() wipe(ns.ChatLog(k)); SyncUI() end }
          end
          Row(btns)
        end
      end
      if c and c.chatColors and next(c.chatColors) then
        Row({ { "Use the game's chat colors", 220, function() c.chatColors = nil; ns.ChatColorsChanged(); SyncUI() end } })
      end
      if c and c.chatkeep then
        Row({ { Check(c.chatkeep.replay ~= false, "Replay last hour after /reload"), 260, function()
          c.chatkeep.replay = c.chatkeep.replay == false; SyncUI()
        end } })
      end

      Heading("Mentions")
      local mSndLbl = "Sound: Off"
      for _, snd in ipairs(ns.CHAT_SOUNDS or {}) do if snd.value == (o.sounds.mention or false) then mSndLbl = "Sound: " .. snd.label end end
      Row({
        { Check(o.mentions, "Alert when mentioned"), 196, function() o.mentions = not o.mentions; SyncUI() end },
        { mSndLbl, 150, function(self)
          K.OpenMenu(self, ns.CHAT_SOUNDS, o.sounds.mention or false, function(v)
            o.sounds.mention = v or false
            if v and PlaySound then pcall(PlaySound, v, "Master") end
            SyncUI()
          end)
        end },
      })
      Row({
        { Check(o.mentionColor, "Color mentions"), 140, function() o.mentionColor = not o.mentionColor; ns.ChatColorsChanged(); SyncUI() end },
        { ChatColor("mention") .. "Color|r", 64, function() ns.PickChatColor("mention") end },
        { Check(o.mentionGame, "In game chat too"), 154, function() o.mentionGame = not o.mentionGame; SyncUI() end },
      })
      local wordBox = pool:Input(230, "Add mention word...", "word")
      wordBox:SetPoint("TOPLEFT", 4, y)
      local addWordBtn = pool:Button("+ Add Word", 110, 22)
      addWordBtn:SetPoint("LEFT", wordBox, "RIGHT", 6, 0)
      addWordBtn:SetScript("OnClick", function()
        local w = (wordBox:GetText() or ""):lower():match("^%s*(.-)%s*$")
        if w ~= "" then o.words = o.words or {}; o.words[w] = true; SyncUI() end
      end)
      y = y - 28
      local wList = {}
      for w in pairs(o.words or {}) do wList[#wList + 1] = w end
      table.sort(wList)
      if #wList > 0 then
        local wBtns = {}
        for _, w in ipairs(wList) do
          local wc = w
          wBtns[#wBtns + 1] = { wc .. " x", 90, function() o.words[wc] = nil; SyncUI() end }
          if #wBtns == 4 then Row(wBtns); wBtns = {} end
        end
        if #wBtns > 0 then Row(wBtns) end
      end

      if ns.ToggleLogWindow and ns.IsLogWindowEnabled then
        Heading("Customizable Log Windows")
        Row({
          { Check(ns.IsLogWindowEnabled("xp"), "XP & Rep"), 102, function() ns.ToggleLogWindow("xp"); SyncUI() end },
          { Check(ns.IsLogWindowEnabled("system"), "Server & Loot"), 118, function() ns.ToggleLogWindow("system"); SyncUI() end },
        })
        if ns.SetLogWindowsCombined and ns.IsLogWindowsCombined then
          Row({
            { Check(ns.IsLogWindowsCombined(), "Combine log windows into one tabbed window"), 310, function() ns.SetLogWindowsCombined(not ns.IsLogWindowsCombined()); SyncUI() end },
          })
        end
        if ns.OpenInfoBarsSettings then
          Row({
            { "Info Bars (/epu bars)", 140, function() ns.OpenInfoBarsSettings() end },
            { "Travel & QoL (/epu qol)", 140, function() if ns.OpenWorldQoLSettings then ns.OpenWorldQoLSettings() end end },
            { "Gold & Budget (/epu gold)", 150, function() if ns.OpenGoldTracker then ns.OpenGoldTracker() end end },
          })
        end
      end

      Heading("Custom Pop-out Tabs")
      local nameBox = pool:Input(230, "New tab name (e.g. Loot, City)...", "tabname")
      nameBox:SetPoint("TOPLEFT", 4, y)
      local addBtn = pool:Button("+ Add Tab", 110, 22)
      addBtn:SetPoint("LEFT", nameBox, "RIGHT", 6, 0)
      addBtn:SetScript("OnClick", function()
        local nm = (nameBox:GetText() or ""):match("^%s*(.-)%s*$")
        if nm == "" then return ns.Print("Enter a name for the custom tab.") end
        o.customTabs = o.customTabs or {}
        o.customTabs[#o.customTabs + 1] = { id = "t" .. time() .. math.random(10, 99), label = nm:sub(1, 14), sources = { system = true } }
        SyncUI()
      end)
      y = y - 28

      local STREAM_SOURCES = {
        { "xp", "XP & Rep" }, { "system", "Server & Loot" },
        { "whisper", "Whispers" }, { "guild", "Guild" }, { "officer", "Officer" },
        { "party", "Party" }, { "raid", "Raid" }, { "instance", "Instance / BG" },
        { "say", "Say" }, { "yell", "Yell" }, { "general", "General" },
        { "trade", "Trade" }, { "lfg", "LFG" }, { "defense", "LocalDefense" },
        { "worlddefense", "WorldDefense" },
      }
      local function OpenMultiSelect(anchorBtn, ct, keepOpen)
        if not popOptsWin.multiDrop then
          local catcher = CreateFrame("Button", nil, UIParent)
          catcher:SetAllPoints(UIParent)
          catcher:SetFrameStrata("DIALOG")
          catcher:Hide()
          local dd = CreateFrame("Frame", nil, catcher)
          dd:SetFrameStrata("DIALOG")
          dd:SetFrameLevel(catcher:GetFrameLevel() + 10)
          dd:SetWidth(210)
          dd:EnableMouse(true)
          catcher:SetScript("OnClick", function() dd:Hide(); catcher:Hide() end)
          popOptsWin:HookScript("OnHide", function() dd:Hide(); catcher:Hide() end)
          K.Tex(dd, "BACKGROUND", C2.bg or C2.panel):SetAllPoints()
          for _, side in ipairs({ { "TOPLEFT", "TOPRIGHT", true }, { "BOTTOMLEFT", "BOTTOMRIGHT", true }, { "TOPLEFT", "BOTTOMLEFT" }, { "TOPRIGHT", "BOTTOMRIGHT" } }) do
            local t = K.Tex(dd, "BORDER", C2.line)
            t:SetPoint(side[1]); t:SetPoint(side[2])
            if side[3] then t:SetHeight(1) else t:SetWidth(1) end
          end
          dd.pool = ns.NewWidgetPool(dd)
          dd.catcher = catcher
          popOptsWin.multiDrop = dd
        end
        local dd = popOptsWin.multiDrop
        if not keepOpen and dd:IsShown() and dd.tabId == ct.id then dd:Hide(); dd.catcher:Hide(); return end
        dd.tabId = ct.id
        dd.pool:ReleaseAll()
        local dy = -6
        for _, src in ipairs(STREAM_SOURCES) do
          local sk, sl = src[1], src[2]
          if sk ~= "officer" or CanOfficerChat() then
            local on = ct.sources and ct.sources[sk]
            local b = dd.pool:Button(Check(on, sl), 194, 20)
            b:SetPoint("TOPLEFT", 8, dy)
            b:SetScript("OnClick", function()
              ct.sources = ct.sources or {}
              ct.sources[sk] = not (ct.sources[sk] and true or false) and true or nil
              SyncUI()
              OpenMultiSelect(anchorBtn, ct, true)
            end)
            dy = dy - 22
          end
        end
        local done = dd.pool:Button("Done", 194, 20)
        done:SetPoint("TOPLEFT", 8, dy - 4)
        done:SetScript("OnClick", function() dd:Hide(); dd.catcher:Hide() end)
        dd:SetHeight(-dy + 32)
        if not keepOpen then
          dd:ClearAllPoints()
          dd:SetPoint("TOPLEFT", anchorBtn, "BOTTOMLEFT", 0, -2)
        end
        dd.catcher:Show()
        dd:Show()
      end

      for idx, ct in ipairs(o.customTabs or {}) do
        local iCopy, ctCopy = idx, ct
        local cnt = 0
        for _, v in pairs(ct.sources or {}) do if v then cnt = cnt + 1 end end
        local x = 4
        local lblBtn = pool:Button(ct.label, 140, 22)
        lblBtn:SetPoint("TOPLEFT", x, y)
        local dropBtn = pool:Button(string.format("Channels (%d) v", cnt), 150, 22)
        dropBtn:SetPoint("LEFT", lblBtn, "RIGHT", 6, 0)
        dropBtn:SetScript("OnClick", function(btn) OpenMultiSelect(btn, ctCopy) end)
        local delBtn = pool:Button("Delete", 74, 22)
        delBtn:SetPoint("LEFT", dropBtn, "RIGHT", 6, 0)
        delBtn:SetScript("OnClick", function()
          if popOptsWin.multiDrop then popOptsWin.multiDrop:Hide() end
          table.remove(o.customTabs, iCopy); SyncUI()
        end)
        y = y - 26
      end

      self.child:SetHeight(math.max(200, -y + 12))
      local maxV = math.max(0, self.child:GetHeight() - self.scroll:GetHeight())
      self.scroll:SetVerticalScroll(math.min(curScroll, maxV))
    end
  end
  popOptsWin:Refresh()
  popOptsWin:Show()
end

local enterBtn = CreateFrame("Button", "EPUGuildEnterKeyBtn", UIParent)
enterBtn:SetScript("OnClick", function()
  if not Opt().enterToAddon then return end
  if ns.OpenMessenger then
    ns.OpenMessenger()
    local w = Mgr
    if w and w.box then
      if not w.box:IsShown() then
        local st = MState()
        st.key = st.lastWhisper or (ns.ChatKeep("guild") and "guild") or st.key
        w:Update()
      end
      if w.box:IsShown() then w.box:SetFocus() end
    end
  end
end)

local enterBound = false
UpdateEnterBinding = function()
  if not SetOverrideBindingClick or not ClearOverrideBindings then return end
  if InCombatLockdown and InCombatLockdown() then return end
  local want = Opt().enterToAddon and true or false
  if want == enterBound then return end
  if enterBound then
    ClearOverrideBindings(enterBtn)
    enterBound = false
  end
  if want then
    SetOverrideBindingClick(enterBtn, false, "ENTER", "EPUGuildEnterKeyBtn")
    enterBound = true
  end
end

if ns.On then
  ns.On("PLAYER_LOGIN", UpdateEnterBinding)
  ns.On("PLAYER_REGEN_ENABLED", UpdateEnterBinding)
  ns.On("PLAYER_REGEN_DISABLED", function()
    if enterBound and ClearOverrideBindings and not (InCombatLockdown and InCombatLockdown()) then
      ClearOverrideBindings(enterBtn)
      enterBound = false
    end
  end)
end

local function FillChatSettings(det)
  local c = ChatDB()
  local o = Opt()
  local UI = ns.UI
  local K = ns.UIKit
  local function Again()
    local y = det.scroll and det.scroll.GetVerticalScroll and det.scroll:GetVerticalScroll() or 0
    UI:FillDetails(); UI:Refresh()
    if popOptsWin and popOptsWin:IsShown() then popOptsWin:Refresh() end
    if det.scroll and det.scroll.SetVerticalScroll and det.body then
      local maxV = math.max(0, (det.body:GetHeight() or 0) - (det.scroll:GetHeight() or 0))
      det.scroll:SetVerticalScroll(math.min(y, maxV))
    end
  end
  local function Check(on, text) return (on and "[x] " or "[ ] ") .. text end
  det:Reset("Interface\\Icons\\INV_Misc_Gear_01", nil, "Chat settings", "Saved on this PC only and never shared with the guild")
  det:Section("Windows")
  det:Buttons({ { "Tabs in one window", function() o.windows = "tabs"; Again() end, on = o.windows == "tabs",
      tip = "Whispers share one window with tabs for each chat" },
    { "One window per person", function() o.windows = "separate"; Again() end, on = o.windows == "separate",
      tip = "Each person you whisper gets a window of their own; guild, party and raid stay in the tabbed window" } })
  det:Buttons({ { Check(o.pop, "Open a window when a whisper arrives"), function() o.pop = not o.pop; Again() end } })
  det:Buttons({ { Check(o.combat, "Tuck windows into the bubble during combat"), function() o.combat = not o.combat; Again() end,
      tip = "They come back when combat ends" } })
  det:Buttons({ { Check(o.fade, "Fade windows when the mouse is elsewhere"), function() o.fade = not o.fade; Again() end } })
  det:Buttons({ { Check(o.typing, "Show and send \"typing...\" (EPU users)"), function() o.typing = not o.typing; Again() end } })
  det:Buttons({ { Check(o.lineTimes, "Show the time on every message"), function() o.lineTimes = not o.lineTimes; ns.ChatColorsChanged(); Again() end,
      tip = "Otherwise the time shows once for each group of messages" } })
  det:Buttons({ { Check(o.shareGuild ~= false, "Fill in guild chat I missed from guildmates who use EPU"), function()
      o.shareGuild = o.shareGuild == false; Again() end,
    tip = "When you log in, EPU asks guildmates who use it for the guild chat you missed (up to a day), and answers them the same way. Only guild chat; officer chat is never shared." } })
  det:Buttons({ { Check(o.presence ~= false, "Show guildmates coming online and going offline in Guild chat"), function()
    o.presence = o.presence == false; Again() end } })
  det:Section("Text")
  local fontLabel = "EPU (Inter)"
  for _, f in ipairs(ns.CHAT_FONTS) do if f.value == (o.font or "epu") then fontLabel = f.label end end
  local _, size = ns.ChatFont()
  det:Buttons({ { "Font: " .. fontLabel, function(self)
      K.OpenMenu(self, ns.CHAT_FONTS, o.font or "epu", function(v) o.font = v or "epu"; ns.ChatColorsChanged(); Again() end)
    end, tip = "The font for messages in EPU's chat" },
    { "A-", function() o.size = math.max(9, size - 1); ns.ChatColorsChanged(); Again() end, tip = "Smaller text" },
    { "Size " .. size, function() o.size = 12; ns.ChatColorsChanged(); Again() end, tip = "Click to go back to 12" },
    { "A+", function() o.size = math.min(22, size + 1); ns.ChatColorsChanged(); Again() end, tip = "Bigger text" },
    { Check(o.outline, "Outline"), function() o.outline = not o.outline; ns.ChatColorsChanged(); Again() end,
      tip = "A thin dark edge around letters; easier to read on busy backgrounds" } })
  det.textFont = { ns.ChatFont() }
  det:Text("|cffffffffSample Name|r  |cff88888822:30|r\n" .. ChatColor("guild", false) .. "This is how messages will look.|r")
  det.textFont = nil
  det:Section("Chats to keep, colors and sounds")
  for _, k in ipairs(CHANNEL_ORDER) do
    if k ~= "officer" or CanOfficerChat() then
      local keep = ns.ChatKeep(k)
      local specs = { { Check(keep, CHANNELS[k].short or "Whispers"), function() ns.SetChatKeep(k, not keep); Again() end,
        tip = "Save " .. CHANNELS[k].label:lower() .. " on this PC" } }
      specs[#specs + 1] = { ChatColor(k, false) .. "Color|r", function() ns.PickChatColor(k, false) end,
        tip = "Pick a color for " .. CHANNELS[k].label:lower() .. " in EPU. Right now: " .. (select(4, ns.ChatColorRGB(k, false)) and "your own color" or "the game's chat color") }
      if k == "whisper" then
        specs[#specs + 1] = { ChatColor(k, true) .. "Sent|r", function() ns.PickChatColor(k, true) end, tip = "Color for whispers you send" }
      elseif keep then
        local inPop = o.popTabs[k] ~= false
        specs[#specs + 1] = { Check(inPop, "Pop-out"), function()
          o.popTabs[k] = not inPop; if ns.RefreshChatBubble then ns.RefreshChatBubble() end
          for _, w in pairs(Windows) do if w and w.Tabs then w:Tabs() end end
          Again()
        end, tip = "Show " .. CHANNELS[k].label:lower() .. " as a tab in the pop-out Messenger window" }
      end
      local soundLabel = "Sound: Off"
      for _, snd in ipairs(ns.CHAT_SOUNDS) do if snd.value == (o.sounds[k] or false) then soundLabel = "Sound: " .. snd.label end end
      specs[#specs + 1] = { soundLabel, function(self)
        K.OpenMenu(self, ns.CHAT_SOUNDS, o.sounds[k] or false, function(v)
          o.sounds[k] = v or nil
          if v and PlaySound then pcall(PlaySound, v, "Master") end
          Again()
        end)
      end, tip = "Play a sound when a message arrives in " .. CHANNELS[k].label:lower() }
      if #ns.ChatLog(k) > 0 then
        specs[#specs + 1] = { "Clear", function() wipe(ns.ChatLog(k)); Again() end,
          tip = "Delete saved " .. CHANNELS[k].label:lower() .. " from this PC" }
      end
      det:Buttons(specs)
    end
  end
  det:Buttons({ { Check(c.chatkeep.replay ~= false, "Show the last hour after a reload"), function()
    c.chatkeep.replay = c.chatkeep.replay == false; Again() end } })
  det:Buttons({
    { o.oldestFirst and "Messages: Oldest on top" or "Messages: Newest on top", function()
      o.oldestFirst = not o.oldestFirst; ns.ChatColorsChanged(); Again()
    end, tip = "Flip message direction in Chat and the pop-out Messenger" },
    { o.convOldestFirst and "Conversations: Oldest first" or "Conversations: Newest first", function()
      o.convOldestFirst = not o.convOldestFirst; Again()
    end, tip = "Flip whisper conversation order in the Chat sidebar" },
  })
  det:Buttons({
    { ns.ChatBoxAtBottom() and "Pop-out typing box: Bottom" or "Pop-out typing box: Top", function()
      ns.SetChatBoxAtBottom(not ns.ChatBoxAtBottom()); Again()
    end, tip = "Put the typing box at the top of the pop-out Messenger, under the tabs, or at the bottom" },
  })
  -- people with their own color
  local people = {}
  for k2 in pairs(c.chatColors or {}) do if k2:sub(1, 2) == "w:" then people[#people + 1] = k2:sub(3) end end
  table.sort(people)
  if #people > 0 then
    det:Text("People with their own color:", nil)
    local row = {}
    for _, who in ipairs(people) do
      row[#row + 1] = { ChatColor("whisper", false, who) .. (ns.Short and ns.Short(who) or who) .. "|r  x", function() ns.ClearPersonColor(who) end,
        tip = "Back to the normal whisper color" }
      if #row == 3 then det:Buttons(row); row = {} end
    end
    if #row > 0 then det:Buttons(row) end
  end
  if c.chatColors and next(c.chatColors) then
    det:Buttons({ { "Use the game's chat colors", function() c.chatColors = nil; ns.ChatColorsChanged() end,
      tip = "Forget every color picked here, including people's, and follow the game's chat colors again" } })
  end
  det:Section("Mentions")
  local soundLabel = "Sound: Off"
  for _, snd in ipairs(ns.CHAT_SOUNDS) do if snd.value == (o.sounds.mention or false) then soundLabel = "Sound: " .. snd.label end end
  det:Buttons({ { Check(o.mentions, "Alert me when my name comes up"), function() o.mentions = not o.mentions; Again() end,
      tip = "In guild, officer, party or raid chat. Uses your characters' first names and the words below." },
    { soundLabel, function(self)
      K.OpenMenu(self, ns.CHAT_SOUNDS, o.sounds.mention or false, function(v)
        o.sounds.mention = v or false
        if v and PlaySound then pcall(PlaySound, v, "Master") end
        Again()
      end)
    end } })
  det:Buttons({ { Check(o.mentionColor, "Color those messages"), function() o.mentionColor = not o.mentionColor; ns.ChatColorsChanged(); Again() end,
      tip = "Messages that mention you stand out in EPU's chat" },
    { ChatColor("mention") .. "Mention color|r", function() ns.PickChatColor("mention") end, tip = "Pick the color" },
    { Check(o.mentionGame, "In the game's chat too"), function() o.mentionGame = not o.mentionGame; Again() end,
      tip = "Also color them in the game's own chat windows" } })
  local words = {}
  for w in pairs(o.words) do words[#words + 1] = w end
  table.sort(words)
  if #words > 0 then
    local row = {}
    for _, w in ipairs(words) do
      row[#row + 1] = { w .. "  x", function() o.words[w] = nil; Again() end, tip = "Stop alerting on this word" }
      if #row == 4 then det:Buttons(row); row = {} end
    end
    if #row > 0 then det:Buttons(row) end
  end
  local box = det:Field("Also alert on", "", 140)
  local function AddWord()
    local w = (box:GetText() or ""):lower():gsub("^%s+", ""):gsub("%s+$", "")
    if #w >= 2 and #w <= 30 then o.words[w] = true end
    Again()
  end
  box.onEnter = AddWord
  det:Buttons({ { "Add word", AddWord } })
  det:Text("Colors follow the game's chat colors unless you pick your own. Battle.net whispers aren't kept, and messages the game hides in combat are saved as a placeholder.", nil)
  return true
end
function ns.ClearPersonColor(who)
  local c = ChatDB()
  if c and c.chatColors then c.chatColors["w:" .. who] = nil end
  ns.ChatColorsChanged()
end
function ns.HasPersonColor(who)
  local c = ChatDB()
  return c ~= nil and c.chatColors ~= nil and c.chatColors["w:" .. who] ~= nil
end
function ns.ChatColorsChanged()
  local UI = ns.UI
  if UI and UI:IsShown() then
    if UI.details:IsShown() and (UI.details.kind == "chatsettings" or UI.details.kind == "chatwith") then UI:FillDetails() end
    UI:Refresh()
  end
  if Mgr and Mgr:IsShown() then Mgr:Update() end
end
-- who: pick a color for one person's whispers instead of a whole chat
function ns.PickChatColor(channel, out, who)
  if not ColorPickerFrame then return ns.Print("This game client has no color picker.") end
  local key = who and ("w:" .. who) or ColorKey(channel, out)
  local r, g, b = ns.ChatColorRGB(channel, out, who)
  local function Save(nr, ng, nb)
    local c = ChatDB()
    c.chatColors = c.chatColors or {}
    c.chatColors[key] = { nr, ng, nb }
    ns.ChatColorsChanged()
  end
  local function Current()
    local nr, ng, nb = ColorPickerFrame:GetColorRGB()
    Save(nr, ng, nb)
  end
  local function Cancel(prev)
    if type(prev) == "table" and prev.r then Save(prev.r, prev.g, prev.b) else Save(r, g, b) end
  end
  if ColorPickerFrame.SetupColorPickerAndShow then
    ColorPickerFrame:SetupColorPickerAndShow({ r = r, g = g, b = b, hasOpacity = false,
      swatchFunc = Current, cancelFunc = function() Save(r, g, b) end })
  else
    ColorPickerFrame.hasOpacity = false
    ColorPickerFrame.previousValues = { r = r, g = g, b = b }
    ColorPickerFrame.func, ColorPickerFrame.cancelFunc = Current, Cancel
    ColorPickerFrame:SetColorRGB(r, g, b)
    ColorPickerFrame:Hide(); ColorPickerFrame:Show()
  end
end
local fillBefore = ns.FillCommunityDetails
ns.FillCommunityDetails = function(kind, key, det)
  if kind == "chatwith" then return FillChatWith(det, key) end
  if kind == "chatnew" then return FillChatNew(det) end
  if kind == "chatsettings" then return FillChatSettings(det) end
  if kind == "chathistory" then ns.ShowChatHistory(key); return true end
  return fillBefore(kind, key, det)
end
