local ADDON,ns=...
local window,page,labels,status,prev,nextButton
local names={applied='applied to EPU data',partial='partially changed EPU data',no_change='no EPU change',rejected='rejected',pending='pending / acceptance unknown',unknown='unknown'}
local function Draw()
  local rows,source=ns.SyncTimelineRows();local pages=math.max(1,math.ceil(#rows/5));page=math.min(math.max(page or 1,1),pages)
  status:SetText(source=='permission' and 'Available only to the current officer/helper character.' or (#rows..' private observations · page '..page..'/'..pages..'. Refresh reads loaded memory only.'))
  for i=1,5 do
    local r=rows[(page-1)*5+i]
    if r then
      local submitted=r.submitted and ('helper reports local upload '..date('%m-%d %H:%M',r.submitted)) or 'helper submission unknown'
      local received=r.bot_received and ('helper reports bot receipt '..date('%m-%d %H:%M',r.bot_received)) or 'bot observation receipt unknown'
      labels[i]:SetText(date('%m-%d %H:%M',r.at)..' · '..r.label..' · '..names[r.state]..'\n'..submitted..' · '..received..'\nPhysical mail / invite / native calendar / Discord delivery: unknown.')
    else labels[i]:SetText(i==1 and source~='permission' and 'No current-character records. Older versions or expired/capped records remain unknown.' or '') end
  end
  prev:SetEnabled(page>1);nextButton:SetEnabled(page<pages)
end
local function Button(parent,label,x,fn)
  local b=CreateFrame('Button',nil,parent,'UIPanelButtonTemplate');b:SetSize(150,24);b:SetPoint('BOTTOMLEFT',x,14);b:SetText(label);b:SetScript('OnClick',fn);return b
end
function ns.OpenSyncTimeline()
  if not window then
    window=CreateFrame('Frame','EPUGuildSyncTimeline',UIParent,'BackdropTemplate');window:SetSize(780,540);window:SetPoint('CENTER');window:SetFrameStrata('DIALOG')
    window:SetBackdrop({bgFile='Interface\\Buttons\\WHITE8X8',edgeFile='Interface\\Buttons\\WHITE8X8',edgeSize=1});window:SetBackdropColor(.04,.05,.07,.98);window:SetBackdropBorderColor(.5,.45,.25,1)
    window:SetMovable(true);window:EnableMouse(true);window:RegisterForDrag('LeftButton');window:SetScript('OnDragStart',window.StartMoving);window:SetScript('OnDragStop',window.StopMovingOrSizing)
    local title=window:CreateFontString(nil,'OVERLAY','GameFontNormalLarge');title:SetPoint('TOPLEFT',18,-16);title:SetText('Private sync timeline')
    local close=CreateFrame('Button',nil,window,'UIPanelCloseButton');close:SetPoint('TOPRIGHT');close:SetScript('OnClick',function() window:Hide() end)
    local warning=window:CreateFontString(nil,'OVERLAY','GameFontHighlightSmall');warning:SetPoint('TOPLEFT',18,-44);warning:SetWidth(740);warning:SetJustifyH('LEFT');warning:SetText('EPU data application, helper submission and bot observation are separate. Companion reports load only at startup/reload; Lua cannot independently authenticate them. Nothing here proves an external action finished.')
    status=window:CreateFontString(nil,'OVERLAY','GameFontNormal');status:SetPoint('TOPLEFT',18,-90);status:SetWidth(740);status:SetJustifyH('LEFT')
    labels={};for i=1,5 do local f=window:CreateFontString(nil,'OVERLAY','GameFontHighlightSmall');f:SetPoint('TOPLEFT',18,-120-(i-1)*70);f:SetWidth(740);f:SetJustifyH('LEFT');labels[i]=f end
    prev=Button(window,'Previous',18,function() page=page-1;Draw() end);nextButton=Button(window,'Next',176,function() page=page+1;Draw() end)
    Button(window,'Refresh loaded data',334,Draw)
    ns.SyncTimelineWindow=window
  end
  page=1;Draw();window:Show()
end
local personal=ns.AddPersonalActions
ns.AddPersonalActions=function(kind,key,det)
  if personal then personal(kind,key,det) end
  if kind=='reloadadvice' or kind=='noticerouting' then det:Buttons({{'Private sync timeline',ns.OpenSyncTimeline}}) end
end
local slash=SlashCmdList.EPUGUILD
SlashCmdList.EPUGUILD=function(text)
  if type(text)=='string' and text:lower():match('^%s*timeline%s*$') then return ns.OpenSyncTimeline() end
  return slash(text)
end
ns.On('GUILD_ROSTER_UPDATE',function() if window and window:IsShown() then Draw() end end)
ns.On('PLAYER_GUILD_UPDATE',function() if window and window:IsShown() then Draw() end end)

local changed=ns.Changed
ns.Changed=function(...)
  local result=changed(...)
  if window and window:IsShown() then ns.Debounce('privateSyncTimeline',0.3,Draw) end
  return result
end
