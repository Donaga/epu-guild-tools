"""Market-wide demand never becomes a personal sales guarantee or automatic batch."""
from simcore import *
A=Client('Chris Baker')
A.ex('__review=__ns.MarketDemandReview({volume=1000,quantity=2},4)')
check('batch share uses output quantity and whole market volume',A.ev('__review.output==8 and __review.marketSharePct==.8'))
check('trial policy is capped at three crafts',A.ev('__review.trialCrafts==3 and __review.trialSharePct==1 and __review.trialMaxCrafts==3'))
check('larger explicit batch is warned not mutated',A.ev('__review.aboveTrial and __review.output==8'))
A.ex('__low=__ns.MarketDemandReview({volume=20,quantity=10},1)')
check('low volume can yield no whole-craft suggestion',A.ev('__low.trialCrafts==0 and __low.aboveTrial'))
for label,expr in [('absent','nil'),('zero','0'),('negative','-1'),('nan','0/0'),('infinity','math.huge')]:
 check(label+' volume cannot imply personal capacity',A.ev('not __ns.MarketDemandReview({volume='+expr+',quantity=1},1).known'))
check('fractional output quantity is unconfirmed',A.ev('not __ns.MarketDemandReview({volume=500,quantity=1.5},1).known'))
check('fractional batch uses whole crafts consistently',A.ev('__ns.MarketDemandReview({volume=500,quantity=1},1.9).output')==1)
A.ex('__row={volume=500,quantity=1,score=100}; __ns.MarketDemandReview(__row,20)')
check('review does not rewrite market ranking or row data',A.ev('__row.score==100 and __row.quantity==1 and __row.volume==500'))
check('negative batch is not accepted',A.ev('not __ns.MarketDemandReview({volume=500,quantity=1},-1).known'))
A.ex('''
__ns.cdb.recipes={Tailoring={rank=100,market={[30000]={quantity=2,reagents={2589,1}}}}}
AHledgerAPI={GetPrice=function(id) return {minBuyout=id==30000 and 10000 or 1000,median=id==30000 and 10000 or 1000,soldPerDay=1000,updated=__now,market='Test market'} end}
SlashCmdList.EPUGUILD('market'); EPUGuildGatheringMarket.buyTab:Click(); EPUGuildGatheringMarket.crafts:SetText('4')
__hover=nil
for _,button in ipairs(__frames) do if button.row and button.row.item==30000 and button.summary then __hover=button end end
GameTooltip._lines={}; __hover:GetScript('OnEnter')(__hover)
__tips=table.concat(GameTooltip._lines,' / ')
''')
check('real craft tooltip labels whole-market and personal uncertainty', 'Market units/day (source estimate)' in A.ev('__tips') and 'your sales capacity is unconfirmed' in A.ev('__tips'))
check('real tooltip uses selected batch and states the trial policy', '0.80%' in A.ev('__tips') and 'Trial ceiling: 3 crafts' in A.ev('__tips'))
check('real tooltip never labels ranking as expected personal gold/day','not your expected gold/day' in A.ev('__tips'))
check('explicit batch input remains unchanged after review',A.ev('EPUGuildGatheringMarket.crafts:GetText()')=='4')
check('no runtime errors',(A.ev('__errors') or 0)==0)
sys.exit(1 if check.failed else 0)
