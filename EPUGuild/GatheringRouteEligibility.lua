local _,ns=...
-- Existing EPU standard gathering thresholds, mirrored without market/provider reads.
-- Unknown acquisition requirements are intentionally absent and cannot start imports.
local REQUIRED={
 [2447]=1,[765]=1,[2449]=15,[785]=50,[2450]=70,[2452]=50,[3820]=85,[2453]=100,
 [3355]=115,[3369]=120,[3356]=125,[3357]=150,[3818]=160,[3821]=170,[3819]=195,[3358]=185,
 [4625]=205,[8831]=210,[8153]=210,[8836]=220,[8838]=230,[8839]=235,[8845]=245,[8846]=250,
 [13463]=270,[13464]=260,[13465]=280,[13466]=285,[13467]=290,[13468]=300,[19726]=300,
 [2770]=1,[2835]=1,[2771]=65,[2836]=65,[2775]=75,[2772]=125,[2838]=125,[2776]=155,
 [3858]=175,[7912]=175,[7911]=230,[11370]=230,[10620]=245,[12365]=245,
}
function ns.ImportedRouteGatheringEligibility(item)
  local ok,eligible,detail=pcall(function()
    local profession=ns.GatherItemProfession(item)
    local required=REQUIRED[item]
    if not required or (profession~=182 and profession~=186) then return nil,"Item gathering requirement is unknown; imported route cannot start." end
    local player=ns.GuidePlayer() -- current skill APIs, not saved guild ranks
    local prof=player.professions[profession]
    local rank=prof and prof.rank
    if (issecretvalue and issecretvalue(rank)) or type(rank)~="number" or rank~=rank or rank%1~=0 or rank<1 or rank>1000 then
      return nil,"Current gathering profession/skill is unavailable; imported route cannot start."
    end
    if rank<required then return nil,"Gathering skill too low: requires "..required..", current "..rank.."." end
    return true,{profession=profession,rank=rank,required=required}
  end)
  if not ok then return nil,"Current gathering eligibility unavailable; imported route cannot start." end
  return eligible,detail
end
