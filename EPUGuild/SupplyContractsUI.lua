local _,ns=...
local window
local function Font(w,text,y,h)
  local f=ns.InterfaceFont(w,12,ns.InterfaceColors.text);f:SetPoint('TOPLEFT',20,y);f:SetWidth(760);f:SetHeight(h);f:SetWordWrap(true);f:SetText(text);return f
end
local function Input(w,width,label,x,y)
  local b=ns.InterfaceInput(w,width,label);b:SetPoint('TOPLEFT',x,y);return b
end
local function Button(w,label,width,x,y,fn)
  local b=ns.InterfaceButton(w,label,width,26);b:SetPoint('TOPLEFT',x,y);b:SetScript('OnClick',function()if w:Allowed()then fn()end end);return b
end
function ns.OpenSupplyContracts(id)
  if not window then
    local w=ns.InterfaceWindow('EPUGuildSupplyContracts',UIParent,'Guild supply contracts',800,730);window=w
    function w:Allowed()return self:IsShown() and self.who==ns.me and self.character==ns.cdb and self.guild==ns.GuildKey()end
    function w:Render()
      local rows=ns.SupplyContracts();self.index=math.max(1,math.min(self.index or 1,#rows))
      self.view=rows[self.index];local v=self.view
      self.receiptIndex=math.max(1,math.min(self.receiptIndex or 1,v and #v.receipts or 0));self.proofIndex=math.max(1,math.min(self.proofIndex or 1,v and #v.verified or 0))
      self.receipt=v and v.receipts[self.receiptIndex];self.proof=v and v.verified[self.proofIndex]
      if v then
        self.summary:SetText(self.index..'/'..#rows..' '..v.title..' ['..v.status..']\n'..ns.ItemName(v.item,true)..' → '..v.recipient..' | target '..v.quantity..' | deadline '..date('%Y-%m-%d %H:%M',v.deadline)..' (local time)\nPromises '..v.pledged..'; verified deliveries '..v.delivered..'; remaining '..v.remaining..'; evidence unavailable/conflicting '..v.pendingEvidence..(v.conflict and '\nCONFLICT: do not rely on this contract.' or ''))
        self.evidence:SetText('Physical stock '..v.ledger.physical..'; existing request deductions '..v.ledger.requested..'. Promises do not change these counts.\nEligible receipt: '..(self.receipt and (self.receipt.who..' / '..self.receipt.quantity..' units / '..self.receipt.id..(self.receipt.late and ' (late)' or '')) or 'none observed')..'\nVerification: '..(self.proof and (self.proof.receipt..' ['..self.proof.status..']') or 'none observed'))
      else self.summary:SetText('No contracts observed. Refresh page 1 to ask online authors.');self.evidence:SetText('') end
      self.pledge:SetEnabled(v and v.status=='open' and not v.overdue and not v.conflict or false)
      self.withdraw:SetEnabled(v and v.status=='open' and not v.overdue or false)
      self.verify:SetEnabled(v and not v.conflict and v.status=='open' and ns.IsBankTrusted(ns.me) and #v.receipts>0 or false)
      self.revoke:SetEnabled(v and ns.IsBankTrusted(ns.me) and self.proof and self.proof.status=='verified' or false)
      self.complete:SetEnabled(v and v.status=='open' and ns.IsBankTrusted(ns.me) and v.remaining==0 and v.pendingEvidence==0 and not v.conflict or false)
      self.cancel:SetEnabled(v and v.status=='open' and ns.IsBankTrusted(ns.me) or false)
    end
    function w:Result(ok,message)self:Render();self.status:SetText(message or (ok and 'Saved explicitly.' or 'Not accepted; review current evidence.'))end
    Font(w,'Voluntary quantities and deadlines. No stock reservation, automatic payment or automatic request. Officers verify whole recorded donation receipts; retained history may be incomplete.',-44,44)
    w.previous=Button(w,'Previous',100,20,-96,function()w.index=(w.index or 1)-1;w:Render()end)
    w.next=Button(w,'Next',100,130,-96,function()w.index=(w.index or 1)+1;w:Render()end)
    w.refresh=Button(w,'Refresh page 1',150,240,-96,function()w.page=0;local ok,msg=ns.RefreshSupplyContracts(0);w:Result(ok,msg)end)
    w.more=Button(w,'Next refresh page',170,400,-96,function()local page=math.min(83,(w.page or 0)+1);local ok,msg=ns.RefreshSupplyContracts(page);if ok then w.page=page end;w:Result(ok,'Page '..(page+1)..': '..msg)end)
    w.localRefresh=Button(w,'Review local',150,580,-96,function()w:Render();w.status:SetText('Local evidence refreshed; no completeness or receipt acknowledgement implied.')end)
    w.summary=Font(w,'',-136,95);w.evidence=Font(w,'',-229,65)
    w.nextReceipt=Button(w,'Next receipt',130,20,-300,function()local v=w.view;if v and #v.receipts>0 then w.receiptIndex=(w.receiptIndex or 1)%#v.receipts+1;w:Render()end end)
    w.nextProof=Button(w,'Next proof',130,165,-300,function()local v=w.view;if v and #v.verified>0 then w.proofIndex=(w.proofIndex or 1)%#v.verified+1;w:Render()end end)
    w.quantity=Input(w,100,'Own quantity',20,-342)
    w.pledge=Button(w,'Commit own quantity',180,135,-342,function()local v=w.view;if v then w:Result(ns.PledgeSupplyContract(v.id,tonumber(w.quantity:GetText()),false,v.context))end end)
    w.withdraw=Button(w,'Withdraw own',150,325,-342,function()local v=w.view;if v then w:Result(ns.PledgeSupplyContract(v.id,nil,true,v.context))end end)
    w.remind=Button(w,'Enable reminder',140,485,-342,function()local v=w.view;if v then local ok=ns.SetSupplyReminder(v.id,true,v.context);w:Result(ok,ok and 'Private reminder enabled; requires an active own promise within one hour of deadline.' or 'Context changed; review again.')end end)
    w.unremind=Button(w,'Reminder off',125,635,-342,function()local v=w.view;if v then local ok=ns.SetSupplyReminder(v.id,false,v.context);w:Result(ok,ok and 'Private reminder disabled.' or 'Context changed; review again.')end end)
    w.verify=Button(w,'Verify shown receipt',185,20,-372,function()local v=w.view;local row=w.receipt;if row then w:Result(ns.VerifySupplyReceipt(v.id,row.id,v.context,row))end end)
    w.revoke=Button(w,'Revoke shown proof',185,215,-372,function()local v=w.view;local row=w.proof;if row then w:Result(ns.RevokeSupplyReceipt(row.receipt,row.t,v.context))end end)
    w.complete=Button(w,'Officer: complete',160,410,-372,function()local v=w.view;if v then w:Result(ns.CloseSupplyContract(v.id,false,v.context))end end)
    w.cancel=Button(w,'Officer: cancel',160,580,-372,function()local v=w.view;if v then w:Result(ns.CloseSupplyContract(v.id,true,v.context))end end)
    Font(w,'Create: review B12 evidence first; enter a quantity and deadline in hours (up to 672). Recipient is a full guild character name or the guild-bank key shown below.',-412,43)
    w.item=Input(w,100,'Item ID',20,-470);w.title=Input(w,220,'Title',130,-470);w.goal=Input(w,100,'Quantity',360,-470);w.hours=Input(w,100,'Hours',470,-470);w.recipient=Input(w,180,'Recipient',580,-470)
    w.review=Button(w,'Review restock evidence',220,20,-510,function()
      w.proposal=nil;local r,why=ns.PreviewSupplyContract(ns.ItemID(w.item:GetText()));w.proposal=r
      if r then
        local stock='Physical stock '..r.restock.ledger.physical..'; known request deductions '..r.restock.ledger.requested..'. '
        if r.demandKnown==false then w.status:SetText(stock..'No suggested quantity. '..r.reason..' Your typed quantity is unchanged.')
        else w.status:SetText(stock..'B12 target '..r.restock.target..'; suggested gap '..r.suggested..'. '..r.restock.confidence..'. '..r.restock.unknown) end
      else w.status:SetText(why)end
      w.create:SetEnabled(r~=nil)
    end)
    w.create=Button(w,'Create explicit contract',220,250,-510,function()
      local hours=tonumber(w.hours:GetText());local result,msg=ns.CreateSupplyContract(w.proposal,w.title:GetText(),tonumber(w.goal:GetText()),hours and ns.Now()+hours*3600,w.recipient:GetText())
      if result then w.proposal=nil;w.create:SetEnabled(false) end;w:Result(result,msg)
    end)
    w.share=Button(w,'Share eligible records',220,480,-510,function()local sent,refused=ns.ShareOwnSupplyContracts();w:Result(true,sent..' eligible records queued; '..refused..' unavailable. Delivery is unacknowledged; members must share their own promises; current officers may attest retained contract/proof records.')end)
    w.status=Font(w,'',-550,90)
    Font(w,'Refresh: 25 records per online responder per page, five-second spacing. Use later pages for larger stores (up to 84). Offline authors, old clients, pruned donations and full guild coverage remain unknown. Officer relay is a current attestation, not a historical signature. No automatic helper export.',-646,58)
    w.item:SetScript('OnTextChanged',function()w.proposal=nil;w.create:SetEnabled(false)end)
  end
  local w=window
  if w.who~=ns.me or w.character~=ns.cdb or w.guild~=ns.GuildKey() then
    w.who=ns.me;w.character=ns.cdb;w.guild=ns.GuildKey();w.proposal=nil;w.create:SetEnabled(false);w.index=1;w.page=0
    w.item:SetText('');w.title:SetText('');w.goal:SetText('');w.quantity:SetText('');w.hours:SetText('24');w.recipient:SetText(ns.GB_KEY)
  end
  if id then for n,row in ipairs(ns.SupplyContracts())do if row.id==id then w.index=n;break end end end
  w:Show();w:Render()
end
local slash=SlashCmdList.EPUGUILD
SlashCmdList.EPUGUILD=function(text)
  if type(text)=='string' and text:lower():match('^%s*supplies%s*$')then return ns.OpenSupplyContracts()end
  return slash(text)
end
