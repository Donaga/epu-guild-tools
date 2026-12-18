"""Build EPU's reference gear swaps with the pinned WoWSims Forever CLI.

Use the official release executable and its matching source checkout. A sparse
checkout needs assets/database and the ui/specs directories named below.
Run with --cli PATH --upstream PATH --output EPUGuild/WoWSimsGear.lua.
"""
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
import argparse
import json
import math
import os
from pathlib import Path
import subprocess
import tempfile

VERSION = "v1.0.85"
REVISION = "088c8f15b4858fff1f8041418f317dccf2816850"
ITERATIONS = 2400
TRINKETS = (13965, 12930, 11832, 22321)
# In-game equipment slots whose WoWSims EquipmentSpec positions differ.
EQUIPMENT_POSITIONS = {6: 7, 7: 8, 8: 9, 9: 5, 10: 6, 15: 3, 16: 14, 17: 15, 18: 16}
RET_TRINKETS = (11815, 11832, 12930, 13965, 19120, 19289, 22321, 272437, 272438)
RET_PARTNER_TRINKET = 18472  # Paladin's stat-only Royal Seal; no competing on-use cooldown.
SCARLET_BONEBREAKER, BEASTSLAYER_TRIDENT = 276403, 279910
RET_WEAPONS = (647, 2801, 12784, 13053, 13167, 13348, 13393, 17182, 18520, 276397,
               SCARLET_BONEBREAKER, BEASTSLAYER_TRIDENT, 280206)
TRIDENT_HIT_BANDS = (0, 2, 4, 5, 6, 7, 8, 10, 17)
TRIDENT_LEVELS = (57, 58, 59, 60, 61, 62, 63)
TRIDENT_TARGETS = {"other": "MobTypeHumanoid", "beast": "MobTypeBeast", "undead": "MobTypeUndead"}
# Strip all three modeled sets from the reference slots before restoring the
# exact number of pieces needed for one threshold scenario.
RET_ARMOR = {
    1: (12640, 16727, 226976, 280930),
    3: (12927, 16729, 226969, 280929),
    5: (12618, 16726, 226973, 280928),
    6: (13959, 16723, 226971, None),
    7: (13498, 16728, 226972, 280927),
    8: (13967, 16725, 226974, 280926),
    9: (12936, 16722, 226970, None),
    10: (14525, 16724, 226975, 280925),
}
RET_SET_SCENARIOS = {
    188: ("Lightforge Armor", 1, (3, 5, 8, 10), (2, 4, 5)),
    1673: ("Soulforge Armor", 2, (3, 5, 8, 10), (3, 5)),
    2106: ("Justice Battlegear", 3, (3, 5, 8, 10), (1, 3, 4)),
}
# Only display a proc label if the run recorded a matching aura or action.
RET_EFFECTS = {
    647: ("Destiny: Strength proc", (17152,), ()),
    11815: ("Hand of Justice: extra attack", (), (15601,)),
    19289: ("Maelstrom: Lightning Strike", (), (23687,)),
    22321: ("Wyrmthalak: Flame Lash", (), (27655,)),
    280206: ("Abysswalker: Light in the Dark", (), (1307940,)),
}
PROFILES = (
    ("PALADIN", "Retribution", "paladin/retribution", "dps", "apls/default.apl.siml"),
    ("PALADIN", "Protection", "paladin/protection", "tps", None),
    ("DRUID", "Balance", "druid/balance", "dps", None),
    ("PRIEST", "Shadow", "priest/dps", "dps", None),
    ("SHAMAN", "Elemental", "shaman/elemental", "dps", None),
    ("SHAMAN", "Enhancement", "shaman/enhancement", "dps", None),
    ("PALADIN", "Holy", "paladin/holy", "hps", None),
    ("PRIEST", "Holy", "priest/healer", "hps", None),
    ("PRIEST", "Discipline", "priest/healer", "hps", None),
    ("HUNTER", "Beast Mastery", "hunter/dps", "dps", None),
    ("HUNTER", "Marksmanship", "hunter/dps", "dps", None),
    ("HUNTER", "Survival", "hunter/dps", "dps", None),
    ("WARLOCK", "Affliction", "warlock/dps", "dps", None),
    ("WARLOCK", "Demonology", "warlock/dps", "dps", None),
    ("WARLOCK", "Destruction", "warlock/dps", "dps", None),
    ("MAGE", "Arcane", "mage/dps", "dps", None),
    ("MAGE", "Fire", "mage/dps", "dps", None),
    ("MAGE", "Frost", "mage/dps", "dps", None),
    ("ROGUE", "Assassination", "rogue/dps", "dps", None),
    ("ROGUE", "Combat", "rogue/dps", "dps", None),
    ("ROGUE", "Subtlety", "rogue/dps", "dps", None),
    ("WARRIOR", "Arms", "warrior/dps", "dps", None),
    ("WARRIOR", "Fury", "warrior/dps", "dps", None),
    ("WARRIOR", "Protection", "warrior/protection", "tps", None),
    ("DRUID", "Feral", "druid/feralcat", "dps", None),
    ("SHAMAN", "Restoration", "shaman/restoration", "hps", None),
)

# The healer site supplies talents/gear beside its testing builds. Put the
# same upstream pieces together here and run the published healing rotation.
HEALER_BUILDS = {
    ("PALADIN", "Holy"): ("holy", "default", "55320015022101251-503020005001", (10329, 19943)),
    ("PRIEST", "Holy"): ("holy", "preraid", "00500502103-33505003030121531", (10928, 6064)),
    ("PRIEST", "Discipline"): ("disc", "preraid", "005005031330011531-335020030301", (10928, 6063)),
}
RESTORATION_SHAMAN = ("SHAMAN", "Restoration")
RESTORATION_HEALS = (10622, 1239242, 1239243)
PROFILE_LABELS = {("DRUID", "Feral"): "Cat", RESTORATION_SHAMAN: "Chain Heal"}
HUNTER_BUILDS = {"Beast Mastery": "bm", "Marksmanship": "mm", "Survival": "sv"}
WARLOCK_BUILDS = {"Affliction": "aff_wrack", "Demonology": "demo_shadow_brand", "Destruction": "destro"}
# Reference scenarios assembled from the tagged preset gear, talents and APL.
# These use the reference raid target and intentionally omit consumable buffs.
PARTIAL_BUILDS = {
    ("MAGE", "Arcane"): ("mage", "preraid", "arcane", "050205223101311531-5500003-003"),
    ("MAGE", "Fire"): ("mage", "preraidFire", "deepFire", "0502052001001-55500001230133031-003"),
    ("MAGE", "Frost"): ("mage", "preraidFrost", "frost", "2032250100003--053500001121331251"),
    ("ROGUE", "Assassination"): ("rogue", "muti/muti_preraid", "default", "00530311231251031-32030302020103-001"),
    ("ROGUE", "Combat"): ("rogue", "sinister/sinister_preraid", "default", "00530320201-3200132202012321551"),
    ("ROGUE", "Subtlety"): ("rogue", "hemo/hemo_preraid", "default", "005303012-320001-025210231321101151"),
    ("WARRIOR", "Arms"): ("dpsWarrior", "prebis_arms", "arms", "30303213132215201-05050005012-1"),
    ("WARRIOR", "Fury"): ("dpsWarrior", "prebis_fury", "fury", "30303213102-050530035122100231"),
    ("WARRIOR", "Protection"): ("protectionWarrior", "prebis_balanced", "default", "05-05050005-150531120300001351"),
}


def run(*args, cwd=None):
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0) | getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0)
    environment = dict(os.environ, GOMAXPROCS="2")
    result = subprocess.run(args, cwd=cwd, capture_output=True, text=True, encoding="utf-8",
                            creationflags=flags, env=environment)
    if result.returncode:
        raise RuntimeError(f"{' '.join(args)}: {result.stderr or result.stdout}")
    return result.stdout


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def parse_siml(cli, path):
    return json.loads(run(cli, "siml", "parse", "-json", str(path)))


def healer_settings(folder, profile):
    name, gear, talents, _ = HEALER_BUILDS[profile]
    settings = read_json(folder / f"builds/{name}_testing.build.json")
    settings["player"]["equipment"] = read_json(folder / f"gear_sets/{gear}.gear.json")
    settings["player"]["talentsString"] = talents
    return settings


def partial_settings(preset, profile):
    class_name, spec = profile
    field, gear, apl, talents = PARTIAL_BUILDS[profile]
    options = {}
    player = {
        "race": "RaceOrc" if class_name == "WARRIOR" else "RaceHuman",
        "class": "Class" + class_name.title(), "talentsString": talents,
        "rotation": read_json(preset / f"apls/{apl}.apl.json"),
        "equipment": read_json(preset / f"gear_sets/{gear}.gear.json"),
        "distanceFromTarget": 20 if class_name == "MAGE" else 5,
        field: {"options": {"classOptions": options}},
    }
    settings = {"player": player}
    if class_name == "MAGE":
        options["defaultMageArmor"] = "MageArmorMageArmor"
    if class_name == "WARRIOR":
        tank = spec == "Protection"
        options.update(defaultStance="WarriorStanceDefensive" if tank else "WarriorStanceBerserker",
                       startingRage=0 if tank else 50, useBattleShout=True, queueDelay=250, stanceSnapshot=True)
        if tank:
            player["inFrontOfTarget"] = True
            player["healingModel"] = {"hps": 550, "cadenceSeconds": 0.63, "cadenceVariation": 1.45}
            settings["tanks"] = [{"type": "Player", "index": 0}]
    return settings


def load_settings(cli, preset, profile, apl):
    class_name, spec = profile
    if profile in HEALER_BUILDS:
        return healer_settings(preset, profile)
    if profile == RESTORATION_SHAMAN:
        # Upstream provides a runnable Chain Heal rotation and talents but no
        # restoration gear preset. Use its elemental pre-raid gear and the
        # same 10-player raid-healing encounter as the other healer profiles.
        heal = read_json(preset.parent.parent / "paladin/holy/builds/holy_testing.build.json")
        gear = parse_siml(cli, preset.parent / "elemental/defaults.siml")["player"]
        heal["player"] = {
            "class": "ClassShaman", "race": gear["race"], "equipment": gear["equipment"],
            "restorationShaman": {"options": {"classOptions": {}}},
            "talentsString": "--5533523315513151", "distanceFromTarget": 20,
            "rotation": read_json(preset / "rotations/chain_heal.apl.json"),
        }
        return heal
    if class_name == "HUNTER":
        base = parse_siml(cli, preset / "defaults.siml")
        build = parse_siml(cli, preset / f"builds/{HUNTER_BUILDS[spec]}.siml")
        # These published builds own the gear/rotation. The defaults supply
        # the encounter and buff groups that the build does not replace.
        return {**base, **build, "player": {**base["player"], **build["player"]}}
    if class_name == "WARLOCK":
        return read_json(preset / f"builds/{WARLOCK_BUILDS[spec]}.build.json")
    if profile in PARTIAL_BUILDS:
        return partial_settings(preset, profile)
    source = preset / "defaults.siml"
    if not apl and profile != ("DRUID", "Feral"):
        return parse_siml(cli, source)
    overlay = preset / "epu-reference.siml"
    if overlay.exists():
        raise RuntimeError(f"Temporary overlay already exists: {overlay}")
    try:
        if profile == ("DRUID", "Feral"):
            body = ('siml 1\nspec feral_cat_druid\ntalents "050021-53200032123012125001-055"\n'
                    'use "gear_sets/cat.gear.siml"\nuse "apls/adaptive.apl.siml"\n'
                    'settings:\n  race night_elf\n  distance_from_target 5\n')
        else:
            lines = source.read_text(encoding="utf-8").splitlines()
            last_import = max(i for i, line in enumerate(lines) if line.startswith("use "))
            lines.insert(last_import + 1, f'use "{apl}"')
            body = "\n".join(lines) + "\n"
        overlay.write_text(body, encoding="utf-8")
        return parse_siml(cli, overlay)
    finally:
        overlay.unlink()


def load_request(cli, scratch, folder, profile, metric, apl, reference_encounter):
    preset = scratch / "ui/specs" / folder
    settings = load_settings(cli, preset, profile, apl)
    player = settings["player"]
    assert player["rotation"]["priorityList"], folder
    player["rotation"]["type"] = "TypeAPL"
    if "Enchanting" not in (player.get("profession1"), player.get("profession2")):
        for slot in (11, 12):
            player["equipment"]["items"][slot - 1].pop("enchant", None)
    raid = {
        "parties": [{"players": [player], "buffs": settings.get("partyBuffs", {})}],
        "buffs": settings.get("raidBuffs", {}),
        "debuffs": settings.get("debuffs", {}),
        "tanks": settings.get("tanks", []),
    }
    if metric == "hps":
        healing = settings["healingSettings"]
        assert healing["assignment"] == "RaidHealing" and healing["groupSize"] == 10
        raid["parties"].append({})
        raid.update(targetDummies=9, numActiveParties=2)
    return {
        "raid": raid,
        "encounter": settings.get("encounter", reference_encounter),
        "simOptions": {"iterations": ITERATIONS, "randomSeed": "8216103"},
        "type": "SimTypeIndividual",
    }


def equipment_position(slot):
    return EQUIPMENT_POSITIONS.get(slot, slot - 1)


def observed_effect(player, item_id):
    name, aura_ids, action_ids = RET_EFFECTS[item_id]
    for aura in player["auras"]:
        action = aura.get("id", {})
        if aura.get("procsAvg", 0) > 0 and (action.get("spellId") in aura_ids or action.get("itemId") == item_id):
            return name
    for action in player["actions"]:
        key = action.get("id", {})
        if key.get("spellId") not in action_ids and key.get("tag") not in action_ids:
            continue
        if any(target.get("casts", 0) > 0 or target.get("damage", 0) > 0 for target in action["targets"]):
            return name
    raise RuntimeError(f"Expected item effect was not observed: {name}")


def sim(cli, request, slot, item_id, metric, replacements, heal_spells, check_ret_effects):
    request = deepcopy(request)
    equipment = request["raid"]["parties"][0]["players"][0]["equipment"]["items"]
    equipment[equipment_position(slot)] = {"id": item_id}
    for gear_slot, replacement in replacements.items():
        equipment[equipment_position(gear_slot)] = {"id": replacement}
    with tempfile.TemporaryDirectory(prefix="epu-wowsims-") as tmp:
        source = Path(tmp) / "input.json"
        result = Path(tmp) / "output.json"
        source.write_text(json.dumps(request), encoding="utf-8")
        run(cli, "sim", "--infile", str(source), "--outfile", str(result))
        payload = json.loads(result.read_text(encoding="utf-8"))
    if payload.get("error") or payload["iterationsDone"] != ITERATIONS:
        raise RuntimeError(f"Invalid result for item {item_id}: {payload.get('error')}")
    player = payload["raidMetrics"]["parties"][0]["players"][0]
    effect = observed_effect(player, item_id) if check_ret_effects and item_id in RET_EFFECTS else None
    if metric == "hps" and not any(
        action.get("id", {}).get("spellId") in heal_spells
        and any(target.get("healing", 0) > 0 for target in action["targets"])
        for action in player["actions"]
    ):
        raise RuntimeError(f"The preset did not cast its expected healing spells for item {item_id}.")
    keys = ("threat", "dtps") if metric == "tps" else (metric,)
    values = []
    for key in keys:
        value = player[key]
        mean, sd = value["avg"], value["stdev"]
        # Both reference estimates are independently readable and the addon
        # uses a conservative interval when comparing their means.
        if not math.isfinite(mean) or not math.isfinite(sd) or mean <= 0:
            raise RuntimeError(f"Invalid {key} for item {item_id}: {value}")
        values.extend((round(mean, 2), round(sd / math.sqrt(ITERATIONS), 2)))
    if metric == "hps":
        oom = player["secondsOomAvg"]
        if not math.isfinite(oom) or oom < 0:
            raise RuntimeError(f"Invalid out-of-mana time for item {item_id}: {oom}")
        values.append(round(oom, 2))
    return values, effect


def ret_groups(equipment, database):
    groups = []
    assert equipment[equipment_position(16)]["id"] == 647 and not equipment[equipment_position(17)].get("id")
    assert all(database[item]["weaponSpeed"] > 0 and database[item]["handType"] == 4 for item in RET_WEAPONS)
    assert database[RET_PARTNER_TRINKET]["type"] == 12 and not database[RET_PARTNER_TRINKET].get("itemEffects")
    for slot, other in ((13, 14), (14, 13)):
        groups.append((slot, 0, 0, {other: RET_PARTNER_TRINKET}, RET_TRINKETS))
    groups.append((16, 0, 0, {}, RET_WEAPONS))
    for set_id, (_, index, slots, counts) in RET_SET_SCENARIOS.items():
        for slot in slots:
            comparison, piece = RET_ARMOR[slot][0], RET_ARMOR[slot][index]
            assert database[piece]["setId"] == set_id and database[comparison]["type"] == database[piece]["type"]
            for count in counts:
                others = [s for s, items in RET_ARMOR.items() if s != slot and items[index]]
                assert len(others) >= count
                picked_set_slots = set(others[:count])
                replacements = {s: items[index] if s in picked_set_slots else items[0]
                                for s, items in RET_ARMOR.items() if s != slot}
                assert sum(database[item].get("setId") == set_id for item in replacements.values()) == count
                groups.append((slot, set_id, count, replacements, (comparison, piece)))
    return groups


def make_groups(profile, equipment, database):
    class_name, spec = profile
    if profile == ("PALADIN", "Retribution"):
        return ret_groups(equipment, database)
    groups = []
    trinkets = (*TRINKETS, 11819) if profile in HEALER_BUILDS or profile == RESTORATION_SHAMAN else TRINKETS
    for slot in (13, 14):
        current = equipment[slot - 1]["id"]
        other = equipment[14 - 1 if slot == 13 else 13 - 1]["id"]
        groups.append((slot, 0, 0, {}, sorted({current, *trinkets} - {other})))
    if profile == ("PALADIN", "Protection"):
        for slot, candidates in ((16, (13408, 22383)), (17, (1168, 12602, 14528, 18168))):
            ids = sorted({equipment[equipment_position(slot)]["id"], *candidates})
            if slot == 16:
                assert all(database[item].get("weaponSpeed", 0) > 0 for item in ids)
            else:
                assert all(database[item].get("weaponType") == 7 for item in ids)
            groups.append((slot, 0, 0, {}, ids))
    elif profile == ("PALADIN", "Holy"):
        offhands = [14528, 18316, 18523, 276754]
        assert all(database[item]["type"] == 13 and database[item]["handType"] == 3 for item in offhands)
        groups.append((16, 0, 0, {}, [18321, 20648]))
        groups.append((17, 0, 0, {}, offhands))
    elif class_name == "HUNTER":
        ranged = sorted({equipment[equipment_position(18)]["id"], 12651, 18323, 18713})
        # The reference uses arrows. Keep the profile on bows/crossbows.
        assert all(database[item].get("rangedWeaponType") in (1, 2) and database[item]["weaponSpeed"] > 0
                   for item in ranged)
        groups.append((18, 0, 0, {}, ranged))
    return groups


def trident_scenarios(pool, cli, request, database, enchants):
    player = request["raid"]["parties"][0]["players"][0]
    rating_index, rating_per_percent = 17, 10
    def item_hit(item_id):
        return database[item_id]["scalingOptions"]["0"].get("stats", {}).get(str(rating_index), 0)

    # The pinned reference gets 60 rating from non-weapon gear and 3%
    # universal hit from Precision. Calc the exact item/enchant subtotal
    # and fail if the preset shape we verified changes.
    non_weapon_rating = 0
    for index, item in enumerate(player["equipment"]["items"]):
        if index == equipment_position(16) or not item.get("id"):
            continue
        non_weapon_rating += item_hit(item["id"])
        if item.get("enchant"):
            non_weapon_rating += enchants[item["enchant"]]["stats"][rating_index]
    precision = int(player["talentsString"].split("-")[1][2])
    assert non_weapon_rating == 60 and precision == 3
    assert item_hit(SCARLET_BONEBREAKER) == 0 and item_hit(BEASTSLAYER_TRIDENT) == 16
    trident_hit = item_hit(BEASTSLAYER_TRIDENT) / rating_per_percent
    rows = [
        "ns.WoWSimsGear.retTrident = {",
        f"  scarlet={SCARLET_BONEBREAKER}, trident={BEASTSLAYER_TRIDENT}, tridentHit={trident_hit:.1f},",
        "  hitBands={" + ", ".join(map(str, TRIDENT_HIT_BANDS)) + "},",
        "  targets={",
    ]
    for key, mob in TRIDENT_TARGETS.items():
        rows.append(f"    {key}={{")
        for level in TRIDENT_LEVELS:
            pending = []
            for hit in TRIDENT_HIT_BANDS:
                case = deepcopy(request)
                target = case["encounter"]["targets"][0]
                target.update(level=level, mobType=mob)
                stats = [0] * 40
                stats[rating_index] = (hit - precision) * rating_per_percent - non_weapon_rating
                case["raid"]["parties"][0]["players"][0]["bonusStats"] = {
                    "apiVersion": 4, "stats": stats, "pseudoStats": [0] * 39,
                }
                pending.append([pool.submit(sim, cli, case, 16, item, "dps", {}, (), False)
                                for item in (SCARLET_BONEBREAKER, BEASTSLAYER_TRIDENT)])
            encoded = []
            for scarlet, trident in pending:
                (old, old_error), _ = scarlet.result()
                (new, new_error), _ = trident.result()
                delta, margin = new - old, 2 * math.hypot(old_error, new_error)
                encoded.append(f"{{{delta:.2f}, {margin:.2f}}}")
            rows.append(f"      [{level}]={{" + ", ".join(encoded) + "},")
        rows.append("    },")
        print(f"Measured Trident vs Bonebreaker: {key}, levels {TRIDENT_LEVELS[0]}–{TRIDENT_LEVELS[-1]}", flush=True)
    rows.extend(("  },", "}", ""))
    return "\n".join(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cli", type=Path, required=True)
    parser.add_argument("--upstream", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--ret-only", action="store_true", help="Refresh only Retribution in an existing pinned catalog.")
    args = parser.parse_args()
    upstream, cli = args.upstream.resolve(), str(args.cli.resolve())
    if run("git", "rev-parse", "HEAD", cwd=upstream).strip() != REVISION or run(cli, "version").strip() != VERSION:
        raise RuntimeError("CLI and preset checkout must match the pinned WoWSims release.")
    source = upstream / "assets/database/db.json"
    raw_database = read_json(source)
    database = {item["id"]: item for item in raw_database["items"]}
    enchants = {enchant.get("effectId"): enchant for enchant in raw_database["enchants"]}
    output = [
        "-- Generated by tools/build_wowsims_catalog.py from WoWSims Forever (MIT).",
        "-- https://github.com/wowsims/forever",
        "local _, ns = ...",
        "ns.WoWSimsGear = {",
        f'  version = "{VERSION}", revision = "{REVISION}", iterations = {ITERATIONS},',
        "  profiles = {",
    ]
    prior = args.output.read_text(encoding="utf-8") if args.ret_only else None
    if prior and (f'version = "{VERSION}", revision = "{REVISION}", iterations = {ITERATIONS},' not in prior):
        raise RuntimeError("The existing catalog was produced with a different WoWSims build or iteration count.")
    reference_encounter = None
    ret_request = None
    with ThreadPoolExecutor(max_workers=1) as pool:
        for class_name, spec, folder, metric, apl in (PROFILES[:1] if args.ret_only else PROFILES):
            profile = (class_name, spec)
            request = load_request(cli, upstream, folder, profile, metric, apl, reference_encounter)
            reference_encounter = reference_encounter or request["encounter"]
            if profile == ("PALADIN", "Retribution"):
                ret_request = request
            equipment = request["raid"]["parties"][0]["players"][0]["equipment"]["items"]
            groups = make_groups(profile, equipment, database)
            heal_spells = HEALER_BUILDS[profile][3] if profile in HEALER_BUILDS else (
                RESTORATION_HEALS if profile == RESTORATION_SHAMAN else ()
            )
            label = f' label="{PROFILE_LABELS[profile]}",' if profile in PROFILE_LABELS else ""
            output.append(f'    ["{class_name}:{spec}"] = {{metric="{metric}",{label} groups={{')
            pending = []
            for slot, set_id, others, replacements, ids in groups:
                assert all(item in database for item in ids), ids
                context = ""
                if set_id:
                    context = f"setName={json.dumps(RET_SET_SCENARIOS[set_id][0])}, "
                elif profile == ("PALADIN", "Retribution") and slot in (13, 14):
                    context = f"partner={json.dumps(database[RET_PARTNER_TRINKET]['name'])}, "
                pending.append((slot, set_id, others, context, [
                    (item, pool.submit(sim, cli, request, slot, item, metric, replacements, heal_spells,
                                       profile == ("PALADIN", "Retribution"))) for item in ids
                ]))
            for slot, set_id, others, context, measurements in pending:
                output.append(f"      {{slot={slot}, setID={set_id}, otherPieces={others}, {context}items={{")
                for item, future in measurements:
                    values, effect = future.result()
                    score = ", ".join(f"{value:.2f}" for value in values)
                    if effect:
                        score += ", effect=" + json.dumps(effect)
                    output.append(f"        [{item}] = {{{score}}},")
                output.append("      }},")
            output.append("    }},")
            print(f"Measured {class_name} {spec}: {sum(len(group[-1]) for group in groups)} swaps", flush=True)
        assert ret_request is not None
        trident_rows = trident_scenarios(pool, cli, ret_request, database, enchants)
    if prior:
        # Each generated profile is a top-level line plus its group rows.
        start = prior.index('    ["PALADIN:Retribution"]')
        end = prior.index("\n    [", start + 1)
        header = next(i for i, line in enumerate(output) if line.startswith('    ["PALADIN:Retribution"]'))
        base = prior[:start] + "\n".join(output[header:]) + prior[end:]
        base = base.split("ns.WoWSimsGear.retTrident = {", 1)[0]
    else:
        output.extend(("  },", "}", ""))
        base = "\n".join(output)
    args.output.write_text(base + trident_rows, encoding="utf-8")


if __name__ == "__main__":
    main()
