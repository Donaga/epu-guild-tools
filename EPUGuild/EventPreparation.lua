-- Personal, read-only preparation evidence. No event/character schema changes.
local _,ns=...
local function Number(n)
  return not (issecretvalue and issecretvalue(n)) and type(n)=='number' and n==n and n>=0 and n<math.huge
end
local function Count(item)
  local api=(C_Item and C_Item.GetItemCount) or GetItemCount
  if not api then return nil end
  local ok,n=pcall(api,item,false)
  if ok and Number(n) then return n end
end
local function Detail(id,label,kind,key) return {id=id,label=label,kind='detail',detailKind=kind,key=key} end
local function Trackers(tab) return {id='trackers',label='Review personal '..tab,kind='trackers',tab=tab} end

function ns.EventPreparation(id)
  local now=ns.Now(); local g=ns.G() or {}; local event=(g.guildEvents or {})[id]
  local out={event=id,who=ns.me,generatedAt=now,steps={},supported=false}
  local function Add(key,title,state,text,source,at,actions)
    local row={id=key,title=title,state=state,text=text,source=source,observedAt=Number(at) and at>0 and at or nil,actions=actions or {}}
    out.steps[#out.steps+1]=row; return row
  end
  if not event or event.status~='scheduled' then
    Add('event','Activity unavailable','unknown','Choose a scheduled activity before preparing.','event',event and event.t)
    return out
  end
  out.eventRevision=event.t
  local dungeon; local name=event.dungeon or event.title
  for _,d in ipairs(ns.DUNGEON_READINESS or {}) do
    if d.id==name or d.name==name or d.name:gsub(' %(Forever%)','')==name then dungeon=d; break end
  end
  if not dungeon then
    Add('dungeon','Dungeon not matched','unknown','Select a supported dungeon on the activity; no fuzzy match or inferred requirements.','event',event.t,{Detail('event','Review activity','event',id)})
    return out
  end
  out.supported=true; out.dungeon=dungeon.id
  local lv=ns.GetPlayerLevel and ns.GetPlayerLevel()
  local known=Number(lv) and lv>0
  Add('level','Suggested level',known and (lv<dungeon.levelRange[1] and 'below_suggested' or 'observed') or 'unknown',
    (known and ('Your level '..lv..'; ') or 'Your level is unknown; ')..'catalog suggests '..dungeon.levelRange[1]..'-'..dungeon.levelRange[2]..'. This is not an entry guarantee.','current character',known and now)
  local progress=(g.levelingProgress or {})[ns.me]
  local recorded=progress and progress.done and progress.done[dungeon.id]==true
  local keyActions={{id='readiness',label='Review keys and attunement',kind='readiness'},
    {id='questprogress',label='Review quest evidence',kind='questprogress'}}
  local key=Add('key','Key / attunement','unknown',dungeon.key or 'Requirement not specified','readiness record',progress and progress.t,keyActions)
  key.recordedReady=recorded or false; key.recordedAt=progress and progress.t or nil
  if dungeon.key=='None' then key.state='not_required'; key.text='No key listed in the dungeon catalog.'; key.source='dungeon catalog'; key.observedAt=nil
  elseif dungeon.keyItemID then
    local held=Count(dungeon.keyItemID); key.item=dungeon.keyItemID; key.held=held
    key.state=held==nil and 'unknown' or held>0 and 'held' or 'not_held'
    key.source='current bags/keyring'; key.observedAt=held~=nil and now or nil
    key.text=dungeon.key..(held==nil and '; inventory unavailable.' or ('; '..held..' carried.'))..' Check the route and party key holder; this may be a shortcut key.'
  elseif recorded then key.state='recorded'; key.text=dungeon.key..'; readiness recorded, possibly manually. Verify before travel.' end
  if recorded and dungeon.keyItemID then key.text=key.text..' An older readiness mark does not prove current possession.' end

  local quests,reason=ns.CurrentQuests(); local faction=UnitFactionGroup and UnitFactionGroup('player')
  for index,q in ipairs(dungeon.quests or {}) do
    if not faction or not q.faction or q.faction=='Neutral' or q.faction==faction then
      local match,ambiguous
      for qid,entry in pairs(quests) do
        if entry.title==q.name then if match then ambiguous=true else match=qid end end
      end
      if ambiguous then match=nil end
      local actions={}
      if match then actions[#actions+1]=Detail('quest','Open matching quest','questmatch',match) end
      if q.x and q.y and (q.mapID or dungeon.mapID) then actions[#actions+1]={id='giver',label='Show catalog quest giver',kind='waypoint',map=q.mapID or dungeon.mapID,x=q.x,y=q.y,name=q.giver or q.name} end
      Add('quest:'..dungeon.id..':'..index,q.name,match and (quests[match].done and 'ready_to_turn_in' or 'in_log') or 'unknown',
        match and (quests[match].progress..'; log presence is not completed attunement.') or (reason or 'No unique exact quest-log match; completion and availability are unknown.'),
        match and 'current quest log' or 'dungeon catalog',match and now or nil,actions)
    end
  end
  local personal=ns.db and ns.db.personalTrackers or {}
  local realm=GetRealmName and GetRealmName() or ''
  local record=((personal.lockouts or {})[realm] or {})[ns.me]
  local locks={}
  for _,lock in ipairs(record and record.items or {}) do
    if lock.name==dungeon.name and Number(lock.expires) and lock.expires>now then locks[#locks+1]=lock.expires end
  end
  table.sort(locks)
  local lock=Add('lockouts','Saved lockouts',#locks>0 and 'recorded_lockout' or 'unknown',
    #locks>0 and 'Matching unexpired lockout recorded; review reset time and event start before joining.' or 'No matching unexpired lockout in this snapshot. This does not prove you are unsaved.',
    'personal lockout snapshot',record and record.updated,{Trackers('lockouts')})
  lock.expires=locks; lock.eventStarts=event.starts
  local supplies=personal.consumables or {}
  for _,item in ipairs(supplies) do
    if ns.PositiveInt(item.id) and Number(item.target) then
      local held=Count(item.id); local missing=held and math.max(0,item.target-held) or nil
      local actions={Detail('item','Review bank supplies','item',item.id),Trackers('consumables')}
      local requestIDs={}
      for rid,r in pairs(g.requests or {}) do
        if r.item==item.id and (r.to or r.who)==ns.me and ns.IsActiveRequest(r) then requestIDs[#requestIDs+1]=rid end
      end
      table.sort(requestIDs)
      for _,rid in ipairs(requestIDs) do actions[#actions+1]=Detail('request:'..rid,'Review '..(g.requests[rid].crafter and 'craft' or 'bank')..' request','request',rid) end
      local recipe=ns.RecipeFor('item:'..item.id)
      if recipe then actions[#actions+1]=Detail('recipe','Review crafters','recipe',recipe.key) end
      local row=Add('supply:'..item.id,item.name or ns.ItemName(item.id),held==nil and 'unknown' or missing>0 and 'missing' or 'held',
        (held and (held..' / '..item.target..' carried; '..missing..' missing.') or 'Inventory unavailable; missing amount unknown.')..' Personal target, not an event-specific requirement.',
        'current bags and personal target',held~=nil and now or nil,actions)
      row.item=item.id; row.held=held; row.target=item.target; row.missing=missing
      -- Consume B06 only when integrated; never invent a replacement reservation calculation.
      if ns.BankItemLedger then
        local ledger=ns.BankItemLedger(item.id)
        row.bank={physical=ledger.physical,available=ledger.available,requested=ledger.requested,reconciled=ledger.reconciled,evidence=ledger.evidence,
          uncertain=type(ledger.unknownMaterials)=='table' and #ledger.unknownMaterials>0 or false}
      end
    end
  end
  if #supplies==0 then Add('supplies','Personal supplies','unknown','Choose personal consumable targets; no event supply list is inferred.','personal targets',nil,{Trackers('consumables')}) end
  return out
end

-- Use only from a user click. Rebuild by stable keys to reject obsolete actions.
function ns.OpenEventPreparationAction(eventID,stepID,actionID)
  for _,row in ipairs(ns.EventPreparation(eventID).steps) do if row.id==stepID then
    for _,a in ipairs(row.actions) do if a.id==actionID then
      if a.kind=='detail' and ns.UI then ns.UI:Show(); ns.UI:OpenDetails(a.detailKind,a.key); return true
      elseif a.kind=='trackers' and ns.OpenPersonalTrackers then ns.OpenPersonalTrackers(a.tab); return true
      elseif a.kind=='readiness' and ns.OpenLevelingTools then ns.OpenLevelingTools('dungeons'); return true
      elseif a.kind=='questprogress' and ns.OpenQuestProgress then ns.OpenQuestProgress(); return true
      elseif a.kind=='waypoint' and ns.SetZoneWaypoint then ns.SetZoneWaypoint(a.map,a.x,a.y,a.name); return true end
    end end
  end end
  return false
end
