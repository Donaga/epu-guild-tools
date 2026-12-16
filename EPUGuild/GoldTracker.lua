-- EPU Guild Tools: Personal gold tracking, spending categories, and budgeting.
local _, ns = ...

local CATEGORIES = {
  { id = "loot", label = "Loot & Quests", color = "|cff4ade80", rgb = { 0.29, 0.87, 0.50 } },
  { id = "vendor", label = "Vendor / Junk", color = "|cffffd100", rgb = { 1.00, 0.82, 0.00 } },
  { id = "repair", label = "Repairs", color = "|cffff6b6b", rgb = { 1.00, 0.42, 0.42 } },
  { id = "auction", label = "Auction House", color = "|cff4fc3f7", rgb = { 0.31, 0.76, 0.97 } },
  { id = "mail", label = "Mail / COD", color = "|cffc77dff", rgb = { 0.78, 0.49, 1.00 } },
  { id = "training", label = "Training & Riding", color = "|cffff9e64", rgb = { 1.00, 0.62, 0.39 } },
  { id = "flight", label = "Flight Paths", color = "|cff70b8ff", rgb = { 0.44, 0.72, 1.00 } },
  { id = "trade", label = "Player Trade", color = "|cfff2c14e", rgb = { 0.95, 0.76, 0.31 } },
  -- Transfers: gold moved between your own characters, or into and out of the
  -- guild bank. It isn't earned or spent, so it stays out of income, spending
  -- and the budget, and is shown on its own line instead.
  { id = "guildbank", label = "Guild Bank", color = "|cff8a9cff", rgb = { 0.54, 0.61, 1.00 }, transfer = true },
  { id = "alts", label = "Your Other Characters", color = "|cff7fd4c1", rgb = { 0.50, 0.83, 0.76 }, transfer = true },
  { id = "other", label = "Other", color = "|cffaaaaaa", rgb = { 0.67, 0.67, 0.67 } },
}
local CAT_MAP = {}
for _, c in ipairs(CATEGORIES) do CAT_MAP[c.id] = c end

local function SafeNum(v)
  if type(v) ~= "number" or (issecretvalue and issecretvalue(v)) then return nil end
  return v
end

local function SafeStr(v)
  if type(v) ~= "string" or (issecretvalue and issecretvalue(v)) then return nil end
  return v
end

local function FormatMoney(copper, colored)
  local neg = (copper or 0) < 0
  copper = math.floor(math.abs(copper or 0))
  local g = math.floor(copper / 10000)
  local s = math.floor((copper % 10000) / 100)
  local c = copper % 100
  local gStr = tostring(g):reverse():gsub("(%d%d%d)", "%1,"):reverse():gsub("^,", "")
  local prefix = neg and "-" or ""
  if colored then
    if g > 0 then return string.format("%s|cffffffff%s|r|cffffd100g|r |cffffffff%d|r|cffc7c7cfs|r", prefix, gStr, s) end
    if s > 0 then return string.format("%s|cffffffff%d|r|cffc7c7cfs|r |cffffffff%d|r|cffeda55fc|r", prefix, s, c) end
    return string.format("%s|cffffffff%d|r|cffeda55fc|r", prefix, c)
  end
  if g > 0 then return string.format("%s%sg %ds", prefix, gStr, s) end
  if s > 0 then return string.format("%s%ds %dc", prefix, s, c) end
  return string.format("%s%dc", prefix, c)
end

-- Each gold change is kept as its own entry, newest last, up to MAX_ENTRIES.
-- Looting coin makes one entry per mob, so a long play day can be 800 or more
-- and the list alone only reaches back two or three days. Entries that roll
-- off the list are added into hourly totals (db.hourly[hourStart][realm][who]
-- [category] = { income, spending }), kept for HOURLY_DAYS, so the Today,
-- 7 Days and 30 Days figures, the 7-day graph and the budget still count them.
-- Expired hourly buckets become permanent daily summaries, preserving realm,
-- character and category. Only Clear History or a saved-data reset removes them.
-- Only the transaction list is limited to the entries themselves.
local historyRevision = 0
local MAX_ENTRIES = 2000
local HOURLY_DAYS = 90
local HOUR = 3600

local function DB()
  if not ns.db then return { entries = {}, hourly = {}, daily = {}, budgets = {} } end
  ns.db.goldTracker = ns.db.goldTracker or {}
  local db = ns.db.goldTracker
  db.entries = db.entries or {}
  db.hourly = db.hourly or {}
  db.daily = db.daily or {}
  db.budgets = db.budgets or {}
  if db.budgets.enabled == nil then db.budgets.enabled = false end
  if db.budgets.dailyGold == nil then db.budgets.dailyGold = 50 end
  if db.budgets.weeklyGold == nil then db.budgets.weeklyGold = 250 end
  if db.budgets.warnChat == nil then db.budgets.warnChat = true end
  return db
end

local sessionStart = time()
local lastMoney = nil
local openState = {}
local pendingCat = nil
local pendingUntil = 0
local warnedDay, warnedWeek

local pendingSign, pendingAmount
local function SetPending(cat, secs, sign, amount)
  pendingCat = cat
  pendingUntil = GetTime() + (secs or 2)
  pendingSign, pendingAmount = sign, amount
end

function ns.IsGoldTransfer(cat)
  local c = CAT_MAP[cat]
  return c ~= nil and c.transfer == true
end

-- Is this one of your own characters? SavedVariables are shared by the whole
-- account, so EPU knows every character that has logged in with it. Mail
-- may name just the first name; that counts if only one of yours has it.
local function MyCharacters()
  local mine = {}
  local function Add(n) n = ns.Short and ns.Short(n) or n; if type(n) == "string" and n ~= "" then mine[n:lower()] = n end end
  Add(ns.me)
  local adb = ns.db or {}
  for _, chars in pairs(adb.accountChars or {}) do
    if type(chars) == "table" then for n in pairs(chars) do Add(n) end end
  end
  for _, chars in pairs((adb.infoBars and adb.infoBars.altGold) or {}) do
    if type(chars) == "table" then for n in pairs(chars) do Add(n) end end
  end
  for _, e in ipairs((adb.goldTracker and adb.goldTracker.entries) or {}) do Add(e.who) end
  return mine
end

function ns.IsMyCharacter(name)
  name = SafeStr(name)
  if not name then return false end
  name = (ns.Short and ns.Short(name)) or name
  if not name then return false end
  local mine, lower = MyCharacters(), name:lower()
  if mine[lower] then return true end
  if lower:find(" ", 1, true) then return false end
  local hits = 0
  for l in pairs(mine) do if l:match("^(%S+)") == lower then hits = hits + 1 end end
  return hits == 1
end

-- Repairs and flights only cost gold; loot only brings it in. A pending label
-- waits for a change of its own sign, so grey items sold at the same vendor
-- visit as a repair stay "vendor" and the repair still gets its label.
local SPEND_ONLY = { repair = true, flight = true }
local function DetectCategory(delta)
  if pendingCat and GetTime() <= pendingUntil then
    local spend = SPEND_ONLY[pendingCat]
    if pendingSign then spend = pendingSign < 0 end
    if (spend and delta < 0) or (not spend and delta > 0) then
      local c, amount = pendingCat, pendingAmount
      pendingCat, pendingSign, pendingAmount = nil, nil, nil
      return c, amount
    end
  end
  if openState.auction then return "auction" end
  if openState.mail then return "mail" end
  if openState.trainer then return "training" end
  if openState.merchant then return "vendor" end
  if openState.trade then return "trade" end
  if openState.guildbank then return "guildbank" end
  if UnitOnTaxi and UnitOnTaxi("player") then return "flight" end
  return "other"
end

-- The realm name can come back blank on WoW: Forever, so an entry saved with
-- no realm (or a blank one) belongs to whichever realm you're on, and when the
-- current realm can't be read every entry counts.
local function CurrentRealm()
  local r = GetRealmName and SafeStr(GetRealmName())
  if r == "" then return nil end
  return r
end

local function RealmMatches(r, cur)
  return cur == nil or r == nil or r == "" or r == cur
end

-- Add one entry into its hour's totals.
local function FoldEntry(db, e)
  local t, delta = SafeNum(e.t), SafeNum(e.delta)
  if not t or not delta or delta == 0 then return end
  local h = t - t % HOUR
  local hb = db.hourly[h]
  if not hb then hb = {}; db.hourly[h] = hb end
  local rk = (type(e.realm) == "string" and e.realm) or ""
  local rb = hb[rk]
  if not rb then rb = {}; hb[rk] = rb end
  local who = (type(e.who) == "string" and e.who) or "Player"
  local wb = rb[who]
  if not wb then wb = {}; rb[who] = wb end
  local cat = CAT_MAP[e.cat] and e.cat or "other"
  local cb = wb[cat]
  if not cb then cb = { 0, 0 }; wb[cat] = cb end
  if delta >= 0 then cb[1] = cb[1] + delta else cb[2] = cb[2] - delta end
end

local function ArchiveHour(db,h,hb)
  local d=date("*t",h); d.hour,d.min,d.sec,d.isdst=0,0,0,nil
  local ds=time(d)
  local nextDay=date("*t",ds); nextDay.day=nextDay.day+1; nextDay.isdst=nil
  local day=db.daily[ds]
  if not day then day={ends=time(nextDay),totals={}}; db.daily[ds]=day end
  for realm,rb in pairs(hb) do
    day.totals[realm]=day.totals[realm] or {}
    for who,wb in pairs(rb) do
      local chars=day.totals[realm]; chars[who]=chars[who] or {}
      for cat,cb in pairs(wb) do
        local cats=chars[who]; cats[cat]=cats[cat] or {0,0}
        cats[cat][1]=cats[cat][1]+(cb[1] or 0)
        cats[cat][2]=cats[cat][2]+(cb[2] or 0)
      end
    end
  end
end
local function PruneHourly(db)
  local cutoff = time() - HOURLY_DAYS * 86400
  for h,hb in pairs(db.hourly) do
    if type(h) ~= "number" then db.hourly[h] = nil
    elseif h + HOUR <= cutoff then
      ArchiveHour(db,h,hb)
      db.hourly[h] = nil
      historyRevision = historyRevision + 1
    end
  end
end

-- Move entries past the limit into the hourly totals, oldest first.
local lastPrune = 0
local function TrimEntries(db)
  local n = #db.entries
  if n <= MAX_ENTRIES then return end
  local extra = n - MAX_ENTRIES
  for i = 1, extra do FoldEntry(db, db.entries[i]) end
  local kept = {}
  for i = extra + 1, n do kept[#kept + 1] = db.entries[i] end
  db.entries = kept
  if time() - lastPrune >= HOUR then
    lastPrune = time()
    PruneHourly(db)
  end
end
ns.GoldTrackerLimits = { entries = MAX_ENTRIES, hourlyDays = HOURLY_DAYS, dailyExpiry = false }

local function TodayStart()
  local d = date("*t")
  d.hour, d.min, d.sec = 0, 0, 0
  return time(d)
end

-- untilTime (optional) stops the summary before that time, for one day's
-- totals. entries lists only the saved entries, newest first; hourly totals
-- count in the figures but have no single transactions to list.
function ns.GetGoldSummary(sinceTime, charOnly, untilTime)
  local db = DB()
  local realm = CurrentRealm()
  local since, untilT = sinceTime or 0, untilTime or math.huge
  local byCat = {}
  local income, expense, moveIn, moveOut = 0, 0, 0, 0
  local list = {}
  local fromTotals = false
  for _, c in ipairs(CATEGORIES) do byCat[c.id] = { inc = 0, exp = 0 } end
  local function Add(cat, inc, exp)
    local bucket = byCat[cat] or byCat.other
    local transfer = ns.IsGoldTransfer(cat)
    if inc > 0 then
      if transfer then moveIn = moveIn + inc else income = income + inc end
      bucket.inc = bucket.inc + inc
    end
    if exp > 0 then
      if transfer then moveOut = moveOut + exp else expense = expense + exp end
      bucket.exp = bucket.exp + exp
    end
  end
  for i = #db.entries, 1, -1 do
    local e = db.entries[i]
    local t = e.t or 0
    if t < since then break end
    if t < untilT and RealmMatches(e.realm, realm) and (not charOnly or e.who == ns.me) then
      local d = e.delta or 0
      if d >= 0 then Add(e.cat, d, 0) else Add(e.cat, 0, -d) end
      list[#list + 1] = e
    end
  end
  local fromDaily=false
  local dailyPartial=false
  local function AddTotals(hb,archived)
    for rk,rb in pairs(hb) do
      if RealmMatches(rk,realm) then
        for who,wb in pairs(rb) do
          if not charOnly or who==ns.me then
            for cat,cb in pairs(wb) do
              local inc,exp=cb[1] or 0,cb[2] or 0
              if inc>0 or exp>0 then
                fromTotals=true; if archived then fromDaily=true end
                Add(cat,inc,exp)
              end
            end
          end
        end
      end
    end
  end
  -- Hour/day aggregates count if they overlap. Partial archived-day queries
  -- are explicitly marked: totals have daily precision, not invented hours.
  for h,hb in pairs(db.hourly) do
    if type(h)=="number" and h+HOUR>since and h<untilT then AddTotals(hb,false) end
  end
  for ds,day in pairs(db.daily) do
    if ds<untilT and day.ends>since then
      AddTotals(day.totals,true)
      if since>ds or untilT<day.ends then dailyPartial=true end
    end
  end
  return {
    income = income,
    expense = expense,
    net = income - expense,
    transferIn = moveIn,     -- from your other characters and the guild bank
    transferOut = moveOut,   -- to your other characters and the guild bank
    byCat = byCat,
    entries = list,
    fromDaily = fromDaily,
    dailyPartial = dailyPartial,
    fromTotals = fromTotals, -- some of it came from hourly totals of older entries
  }
end

-- Export additive stored contributions, not a second reconstruction of old
-- transactions. Entries were removed when folded; hours were removed when
-- archived. Keeping these tiers separate preserves their actual precision.
local function GoldExportRows(charOnly)
  local db, realm, rows = DB(), CurrentRealm(), {}
  local function Number(n)
    assert(SafeNum(n) and n == n and math.abs(n) <= 9007199254740991 and n % 1 == 0)
    return n
  end
  local function Add(precision, starts, ends, rk, who, cat, inc, exp)
    if not RealmMatches(rk, realm) or (charOnly and who ~= ns.me) then return end
    starts = Number(starts)
    if ends then ends = Number(ends); assert(ends > starts) end
    inc, exp = Number(inc), Number(exp)
    inc, exp = math.max(0, inc), math.max(0, exp)
    if inc == 0 and exp == 0 then return end
    rk, who = SafeStr(rk) or "", SafeStr(who) or "Player"
    cat = CAT_MAP[cat] and cat or "other"
    rows[#rows + 1] = {precision = precision, starts = starts, ends = ends,
      realm = rk, who = who, category = cat, income = inc, expense = exp,
      net = inc - exp, transfer = ns.IsGoldTransfer(cat)}
  end
  for _, entry in ipairs(db.entries) do
    local delta = Number(entry.delta or 0)
    Add("transaction", entry.t or 0, nil, entry.realm, entry.who, entry.cat,
      delta >= 0 and delta or 0, delta < 0 and -delta or 0)
  end
  local function Totals(precision, starts, ends, totals)
    for rk, chars in pairs(totals) do
      for who, cats in pairs(chars) do
        for cat, amounts in pairs(cats) do Add(precision, starts, ends, rk, who, cat, amounts[1] or 0, amounts[2] or 0) end
      end
    end
  end
  for starts, totals in pairs(db.hourly) do Totals("hour", starts, Number(starts) + HOUR, totals) end
  for starts, day in pairs(db.daily) do Totals("day", starts, Number(day.ends), day.totals) end
  table.sort(rows, function(a, b)
    for _, key in ipairs({"starts", "precision", "realm", "who", "category", "income", "expense"}) do
      if a[key] ~= b[key] then return a[key] < b[key] end
    end
    return (a.ends or 0) < (b.ends or 0)
  end)
  return rows
end

function ns.GoldHistoryExportRows(charOnly)
  local ok, rows = pcall(GoldExportRows, charOnly)
  if not ok then return nil, "Gold history could not be exported safely. Keep the saved data and ask for help; no history was changed." end
  return rows
end

local function GoldCSVText(text)
  text = tostring(text or "")
  -- Quote CSV and make text labels inert when opened by a spreadsheet.
  if text:match("^%s*[=+@%-]") then text = "'" .. text end
  return '"' .. text:gsub('"', '""') .. '"'
end

function ns.GoldHistoryCSV(charOnly)
  local rows, err = ns.GoldHistoryExportRows(charOnly)
  if not rows then return nil, err end
  local out = {"schema,precision,start_epoch,end_exclusive_epoch,realm,character,category,in_copper,out_copper,net_copper,is_transfer"}
  for _, r in ipairs(rows) do
    out[#out + 1] = table.concat({"1", GoldCSVText(r.precision), string.format("%.0f", r.starts),
      r.ends and string.format("%.0f", r.ends) or "", GoldCSVText(r.realm), GoldCSVText(r.who), GoldCSVText(r.category),
      string.format("%.0f", r.income), string.format("%.0f", r.expense), string.format("%.0f", r.net), r.transfer and "true" or "false"}, ",")
  end
  return table.concat(out, "\r\n") .. "\r\n", #rows
end

function ns.OpenGoldHistoryExport(charOnly)
  local csv, err = ns.GoldHistoryCSV(charOnly)
  if not csv then return ns.Print(err) end
  if not ns.ShowCopy then return ns.Print("The copy window is unavailable. No gold history was changed.") end
  local scope = charOnly and "this character" or "all alts"
  local realm = CurrentRealm() and "this realm" or "all realms (realm unknown)"
  ns.ShowCopy(csv, "Gold CSV: All / " .. scope .. " / " .. realm)
end

function ns.GetGoldBudgetStatus()
  local b = DB().budgets
  if not b or not b.enabled then return nil end
  local daySum = ns.GetGoldSummary(TodayStart(), false)
  local weekSum = ns.GetGoldSummary(time() - 7 * 86400, false)
  return {
    dailySpent = daySum.expense,
    dailyLimit = (b.dailyGold or 50) * 10000,
    weeklySpent = weekSum.expense,
    weeklyLimit = (b.weeklyGold or 250) * 10000,
  }
end

local win
local timeframe = "today"
local scopeAll = true
local graphMode = "both"

local function CheckBudgetAlerts()
  local b = DB().budgets
  if not b or not b.enabled or not b.warnChat then return end
  local st = ns.GetGoldBudgetStatus()
  if not st then return end
  local dayKey = date("%Y-%m-%d")
  if st.dailyLimit > 0 and st.dailySpent >= st.dailyLimit and warnedDay ~= dayKey then
    warnedDay = dayKey
    ns.Print(string.format("|cffff6b6bDaily budget reached:|r spent %s of %s today.", FormatMoney(st.dailySpent), FormatMoney(st.dailyLimit)))
  end
  local weekKey = date("%Y-W%W")
  if st.weeklyLimit > 0 and st.weeklySpent >= st.weeklyLimit and warnedWeek ~= weekKey then
    warnedWeek = weekKey
    ns.Print(string.format("|cffff6b6bWeekly budget reached:|r spent %s of %s this week.", FormatMoney(st.weeklySpent), FormatMoney(st.weeklyLimit)))
  end
end

local function AddEntry(db, delta, cat)
  historyRevision = historyRevision + 1
  local realm = CurrentRealm()
  local cf
  if UnitClass then cf = select(2, UnitClass("player")) end
  db.entries[#db.entries + 1] = {
    t = time(),
    who = ns.me or "Player",
    cf = cf,
    realm = realm,
    delta = delta,
    cat = CAT_MAP[cat] and cat or "other",
  }
  -- A secondary view must never prevent the authoritative ledger from recording.
  if ns.RecordDungeonGold then
    local ok,err=pcall(ns.RecordDungeonGold,delta,cat)
    if not ok and geterrorhandler then pcall(geterrorhandler(),err) end
  end
end

-- amount: the part of a loss that was a transfer (gold mailed to an alt); the
-- rest of it (postage) is mail spending.
local function RecordDelta(delta, cat, amount)
  if not delta or delta == 0 then return end
  local db = DB()
  if amount and amount > 0 and delta < 0 and -delta > amount then
    AddEntry(db, -amount, cat)
    AddEntry(db, delta + amount, "mail")
  else
    AddEntry(db, delta, cat)
  end
  TrimEntries(db)
  CheckBudgetAlerts()
  if win and win:IsShown() and win.Refresh then win:Refresh() end
end

-- Trend buckets use exclusive end times, just like the summary. Calendar days
-- are constructed at local midnight rather than assuming every day is 24 hours.
function ns.GoldTrendBins(period, charOnly, now, page)
  now=SafeNum(now) or time()
  if now~=now or now<0 or now==math.huge then now=time() end
  local hourly=period=="day"
  local count=hourly and 24 or period=="month" and 30 or 7
  page=SafeNum(page) or 0
  if page~=page or page<0 or page==math.huge then page=0 end
  page=math.floor(page)
  local records,err=ns.GoldHistoryExportRows(charOnly)
  local earliest
  for _,r in ipairs(records or {}) do
    if r.starts>=0 and r.starts<=now and (not earliest or r.starts<earliest) then earliest=r.starts end
  end
  local function Bounds(p,offset)
    if hourly then
      -- Storage hours are epoch-aligned, including clients with half-hour zones.
      local starts=now-now%3600-(p*count+offset)*3600
      assert(starts>=0)
      return starts,starts+3600
    end
    local d=date("*t",now);d.day=d.day-p*count-offset;d.hour,d.min,d.sec,d.isdst=0,0,0,nil
    local starts=time(d)
    assert(type(starts)=="number" and starts>=0)
    local nextDay=date("*t",starts);nextDay.day=nextDay.day+1;nextDay.isdst=nil
    local ends=time(nextDay);assert(type(ends)=="number" and ends>starts)
    return starts,ends
  end
  local valid,first=pcall(Bounds,0,count-1)
  if not valid then return {},{page=0,canNewer=false,canOlder=false,error="This client cannot represent the requested date range."} end
  local limit=earliest and math.max(0,math.ceil((first-earliest)/(count*(hourly and 3600 or 86400)))+2) or 0
  page=math.min(page,limit)
  while page>0 do
    local ok,previous=pcall(Bounds,page-1,count-1)
    if not ok or previous>earliest then break end
    page=page-1
  end
  local out,meta={},{page=page,earliest=earliest,canNewer=page>0,canOlder=false,error=err,ignoredFuture=0}
  for offset=count-1,0,-1 do
    local ok,startAt,endAt=pcall(Bounds,page,offset)
    if not ok or not startAt or not endAt then
      meta.error="This client cannot represent that historical date range. Choose Current period."
      return {},meta
    end
    out[#out+1]={starts=startAt,ends=endAt,inc=0,exp=0,net=0,transferIn=0,transferOut=0,
      available=records~=nil,coverage=records and "no_records" or "invalid_data",precision={},
      label=date(hourly and (date("%M",startAt)=="00" and "%H" or "%H:%M") or count==7 and "%a" or "%d",startAt)}
  end
  meta.starts,meta.ends=out[1].starts,out[#out].ends
  meta.canOlder=earliest~=nil and earliest<meta.starts
  for _,r in ipairs(records or {}) do
    if r.starts>now then meta.ignoredFuture=meta.ignoredFuture+1
    else
      for _,bin in ipairs(out) do
        local overlap=r.ends and r.starts<bin.ends and r.ends>bin.starts or not r.ends and r.starts>=bin.starts and r.starts<bin.ends
        if overlap then
          bin.precision[r.precision]=true
          if r.ends and (r.starts<bin.starts or r.ends>bin.ends) then
            bin.available=false;bin.coverage="coarse_overlap"
          else
            if bin.coverage=="no_records" then bin.coverage="recorded" end
            if r.transfer then bin.transferIn=bin.transferIn+r.income;bin.transferOut=bin.transferOut+r.expense
            else bin.inc=bin.inc+r.income;bin.exp=bin.exp+r.expense end
          end
        end
      end
    end
  end
  meta.unavailable,meta.noRecords=0,0
  for _,bin in ipairs(out) do
    if not bin.available then
      bin.knownInc,bin.knownExp=bin.inc,bin.exp
      bin.inc,bin.exp,bin.net,bin.transferIn,bin.transferOut=nil,nil,nil,nil,nil
      meta.unavailable=meta.unavailable+1
    else bin.net=bin.inc-bin.exp end
    if bin.coverage=="no_records" then meta.noRecords=meta.noRecords+1 end
  end
  return out,meta
end
local function ExactMoney(n)
  local sign=n<0 and "-" or ""
  n=math.floor(math.abs(n))
  return string.format("%s%dg %ds %dc",sign,math.floor(n/10000),math.floor(n%10000/100),n%100)
end
local function TrendTooltip(hit)
  local d=hit.goldTrend
  if not d then return end
  GameTooltip:SetOwner(hit,"ANCHOR_RIGHT")
  GameTooltip:SetText(date("%a %b %d, %Y %H:%M %Z",d.starts))
  GameTooltip:AddLine("Until "..date("%b %d %H:%M %Z",d.ends).." (local time)",.7,.7,.7)
  GameTooltip:AddLine(d.all and "All alts on this realm" or "This character",.8,.8,.8)
  if not d.available then
    GameTooltip:AddLine("Exact amounts unavailable for this bucket.",1,.82,0,true)
    GameTooltip:AddLine(d.coverage=="coarse_overlap" and "A stored hour/day crosses this range. It cannot be split or repeated as finer history; use a wider period." or "Saved history could not be read safely; keep the data and ask for help.",.8,.8,.8,true)
    GameTooltip:Show();return
  end
  local precision={}
  if d.precision.transaction then precision[#precision+1]="retained transactions" end
  if d.precision.hour then precision[#precision+1]="hourly summaries" end
  if d.precision.day then precision[#precision+1]="daily archive" end
  GameTooltip:AddLine(#precision>0 and ("Recorded sources: "..table.concat(precision,", ")) or "No saved observations for this bucket; coverage is unknown.",.7,.7,.7,true)
  GameTooltip:AddLine("Left bar - Gold in: "..ExactMoney(d.inc),.29,.87,.50)
  GameTooltip:AddLine("Right bar - Gold out: "..ExactMoney(d.exp),1,.42,.42)
  GameTooltip:AddLine("Net: "..(d.net>0 and "+" or "")..ExactMoney(d.net),1,1,1)
  if d.transferIn>0 or d.transferOut>0 then
    GameTooltip:AddLine("Transfers excluded: "..ExactMoney(d.transferIn).." in / "..ExactMoney(d.transferOut).." out",.7,.7,.7)
  end
  if d.inc==0 and d.exp==0 then GameTooltip:AddLine("No recorded income or spending; this does not prove no activity.",.7,.7,.7,true) end
  if d.ends>time() then GameTooltip:AddLine("Current period: totals so far",1,.82,0) end
  GameTooltip:Show()
end
local function HideTrendTooltip(hit)
  if GameTooltip:IsOwned(hit) then GameTooltip:Hide() end
end

-- Explicit opt-in for this window only; pools retain their original-size keys.
local function GoldDelta() return ns.ReadabilityFontSize and ns.ReadabilityFontSize(12)-12 or 0 end
local function GoldFont(pool,size,color,tag)
  local f=pool:Font(size,color,tag)
  f.goldCategory=nil; f.goldSlice=nil; f.goldLegendIndex=nil
  if ns.ApplyReadabilityFont then ns.ApplyReadabilityFont(f,size) end
  f:SetHeight(0); f:SetWidth(480); f:SetWordWrap(GoldDelta()>0)
  return f
end
local function GoldButton(pool,label,width,height,style,tag)
  local b=pool:Button(label,width,height,style,tag)
  if ns.ApplyReadabilityFont then ns.ApplyReadabilityFont(b.text,12) end
  if GoldDelta()>0 then b:SetWidth(math.min(480,math.max(width,(b.text:GetStringWidth() or 0)+18))) end
  b:SetHeight(height+2*GoldDelta())
  return b
end
local function GoldSpace(font,base)
  return GoldDelta()>0 and math.max(base+2*GoldDelta(),(font:GetStringHeight() or 0)+8) or base
end
local function SliceTooltip(hit)
  local sl=hit.goldSlice
  if not sl then return end
  GameTooltip:SetOwner(hit,'ANCHOR_RIGHT')
  GameTooltip:SetText(sl.label)
  GameTooltip:AddLine('Recorded spending: '..FormatMoney(sl.value)..string.format(' (%.1f%%)',sl.percent*100),1,1,1,true)
  GameTooltip:Show()
end
function ns.RefreshGoldReadability()
  if win and win:IsShown() then win:Refresh() end
end

function ns.OpenGoldTracker()
  if not win then
    local C = ns.InterfaceColors
    win = ns.InterfaceWindow("EPUGuildGoldTracker", UIParent, "EPU Gold & Budget Tracker", 520, 520)
    win:SetFrameStrata("DIALOG")

    local scroll = CreateFrame("ScrollFrame", nil, win)
    scroll:SetPoint("TOPLEFT", 12, -44)
    scroll:SetPoint("BOTTOMRIGHT", -12, 12)
    scroll:EnableMouseWheel(true)
    local child = CreateFrame("Frame", nil, scroll)
    child:SetWidth(490); child:SetHeight(440)
    scroll:SetScrollChild(child)
    scroll:SetScript("OnMouseWheel", function(self, delta)
      local maxV = math.max(0, child:GetHeight() - self:GetHeight())
      self:SetVerticalScroll(math.min(maxV, math.max(0, self:GetVerticalScroll() - delta * 36)))
    end)
    win.scroll, win.child = scroll, child
    win.pool = ns.NewWidgetPool(child)
    -- Confirmation is session-only and never uses Blizzard's shared popups.
    -- Closing the window revokes old callbacks, even if it is opened again.
    win:HookScript("OnHide", function(self)
      self.goldClearPending, self.goldClearNotice = nil, nil
    end)

    function win:Refresh()
      local pool = self.pool
      if ns.ApplyReadabilityFont then ns.ApplyReadabilityFont(self.TitleText,16) end
      pool:ReleaseAll()
      local db = DB()
      local pending = self.goldClearPending
      if pending and (pending.revision ~= historyRevision or pending.db ~= db
        or pending.entries ~= db.entries or pending.hourly ~= db.hourly or pending.daily ~= db.daily) then
        self.goldClearPending = nil
        self.goldClearNotice = "History changed. Review Clear History again before deleting."
      end
      local b = db.budgets
      local y = -4
      local function Row(items)
        local x,rowH = 0,22+2*GoldDelta()
        for _, it in ipairs(items) do
          local btn = GoldButton(pool,it[1], it[2], 22, it[4])
          local width=btn:GetWidth()
          if x>0 and x+width>480 then x=0; y=y-rowH-6 end
          btn:SetPoint("TOPLEFT", x, y)
          btn:SetScript("OnClick", function() it[3](); win:Refresh() end)
          if it[5]~=nil then btn:SetEnabled(it[5]) end
          x = x + width + 6
        end
        y = y - rowH-6
      end
      local function Heading(t)
        local h = GoldFont(pool,12, C.gold or C.white)
        h:SetPoint("TOPLEFT", 0, y - 4)
        h:SetText(t)
        y = y - GoldSpace(h,22)
      end

      Row({
        { "XP history", 92, function() if ns.OpenXPHistory then ns.OpenXPHistory();if _G.EPUGuildXPHistory and _G.EPUGuildXPHistory:IsShown() then win:Hide() end end end },
        { "Session", 64, function() timeframe = "session" end, timeframe == "session" and "accent" or nil },
        { "Today", 58, function() timeframe = "today" end, timeframe == "today" and "accent" or nil },
        { "7 Days", 62, function() timeframe = "week" end, timeframe == "week" and "accent" or nil },
        { "30 Days", 66, function() timeframe = "month" end, timeframe == "month" and "accent" or nil },
        { "All", 44, function() timeframe = "all" end, timeframe == "all" and "accent" or nil },
        { scopeAll and "All Alts" or "This Char", 82, function() scopeAll = not scopeAll; win.goldTrendPage=0 end },
        { "Graph: " .. graphMode, 84, function()
          local modes = { "both", "bar", "pie", "off" }
          local idx = 1
          for i, m in ipairs(modes) do if m == graphMode then idx = i; break end end
          graphMode = modes[(idx % #modes) + 1]
        end },
      })

      Row({{ "Dungeon runs", 120, function() if ns.OpenDungeonRuns then ns.OpenDungeonRuns(); win:Hide() end end }})

      local since = 0
      if timeframe == "session" then since = sessionStart
      elseif timeframe == "today" then since = TodayStart()
      elseif timeframe == "week" then since = time() - 7 * 86400
      elseif timeframe == "month" then since = time() - 30 * 86400 end

      local sum = ns.GetGoldSummary(since, not scopeAll)
      local netCol = sum.net >= 0 and "|cff4ade80+" or "|cffff6b6b"
      local sumText = GoldFont(pool,12, C.white)
      sumText:SetPoint("TOPLEFT", 0, y)
      sumText:SetText(string.format("Income: |cff4ade80%s|r    Spent: |cffff6b6b%s|r    Net: %s%s|r",
        FormatMoney(sum.income), FormatMoney(sum.expense), netCol, FormatMoney(sum.net)))
      y = y - GoldSpace(sumText,24)
      if sum.transferIn > 0 or sum.transferOut > 0 then
        local moved = GoldFont(pool,11, C.muted, "moved")
        moved:SetPoint("TOPLEFT", 0, y + 4)
        moved:SetText(string.format("Moved, not earned or spent: |cff4ade80+%s|r in, |cffff6b6b-%s|r out (your alts and the guild bank)",
          FormatMoney(sum.transferIn), FormatMoney(sum.transferOut)))
        y = y - GoldSpace(moved,18)
      end

      -- Pie / Donut Chart (Spending by Category)
      if (graphMode == "both" or graphMode == "pie") and sum.expense > 0 then
        local slices = {}
        for _, cat in ipairs(CATEGORIES) do
          local bucket = sum.byCat[cat.id]
          if bucket and bucket.exp > 0 and not cat.transfer then
            slices[#slices + 1] = { cat = cat, val = bucket.exp, pct = (bucket.exp / sum.expense) }
          end
        end
        table.sort(slices, function(a, b) return a.val > b.val end)
        if #slices > 0 then
          Heading("Spending Pie Chart")
          local pieBox, piePool = pool:Frame("pie")
          local legendStep=24+2*GoldDelta()
          local pieH = math.max(154, #slices * legendStep + 12)
          pieBox:SetSize(480, pieH)
          pieBox:SetPoint("TOPLEFT", 0, y)

          local cx, cy, radius = 74, -math.floor(pieH / 2), 54
          local SEGS = 90
          local segIdx = 1
          for index, sl in ipairs(slices) do
            -- Reserve at least one segment for every remaining positive slice.
            -- Tiny categories remain visible and retain their exact legend details.
            local remaining=SEGS-segIdx+1
            local count=index==#slices and remaining or math.max(1,math.min(remaining-(#slices-index),math.floor(sl.pct*SEGS+0.5)))
            local rgb = sl.cat.rgb or { 0.7, 0.7, 0.7 }
            for _ = 1, count do
              if segIdx <= SEGS then
                local angle = ((segIdx - 1) / SEGS) * math.pi * 2
                local tex = piePool:Texture("ARTWORK", "segment")
                tex:SetTexture("Interface\\BUTTONS\\WHITE8X8")
                tex:SetVertexColor(rgb[1], rgb[2], rgb[3], 0.95)
                tex:SetSize(5, 18); tex.goldSlice=sl.cat.id; tex.goldLegendIndex=index
                local px = cx + math.cos(angle) * radius
                local py = cy + math.sin(angle) * radius
                tex:SetPoint("CENTER", pieBox, "TOPLEFT", px, py)
                if tex.SetRotation then tex:SetRotation(angle + math.pi / 2) end
                segIdx = segIdx + 1
              end
            end
          end

          local centerLbl = GoldFont(piePool,12, C.white, "center")
          centerLbl:SetWidth(84); centerLbl:SetWordWrap(true); centerLbl:SetNonSpaceWrap(true); centerLbl:SetJustifyH("CENTER"); centerLbl:SetJustifyV("MIDDLE")
          centerLbl:SetPoint("CENTER", pieBox, "TOPLEFT", cx, cy)
          centerLbl:SetText("Spent\n"..FormatMoney(sum.expense))
          centerLbl:SetHeight(math.max(28,centerLbl:GetStringHeight() or 0))

          local ly = -6
          for index, sl in ipairs(slices) do
            local swatch = piePool:Texture("ARTWORK", "swatch")
            swatch:SetColorTexture(sl.cat.rgb[1], sl.cat.rgb[2], sl.cat.rgb[3], 1)
            swatch:SetSize(12, 12)
            swatch:SetPoint("TOPLEFT", 164, ly - 2)
            local lbl = GoldFont(piePool,12, C.text,"slice-legend")
            lbl:SetPoint("TOPLEFT", 182, ly); lbl:SetWidth(298); lbl:SetWordWrap(true); lbl:SetNonSpaceWrap(true); lbl:SetJustifyV("TOP")
            lbl:SetText(string.format("%s: %s (%.1f%%)", sl.cat.label, FormatMoney(sl.val), sl.pct * 100))
            lbl.goldSlice=sl.cat.id; lbl.goldLegendIndex=index
            local labelH=math.max(14,lbl:GetStringHeight() or 0); lbl:SetHeight(labelH)
            local rowH=math.max(legendStep,labelH+4)
            local hit=piePool:Frame('slice-legend-hit'); hit:SetPoint('TOPLEFT',164,ly); hit:SetSize(316,rowH)
            hit.goldSlice={index=index,label=sl.cat.label,value=sl.val,percent=sl.pct,id=sl.cat.id}
            hit:EnableMouse(true); hit:SetScript('OnEnter',SliceTooltip); hit:SetScript('OnMouseDown',SliceTooltip)
            hit:SetScript('OnLeave',HideTrendTooltip); hit:SetScript('OnHide',HideTrendTooltip)
            ly = ly - rowH
          end
          pieBox:SetHeight(math.max(pieH,-ly+6))
          y = y - math.max(pieH,-ly+6) - 6
        end
      end

      -- Bar Graph (Category Spending + 7-Day Income vs Expense)
      if graphMode == "both" or graphMode == "bar" then
        local bars = {}
        local maxBar = 1
        for _, cat in ipairs(CATEGORIES) do
          local bucket = sum.byCat[cat.id]
          if bucket and bucket.exp > 0 and not cat.transfer then
            bars[#bars + 1] = { cat = cat, val = bucket.exp }
            if bucket.exp > maxBar then maxBar = bucket.exp end
          end
        end
        table.sort(bars, function(a, b) return a.val > b.val end)
        if #bars > 0 then
          Heading("Spending Bar Graph")
          local barBox, barPool = pool:Frame("bars")
          local bh = #bars * 20 + 6
          barBox:SetSize(480, bh)
          barBox:SetPoint("TOPLEFT", 0, y)
          local by = -2
          for _, br in ipairs(bars) do
            local lbl = GoldFont(barPool,11, C.text)
            lbl:SetPoint("TOPLEFT", 0, by)
            lbl:SetText(br.cat.label); lbl:SetWidth(124); lbl.goldCategory=br.cat.id

            local bgBar = barPool:Texture("BACKGROUND")
            bgBar:SetColorTexture(0.14, 0.16, 0.20, 0.9)
            bgBar:SetSize(220, 12)
            bgBar:SetPoint("TOPLEFT", 130, by - 1)

            local fillW = math.max(3, math.floor((br.val / maxBar) * 220))
            local fill = barPool:Texture("ARTWORK")
            fill:SetColorTexture(br.cat.rgb[1], br.cat.rgb[2], br.cat.rgb[3], 0.95)
            fill:SetSize(fillW, 12); fill.goldCategory=br.cat.id
            fill:SetPoint("TOPLEFT", 130, by - 1)

            local valLbl = GoldFont(barPool,11, C.white)
            valLbl:SetPoint("TOPLEFT", 358, by)
            valLbl:SetText(FormatMoney(br.val)); valLbl:SetWidth(122)
            by = by - math.max(20+2*GoldDelta(),(lbl:GetStringHeight() or 0)+4,(valLbl:GetStringHeight() or 0)+4)
          end
          barBox:SetHeight(math.max(bh,-by+4))
          y = y - math.max(bh,-by+4) - 6
        end

        local trendPeriod=db.trendPeriod or "week"
        if trendPeriod~="day" and trendPeriod~="month" then trendPeriod="week" end
        Heading("Gold trend: In = left bar; Out = right bar")
        Row({
          { "24 hours", 80, function() db.trendPeriod="day";win.goldTrendPage=0 end, trendPeriod=="day" and "accent" or nil },
          { "7 days", 72, function() db.trendPeriod="week";win.goldTrendPage=0 end, trendPeriod=="week" and "accent" or nil },
          { "30 days", 76, function() db.trendPeriod="month";win.goldTrendPage=0 end, trendPeriod=="month" and "accent" or nil },
        })
        local dayTotals,range=ns.GoldTrendBins(trendPeriod,not scopeAll,nil,win.goldTrendPage)
        win.goldTrendPage=range.page
        Row({
          { "Previous period", 116, function() win.goldTrendPage=range.page+1 end, nil, range.canOlder },
          { "Current period", 112, function() win.goldTrendPage=0 end, nil, range.canNewer },
          { "Next period", 104, function() win.goldTrendPage=math.max(0,range.page-1) end, nil, range.canNewer },
        })
        local rangeLabel=GoldFont(pool,10,C.muted,"trend-range")
        rangeLabel:SetPoint("TOPLEFT",0,y)
        rangeLabel:SetText(range.error or (date("%b %d %Y %H:%M",range.starts).." to "..date("%b %d %Y %H:%M",range.ends).." (local time)"))
        y=y-GoldSpace(rangeLabel,20)
        local maxDay=1
        for _,d in ipairs(dayTotals) do maxDay=math.max(maxDay,d.inc or 0,d.exp or 0) end
        local trendBox, trendPool = pool:Frame("trend")
        local trendH,baseline=96+2*GoldDelta(),22+2*GoldDelta()
        trendBox:SetSize(480, trendH)
        trendBox:SetPoint("TOPLEFT", 0, y)
        local tBg = trendPool:Texture("BACKGROUND")
        tBg:SetColorTexture(0.10, 0.12, 0.16, 0.85)
        tBg:SetAllPoints()
        for i, dt in ipairs(dayTotals) do
          local step=464/#dayTotals
          local barW=math.min(16,(step-5)/2)
          local gx = 8 + (i - 1) * step + (step-2*barW-2)/2
          local inc,exp=dt.inc or 0,dt.exp or 0
          local incH = inc > 0 and math.max(3, math.floor((inc / maxDay) * 64)) or 2
          local expH = exp > 0 and math.max(3, math.floor((exp / maxDay) * 64)) or 2
          local incBar = trendPool:Texture("ARTWORK", "in")
          incBar:SetColorTexture(0.29, 0.87, 0.50, dt.available and (inc > 0 and 0.95 or 0.2) or 0)
          incBar:SetSize(barW, incH)
          incBar:SetPoint("BOTTOMLEFT", trendBox, "BOTTOMLEFT", gx, baseline)
          local expBar = trendPool:Texture("ARTWORK", "out")
          expBar:SetColorTexture(1.00, 0.42, 0.42, dt.available and (exp > 0 and 0.95 or 0.2) or 0)
          expBar:SetSize(barW, expH)
          expBar:SetPoint("BOTTOMLEFT", trendBox, "BOTTOMLEFT", gx + barW + 2, baseline)
          local dLbl = GoldFont(trendPool,10, C.muted)
          dLbl:SetPoint("BOTTOM", trendBox, "BOTTOMLEFT", gx + barW + 1, 5)
          local every=trendPeriod=="day" and 3 or trendPeriod=="month" and 5 or 1
          dLbl:SetWidth(math.max(40,step*every)); dLbl:SetWordWrap(false)
          dLbl:SetText(not dt.available and "?" or (i==1 or i==#dayTotals or (i-1)%every==0) and dt.label or "")
          local hit=trendPool:Frame("trend-hit")
          hit:SetSize(step,trendH)
          hit.goldIncomeMark,hit.goldExpenseMark=incBar,expBar
          hit:SetPoint("BOTTOMLEFT",trendBox,"BOTTOMLEFT",8+(i-1)*step,0)
          hit:EnableMouse(true)
          dt.all=scopeAll; hit.goldTrend=dt
          hit:SetScript("OnEnter",TrendTooltip)
          hit:SetScript("OnMouseDown",TrendTooltip)
          hit:SetScript("OnLeave",HideTrendTooltip)
          hit:SetScript("OnHide",HideTrendTooltip)
        end
        local hint=GoldFont(pool,10,C.muted,"trend-hint")
        hint:SetPoint("TOPLEFT",0,y-trendH-2)
        hint:SetWidth(480);hint:SetWordWrap(true)
        hint:SetText("Hover/click for sources and coverage. ? = finer totals unavailable; blank buckets do not prove no activity.\nLocal time; transfers excluded. "..(range.noRecords or 0).." buckets without saved observations."
          ..((range.ignoredFuture or 0)>0 and (" "..range.ignoredFuture.." future-dated records excluded.") or ""))
        y = y - math.max(136+2*GoldDelta(),trendH+16+(hint:GetStringHeight() or 28))
      end

      Heading("Export saved history")
      Row({ { "Export All CSV", 132, function() ns.OpenGoldHistoryExport(not scopeAll) end } })
      local exportHint = GoldFont(pool,10, C.muted, "export-hint")
      exportHint:SetPoint("TOPLEFT", 0, y)
      exportHint:SetText("All saved history for the selected character scope and realm. Contains character names.\nManual copy only; CSV is not a restorable addon backup.")
      y = y - GoldSpace(exportHint,34)

      Heading("Spending Budget")
      Row({
        { (b.enabled and "[x] " or "[ ] ") .. "Enable Budget", 130, function() b.enabled = not b.enabled end },
        { (b.warnChat and "[x] " or "[ ] ") .. "Chat Alert", 110, function() b.warnChat = not b.warnChat end },
        { "Clear History", 104, function()
          local hours, days = 0, 0
          for _ in pairs(db.hourly) do hours = hours + 1 end
          for _ in pairs(db.daily) do days = days + 1 end
          win.goldClearNotice = nil
          win.goldClearPending = { db=db, entries=db.entries, hourly=db.hourly, daily=db.daily,
            revision=historyRevision, transactions=#db.entries, hours=hours, days=days }
        end },
      })
      local clear = self.goldClearPending
      if clear then
        Heading("Clear all saved gold history?")
        local preview = GoldFont(pool,11, C.text, "clear-preview")
        preview:SetPoint("TOPLEFT", 0, y); preview:SetWidth(480); preview:SetWordWrap(true)
        preview:SetText(string.format("Transactions: %d. Hourly totals: %d. Permanent daily summaries: %d.\nApplies to ALL characters and ALL realms, regardless of the filters above.\nCannot be undone here. Budgets and preferences are kept.", clear.transactions, clear.hours, clear.days))
        y = y - math.max(68, (preview:GetStringHeight() or 0) + 8)
        local confirm = GoldButton(pool,"Confirm clear", 126, 24, "accent", "clear-confirm")
        confirm:SetPoint("TOPLEFT", 0, y)
        confirm:SetScript("OnClick", function()
          -- A cancelled, hidden, replaced or already-used confirmation cannot
          -- delete history, even if an old click handler is invoked again.
          if win.goldClearPending ~= clear or not win:IsShown() then return end
          local live = DB()
          if clear.revision ~= historyRevision or clear.db ~= live
            or clear.entries ~= live.entries or clear.hourly ~= live.hourly or clear.daily ~= live.daily then
            win.goldClearPending = nil
            win.goldClearNotice = "History changed. Review Clear History again before deleting."
            win:Refresh()
            return
          end
          win.goldClearPending = nil
          live.entries, live.hourly, live.daily = {}, {}, {}
          historyRevision = historyRevision + 1
          win.goldClearNotice = "Gold history cleared. Budgets and preferences were kept."
          confirm:SetEnabled(false)
          win:Refresh()
        end)
        local cancel = GoldButton(pool,"Cancel", 86, 24, nil, "clear-cancel")
        cancel:SetPoint("TOPLEFT", confirm:GetWidth()+6, y)
        cancel:SetScript("OnClick", function()
          if win.goldClearPending ~= clear then return end
          win.goldClearPending, win.goldClearNotice = nil, nil
          win:Refresh()
        end)
        y = y - math.max(confirm:GetHeight(),cancel:GetHeight())-6
      elseif self.goldClearNotice then
        local notice = GoldFont(pool,11, C.muted, "clear-notice")
        notice:SetPoint("TOPLEFT", 0, y); notice:SetWidth(480); notice:SetWordWrap(true)
        notice:SetText(self.goldClearNotice)
        y = y - GoldSpace(notice,30)
      end
      if b.enabled then
        Row({
          { "Daily: " .. (b.dailyGold or 50) .. "g", 96, function() end },
          { "-10g", 48, function() b.dailyGold = math.max(10, (b.dailyGold or 50) - 10) end },
          { "+10g", 48, function() b.dailyGold = (b.dailyGold or 50) + 10 end },
          { "Weekly: " .. (b.weeklyGold or 250) .. "g", 110, function() end },
          { "-50g", 48, function() b.weeklyGold = math.max(25, (b.weeklyGold or 250) - 50) end },
          { "+50g", 48, function() b.weeklyGold = (b.weeklyGold or 250) + 50 end },
        })
        local st = ns.GetGoldBudgetStatus()
        if st then
          local dPct = st.dailyLimit > 0 and math.floor((st.dailySpent / st.dailyLimit) * 100 + 0.5) or 0
          local wPct = st.weeklyLimit > 0 and math.floor((st.weeklySpent / st.weeklyLimit) * 100 + 0.5) or 0
          local dCol = dPct >= 100 and "|cffff6b6b" or (dPct >= 80 and "|cffffd100" or "|cff4ade80")
          local wCol = wPct >= 100 and "|cffff6b6b" or (wPct >= 80 and "|cffffd100" or "|cff4ade80")
          local bLine = GoldFont(pool,11, C.text)
          bLine:SetPoint("TOPLEFT", 0, y)
          bLine:SetText(string.format("Today: %s%s|r / %s (%d%%)    7-Day: %s%s|r / %s (%d%%)",
            dCol, FormatMoney(st.dailySpent), FormatMoney(st.dailyLimit), dPct,
            wCol, FormatMoney(st.weeklySpent), FormatMoney(st.weeklyLimit), wPct))
          y = y - GoldSpace(bLine,22)
        end
      end

      Heading("Breakdown by Category")
      for _, cat in ipairs(CATEGORIES) do
        local bucket = sum.byCat[cat.id]
        if bucket and (bucket.inc > 0 or bucket.exp > 0) then
          local line = GoldFont(pool,11, C.text)
          line:SetPoint("TOPLEFT", 4, y)
          local parts = {}
          if bucket.inc > 0 then parts[#parts + 1] = "|cff4ade80+" .. FormatMoney(bucket.inc) .. "|r" end
          if bucket.exp > 0 then parts[#parts + 1] = "|cffff6b6b-" .. FormatMoney(bucket.exp) .. "|r" end
          line:SetText(string.format("%s%s|r%s:  %s", cat.color, cat.label, cat.transfer and " |cff888888(moved, not spent)|r" or "", table.concat(parts, "   ")))
          y = y - GoldSpace(line,18)
        end
      end

      Heading("Recent Transactions (" .. math.min(25, #sum.entries) .. " of " .. #sum.entries .. ")")
      if sum.fromTotals then
        local note = GoldFont(pool,11, C.muted, "older")
        note:SetPoint("TOPLEFT", 4, y + 2)
        note:SetText(string.format("Only the last %d gold changes are listed one by one. Older ones are kept\nas hourly totals for %d days, then as daily summaries with no automatic expiry. They still count in the figures above.", MAX_ENTRIES, HOURLY_DAYS))
        y = y - GoldSpace(note,32)
      end
      if #sum.entries == 0 then
        local empty = GoldFont(pool,11, C.muted)
        empty:SetPoint("TOPLEFT", 4, y)
        empty:SetText(sum.fromTotals and "None of this timeframe's gold changes are in the last " .. MAX_ENTRIES .. "." or "No gold transactions recorded in this timeframe yet.")
        y = y - GoldSpace(empty,20)
      else
        for i = 1, math.min(25, #sum.entries) do
          local e = sum.entries[i]
          local cat = CAT_MAP[e.cat] or CAT_MAP.other
          local dCol = e.delta >= 0 and "|cff4ade80+" or "|cffff6b6b"
          if cat.transfer then dCol = e.delta >= 0 and "|cffa3afc2+" or "|cffa3afc2" end
          local short = ns.Short and ns.Short(e.who or "?") or (e.who or "?")
          local rowText = GoldFont(pool,11, C.text)
          rowText:SetPoint("TOPLEFT", 4, y)
          rowText:SetText(string.format("|cff888888%s|r  %s  %s%s|r  %s%s|r",
            date("%m/%d %H:%M", e.t or 0), short, cat.color, cat.label, dCol, FormatMoney(e.delta)))
          y = y - GoldSpace(rowText,18)
        end
      end
      local retention=GoldFont(pool,11,C.muted,"retention")
      retention:SetPoint("TOPLEFT",0,y); retention:SetWidth(480); retention:SetWordWrap(true)
      retention:SetText("History: last 2,000 transactions; 90 days of hourly totals; daily summaries never expire automatically. Clear History deletes all of these."
        .. (sum.dailyPartial and " This range overlaps part of an archived day; archived totals have daily precision." or ""))
      y=y-GoldSpace(retention,48)
      child:SetHeight(math.max(440, -y + 20))
      scroll:SetVerticalScroll(math.max(0,math.min(scroll:GetVerticalScroll() or 0,child:GetHeight()-(scroll:GetHeight() or 0))))
    end
  end
  win:Refresh()
  win:Show()
end

if hooksecurefunc then
  -- A guild-funded repair (RepairAllItems(true)) doesn't touch the player's gold.
  if RepairAllItems then hooksecurefunc("RepairAllItems", function(guild) if not guild then SetPending("repair", 3) end end) end
  if TakeTaxiNode then hooksecurefunc("TakeTaxiNode", function() SetPending("flight", 4) end) end
  -- Gold mailed to, or taken from mail sent by, one of your own characters.
  if SendMail then
    hooksecurefunc("SendMail", function(to)
      local money = GetSendMailMoney and SafeNum(GetSendMailMoney()) or 0
      if money > 0 and ns.IsMyCharacter(to) then SetPending("alts", 6, -1, money) end
    end)
  end
  local function FromMyCharacter(i)
    if not GetInboxHeaderInfo then return end
    local _, _, sender, _, money, cod = GetInboxHeaderInfo(i)
    if (SafeNum(money) or 0) > 0 and (SafeNum(cod) or 0) == 0 and ns.IsMyCharacter(sender) then
      SetPending("alts", 4, 1)
    end
  end
  if TakeInboxMoney then hooksecurefunc("TakeInboxMoney", FromMyCharacter) end
  if AutoLootMailItem then hooksecurefunc("AutoLootMailItem", FromMyCharacter) end
end

if ns.On then
  ns.On("PLAYER_LOGIN", function()
    lastMoney = GetMoney and SafeNum(GetMoney()) or 0
    if ns.db then
      local db = DB()
      TrimEntries(db)
      PruneHourly(db)
    end
  end)
  ns.On("PLAYER_MONEY", function()
    local cur = GetMoney and SafeNum(GetMoney())
    if not cur then return end
    if lastMoney ~= nil and cur ~= lastMoney then
      local cat, amount = DetectCategory(cur - lastMoney)
      RecordDelta(cur - lastMoney, cat, amount)
    end
    lastMoney = cur
  end)
  ns.On("MERCHANT_SHOW", function() openState.merchant = true end)
  ns.On("MERCHANT_CLOSED", function() openState.merchant = false end)
  ns.On("AUCTION_HOUSE_SHOW", function() openState.auction = true end)
  ns.On("AUCTION_HOUSE_CLOSED", function() openState.auction = false end)
  ns.On("MAIL_SHOW", function() openState.mail = true end)
  ns.On("MAIL_CLOSED", function() openState.mail = false end)
  ns.On("TRAINER_SHOW", function() openState.trainer = true end)
  ns.On("TRAINER_CLOSED", function() openState.trainer = false end)
  ns.On("TRADE_SHOW", function() openState.trade = true end)
  ns.On("TRADE_CLOSED", function() openState.trade = false end)
  ns.On("GUILDBANKFRAME_OPENED", function() openState.guildbank = true end)
  ns.On("GUILDBANKFRAME_CLOSED", function() openState.guildbank = false end)
  ns.On("QUEST_TURNED_IN", function() SetPending("loot", 3) end)
  ns.On("CHAT_MSG_MONEY", function() SetPending("loot", 2) end)
end


-- Private dungeon observations. A second view of gold entries, never another
-- transaction in the gold ledger. Item values are unsold vendor estimates.
do
  local MAX_RUNS, MAX_ITEMS, RESUME = 100, 512, 900
  local owner, cursor, inside, seen = nil, nil, false, {}
  local runWin
  local function Num(v, max)
    if issecretvalue and issecretvalue(v) then return nil end
    if type(v)=="number" and v==v and v>=0 and v<=(max or 1e12) then return v end
  end
  local function Text(v)
    if issecretvalue and issecretvalue(v) then return nil end
    if type(v)=="string" and #v<=2048 then return v end
  end
  local function Store()
    if type(ns.cdb)~="table" then return nil end
    if owner~=ns.cdb then owner=ns.cdb;cursor=nil;inside=false;seen={} end
    if owner.dungeonRuns==nil then owner.dungeonRuns={version=1,runs={},daily={}} end
    local d=owner.dungeonRuns
    if type(d)~="table" or d.version~=1 or type(d.runs)~="table" or type(d.daily)~="table" then return nil end
    return d
  end
  local function Location()
    if not IsInInstance or not GetInstanceInfo then return nil end
    local ok,kind=IsInInstance()
    if issecretvalue and (issecretvalue(ok) or issecretvalue(kind)) then return nil end
    if ok~=true or kind~="party" then return nil end
    local name,typ,difficulty,_,_,_,_,id=GetInstanceInfo()
    name,typ=Text(name),Text(typ);difficulty,id=Num(difficulty,10000),Num(id,1e7)
    if not name or name=="" or typ~="party" or not difficulty or not id or id<1 then return nil end
    return {name=name,id=id,difficulty=difficulty,key=id..":"..difficulty}
  end
  local function Accrue(d)
    local now=Num(GetTime())
    if d and d.active and inside and now and cursor then
      d.active.seconds=d.active.seconds+math.max(0,now-cursor)
    end
    cursor=now
  end
  local function Fold(d,r)
    -- Permanent completed-run totals. Detailed loot is capped separately.
    local key=date("%Y-%m-%d",r.finished)
    d.daily[key]=d.daily[key] or {}
    local b=d.daily[key][r.key]
    if not b then b={name=r.name,runs=0,seconds=0,gold=0,repairs=0,units=0};d.daily[key][r.key]=b end
    for _,k in ipairs({"seconds","gold","repairs","units"}) do b[k]=b[k]+r[k] end
    b.runs=b.runs+1
  end
  local function Finish(d,why)
    if not d or not d.active then return end
    Accrue(d)
    local r=d.active;r.finished=ns.Now();r.reason=why
    Fold(d,r);table.insert(d.runs,1,r)
    if #d.runs>MAX_RUNS then table.remove(d.runs) end
    d.active=nil;cursor=nil;inside=false;seen={}
  end
  function ns.CheckDungeonRun()
    local d=Store();if not d then return end
    local loc=Location();local r=d.active
    if r then
      Accrue(d)
      if loc and loc.key==r.key and (not r.leftAt or ns.Now()-r.leftAt<=RESUME) then
        r.leftAt=nil;inside=true;return r
      end
      if not r.leftAt then r.leftAt=ns.Now() end
      inside=false
      if loc or ns.Now()-r.leftAt>RESUME then Finish(d,"Left dungeon") else return r end
    end
    if not loc then d.stoppedKey=nil end
    if loc and d.stoppedKey~=loc.key then
      r={name=loc.name,id=loc.id,difficulty=loc.difficulty,key=loc.key,started=ns.Now(),
        seconds=0,gold=0,repairs=0,otherNet=0,units=0,items={},itemKinds=0,skipped=0}
      d.active=r;inside=true;cursor=Num(GetTime());seen={};return r
    end
  end
  function ns.FinishDungeonRun()
    local d=Store();if not d or not d.active then return end
    Finish(d,"Finished by player");local loc=Location();d.stoppedKey=loc and loc.key or nil
  end
  function ns.NewDungeonRun()
    local d=Store();if d and d.active then Finish(d,"New run") end
    if d then d.stoppedKey=nil end;return ns.CheckDungeonRun()
  end
  function ns.RecordDungeonGold(delta,cat)
    delta=SafeNum(delta);if not delta or not Num(math.abs(delta)) then return end
    local r=ns.CheckDungeonRun();if not r or not inside then return end
    if ns.IsGoldTransfer(cat) then return end
    if cat=="loot" and delta>0 then r.gold=r.gold+delta
    elseif cat=="repair" and delta<0 then r.repairs=r.repairs-delta
    else r.otherNet=r.otherNet+delta end
  end
  -- Match only the client's localized personal loot formats. Group loot,
  -- crafting, trade messages and encounter events must not duplicate drops.
  local function ParseFormat(msg,fmt)
    fmt=Text(fmt);if not fmt or fmt=="" then return end
    local pattern,order,i,nextArg={}, {},1,1
    while i<=#fmt do
      local tail=fmt:sub(i);local token,position,kind=tail:match("^(%%(%d+)%$([sd]))")
      if not token then token,kind=tail:match("^(%%([sd]))");position=nil end
      if token then
        pattern[#pattern+1]=kind=="d" and "(%d+)" or "(.-)"
        order[#order+1]=tonumber(position) or nextArg;nextArg=nextArg+1;i=i+#token
      elseif tail:sub(1,2)=="%%" then pattern[#pattern+1]="%%";i=i+2
      else pattern[#pattern+1]=fmt:sub(i,i):gsub("(%W)","%%%1");i=i+1 end
    end
    local captures={msg:match("^"..table.concat(pattern).."$")}
    if #captures==0 then return end
    local args={};for n,v in ipairs(captures) do args[order[n]]=v end
    return args[1],tonumber(args[2]) or 1
  end
  local function Loot(msg,_,_,_,_,_,_,_,_,_,lineID)
    msg=Text(msg);if not msg then return end
    local r=ns.CheckDungeonRun();if not r or not inside then return end
    local link,count=ParseFormat(msg,LOOT_ITEM_SELF_MULTIPLE)
    if not link then link,count=ParseFormat(msg,LOOT_ITEM_SELF) end
    if not link or not Num(count,100000) or count<1 or count%1~=0 then return end
    local id=tonumber(link:match("|Hitem:(%d+):"))
    if not Num(id,1e10) or id<1 or id%1~=0 or not link:match("|h.-|h|r$") then return end
    lineID=Num(lineID,1e15)
    if lineID and lineID>0 then
      if seen[lineID] then return end
      -- Bounded duplicate guard; no heuristic dedupe of identical legitimate drops.
      seen[lineID]=true;seen.n=(seen.n or 0)+1
      if seen.n>2048 then seen={n=1,[lineID]=true} end
    end
    local item=r.items[id]
    if not item then
      if r.itemKinds>=MAX_ITEMS then r.skipped=r.skipped+count;return end
      item={id=id,link=link,count=0};r.items[id]=item;r.itemKinds=r.itemKinds+1
    end
    item.count=item.count+count;r.units=r.units+count
  end
  function ns.DungeonLootRows(r)
    local rows,total,unknown={},0,0
    for id,item in pairs(r and r.items or {}) do
      local name,link,quality,_,_,_,_,_,_,icon,price
      if GetItemInfo then name,link,quality,_,_,_,_,_,_,icon,price=GetItemInfo(item.link) end
      price=Num(price);name,link=Text(name),Text(link)
      local value=price and price*item.count or nil
      if value then total=total+value else unknown=unknown+item.count end
      rows[#rows+1]={id=id,name=name or ("Item "..id),link=link or item.link,count=item.count,
        value=value,quality=Num(quality,10),icon=icon}
    end
    table.sort(rows,function(a,b) if (a.value or -1)~=(b.value or -1) then return (a.value or -1)>(b.value or -1) end;return a.id<b.id end)
    return rows,total,unknown
  end
  function ns.GetDungeonRuns()
    ns.CheckDungeonRun();local d=Store()
    return d and d.active,d and d.runs or {},d and d.daily or {}
  end
  function ns.GetDungeonRunSummary(days)
    ns.CheckDungeonRun();local d=Store();local totals={runs=0,gold=0,repairs=0,seconds=0,units=0}
    if not d then return totals end
    local cutoff=""
    if days then
      local t=date("*t",ns.Now());t.day=t.day-days+1;t.hour,t.min,t.sec,t.isdst=0,0,0,nil
      cutoff=date("%Y-%m-%d",time(t))
    end
    for day,instances in pairs(d.daily) do
      if day>=cutoff then for _,row in pairs(instances) do
        for k in pairs(totals) do totals[k]=totals[k]+(row[k] or 0) end
      end end
    end
    return totals
  end
  ns.On("PLAYER_ENTERING_WORLD",function() ns.CheckDungeonRun() end)
  ns.On("ZONE_CHANGED_NEW_AREA",function() ns.CheckDungeonRun() end)
  ns.On("PLAYER_LOGOUT",function() local d=Store();Accrue(d) end)
  ns.On("CHAT_MSG_LOOT",Loot)
  -- Not a timer: this event only refreshes a visible estimate after cache arrival.
  ns.On("GET_ITEM_INFO_RECEIVED",function() if runWin and runWin:IsShown() then runWin:Refresh() end end)

  function ns.OpenDungeonRuns()
    if not runWin then
      runWin=ns.InterfaceWindow("EPUGuildDungeonRuns",UIParent,"Dungeon drops & gold",700,620)
      local scroll=CreateFrame("ScrollFrame",nil,runWin);scroll:SetPoint("TOPLEFT",14,-42);scroll:SetPoint("BOTTOMRIGHT",-14,14)
      local child=CreateFrame("Frame",nil,scroll);child:SetWidth(660);child:SetHeight(550);scroll:SetScrollChild(child)
      scroll:EnableMouseWheel(true);scroll:SetScript("OnMouseWheel",function(self,delta)
        self:SetVerticalScroll(math.max(0,math.min(math.max(0,child:GetHeight()-self:GetHeight()),self:GetVerticalScroll()-delta*36)))
      end)
      runWin.pool=ns.NewWidgetPool(child);runWin.child=child;runWin.page=1
      runWin:SetScript("OnUpdate",function(self,dt) self.elapsed=(self.elapsed or 0)+dt;if self.elapsed>=5 then self.elapsed=0;self:Refresh() end end)
      function runWin:Refresh()
        if self.refreshing then return end;self.refreshing=true
        local active,runs=ns.GetDungeonRuns();local C=ns.InterfaceColors;local pool=self.pool;pool:ReleaseAll();local y=-4
        local function TextRow(text,color)
          local f=pool:Font(12,color or C.text,"dungeon-text");f:SetPoint("TOPLEFT",0,y);f:SetWidth(650);f:SetHeight(0)
          f:SetWordWrap(true);f:SetText(text);local h=math.max(16,f:GetStringHeight() or 16);f:SetHeight(h);y=y-h-9
        end
        local function Buttons(list)
          local x=0
          for _,v in ipairs(list) do
            local button=pool:Button(v[1],v[2],24,nil,"dungeon-controls");button:SetPoint("TOPLEFT",x,y)
            button:SetScript("OnClick",function() v[3]();self:Refresh() end);x=x+v[2]+6
          end
          y=y-34
        end
        TextRow("Your character's dungeon runs. Auto-tracks while inside a 5-player dungeon; raids and outdoor loot are excluded.",C.muted)
        Buttons({{"Current run",100,function() self.selected=nil;self.lootPage=1 end},
          {"Finish run",90,function() ns.FinishDungeonRun();self.selected=nil end},
          {"New run",90,function() ns.NewDungeonRun();self.selected=nil;self.lootPage=1 end},
          {"Gold tracker",100,function() ns.OpenGoldTracker();self:Hide() end}})
        Buttons({{"Today",80,function() self.days=1 end},{"7 days",80,function() self.days=7 end},
          {"30 days",80,function() self.days=30 end},{"All time",80,function() self.days=nil end}})
        local totals=ns.GetDungeonRunSummary(self.days)
        TextRow((self.days and (self.days.." day(s)") or "All time")..": "..totals.runs.." completed runs; "..FormatMoney(totals.gold).." loot/quest gold; "..totals.units.." received items",C.gold)
        local r=self.selected or active
        if r then
          TextRow(r.name.." - "..(r.finished and "Finished" or r.leftAt and "Paused outside" or "Recording"),C.gold)
          TextRow(string.format("%dm %ds inside; %d items received",math.floor(r.seconds/60),math.floor(r.seconds%60),r.units))
          TextRow("Loot / quest gold: "..FormatMoney(r.gold).."  |  Repairs inside: "..FormatMoney(r.repairs))
          TextRow("Recorded gold less repairs: "..FormatMoney(r.gold-r.repairs).."  |  per hour: "..(r.seconds>=60 and FormatMoney((r.gold-r.repairs)*3600/r.seconds) or "-- (under 1 minute)"))
          if r.otherNet~=0 then TextRow("Other cash changes: "..FormatMoney(r.otherNet).." (excluded from loot earnings)",C.muted) end
          local rows,estimate,unknown=ns.DungeonLootRows(r)
          TextRow("Unsold vendor estimate: "..FormatMoney(estimate)..(unknown>0 and ("; "..unknown.." items have no cached price") or ""),C.gold)
          TextRow("Estimate is not earned gold. Later AH/vendor sales and repairs outside the dungeon are not assigned to this run. New run splits repeated resets; leaving pauses for up to 15 minutes.",C.muted)
          if r.skipped>0 then TextRow(r.skipped.." additional items exceeded this run's detail limit.",C.muted) end
          self.lootPage=math.max(1,math.min(self.lootPage or 1,math.max(1,math.ceil(#rows/12))))
          Buttons({{"Previous loot",110,function() self.lootPage=math.max(1,self.lootPage-1) end},
            {"Next loot",100,function() self.lootPage=self.lootPage+1 end}})
          for i=(self.lootPage-1)*12+1,math.min(#rows,self.lootPage*12) do
            local row=rows[i];local button=pool:Button(row.count.." x "..row.name.." - "..(row.value and FormatMoney(row.value) or "price unknown"),640,24,nil,"dungeon-loot")
            button:SetPoint("TOPLEFT",0,y);y=y-30
            button:SetScript("OnEnter",function(b) GameTooltip:SetOwner(b,"ANCHOR_RIGHT");GameTooltip:SetHyperlink(row.link);GameTooltip:Show() end)
            button:SetScript("OnLeave",function() GameTooltip:Hide() end)
          end
        else TextRow("No active run. Enter a dungeon to start recording. Earlier drops cannot be recovered.",C.muted) end
        TextRow("Recent runs (last 100; completed daily totals retained)",C.gold)
        self.page=math.max(1,math.min(self.page,math.max(1,math.ceil(#runs/8))))
        Buttons({{"Previous runs",110,function() self.page=math.max(1,self.page-1) end},
          {"Next runs",100,function() self.page=self.page+1 end}})
        for i=(self.page-1)*8+1,math.min(#runs,self.page*8) do
          local saved=runs[i];local button=pool:Button(date("%m/%d %H:%M",saved.started).." "..saved.name.." - "..FormatMoney(saved.gold-saved.repairs),640,24,nil,"dungeon-run")
          button:SetPoint("TOPLEFT",0,y);y=y-30
          button:SetScript("OnClick",function() self.selected=saved;self.lootPage=1;self:Refresh() end)
        end
        child:SetHeight(math.max(550,-y+10));self.refreshing=false
      end
    end
    runWin:Show();runWin:Refresh()
  end
end
