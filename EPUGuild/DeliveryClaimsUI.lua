local ADDON, ns = ...
local personal=ns.AddPersonalActions
ns.AddPersonalActions=function(kind,key,det)
  if personal then personal(kind,key,det) end
  if kind~="request" then return end
  local r=(ns.G() or {}).requests and ns.G().requests[key]
  if not r or r.crafter or not r.item then return end
  local evidence=ns.DeliveryClaimEvidence(key)
  det:Section("Advisory delivery claims");det:Text(evidence.message)
  for _,row in ipairs(evidence.records) do det:Text(row.owner..": "..row.status) end
  local function Run(fn)
    local _,message=fn(key);if message then ns.Print(message) end
    if ns.UI then ns.UI:FillDetails() end
  end
  local buttons={{"Refresh claims",function() ns.RefreshDeliveryClaims(); if ns.UI then ns.UI:FillDetails() end end}}
  if ns.IsBankTrusted(ns.me) then buttons[#buttons+1]={"Claim / renew (5 min)",function() Run(ns.ClaimDelivery) end} end
  for _,row in ipairs(evidence.records) do
    if row.owner==ns.me and row.status~="released" then buttons[#buttons+1]={"Release my claim",function() Run(ns.ReleaseDeliveryClaim) end};break end
  end
  det:Buttons(buttons)
end
