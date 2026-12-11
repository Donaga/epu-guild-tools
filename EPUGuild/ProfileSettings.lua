-- Reviewed, character-only UI settings. This module never imports role grants,
-- account/helper identities, notes, bookmarks, locations or arbitrary commands.
local _,ns=...
local HEADER="EPU-UI-PROFILE:1"
local MAX_BYTES,MAX_ROWS=4096,32
local specs={
  {id="recipes.online",label="Recipes: online crafters",page="recipes",key="online",kind="bool"},
  {id="recipes.designated",label="Recipes: guild crafters",page="recipes",key="designated",kind="bool"},
  {id="recipes.skillup",label="Recipes: skill-ups",page="recipes",key="skillup",kind="bool"},
  {id="recipes.usable",label="Recipes: usable now",page="recipes",key="usable",kind="bool"},
  {id="recipes.showExcluded",label="Recipes: show excluded",page="recipes",key="showExcluded",kind="bool"},
  {id="recipes.level",label="Recipes: required-level filter",page="recipes",key="level",kind="level"},
  {id="activities.kind",label="Activities: board",page="activities",key="kind",kind="board"},
  {id="activities.mine",label="Activities: mine only",page="activities",key="mine",kind="bool"},
  {id="activities.near",label="Activities: near my level",page="activities",key="near",kind="bool"},
  {id="notices.mode",label="Notifications: delivery mode",key="mode",kind="mode",default="instant"},
  {id="notices.sound",label="Notifications: sound",key="sound",kind="bool",default=true},
  {id="notices.reminderMinutes",label="Notifications: reminder lead (minutes)",key="reminderMinutes",kind="minutes",default=15},
}
local byID={};for _,spec in ipairs(specs) do byID[spec.id]=spec end
local pending
local function Readable(value) return not (issecretvalue and issecretvalue(value)) end
local function Valid(spec,value)
  if spec.kind=="bool" then return type(value)=="boolean" end
  if spec.kind=="minutes" then return type(value)=="number" and value==value and value%1==0 and value>=5 and value<=120 end
  if spec.kind=="mode" then return value=="instant" or value=="digest" or value=="off" end
  if spec.page and ns.ValidatePageFilterValue then return ns.ValidatePageFilterValue(spec.page,spec.key,value) end
  return false
end
local function Available()
  if type(ns.cdb)~="table" or not ns.GuildKey() then return false,"Log into a guild character first." end
  local filters=ns.cdb.pageFilters
  if type(filters)=="table" and filters.version~=1 then return false,"Update the addon before importing a newer filter format." end
  return true
end
local function Current(spec)
  local value
  if spec.page then
    local live=ns.UI and ns.UI.state and ns.UI.state[spec.page]
    if live then value=live[spec.key]
    else local saved={};if ns.LoadPageFilters(spec.page,saved) then value=saved[spec.key] end end
    local valid,normalized=ns.ValidatePageFilterValue(spec.page,spec.key,value)
    if valid then return normalized end
    return nil
  end
  local notices=ns.cdb and ns.cdb.community and ns.cdb.community[ns.GuildKey()]
  value=notices and notices[spec.key]
  if value~=nil and Readable(value) and Valid(spec,value) then return value end
  return spec.default
end
local function Format(value)
  if value==nil then return "@default" end
  if type(value)=="boolean" then return value and "true" or "false" end
  return tostring(value)
end
local function Fingerprint()
  local out={};for _,spec in ipairs(specs) do out[#out+1]=spec.id.."="..Format(Current(spec)) end
  return table.concat(out,"\n")
end
function ns.ExportSettingsProfile()
  local ok,reason=Available();if not ok then return nil,reason end
  return HEADER.."\n"..Fingerprint()
end
function ns.SettingsProfilePreset(name)
  local presets={
    member={['recipes.online']=true,['recipes.usable']=true,['recipes.level']='mine',['activities.kind']='events',['activities.near']=true,['notices.mode']='instant'},
    officer={['recipes.online']=false,['recipes.designated']=true,['recipes.usable']=false,['recipes.level']='@default',['activities.kind']='events',['activities.mine']=false,['notices.mode']='digest'},
    helper={['recipes.online']=false,['recipes.usable']=false,['activities.kind']='events',['activities.mine']=false,['notices.mode']='digest',['notices.sound']=false},
  }
  local preset=presets[name];if not preset then return end
  local lines={HEADER};for _,spec in ipairs(specs) do if preset[spec.id]~=nil then lines[#lines+1]=spec.id.."="..Format(preset[spec.id]) end end
  return table.concat(lines,"\n")
end
local function Parse(text)
  if not ns.IsReadableString(text) or #text>MAX_BYTES then return nil,"Use an EPU UI profile up to 4 KB." end
  text=text:gsub("\r\n","\n"):gsub("\r","\n")
  local header,body=text:match("^([^\n]+)\n(.*)$")
  if header~=HEADER then return nil,"Unsupported profile format. Use EPU-UI-PROFILE:1; newer formats are not imported." end
  local rows,seen={},{}
  for line in body:gmatch("[^\n]+") do
    local id,raw=line:match("^([%w%.]+)=([^=]+)$")
    local spec=id and byID[id]
    if not spec or seen[id] then return nil,"Profile has an unknown or duplicate setting. Nothing was changed." end
    local value
    if raw=="@default" then
      if spec.page then local valid;valid,value=ns.ValidatePageFilterValue(spec.page,spec.key,nil);if not valid then return nil,"Unsupported setting." end
      else value=spec.default end
    elseif spec.kind=="bool" then
      if raw~="true" and raw~="false" then return nil,"Profile has an invalid value. Nothing was changed." end
      value=raw=="true"
    elseif spec.kind=="minutes" or spec.kind=="level" and raw:match("^%d+$") then value=tonumber(raw)
    else value=raw end
    if not Readable(value) or not (value==nil and spec.page or Valid(spec,value)) then return nil,"Profile has an invalid value. Nothing was changed." end
    rows[#rows+1]={id=id,spec=spec,value=value};seen[id]=true
    if #rows>MAX_ROWS then return nil,"Too many profile settings." end
  end
  if #rows==0 then return nil,"The profile contains no supported settings." end
  return rows
end
function ns.InvalidateSettingsProfilePreview(report)
  if not report or pending and pending.report==report then pending=nil end
end
function ns.PreviewSettingsProfile(text)
  pending=nil
  local ok,reason=Available();if not ok then return nil,reason end
  local values;values,reason=Parse(text);if not values then return nil,reason end
  local report={rows={},scope="Current character UI preferences only; presets do not grant officer/helper permissions."}
  for _,entry in ipairs(values) do
    local before=Current(entry.spec)
    report.rows[#report.rows+1]={id=entry.id,label=entry.spec.label,before=before,after=entry.value,
      beforeText=Format(before),afterText=Format(entry.value),changed=before~=entry.value}
  end
  pending={report=report,values=values,character=ns.cdb,guild=ns.GuildKey(),fingerprint=Fingerprint()}
  return report
end
local function Clone(value,seen)
  if type(value)~="table" then return value end
  seen=seen or {};if seen[value] then return seen[value] end
  local copy={};seen[value]=copy;for key,item in pairs(value) do copy[key]=Clone(item,seen) end;return copy
end
function ns.ApplySettingsProfile(report,selected)
  local ok,reason=Available();if not ok then return false,reason end
  if not pending or pending.report~=report or pending.character~=ns.cdb or pending.guild~=ns.GuildKey() or pending.fingerprint~=Fingerprint() or (pending.window and not pending.window:IsShown()) then
    return false,"Preview expired or preferences changed. Preview again before applying."
  end
  if type(selected)~="table" then return false,"Select the individual settings to apply." end
  local entries={};for _,entry in ipairs(pending.values) do entries[entry.id]=entry end
  local chosen,count={},0
  for id,on in pairs(selected) do
    if not entries[id] or type(on)~="boolean" then return false,"Select only reviewed settings." end
    if on then chosen[id]=true;count=count+1 end
  end
  if count==0 then return false,"Select at least one setting; nothing was changed." end
  local pages={}
  for _,entry in ipairs(pending.values) do if chosen[entry.id] and entry.spec.page then
    local page=entry.spec.page
    if not pages[page] then
      pages[page]={};ns.LoadPageFilters(page,pages[page])
      local live=ns.UI and ns.UI.state and ns.UI.state[page]
      if live then for key,value in pairs(live) do pages[page][key]=value end end
    end
    pages[page][entry.spec.key]=entry.value
  end end
  local original=ns.cdb.pageFilters;if next(pages) then ns.cdb.pageFilters=Clone(original) end
  for page,values in pairs(pages) do
    local saved,result=pcall(ns.SavePageFilters,page,values)
    if not saved or not result then ns.cdb.pageFilters=original;return false,"Could not save preferences; previous saved filters were restored." end
  end
  for _,entry in ipairs(pending.values) do if chosen[entry.id] then
    local spec=entry.spec
    if spec.page then
      local live=ns.UI and ns.UI.state and ns.UI.state[spec.page];if live then live[spec.key]=entry.value end
    else local notices=ns.CommunityState();notices[spec.key]=entry.value end
  end end
  pending=nil
  if next(pages) and ns.UI and ns.UI.Refresh then ns.UI:Refresh() end
  return true,count
end

local window
function ns.ShowSettingsProfiles()
  if not window then
    local w=ns.InterfaceWindow("EPUGuildSettingsProfiles",UIParent,"Safe UI profiles",720,650);window=w
    w.rows={};w.selected={};w.page=1
    local function Button(label,width,x,y,action)
      local b=ns.InterfaceButton(w,label,width,24);b:SetPoint("TOPLEFT",x,y);b:SetScript("OnClick",action);return b
    end
    local function Text(value,x,y,width,height)
      local f=ns.InterfaceFont(w,12,ns.InterfaceColors.muted);f:SetPoint("TOPLEFT",x,y);f:SetWidth(width);f:SetHeight(height);f:SetWordWrap(true);f:SetText(value);return f
    end
    w.scope=Text("Current character UI preferences only. Role presets do not grant officer/helper permissions.",20,-44,680,32)
    w.inputScroll=CreateFrame("ScrollFrame",nil,w,"UIPanelScrollFrameTemplate")
    w.inputScroll:SetPoint("TOPLEFT",20,-84);w.inputScroll:SetSize(660,84)
    w.input=ns.InterfaceInput(w.inputScroll,660,"Paste a safe EPU UI profile, or choose a preset below.")
    w.input:SetPoint("TOPLEFT",0,0);w.input:SetMultiLine(true);w.input:SetHeight(84);w.input:SetMaxLetters(MAX_BYTES);w.input:SetJustifyV("TOP")
    w.input.ph:ClearAllPoints();w.input.ph:SetPoint("TOPLEFT",6,-6);w.input.ph:SetPoint("TOPRIGHT",-6,-6)
    w.inputScroll:SetScrollChild(w.input)
    w.status=Text("Preview first, then select each setting you want to apply. Nothing starts selected.",20,-232,680,38)
    function w:ClearPreview()
      ns.InvalidateSettingsProfilePreview(self.report);self.report=nil;self.selected={};self.page=1
      for _,row in ipairs(self.rows) do row.button:Hide();row.text:Hide() end
      if self.apply then self.apply:SetEnabled(false) end
    end
    function w:Refresh()
      local rows=self.report and self.report.rows or {};local pages=math.max(1,math.ceil(#rows/7));self.page=math.max(1,math.min(self.page,pages))
      for i=1,7 do
        local controls=self.rows[i]
        if not controls then
          controls={};controls.button=Button("Select",84,20,-280-(i-1)*38,function() end)
          controls.text=Text("",114,-280-(i-1)*38,586,36);self.rows[i]=controls
        end
        local row=rows[(self.page-1)*7+i];controls.button:SetShown(row~=nil);controls.text:SetShown(row~=nil)
        if row then
          local id=row.id;controls.button.settingID=id
          controls.button:SetLabel(self.selected[id] and "Selected" or "Select");controls.button:SetOn(self.selected[id]==true)
          controls.button:SetScript("OnClick",function() self.selected[id]=not self.selected[id];self:Refresh() end)
          controls.text:SetText(row.label..": "..row.beforeText.." -> "..row.afterText..(row.changed and "" or " (same)"))
        else controls.button.settingID=nil;controls.button:SetScript("OnClick",nil) end
      end
      local count=0;for _,on in pairs(self.selected) do if on then count=count+1 end end
      self.apply:SetEnabled(self.report~=nil and count>0);self.apply:SetLabel("Apply selected ("..count..")")
      self.counter:SetText(self.page.." / "..pages.." pages")
    end
    function w:Preview()
      self:ClearPreview()
      local report,reason=ns.PreviewSettingsProfile(self.input:GetText());self.report=report
      if pending and pending.report==report then pending.window=self end
      self.status:SetText(report and "Review every change. Select only the settings you want; Apply does not change permissions or helper setup." or reason)
      self:Refresh()
    end
    local function Preset(name)
      w.input:SetText(ns.SettingsProfilePreset(name));w:Preview()
    end
    w.member=Button("Member UI",110,20,-180,function() Preset("member") end)
    w.officer=Button("Officer UI",110,138,-180,function() Preset("officer") end)
    w.helper=Button("Helper UI",110,256,-180,function() Preset("helper") end)
    w.export=Button("Export mine",130,374,-180,function()
      local value,reason=ns.ExportSettingsProfile()
      if not value then w.status:SetText(reason);return end
      w.input:SetText(value);w.inputScroll:SetVerticalScroll(0);w.input:SetFocus();w.input:HighlightText();w.status:SetText("Only supported UI settings are included. Copy with Ctrl+C; sharing is manual.")
    end)
    w.preview=Button("Preview pasted settings",180,512,-180,function() w:Preview() end)
    w.preview:SetWidth(188)
    w.previous=Button("Previous",90,20,-556,function() w.page=math.max(1,w.page-1);w:Refresh() end)
    w.next=Button("Next",90,118,-556,function() if w.report and w.page*7<#w.report.rows then w.page=w.page+1 end;w:Refresh() end)
    w.counter=Text("",218,-560,180,24)
    w.apply=Button("Apply selected (0)",190,510,-556,function()
      local ok,result=ns.ApplySettingsProfile(w.report,w.selected)
      w.status:SetText(ok and (result.." selected setting(s) applied to this character.") or result)
      if ok then w:ClearPreview();w:Refresh() end
    end)
    w.apply:SetEnabled(false)
    w.limits=Text("v1 supports recipe/activity filters and notification UI preferences. Market filters, quiet hours, mutes, bookmarks and private/helper data are excluded. No automatic backup is created.",20,-594,680,42)
    w.input.onChange=function(self)
      local text=self:GetText();local _,lines=text:gsub("\n","")
      self:SetHeight(math.max(84,20*(2+lines+math.ceil(#text/80))))
      w:ClearPreview();w.status:SetText("Text changed. Preview again before selecting settings.")
    end
    w:SetScript("OnHide",function() w:ClearPreview() end)
  end
  window:Show();window:ClearPreview();window:Refresh()
end
local originalSlash=SlashCmdList.EPUGUILD
SlashCmdList.EPUGUILD=function(text)
  if type(text)=="string" and text:match("^%s*(.-)%s*$"):lower()=="profiles" then ns.ShowSettingsProfiles();return end
  return originalSlash(text)
end
