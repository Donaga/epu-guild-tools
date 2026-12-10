-- Opt-in EPU text sizing. No frame-tree traversal, global hooks or shared font objects.
local _,ns=...
local sizes={standard=0,large=2,larger=4}
local choices={{id='standard',label='Standard'},{id='large',label='Large'},{id='larger',label='Larger'}}
local window
local function Public(v) return not (issecretvalue and issecretvalue(v)) end
local function Choice(v) return Public(v) and type(v)=='string' and sizes[v]~=nil end
local function Saved()
  local saved=type(ns.cdb)=='table' and ns.cdb.readability
  return type(saved)=='table' and saved.version==1 and saved or nil
end
function ns.ReadabilitySize()
  local saved=Saved(); return saved and Choice(saved.textSize) and saved.textSize or 'standard'
end
function ns.ReadabilityFontSize(base)
  if not Public(base) or type(base)~='number' or base~=base or base<6 or base>64 then base=12 end
  return base+sizes[ns.ReadabilitySize()]
end
function ns.SetReadabilitySize(size)
  if not Choice(size) or type(ns.cdb)~='table' then return false end
  local previous=ns.cdb.readability
  if type(previous)=='table' and previous.version~=1 then return false end
  local next={};for k,v in pairs(type(previous)=='table' and previous or {}) do next[k]=v end
  next.version,next.textSize=1,size;ns.cdb.readability=next
  if window and window:IsShown() then window:Refresh() end
  -- Root may install one explicit refresh hook for participating EPU panels.
  if type(ns.ReadabilityChanged)=='function' then ns.ReadabilityChanged() end
  return true
end

function ns.ReadabilityContrast()
  local saved=Saved()
  return saved and Public(saved.contrast) and saved.contrast=='high' and 'high' or 'standard'
end
function ns.SetReadabilityContrast(value)
  if not Public(value) or (value~='high' and value~='standard') or type(ns.cdb)~='table' then return false end
  local previous=ns.cdb.readability
  if type(previous)=='table' and previous.version~=1 then return false end
  local next={};for k,v in pairs(type(previous)=='table' and previous or {}) do next[k]=v end
  next.version,next.contrast=1,value;ns.cdb.readability=next
  if ns.MainContrastChanged then ns.MainContrastChanged() end
  if window and window:IsShown() then window:Refresh() end
  return true
end

-- Explicitly supplied EPU widget only. Retain the font file/flags already chosen
-- by InterfaceFont/Button/Input, including its locale or failed-font fallback.
function ns.ApplyReadabilityFont(widget,base)
  if not widget or type(widget.GetFont)~='function' or type(widget.SetFont)~='function' then return false end
  if type(widget.IsProtected)=='function' then
    local ok,protected=pcall(widget.IsProtected,widget)
    if not ok or not Public(protected) or protected then return false end
  end
  local ok,path,_,flags=pcall(widget.GetFont,widget)
  if not ok or not Public(path) or type(path)~='string' or path=='' or not Public(flags) then return false end
  local applied,result=pcall(widget.SetFont,widget,path,ns.ReadabilityFontSize(base),flags or '')
  return applied and result~=false
end
function ns.ReadabilityFont(parent,base,color,layer,heading)
  local font=ns.InterfaceFont(parent,base,color,layer,heading)
  ns.ApplyReadabilityFont(font,base or 12)
  return font
end
function ns.ReadabilityButton(parent,label,width,height,style)
  local button=ns.InterfaceButton(parent,label,width,height,style)
  ns.ApplyReadabilityFont(button.text,12)
  return button
end
function ns.ReadabilityInput(parent,width,placeholder,numeric)
  local input=ns.InterfaceInput(parent,width,placeholder,numeric)
  ns.ApplyReadabilityFont(input,12); ns.ApplyReadabilityFont(input.ph,11)
  return input
end

local stateText={pending='Pending',open='Pending',approved='Approved',filled='Filled (recorded)',
  rejected='Rejected',cancelled='Cancelled',scheduled='Scheduled',unknown='Unknown',
  stale='Stale evidence',recorded='Recorded, not live verified',missing='Missing',held='Held'}
function ns.ReadabilityStateLabel(state)
  return Public(state) and type(state)=='string' and stateText[state] or 'Unknown'
end
-- Callers supply semantics and value text. Numbers identify series without color;
-- the chart owner must place the same numbers on series/marks to complete the link.
function ns.ReadabilityLegendRows(series)
  local rows={}
  for i,s in ipairs(type(series)=='table' and series or {}) do
    if i>20 then return rows,true end
    if type(s)=='table' and Public(s.label) and type(s.label)=='string' then
      local label=s.label:gsub('|c%x%x%x%x%x%x%x%x',''):gsub('|r','')
      local value=Public(s.valueText) and type(s.valueText)=='string' and s.valueText:gsub('|c%x%x%x%x%x%x%x%x',''):gsub('|r','') or ''
      rows[#rows+1]={marker=tostring(i),label=label,text=i..'. '..label..(value~='' and (': '..value) or '')}
    end
  end
  return rows,false
end

function ns.OpenReadabilitySettings()
  if not window then
    local w=ns.InterfaceWindow('EPUGuildReadability',UIParent,'Reading text size',560,610); window=w
    w.fontRows={}; w.buttons={}
    local function Track(font,base) w.fontRows[#w.fontRows+1]={font=font,base=base}; return font end
    Track(w.TitleText,16)
    local function Text(key,base,y,height,text)
      local f=Track(ns.ReadabilityFont(w,base,ns.InterfaceColors.text),base)
      f:SetPoint('TOPLEFT',18,-y); f:SetWidth(524); f:SetHeight(height)
      f:SetWordWrap(true); f:SetNonSpaceWrap(true); f:SetJustifyV('TOP'); f:SetText(text or ''); w[key]=f
    end
    Text('scope',12,48,64,'Text size applies to the main EPU window and Gold Tracker. Contrast applies only to participating main controls. Independent panels keep their settings.')
    for i,choice in ipairs(choices) do
      local id=choice.id
      local b=ns.ReadabilityButton(w,choice.label,164,32)
      b:SetPoint('TOPLEFT',18+(i-1)*174,-120); Track(b.text,12); w.buttons[id]=b
      b:SetScript('OnClick',function()
        if not ns.SetReadabilitySize(id) then w.selection:SetText('Preference unavailable; existing saved settings were kept.') end
      end)
    end
    Text('selection',14,166,28)
    Text('sample',14,204,48,'Reading sample: guild supplies, quests, and recorded deliveries.')
    Text('states',12,264,64,ns.ReadabilityStateLabel('pending')..': waiting for review\n'..ns.ReadabilityStateLabel('unknown')..': evidence not available')
    w.input=ns.ReadabilityInput(w,524,'Type a sample: names, accents, or your language')
    w.input:SetPoint('TOPLEFT',18,-340); w.input:SetHeight(32)
    Track(w.input,12); Track(w.input.ph,11)
    local legend=ns.ReadabilityLegendRows({{label='Recorded',valueText='Observed in a saved snapshot'},{label='Unknown',valueText='No supporting observation'}})
    Text('legend',12,390,68,legend[1].text..'\n'..legend[2].text)
    Text('note',11,474,58,'Window scale, chat/log text and rate-bar text keep their separate settings. Color is not needed to read these example states and numbered labels.')
    w.contrast=ns.InterfaceButton(w,'',524,28)
    w.contrast:SetPoint('TOPLEFT',18,-552)
    w.contrast:SetScript('OnClick',function()
      ns.SetReadabilityContrast(ns.ReadabilityContrast()=='high' and 'standard' or 'high')
    end)
    function w:Refresh()
      self.contrast:SetText('Main controls contrast: '..(ns.ReadabilityContrast()=='high' and 'High [change]' or 'Standard [change]'))
      self.lastFontVisits=0
      for _,row in ipairs(self.fontRows) do ns.ApplyReadabilityFont(row.font,row.base); self.lastFontVisits=self.lastFontVisits+1 end
      local selected=ns.ReadabilitySize()
      for _,choice in ipairs(choices) do
        local b=self.buttons[choice.id]; b:SetOn(choice.id==selected)
        b:SetText((choice.id==selected and '[Selected] ' or '')..choice.label)
      end
      self.selection:SetText('Selected: '..(selected=='standard' and 'Standard (+0)' or selected=='large' and 'Large (+2)' or 'Larger (+4)')..' font points')
    end
    w:SetScript('OnShow',function(self) self:Refresh() end)
  end
  window:Show(); window:Refresh(); return window
end
SLASH_EPUGUILDREADABILITY1='/epureadability'
SlashCmdList.EPUGUILDREADABILITY=function() ns.OpenReadabilitySettings() end
