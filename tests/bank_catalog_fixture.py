"""Synthetic catalog fixture and frozen pre-A06 implementation for comparison."""
from simcore import Client

REFERENCE = r'''
local function HistoricalItemClass(id)
  local cached=__ns.db and __ns.db.itemClass and __ns.db.itemClass[id]
  local class=cached and cached[1]
  local instant=(C_Item and C_Item.GetItemInfoInstant) or GetItemInfoInstant
  local info=(C_Item and C_Item.GetItemInfo) or GetItemInfo
  if not class and instant then class=select(6,instant(id)) end
  if not class and info then class=select(12,info(id)) end
  return class
end
function __ReferenceBankCatalog()
  local catalog={}; local g=__ns.G(); if not g then return catalog end
  for holder,s in pairs(g.bank) do for id in pairs(__ns.BankHistory(s,nil,holder)) do catalog[id]=true end end
  for _,d in pairs(g.donations) do
    if (g.bank[d.to] or d.to==__ns.GB_KEY) and __ns.PositiveInt(d.item) and (tonumber(d.n) or 0)>0 then catalog[d.item]=true end
  end
  for id in pairs(catalog) do
    if __ns.BankCount(id)<=0 then
      local class=HistoricalItemClass(id)
      if not class or class==2 or class==4 then catalog[id]=nil end
    end
  end
  return catalog
end
'''

def fixture(holders=24, items=600, donations=500):
    c=Client('Chris Baker')
    c.ex(REFERENCE)
    c.ex(f'''
local g=__ns.G(); g.bank={{}}; g.donations={{}}; __ns.db.itemClass={{}}
for i=1,{items} do __ns.db.itemClass[20000+i]={{i%9==0 and 4 or 7,0}} end
for h=1,{holders} do
 local s={{items={{}},seen={{}},v=h,retired=h%8==0}}
 for i=1,{items} do
  if i%{holders}==h-1 then s.seen[20000+i]=true; if i%3~=0 then s.items[20000+i]=i%20+1 end end
 end
 g.bank['Holder '..h]=s
end
for d=1,{donations} do g.donations['d'..d]={{to='Holder '..(d%{holders}+1),item=20000+d%{items}+1,n=1,t=d}} end
''')
    return c
