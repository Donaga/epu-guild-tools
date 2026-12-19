"""EPU Discord companion: the parts that don't need Discord.

* Reads the EPUGuild SavedVariables file that WoW writes on /reload and logout.
* Writes the Discord inbox (EPUGuild_Inbox/Inbox.lua, beside the addon), which
  the addon loads at the next login or /reload.
* Works out what changed since the last read (new requests, status changes,
  donations) so the bot can post or edit Discord messages.
"""
from __future__ import annotations

import csv
import datetime
import glob
import hashlib
import io
import json
import logging
import math
import os
import re
import shutil
import time
import urllib.request
import uuid

# ---------------------------------------------------------------------------
# Lua SavedVariables parser (the subset WoW writes: tables, strings, numbers,
# booleans, nil, and "-- [n]" comments).
# ---------------------------------------------------------------------------
_TOKEN = re.compile(r"""
    (?P<ws>\s+|--[^\n]*)
  | (?P<str>"(?:[^"\\]|\\.)*")
  | (?P<num>-?(?:0[xX][0-9a-fA-F]+|\d+\.?\d*(?:[eE][-+]?\d+)?|\.\d+(?:[eE][-+]?\d+)?))
  | (?P<name>[A-Za-z_][A-Za-z0-9_]*)
  | (?P<op>[{}\[\]=,;])
""", re.VERBOSE | re.DOTALL)

_ESC = {"n": "\n", "t": "\t", "r": "\r", "\\": "\\", '"': '"', "'": "'", "a": "\a", "b": "\b", "f": "\f", "v": "\v"}


def _unescape(body: str) -> str:
    out, i = [], 0
    while i < len(body):
        c = body[i]
        if c != "\\":
            out.append(c)
            i += 1
            continue
        i += 1
        c = body[i]
        if c.isdigit():
            j = i
            while j < len(body) and j < i + 3 and body[j].isdigit():
                j += 1
            out.append(chr(int(body[i:j])))
            i = j
        elif c == "\n":
            out.append("\n")
            i += 1
        else:
            out.append(_ESC.get(c, c))
            i += 1
    return "".join(out)


def _tokens(text: str):
    pos = 0
    for m in _TOKEN.finditer(text):
        if m.start() != pos:
            raise ValueError(f"unexpected text at {pos}: {text[pos:pos + 20]!r}")
        pos = m.end()
        kind = m.lastgroup
        if kind == "ws":
            continue
        val = m.group()
        if kind == "str":
            yield ("str", _unescape(val[1:-1]))
        elif kind == "num":
            yield ("num", int(val, 16) if val.lower().startswith(("0x", "-0x")) else (float(val) if any(c in val for c in ".eE") else int(val)))
        elif kind == "name":
            yield ("name", val)
        else:
            yield ("op", val)
    if pos != len(text):
        raise ValueError(f"unexpected text at {pos}")


class _Parser:
    def __init__(self, text: str):
        self.toks = list(_tokens(text))
        self.i = 0

    def peek(self):
        return self.toks[self.i] if self.i < len(self.toks) else (None, None)

    def take(self, kind=None, val=None):
        t = self.peek()
        if t[0] is None or (kind and t[0] != kind) or (val is not None and t[1] != val):
            raise ValueError(f"expected {kind} {val!r}, got {t!r}")
        self.i += 1
        return t

    def value(self):
        kind, val = self.peek()
        if kind == "op" and val == "{":
            return self.table()
        self.i += 1
        if kind in ("str", "num"):
            return val
        if kind == "name":
            return {"true": True, "false": False, "nil": None}.get(val, val)
        raise ValueError(f"bad value {val!r}")

    def table(self):
        self.take("op", "{")
        out, n = {}, 1
        while True:
            kind, val = self.peek()
            if kind == "op" and val == "}":
                self.i += 1
                return out
            if kind == "op" and val == "[":
                self.i += 1
                key = self.value()
                self.take("op", "]")
                self.take("op", "=")
                out[key] = self.value()
            elif kind == "name" and self.toks[self.i + 1] == ("op", "="):
                self.i += 2
                out[val] = self.value()
            else:
                out[n] = self.value()
                n += 1
            kind, val = self.peek()
            if kind == "op" and val in (",", ";"):
                self.i += 1

    def chunk(self):
        out = {}
        while self.peek()[0] is not None:
            _, name = self.take("name")
            self.take("op", "=")
            out[name] = self.value()
        return out


def parse_saved_variables(text: str) -> dict:
    return _Parser(text).chunk()


# ---------------------------------------------------------------------------
# Lua writer (for Inbox.lua)
# ---------------------------------------------------------------------------
def lua_value(v, indent=0) -> str:
    pad = "  " * indent
    if v is None:
        return "nil"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return repr(v)
    if isinstance(v, str):
        out = ['"']
        for ch in v:
            if ch in '"\\':
                out.append("\\" + ch)
            elif ch == "\n":
                out.append("\\n")
            elif ord(ch) < 32:
                out.append("\\%03d" % ord(ch))
            else:
                out.append(ch)
        out.append('"')
        return "".join(out)
    if isinstance(v, (list, tuple)):
        if not v:
            return "{}"
        inner = ",\n".join(pad + "  " + lua_value(x, indent + 1) for x in v)
        return "{\n" + inner + ",\n" + pad + "}"
    if isinstance(v, dict):
        if not v:
            return "{}"
        items = []
        for k, x in v.items():
            key = k if isinstance(k, str) and re.fullmatch(r"[A-Za-z_]\w*", k) else "[" + lua_value(k) + "]"
            items.append(pad + "  " + key + " = " + lua_value(x, indent + 1))
        return "{\n" + ",\n".join(items) + ",\n" + pad + "}"
    raise TypeError(f"can't write {type(v)} to Lua")


INBOX_HEADER = (
    "-- Written by the EPU Discord companion for older copies of EPU. EPU now reads\n"
    "-- the inbox from the EPUGuild_Inbox addon beside this one, which addon updates\n"
    "-- can't replace. Entries here are applied once, by id, at login or /reload.\n"
)


def safe_replace(tmp: str, path: str) -> None:
    """Move tmp over path. On Windows a sync app (OneDrive, Dropbox), an antivirus scan
    or WoW itself can hold the file for a moment, so retry, then fall back to a plain copy."""
    last = None
    for attempt in range(15):
        try:
            os.replace(tmp, path)
            return
        except PermissionError as e:
            last = e
            time.sleep(0.2 * (attempt + 1) if attempt < 5 else 1.0)
    try:
        with open(tmp, encoding="utf-8") as src, open(path, "w", encoding="utf-8") as dst:
            dst.write(src.read())
        os.remove(tmp)
    except OSError:
        raise last


# ---------------------------------------------------------------------------
# Guild chat from the Discord channel linked to the game (#in-game-chat)
# ---------------------------------------------------------------------------
INGAME_CHAT_HOURS = 24
INGAME_CHAT_MAX = 300


def channel_matches(name: str, wanted: str) -> bool:
    """'🖥️in-game-chat' matches 'in-game-chat' (emoji and symbols ignored)."""
    clean = lambda x: re.sub(r"[^a-z0-9-]", "", (x or "").lower())
    return bool(clean(wanted)) and clean(name) == clean(wanted)


def ingame_chat_line(msg_id, created: float, who: str, text: str, chars=None, from_game=False, guild=None) -> dict | None:
    """One Discord message as a guild chat line for the addon, or None if there's no text."""
    text = " ".join((text or "").split())[:255]
    who = (who or "").strip()[:48]
    if not text or not who:
        return None
    line = {"id": str(msg_id)[:32], "t": int(created), "who": who, "msg": text}
    chars = [c for c in (chars or []) if isinstance(c, str) and c][:12]
    if chars:
        line["chars"] = chars
    if from_game:
        line["game"] = True
    if guild:
        line["guild"] = guild
    return line


def ingame_chat_list(lines: dict, now: float | None = None) -> list:
    """The last day of lines, oldest first; drops older ones from `lines`."""
    now = time.time() if now is None else now
    for k in [k for k, v in lines.items() if v["t"] < now - INGAME_CHAT_HOURS * 3600]:
        del lines[k]
    out = sorted(lines.values(), key=lambda v: (v["t"], v["id"]))
    return out[-INGAME_CHAT_MAX:]


def _write_text(path: str, text: str) -> bool:
    """Write text to path atomically; False when the file already says that."""
    if os.path.exists(path):
        with open(path, encoding="utf-8") as existing:
            if existing.read() == text:
                return False
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    safe_replace(tmp, path)
    return True


def write_inbox(path: str, entries: list, chat: list | None = None) -> None:
    """The old inbox, Inbox.lua inside the EPUGuild folder (EPUGuildInbox).

    Addon updates (CurseForge, WowUp, a folder copy) replace that folder, so
    new addons read the inbox from EPUGuild_Inbox instead (write_inbox_files)."""
    lock = os.path.join(os.path.dirname(os.path.dirname(path)), ".EPUGuild-update.lock")
    if os.path.exists(lock) and time.time() - os.path.getmtime(lock) < 600:
        raise BlockingIOError("The addon updater is installing EPU; queued actions will retry shortly.")
    text = INBOX_HEADER + "EPUGuildInbox = " + lua_value(entries) + "\n"
    if chat is not None:
        text += "-- the last day of the guild's linked Discord chat, added to EPU's Guild chat at login\n"
        text += "EPUGuildDiscordChat = " + lua_value(chat) + "\n"
    _write_text(path, text)


# ---------------------------------------------------------------------------
# The Discord inbox addon (EPUGuild_Inbox)
#
# The EPU download is only the EPUGuild folder, and every addon manager
# replaces that folder whole on an update. So the companion keeps the inbox
# in a small addon of its own beside it, EPUGuild_Inbox, which no EPU
# download contains and so no update can replace. EPUGuild lists it under
# OptionalDeps, so WoW loads it first; it only sets EPUGuildInboxDrop.
# ---------------------------------------------------------------------------
INBOX_ADDON = "EPUGuild_Inbox"
INBOX_DROP_HEADER = (
    "-- Written by the EPU Discord companion: requests, approvals and guild chat\n"
    "-- from Discord, applied by an officer's EPU at login or /reload. This addon\n"
    "-- is not part of the EPU download, so addon updates leave it alone.\n"
)


def inbox_addon_dir(wow_path: str) -> str:
    return os.path.join(wow_path, "Interface", "AddOns", INBOX_ADDON)


def inbox_drop_path(wow_path: str) -> str:
    return os.path.join(inbox_addon_dir(wow_path), "Inbox.lua")


def _addon_toc(wow_path: str) -> list[str]:
    toc = os.path.join(wow_path, "Interface", "AddOns", "EPUGuild", "EPUGuild.toc")
    try:
        with open(toc, encoding="utf-8-sig") as f:
            return f.read().splitlines()
    except OSError:
        return []


def addon_reads_inbox_addon(wow_path: str) -> bool:
    """True when the installed EPU loads EPUGuild_Inbox (its TOC lists it under OptionalDeps)."""
    for line in _addon_toc(wow_path):
        m = re.match(r"\s*##\s*OptionalDeps\s*:(.*)", line, re.I)
        if m and INBOX_ADDON.lower() in [d.strip().lower() for d in m.group(1).split(",")]:
            return True
    return False


def inbox_addon_toc(wow_path: str) -> str:
    interface = "16001, 11509"
    for line in _addon_toc(wow_path):
        m = re.match(r"\s*##\s*Interface\s*:\s*(.+?)\s*$", line, re.I)
        if m:
            interface = m.group(1)
            break
    return ("## Interface: " + interface + "\n"
            "## Title: EPU Guild Tools: Discord inbox\n"
            "## Notes: Requests and approvals from Discord, kept by the EPU Discord companion. "
            "Not part of the EPU download, so updates can't replace it. Keep it enabled on officers' PCs.\n"
            "## Author: EPU Discord companion\n"
            "## Version: 1\n"
            "Inbox.lua\n")


def inbox_drop_text(entries: list, chat: list | None = None, import_evidence: dict | None = None) -> str:
    drop = {"v": 1, "entries": entries}
    if import_evidence is not None:
        drop["importEvidence"] = import_evidence
    if chat is not None:
        drop["chat"] = chat
    return INBOX_DROP_HEADER + "EPUGuildInboxDrop = " + lua_value(drop) + "\n"


def read_inbox_drop(wow_path: str) -> list:
    """Entries in EPUGuild_Inbox\\Inbox.lua, or [] when there's none yet."""
    path = inbox_drop_path(wow_path)
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        drop = parse_saved_variables(f.read()).get("EPUGuildInboxDrop") or {}
    entries = drop.get("entries") if isinstance(drop, dict) else None
    entries = list(entries.values()) if isinstance(entries, dict) else (entries or [])
    return [e for e in entries if isinstance(e, dict)]


def read_legacy_inbox(wow_path: str) -> list:
    """Entries still in the old EPUGuild\\Inbox.lua, to carry into EPUGuild_Inbox."""
    path = inbox_path(wow_path)
    if not os.path.exists(path):
        return []
    try:
        with open(path, encoding="utf-8") as f:
            parsed = parse_saved_variables(f.read()).get("EPUGuildInbox") or []
    except Exception:
        return []
    entries = list(parsed.values()) if isinstance(parsed, dict) else parsed
    return [e for e in entries if isinstance(e, dict) and isinstance(e.get("id"), str)]


def write_inbox_files(wow_path: str, entries: list, chat: list | None = None, seen_at: float = 0, import_evidence: dict | None = None) -> str:
    """Write the Discord inbox where the installed EPU reads it.

    An EPU that loads EPUGuild_Inbox gets it there. WoW only finds a new addon
    folder when the game starts, so until EPU has said it loaded this
    EPUGuild_Inbox (seen_at, EPUGuildDB.inboxDropSeen, later than the folder's
    TOC), the old EPUGuild\\Inbox.lua gets the same entries, which the addon
    applies once by id. After that the old file is left empty.
    An older EPU only gets the old file. Returns "addon", "legacy", or
    "denied" when Windows won't let the companion make EPUGuild_Inbox (the
    old file is written then, as before)."""
    if not addon_reads_inbox_addon(wow_path):
        write_inbox(inbox_path(wow_path), entries, chat)
        return "legacy"
    folder = inbox_addon_dir(wow_path)
    toc = os.path.join(folder, INBOX_ADDON + ".toc")
    try:
        os.makedirs(folder, exist_ok=True)
        _write_text(toc, inbox_addon_toc(wow_path))
        _write_text(inbox_drop_path(wow_path), inbox_drop_text(entries, chat, import_evidence))
    except PermissionError:
        write_inbox(inbox_path(wow_path), entries, chat)
        return "denied"
    legacy = inbox_path(wow_path)
    if os.path.isdir(os.path.dirname(legacy)):
        try:
            loaded = isinstance(seen_at, (int, float)) and seen_at > 0 and seen_at >= os.path.getmtime(toc)
            if loaded:
                write_inbox(legacy, [])
            else:
                write_inbox(legacy, entries, chat)
        except BlockingIOError:
            pass  # the updater is replacing EPUGuild; the inbox addon already has everything
    return "addon"


# ---------------------------------------------------------------------------
# Locating files
# ---------------------------------------------------------------------------
def find_saved_variables(wow_path: str) -> list[str]:
    pattern = os.path.join(wow_path, "WTF", "Account", "*", "SavedVariables", "EPUGuild.lua")
    return sorted(glob.glob(pattern), key=os.path.getmtime, reverse=True)


def inbox_path(wow_path: str) -> str:
    return os.path.join(wow_path, "Interface", "AddOns", "EPUGuild", "Inbox.lua")


# ---------------------------------------------------------------------------
# Guild data access
# ---------------------------------------------------------------------------
ACTIVE = {"pending", "approved", "open"}
STATUS_LABEL = {"open": "pending"}


# Same groups as the addon's Bank page (Blizzard item class / subclass numbers)
CATEGORIES = ["Cloth", "Leather", "Metal & Stone", "Herbs", "Cooking", "Enchanting", "Elemental",
              "Parts & Engineering", "Other Trade Goods", "Consumables", "Reagents", "Bags", "Weapons & Armor", "Recipes", "Other"]
_TRADE = {5: "Cloth", 6: "Leather", 7: "Metal & Stone", 9: "Herbs", 8: "Cooking", 12: "Enchanting", 10: "Elemental",
          1: "Parts & Engineering", 2: "Parts & Engineering", 3: "Parts & Engineering"}


def category_of(class_id: int | None, subclass_id: int | None = 0) -> str:
    if class_id == 7:
        return _TRADE.get(subclass_id, "Other Trade Goods")
    return {0: "Consumables", 5: "Reagents", 1: "Bags", 11: "Bags", 2: "Weapons & Armor", 4: "Weapons & Armor",
            9: "Recipes"}.get(class_id, "Other")


def game_client_context(value):
    """Allowlisted observed client/export context, never a server-build assertion."""
    if not isinstance(value,dict) or set(value)-{'api','version','build','interface','project'} or value.get('api')!='GetBuildInfo': return None
    def whole(v,maximum): return type(v) in (int,float) and 0<v<=maximum and math.isfinite(v) and v==int(v)
    if any(not isinstance(value.get(k),str) or not 0<len(value[k])<=40 or any(ord(c)<32 for c in value[k]) for k in ('version','build')) or not whole(value.get('interface'),10000000): return None
    out=dict(api='GetBuildInfo',version=value['version'],build=value['build'],interface=int(value['interface']))
    if 'project' in value:
        if not whole(value['project'],1000): return None
        out['project']=int(value['project'])
    return out


def status_of(r: dict) -> str:
    s = r.get("status", "pending")
    return STATUS_LABEL.get(s, s)


def is_craft(r: dict) -> bool:
    """A craft request goes to a crafter, not the bank."""
    return isinstance(r, dict) and bool(r.get("crafter"))


CRAFT_LABEL = {"pending": "asked", "approved": "accepted", "filled": "made", "rejected": "declined", "cancelled": "cancelled"}


def status_label(r: dict) -> str:
    st = status_of(r)
    return CRAFT_LABEL.get(st, st) if is_craft(r) else st


GUILD_BANK = "Guild Bank"
DUP_WINDOW = 3 * 3600
_LOGGER_RE = re.compile(r"^(.*?):\d+:\d+$")


def donation_logger(did) -> str:
    """Who logged a donation: ids look like "Chris Baker:1700000000:3"."""
    m = _LOGGER_RE.match(str(did))
    return m.group(1) if m else str(did)


def donation_clusters(donations: dict) -> list[tuple[list[str], list[str]]]:
    """Group donation records that are one real gift: (all ids, ids to keep).

    Two officers who open the guild bank close together each log the same
    deposit before the other's record reaches them, under two ids. This
    matches the addon's GuildBank.lua MarkDuplicateDonations: records to the
    guild bank with the same who/item/count/gold, each within 3 hours of the
    next, are one run; the logger who recorded the most of them is kept (ties:
    the lowest name), so real identical deposits logged by one officer stay.
    Voided records and mail or trade gifts (logged by one bank alt) stand alone.
    """
    groups: dict[tuple, list] = {}
    out = []
    for did, d in donations.items():
        if not isinstance(d, dict) or d.get("void"):
            continue
        if d.get("to") != GUILD_BANK:
            out.append(([str(did)], [str(did)]))
            continue
        def num(v):
            try:
                return float(v or 0)
            except (TypeError, ValueError):
                return 0.0
        sig = (str(d.get("who")), str(d.get("item") or ""), num(d.get("n")), num(d.get("money")))
        groups.setdefault(sig, []).append((num(d.get("t")), str(did), donation_logger(did)))
    for rows in groups.values():
        rows.sort(key=lambda r: (r[0], r[1]))
        i = 0
        while i < len(rows):
            j = i
            while j + 1 < len(rows) and rows[j + 1][0] - rows[j][0] <= DUP_WINDOW:
                j += 1
            run = rows[i:j + 1]
            count: dict[str, int] = {}
            for _, _, by in run:
                count[by] = count.get(by, 0) + 1
            keep = min(count, key=lambda by: (-count[by], by))
            out.append(([r[1] for r in run], [r[1] for r in run if r[2] == keep]))
            i = j + 1
    return out


def duplicate_donations(donations: dict) -> set[str]:
    """Ids of guild bank deposits that another officer also logged."""
    dups = set()
    for ids, keep in donation_clusters(donations):
        dups.update(set(ids) - set(keep))
    return dups


NEEDED_MATS_STALE = 30 * 86400   # the addon hides lists nobody has refreshed for 30 days


class GuildData:
    """A read of one guild's data out of EPUGuildDB."""

    def __init__(self, db: dict, guild_key: str | None = None):
        self.db = db or {}
        guilds = self.db.get("guilds") or {}
        if guild_key and guild_key in guilds:
            self.key = guild_key
        elif guild_key:
            matches = [k for k in guilds if k.lower().startswith(guild_key.lower())]
            self.key = matches[0] if matches else None
        else:
            self.key = next(iter(guilds), None)
        self.g = guilds.get(self.key) or {}
        self.item_names = {int(k): v for k, v in (self.db.get("itemNames") or {}).items() if isinstance(k, (int, float))}
        self.item_class = {}
        for k, v in (self.db.get("itemClass") or {}).items():
            vals = list(v.values()) if isinstance(v, dict) else list(v or [])
            if isinstance(k, (int, float)) and vals:
                self.item_class[int(k)] = (int(vals[0]), int(vals[1]) if len(vals) > 1 else 0)
        self.inbox_done = self.db.get("inboxDone") or {}

    @property
    def members(self) -> list[str]:
        """Guild roster names as the addon saw them ("First Surname" on Forever)."""
        m = self.g.get("members") or {}
        names = list(m.values()) if isinstance(m, dict) else list(m)
        return sorted(n for n in names if isinstance(n, str))

    def resolve_member(self, text: str) -> tuple[str | None, list[str]]:
        """Match typed text to a member: full name (any case), or a first name
        only one member has. Returns (name or None, candidates if ambiguous)."""
        want = " ".join((text or "").split()).lower()
        if not want:
            return None, []
        exact = [n for n in self.members if n.lower() == want]
        if exact:
            return exact[0], []
        firsts = [n for n in self.members if n.split(" ")[0].lower() == want]
        if len(firsts) == 1:
            return firsts[0], []
        return None, firsts

    def group_of(self, name: str) -> dict | None:
        """The main/alt group a character belongs to (newest claim wins)."""
        proofs = self.g.get("altVerified") or {}
        proof = proofs.get(name) or {}
        group_id = proof.get("id")
        rec = (self.g.get("alts") or {}).get(group_id)
        if not rec:
            return None
        chars = rec.get("chars") or {}
        chars = list(chars.values()) if isinstance(chars, dict) else list(chars)
        chars = sorted(c for c in chars if (proofs.get(c) or {}).get("id") == group_id)
        if name not in chars:
            return None
        main = rec.get("main") if rec.get("main") in chars else name
        return {"t": rec.get("t", 0), "main": main, "chars": [main] + [c for c in chars if c != main]}

    def main_of(self, name: str) -> str:
        g = self.group_of(name)
        return g["main"] if g else name

    def label(self, name: str) -> str:
        main = self.main_of(name)
        return f"{name} ({main})" if main and main != name else name

    @property
    def requests(self) -> dict:
        return self.g.get("requests") or {}

    @property
    def donations(self) -> dict:
        """Donation records, minus ones an officer voided as mistakes and second
        copies of a guild bank deposit that two officers both logged."""
        raw = self.g.get("donations") or {}
        dups = duplicate_donations(raw)
        return {k: d for k, d in raw.items() if not (isinstance(d, dict) and d.get("void")) and str(k) not in dups}

    @property
    def bank(self) -> dict:
        return self.g.get("bank") or {}

    def item_name(self, item_id) -> str:
        try:
            return self.item_names.get(int(item_id)) or EXTRA_NAMES.get(int(item_id)) or f"item {item_id}"
        except (TypeError, ValueError):
            return str(item_id)

    def bank_count(self, item_id) -> int:
        n = 0
        for s in self.bank.values():
            if isinstance(s, dict) and not s.get("retired"):
                n += int((s.get("items") or {}).get(item_id, 0) or 0)
        return n

    def needs(self) -> list[dict]:
        rows = []
        for item_id, v in ((self.g.get("needs") or {}).get("list") or {}).items():
            if isinstance(v, dict):
                target, kind = int(v.get("q") or 0), ("goal" if v.get("k") == "g" else "restock")
            else:
                target, kind = int(v or 0), "restock"
            if target <= 0:
                continue
            have = self.bank_count(item_id)
            rows.append({"id": item_id, "name": self.item_name(item_id), "target": target, "kind": kind,
                         "have": have, "missing": max(0, target - have)})
        rows.sort(key=lambda r: (r["have"] / r["target"], r["name"]))
        return rows

    def category(self, item_id) -> str:
        c = self.item_class.get(int(item_id)) if str(item_id).isdigit() else None
        return category_of(*c) if c else "Other"

    def bank_items(self) -> list[dict]:
        totals: dict = {}
        for s in self.bank.values():
            if isinstance(s, dict) and not s.get("retired"):
                for item_id, c in (s.get("items") or {}).items():
                    totals[item_id] = totals.get(item_id, 0) + int(c or 0)
        return sorted(({"id": i, "name": self.item_name(i), "count": c, "category": self.category(i)} for i, c in totals.items()),
                      key=lambda r: r["name"])

    def guild_focus(self) -> list[dict]:
        """Professions officers marked as a guild focus, with progress.

        Players are counted once across their alts, at their best skill, and only
        while they are on the roster the addon last saw.
        """
        members = set(self.members)
        main_of = {}
        for a in (self.g.get("alts") or {}).values():
            if isinstance(a, dict) and isinstance(a.get("main"), str):
                chars = a.get("chars") or {}
                for c in (chars.values() if isinstance(chars, dict) else chars):
                    main_of[c] = a["main"]
        out = []
        for prof, r in (self.g.get("guildFocus") or {}).items():
            if not isinstance(r, dict) or r.get("on") is not True:
                continue
            goal = int(r.get("goal") or 0)
            best: dict = {}
            for who, c in (self.g.get("crafters") or {}).items():
                if members and who not in members:
                    continue
                skill = ((c or {}).get("profs") or {}).get(prof)
                if isinstance(skill, (int, float)):
                    main = main_of.get(who, who)
                    best[main] = max(best.get(main, 0), int(skill))
            out.append({"prof": prof, "goal": goal, "players": len(best),
                        "at_goal": sum(1 for v in best.values() if goal and v >= goal)})
        out.sort(key=lambda f: f["prof"])
        return out

    def is_designated(self, who: str, prof: str) -> bool:
        des = ((self.g.get("policy") or {}).get("designated") or {}).get(prof) or {}
        names = des.values() if isinstance(des, dict) else des
        return who in names

    def crafters_for(self, item_id: int | None = None, spell: str | None = None) -> list[dict]:
        """Who can craft an item (or an enchant by name): guild crafters first, then by skill."""
        out = []
        for who, rec in (self.g.get("recipes") or {}).items():
            for prof, p in ((rec or {}).get("profs") or {}).items():
                items = p.get("items") or {}
                items = list(items.values()) if isinstance(items, dict) else list(items)
                spells = p.get("spells") or {}
                spells = list(spells.values()) if isinstance(spells, dict) else list(spells)
                key = None
                if item_id is not None and item_id in items:
                    key = f"item:{item_id}"
                elif spell:
                    key = next((f"spell:{s}" for s in spells if s.lower() == spell.lower()), None)
                if key:
                    diff = (p.get("diff") or {}).get(key)
                    out.append({"who": who, "prof": prof, "rank": p.get("rank"), "designated": self.is_designated(who, prof),
                                "skillup": diff in ("o", "y"), "key": key})
        out.sort(key=lambda c: (not c["designated"], -(c["rank"] or 0), c["who"]))
        return out

    def feed(self) -> list[dict]:
        """Guild milestones, oldest first. A shout-out for a guild bank deposit
        that two officers both logged is listed once."""
        dups = {"don:" + d for d in duplicate_donations(self.g.get("donations") or {})}
        rows = [{"id": k, **v} for k, v in (self.g.get("feed") or {}).items() if isinstance(v, dict) and str(k) not in dups]
        rows.sort(key=lambda e: e.get("t", 0))
        return rows

    def motd(self) -> dict | None:
        m = self.g.get("motd")
        return m if isinstance(m, dict) and m.get("text") else None

    def news(self) -> dict:
        """Announcements by id (including removed ones, so their posts can be taken down)."""
        return {k: v for k, v in (self.g.get("news") or {}).items() if isinstance(v, dict)}

    def mats_for(self, key) -> list[tuple[int, int]]:
        """Reagents for a recipe key ("item:123" or "spell:Name") as (item id, count)."""
        m = (self.g.get("mats") or {}).get(key) if key else None
        r = (m or {}).get("r") or []
        r = list(r.values()) if isinstance(r, dict) else list(r)
        return [(int(r[i]), int(r[i + 1])) for i in range(0, len(r) - 1, 2)]

    def craft_output_evidence(self, key, crafter, now=None):
        """Exact selected-character/profession proof; legacy mats/market are not proof."""
        def unknown(reason): return dict(known=False, reason=reason)
        def whole(value, maximum=1000000):
            return type(value) in (int,float) and 0 < value <= maximum and math.isfinite(value) and value == int(value)
        if not isinstance(key,str) or not 0 < len(key) <= 180 or not isinstance(crafter,str) or not 0<len(crafter)<=80 or crafter not in self.members:
            return unknown('Choose a current guild crafter and recipe.')
        if (self.g.get('unconf') or {}).get('recipes',{}).get(crafter):
            return unknown('Recipe source is unconfirmed; wait for the crafter/officer sync.')
        record=(self.g.get('recipes') or {}).get(crafter) or {}
        if not isinstance(record,dict): return unknown('Recipe proof record is malformed.')
        profs=record.get('profs') or {}
        if not isinstance(profs,dict) or len(profs)>32: return unknown('Profession proof scope is unavailable.')
        now=time.time() if now is None else now
        result=None
        contexts=self.db.get('recipeClientContexts') or {}
        if not isinstance(contexts,dict): return unknown('Recipe source-client context is malformed.')
        current_context=contexts[crafter] if crafter in contexts else self.db.get('gameClientContext')
        current_context=game_client_context(current_context)
        for profession,p in profs.items():
            if not isinstance(p,dict): continue
            if not isinstance(profession,str) or not 0<len(profession)<=80: return unknown('Profession proof identity is malformed.')
            items=p.get('items') or {}; spells=p.get('spells') or {}
            if not isinstance(items,(dict,list,tuple)) or not isinstance(spells,(dict,list,tuple)): return unknown('Recipe membership evidence is malformed.')
            items=list(items.values()) if isinstance(items,dict) else items
            spells=list(spells.values()) if isinstance(spells,dict) else spells
            match=re.fullmatch(r'item:(\d+)',key)
            has=(int(match[1]) in items) if match else key.startswith('spell:') and key[6:] in spells
            if not has: continue
            e=p.get('outputEvidence')
            if not isinstance(e,dict) or type(e.get('version')) is not int or e['version']!=1 or e.get('who')!=crafter or e.get('profession')!=profession or e.get('guild')!=self.key or e.get('at')!=p.get('at') or not whole(e.get('at'),10**12) or e['at']>now+300:
                return unknown('Matching character/profession/guild scan evidence is missing or outdated; ask this crafter to rescan.')
            if current_context is None or game_client_context(e.get('client')) is None or game_client_context(e['client'])!=current_context:
                return unknown('Observed client build/interface/project is missing or differs; rescan on the current client.')
            entries=e.get('recipes'); proof=entries.get(key) if isinstance(entries,dict) and len(entries)<=512 else None
            if not isinstance(proof,dict) or proof.get('key')!=key:
                return unknown('Paired output evidence was not shared; ask the crafter to reopen this profession.')
            if proof.get('source') not in ('trade','craft','modern'):
                return unknown('Unknown recipe observation source.')
            state=proof.get('state'); service=key.startswith('spell:'); quantity=proof.get('quantity')
            if state not in ('fixed','service'):
                label={'variable':'variable','ambiguous':'ambiguous','options':'optional ingredient choices','unknown':'unknown'}.get(state,'unknown') if isinstance(state,str) else 'unknown'
                return unknown(f'Recipe output/ingredients are {label}; exact material quantities are unavailable.')
            if not (whole(proof.get('recipeID'),100000000) or isinstance(proof.get('name'),str) and 0<len(proof['name'])<=160):
                return unknown('Observed recipe identity is unavailable.')
            if (state=='service')!=service or not whole(quantity,1000) or service and quantity!=1:
                return unknown('Output units do not match the selected item/service recipe.')
            materials=proof.get('reagents')
            if not isinstance(materials,dict) or not 0<len(materials)<=32:
                return unknown('The paired ingredient evidence is incomplete or malformed.')
            normalized={}
            for item,n in materials.items():
                m=re.fullmatch(r'item:([1-9]\d*)',item) if isinstance(item,str) else None
                if not m or not whole(int(m[1])) or not whole(n):
                    return unknown('The paired ingredient evidence is malformed.')
                normalized[int(m[1])]=int(n)
            current=dict(known=True,quantity=int(quantity),reagents=normalized,unit='service applications' if service else 'output items',crafter=crafter,profession=profession,observedAt=e['at'],source=proof['source'])
            if result and (result['quantity']!=current['quantity'] or result['reagents']!=current['reagents']):
                return unknown('This crafter knows conflicting same-output recipes; exact material planning is unavailable.')
            if result:
                current['profession']=result['profession']+' / '+profession
                current['observedAt']=min(current['observedAt'],result['observedAt'])
            result=current
        return result or unknown('This crafter has not shared the selected recipe.')

    def craft_material_plan(self, request, now=None):
        """Request quantities/deliveries are output items, never craft operations."""
        r=request if isinstance(request,dict) else {}; key=r.get('key') or ''
        output=re.fullmatch(r'item:(\d+)',key) if isinstance(key,str) else None
        service=key[6:] if isinstance(key,str) and key.startswith('spell:') else None
        if output and r.get('item')!=int(output[1]) or service and (r.get('item') is not None or r.get('spell')!=service) or not output and not service:
            return dict(known=False,reason='Request output identity does not match its recipe key.',materials=[])
        qty=r.get('qty'); delivered=r.get('delivered') or 0
        if type(qty) not in (int,float) or not 0<qty<=1000000 or not math.isfinite(qty) or qty!=int(qty) or type(delivered) not in (int,float) or not 0<=delivered<=qty or not math.isfinite(delivered) or delivered!=int(delivered):
            return dict(known=False,reason='Requested or delivered output quantity is invalid.',materials=[])
        evidence=self.craft_output_evidence(key,r.get('crafter'),now)
        if not evidence['known']: return dict(evidence,materials=[])
        units=int(qty-delivered); q=evidence['quantity']; crafts=(units+q-1)//q
        return dict(known=True,units=units,unit=evidence['unit'],yieldQuantity=q,crafts=crafts,output=crafts*q,extra=crafts*q-units,
                    perCraft=sorted(evidence['reagents'].items()),materials=sorted((i,n*crafts) for i,n in evidence['reagents'].items()),
                    crafter=evidence['crafter'],profession=evidence['profession'],observedAt=evidence['observedAt'],source=evidence['source'],
                    caution='Fresh-craft calculation from observed API base yield (specialization/proc/optional extras are not guaranteed); existing outputs, already supplied materials and consumption are unknown. Confirm with the crafter.')

    def bank_request_stock_evidence(self,item_id,queued=()):
        held,asked,unknown=self.bank_count(item_id),0,[]
        for rid,r in self.bank_request_records(queued).items():
            if status_of(r) not in ('pending','approved'): continue
            remaining=max(0,int(r.get('qty') or 0)-int(r.get('delivered') or 0))
            if not is_craft(r) and r.get('item')==item_id: asked+=remaining
            elif is_craft(r) and status_of(r)=='approved' and r.get('mats')=='bank' and remaining>0:
                plan=self.craft_material_plan(r)
                if not plan['known']: unknown.append(dict(id=rid,key=r.get('key'),reason=plan['reason']))
                else: asked+=sum(n for i,n in plan['materials'] if i==item_id)
        return dict(held=held,requested=asked,available=0 if unknown else max(0,held-asked),availabilityKnown=not unknown,unknownMaterials=unknown)

    def bank_availability_text(self,item_id,queued=()):
        return self._bank_availability_text(self.bank_request_stock_evidence(item_id,queued))

    @staticmethod
    def _bank_availability_text(evidence):
        if not evidence['availabilityKnown']:
            return f"{evidence['held']} recorded in bank; available quantity UNKNOWN: approved craft output/material evidence is missing"
        return f"{evidence['held']} in bank, {evidence['available']} available after open requests"

    def request_name(self, r: dict) -> str:
        if r.get("itemName"):
            return r["itemName"]
        if r.get("item"):
            return self.item_name(r["item"])
        return r.get("spell") or "?"

    def craftable_items(self) -> dict[int, str]:
        names = {}
        for rec in (self.g.get("recipes") or {}).values():
            for p in ((rec or {}).get("profs") or {}).values():
                items = p.get("items") or {}
                for i in (items.values() if isinstance(items, dict) else items):
                    names[int(i)] = self.item_name(i)
        return names

    def known_items(self) -> dict[int, str]:
        names = dict(self.item_names)
        for row in self.needs():
            names.setdefault(row["id"], row["name"])
        return names

    def bank_catalog(self) -> dict[int, str]:
        ids = set()
        for holder, snapshot in self.bank.items():
            ids.update(int(i) for i, n in (snapshot.get('items') or {}).items() if int(n or 0) > 0)
            ids.update(int(i) for i, seen in (snapshot.get('seen') or {}).items() if seen is True)
        for d in (self.g.get('donations') or {}).values():
            if d.get('item') and int(d.get('n') or 0) > 0 and (d.get('to') in self.bank or d.get('to') == 'Guild Bank'):
                ids.add(int(d['item']))
        return {i: self.item_name(i) for i in ids
                if self.bank_count(i)>0 or (i in self.item_class and self.item_class[i][0] not in (2,4))}

    def bank_request_records(self, queued=()):
        records = dict(self.requests)
        for entry in queued:
            if entry.get('kind') == 'request' and 'd-' + entry['id'] not in records:
                records['d-' + entry['id']] = dict(entry, status='pending')
        return records

    def bank_request_stock(self, item_id, queued=()):
        e=self.bank_request_stock_evidence(item_id,queued)
        return e['held'],e['requested'],e['available']

    def requestable_items(self, queued=()):
        out = []
        for item_id, name in self.bank_catalog().items():
            evidence=self.bank_request_stock_evidence(item_id,queued)
            out.append(dict(id=item_id,name=name,count=evidence['held'],requested=evidence['requested'],available=evidence['available'],availabilityKnown=evidence['availabilityKnown'],availabilityText=self._bank_availability_text(evidence)))
        return sorted(out, key=lambda r: (r['available'] == 0, r['count'] == 0, r['name'].lower(), r['id']))

    def request_restock(self, rid, request=None, queued=()):
        records = self.bank_request_records(queued)
        if request is not None:
            records[rid] = request
        r = records.get(rid)
        if not r or is_craft(r) or status_of(r) not in ('pending', 'approved'):
            return 0
        pool, queue = self.bank_count(r.get('item')), []
        for key, value in records.items():
            if status_of(value) not in ('pending', 'approved'):
                continue
            need = max(0, int(value.get('qty') or 0) - int(value.get('delivered') or 0))
            if not is_craft(value) and value.get('item') == r.get('item'):
                queue.append((status_of(value) != 'approved', value.get('t') or 0, key, need))
            elif is_craft(value) and status_of(value) == 'approved' and value.get('mats') == 'bank':
                plan=self.craft_material_plan(value)
                if not plan['known'] and need>0: return None
                pool=max(0,pool-sum(n for i,n in plan['materials'] if i==r.get('item')))
        for _, _, key, need in sorted(queue):
            if key == rid:
                return max(0, need - pool)
            pool = max(0, pool - need)
        return 0

    def shopping_uncertainty(self):
        return [dict(id=rid,key=r.get('key'),reason=plan['reason']) for rid,r in self.requests.items()
                if status_of(r)=='approved' and is_craft(r) and r.get('mats')=='bank'
                for plan in [self.craft_material_plan(r)] if not plan['known']]

    def shopping_list(self) -> list[dict]:
        """Same rule as the addon's Shopping tab: need target plus approved
        requests, minus what's banked."""
        demand: dict = {};unknown=[]
        for row in self.needs():
            demand.setdefault(row["id"], {"need": 0, "req": 0})["need"] = row["target"]
        for r in self.requests.values():
            if not isinstance(r, dict) or r.get("status") != "approved":
                continue
            if is_craft(r):
                if r.get("mats") == "bank":       # the bank supplies the materials
                    plan=self.craft_material_plan(r)
                    if not plan["known"]: unknown.append(dict(key=r.get("key"),reason=plan["reason"]))
                    else:
                        for item_id,n in plan["materials"]: demand.setdefault(item_id,{"need":0,"req":0})["req"]+=n
            elif r.get("item"):
                demand.setdefault(r["item"], {"need": 0, "req": 0})["req"] += max(0, int(r.get("qty") or 0) - int(r.get("delivered") or 0))
        rows = []
        for item_id, d in demand.items():
            have = self.bank_count(item_id)
            buy = max(0, d["need"] + d["req"] - have)
            if buy > 0:
                rows.append({"id": item_id, "name": self.item_name(item_id), "buy": buy, "have": have, "uncertain":bool(unknown), **d})
        rows.sort(key=lambda r: (-r["buy"], r["name"]))
        return rows

    def status_summary(self) -> dict:
        """Everything the pinned status post shows."""
        banks = [(name, s) for name, s in self.bank.items() if isinstance(s, dict) and not s.get("retired")]
        counts = {"pending": 0, "approved": 0, "crafts": 0}
        for r in self.requests.values():
            if isinstance(r, dict):
                st = status_of(r)
                if is_craft(r):
                    if st in ("pending", "approved"):
                        counts["crafts"] += 1
                elif st in counts:
                    counts[st] += 1
        return {
            "needs": self.needs(),
            "shopping": self.shopping_list(),
            "gold": sum(int(s.get("money") or 0) for _, s in banks),
            "banks": [name for name, _ in banks],
            "requests": counts,
            "updated": max([int(s.get("v") or 0) for _, s in banks] + [int((self.g.get("needs") or {}).get("v") or 0)]),
        }

    def leveling_board(self, start: float, end: float) -> list[dict]:
        """Levels each guildmate gained between start and end (epoch seconds),
        from the level history the officer's EPU keeps as it reads the roster
        (lvlLog, the same data as the in-game leveling board). Only characters
        still in the guild who gained a level. Rows:
        {name, label, from, to, gained, class}, most levels first."""
        members = set(self.members)
        info = self.g.get("memberInfo") or {}
        out = []
        for name, log in (self.g.get("lvlLog") or {}).items():
            if not isinstance(name, str) or name not in members:
                continue
            a, b = level_span(log, start, end)
            if a is None or b is None or b <= a:
                continue
            cls = (info.get(name) or {}).get("c") if isinstance(info.get(name), dict) else None
            out.append({"name": name, "label": self.label(name), "from": a, "to": b, "gained": b - a,
                        "class": cls if isinstance(cls, str) else None})
        out.sort(key=lambda r: (-r["gained"], -r["to"], r["name"]))
        return out

    def needed_mats(self, now: float | None = None) -> list[dict]:
        """Guildmates' needed mats, one row per material, by the addon's rules:
        only characters still on the roster, and only lists refreshed in the
        last 30 days. Rows: {id, name, total, prof, who: [{who, n, p}]}, where
        n = 0 means no amount was given. Most-wanted materials first."""
        now = time.time() if now is None else now
        members = set(self.members)
        rows: dict[int, dict] = {}
        for who, r in (self.g.get("neededMats") or {}).items():
            if not isinstance(who, str) or who not in members or not isinstance(r, dict):
                continue
            try:
                stamp = float(r.get("t") or 0)
            except (TypeError, ValueError):
                continue
            items = r.get("i")
            if now - stamp > NEEDED_MATS_STALE or not isinstance(items, dict):
                continue
            for item_id, e in items.items():
                try:
                    item_id = int(item_id)
                    n = max(0, int((e or {}).get("n") or 0)) if isinstance(e, dict) else 0
                except (TypeError, ValueError):
                    continue
                if item_id <= 0:
                    continue
                prof = e.get("p") if isinstance(e, dict) and isinstance(e.get("p"), str) else None
                row = rows.setdefault(item_id, {"id": item_id, "name": self.item_name(item_id), "total": 0, "who": []})
                row["who"].append({"who": who, "n": n, "p": prof})
                row["total"] += n
        out = []
        for row in rows.values():
            row["who"].sort(key=lambda w: (-w["n"], w["who"]))
            profs = [w["p"] for w in row["who"] if w["p"]]
            row["prof"] = max(sorted(set(profs)), key=profs.count) if profs else None
            out.append(row)
        out.sort(key=lambda r: (-len(r["who"]), -r["total"], r["name"].lower()))
        return out


def _lua_list(v) -> list:
    """A Lua array as the SavedVariables reader returns it ({1: a, 2: b} or a list)."""
    if isinstance(v, list):
        return v
    if not isinstance(v, dict):
        return []
    keys = sorted(k for k in v if isinstance(k, (int, float)) and not isinstance(k, bool))
    return [v[k] for k in keys]


def level_span(log, start: float, end: float) -> tuple[int | None, int | None]:
    """The level a character had at the start of [start, end) and at its end,
    from a level history {t1, lvl1, t2, lvl2, ...} (oldest first). Someone first
    seen during the window starts at the level they were first seen at. Same
    rules as ns.LevelSpan in the addon's LevelingBoard.lua."""
    seq = _lua_list(log)
    first = last = None
    for i in range(0, len(seq) - 1, 2):
        try:
            at, lv = float(seq[i]), int(seq[i + 1])
        except (TypeError, ValueError):
            continue
        if at < end:
            last = lv
            if at <= start or first is None:
                first = lv
    return first, last


WEEKDAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]


def parse_weekday(text) -> int | None:
    """ "Monday", "mon" -> 0 ... "Sunday" -> 6; anything else -> None."""
    t = str(text or "").strip().lower()
    if len(t) < 3:
        return None
    for i, day in enumerate(WEEKDAYS):
        if day.startswith(t):
            return i
    return None


def leveling_board_period(now, weekday: int, hh: int, mm: int):
    """The weekly leveling board's schedule around `now` (a naive local
    datetime): (when it posts, period start, period end). It posts on
    `weekday` at hh:mm about the seven whole days before that day, so with
    the default Monday it covers Monday to Sunday. The post time returned
    is the latest one at or before now."""
    from datetime import datetime, timedelta
    day = now.date() - timedelta(days=(now.weekday() - weekday) % 7)
    at = datetime(day.year, day.month, day.day, hh, mm)
    if at > now:
        at -= timedelta(days=7)
    end = datetime(at.year, at.month, at.day)
    return at, end - timedelta(days=7), end


def needed_mats_groups(rows: list[dict], max_items: int = 15, max_names: int = 3) -> tuple[list[tuple[str, list[str]]], int]:
    """The daily "guild needs" post, kept short: the most-wanted materials
    (up to max_items), grouped by profession, one line each:
        **Linen Cloth** x40: Tyler Baker (20), Ana Stone (20), +1 more
    Returns ([(profession, lines)], how many materials were left out)."""
    shown = rows[:max(0, max_items)]
    groups: dict[str, list[str]] = {}
    for row in shown:
        names = [f"{w['who']} ({w['n']})" if w["n"] else w["who"] for w in row["who"][:max_names]]
        if len(row["who"]) > max_names:
            names.append(f"+{len(row['who']) - max_names} more")
        amount = f" x{row['total']}" if row["total"] else ""
        groups.setdefault(row["prof"] or "Other", []).append(f"**{row['name']}**{amount}: {', '.join(names)}")
    order = sorted(groups, key=lambda p: (p == "Other", -len(groups[p]), p))
    return [(p, groups[p]) for p in order], max(0, len(rows) - len(shown))


def load_guild_data(sv_path: str, guild_key: str | None = None) -> GuildData:
    with open(sv_path, encoding="utf-8", errors="replace") as f:
        chunk = parse_saved_variables(f.read())
    return GuildData(chunk.get("EPUGuildDB") or {}, guild_key)


# ---------------------------------------------------------------------------
# Companion state (links, posted messages, queued inbox entries)
# ---------------------------------------------------------------------------
def invite_character(first: str, last: str) -> str:
    parts = [str(first).strip(), str(last).strip()]
    for part in parts:
        if not 1 <= len(part) <= 24 or not part[0].isalpha() or not part[-1].isalpha() or not all(c.isalpha() or c in "'’" for c in part):
            raise ValueError("Enter just the character's first name and last name in separate fields (letters, with internal apostrophes allowed).")
    return ' '.join(parts)

def invite_from_message(text: str) -> str | None:
    """Only an explicit, unquoted Character: line. Never guess from chat."""
    found=[]; fenced=False
    for line in str(text).splitlines():
        line=line.strip()
        if line.startswith('```'):
            fenced=not fenced; continue
        if fenced or line.startswith(('>', '`')): continue
        if re.match(r'^character\s*:',line,re.I):
            match=re.fullmatch(r'character\s*:\s*(\S+)\s+(\S+)\s*',line,re.I)
            if not match: return None
            try: found.append(invite_character(*match.groups()))
            except ValueError: return None
    return found[0] if len(found)==1 else None

class State:
    def __init__(self, path: str):
        self.path = path
        self.data = {"links_version": 2, "link_requests": {}, "link_audit": [], "links": {}, "posted": {}, "donations_seen": [], "inbox": [], "primed": False}
        self._loaded_backup = False
        try:
            loaded = self._read(path)
        except (FileNotFoundError, ValueError) as primary_error:
            try:
                loaded = self._read(path + ".bak")
            except FileNotFoundError:
                if isinstance(primary_error, FileNotFoundError):
                    return
                raise ValueError(f"Bot state {path} is invalid and no backup exists") from primary_error
            except ValueError as backup_error:
                raise ValueError(f"Bot state {path} and its backup are unusable") from backup_error
            self._loaded_backup = True
            logging.getLogger(__name__).warning("Loaded bot state from the backup of %s", path)
        if loaded.get("links_version", 0) < 2:
            loaded["legacy_links"] = loaded.pop("links", {})
            loaded["links"] = {}
            loaded["links_version"] = 2
        self.data.update(loaded)

    @staticmethod
    def _read(path: str) -> dict:
        with open(path, encoding="utf-8-sig") as f:
            loaded = json.load(f)
        if not isinstance(loaded, dict):
            raise ValueError("Bot state must be a JSON object")
        return loaded

    def save(self):
        tmp = self.path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(self.data, f, indent=2)
        # During recovery the backup is the last readable copy. Keep it
        # until the restored state has replaced the unreadable primary.
        if not self._loaded_backup and os.path.exists(self.path):
            backup = self.path + ".bak.tmp"
            shutil.copy2(self.path, backup)
            safe_replace(backup, self.path + ".bak")
        safe_replace(tmp, self.path)
        self._loaded_backup = False

    # Discord user -> WoW characters (first one is their main)
    def characters_for(self, discord_id: int) -> list[str]:
        v = self.data["links"].get(str(discord_id))
        if isinstance(v, str):          # links saved by an older version
            return [v]
        return list(v or [])

    def link(self, discord_id: int, *characters: str, main: str | None = None) -> list[str]:
        for uid, owned in self.data["links"].items():
            if str(uid) != str(discord_id):
                existing = [owned] if isinstance(owned, str) else owned
                if any(c.lower() == n.lower() for c in characters for n in existing):
                    raise ValueError("That character is already linked to another Discord account. Ask an officer to resolve it.")
        chars = self.characters_for(discord_id)
        for c in characters:
            if c and c not in chars:
                chars.append(c)
        if main and main in chars:
            chars.remove(main)
            chars.insert(0, main)
        self.data["links"][str(discord_id)] = chars
        self.save()
        return chars

    def request_link(self, discord_id: int, character: str) -> None:
        pending = self.data["link_requests"].setdefault(str(discord_id), [])
        if character not in pending:
            if len(pending) >= 20:
                raise ValueError("You already have 20 pending links. Ask an officer to review them.")
            pending.append(character)
        self.save()

    def approve_link(self, discord_id: int, character: str, officer: str) -> list[str]:
        pending = self.data["link_requests"].get(str(discord_id), [])
        if character not in pending:
            raise ValueError("That character has no pending /link request for this user.")
        chars = self.link(discord_id, character)
        pending.remove(character)
        self.data["link_audit"].append({"user": str(discord_id), "character": character, "by": officer, "t": int(time.time())})
        self.data["link_audit"] = self.data["link_audit"][-200:]
        self.save()
        return chars

    def unlink(self, discord_id: int, character: str) -> list[str]:
        chars = [c for c in self.characters_for(discord_id) if c.lower() != character.lower()]
        self.data["links"][str(discord_id)] = chars
        self.save()
        return chars

    def character_for(self, discord_id: int) -> str | None:
        chars = self.characters_for(discord_id)
        return chars[0] if chars else None

    # Inbox
    def queue_guild_invite(self, source: str, who: str | None, requester: str, user: str, posted: int) -> bool:
        now=int(time.time()); sources=self.data.setdefault('invite_sources',{})
        sources={k:v for k,v in sources.items() if now-int(v.get('posted',0))<14*86400}
        self.data['invite_sources']=sources
        old=sources.get(source)
        if who is None and not old: return False
        if posted>now+300 or now-posted>7*86400: return False
        if who is not None:
            parts=who.split()
            if len(parts)!=2: raise ValueError('A first and last name are required.')
            who=invite_character(*parts)
            if old and old['who']==who and not old.get('cancelled'): return False
            if not old:
                if any(v['who'].casefold()==who.casefold() and not v.get('cancelled') and now-v['posted']<7*86400 for v in sources.values()): return False
                if sum(v.get('user')==str(user) and now-v.get('updated',0)<3600 for v in sources.values())>=5:
                    raise ValueError('You have submitted five requests recently. Please wait before submitting another.')
                if len(sources)>=200: raise ValueError('The invite queue is full. Please ask an officer.')
        elif old.get('cancelled'): return False
        revision=max(int(time.time()*1000),(old or {}).get('revision',0)+1)
        requester=''.join(c for c in str(requester) if ord(c)>=32 and c not in '|').encode('utf-8')[:80].decode('utf-8',errors='ignore')
        record={'who':who or old['who'],'requester':requester, 'user':str(user),'posted':int(posted),'updated':now,'revision':revision,'cancelled':who is None}
        sources[source]=record
        # Keep only the newest pending revision for each source.
        self.data['inbox']=[e for e in self.data['inbox'] if not (e.get('kind')=='guild_invite' and e.get('source')==source)]
        self.data['inbox'].append({'id':uuid.uuid4().hex[:16],'kind':'guild_invite','source':source,'who':record['who'],
                                  'requester':record['requester'],'posted':record['posted'],'cancelled':record['cancelled'],'revision':revision,'t':now})
        self.save(); return True

    def queue_request(self, who: str, item_id: int | None, item_name: str, qty: int, note: str, discord_name: str,
                      to: str | None = None) -> dict:
        e = {"id": uuid.uuid4().hex[:10], "kind": "request", "who": who, "item": item_id, "itemName": item_name,
             "qty": qty, "note": note[:80], "discord": discord_name, "t": int(time.time())}
        if to and to != who:
            e["to"] = to
        self.data["inbox"].append(e)
        self.save()
        return e

    def queue_news(self, title: str, text: str, by: str, nid: str | None = None, edit: bool = False,
                   posted_at: int | None = None, quiet: bool = False) -> dict:
        """An officer's /announce, or a post copied from the announcements channel
        (nid = "m<message id>" so edits and deletes find it again).
        quiet: show it in News but don't pop it up (older posts copied at startup)."""
        if nid and not edit:
            # still waiting for the game? replace that entry instead of adding another
            for old in self.data["inbox"]:
                if old.get("kind") == "news" and old.get("nid") == nid:
                    old.update(title=title[:60], text=text[:400], by=by, posted=posted_at or old.get("posted"))
                    old.pop("quiet", None)
                    if quiet:
                        old["quiet"] = True
                    self.save()
                    return old
        e = {"id": uuid.uuid4().hex[:10], "kind": "news", "title": title[:60], "text": text[:400], "by": by, "t": int(time.time())}
        if posted_at:
            e["posted"] = int(posted_at)
        if quiet:
            e["quiet"] = True
        if nid:
            e["nid"] = nid
        if edit:
            e["edit"] = True
        self.data["inbox"].append(e)
        self.save()
        return e

    def queue_news_remove(self, nid: str) -> dict:
        e = {"id": uuid.uuid4().hex[:10], "kind": "news_remove", "nid": nid, "t": int(time.time())}
        self.data["inbox"].append(e)
        self.save()
        return e

    def queue_status(self, rid: str, status: str, by: str, reason: str = "") -> dict:
        e = {"id": uuid.uuid4().hex[:10], "kind": "status", "rid": rid, "status": status,
             "by": by, "reason": reason[:80], "t": int(time.time())}
        self.data["inbox"].append(e)
        self.save()
        return e

    def adopt_legacy_inbox(self, entries: list) -> int:
        """Queue entries found in the old EPUGuild\\Inbox.lua that this queue
        lost track of, so they move into EPUGuild_Inbox. Runs once; the addon
        applies each id once, and prune_inbox drops them when it has."""
        if self.data.get("legacy_inbox_adopted"):
            return 0
        have = {e.get("id") for e in self.data["inbox"]}
        added = 0
        for e in entries:
            if isinstance(e, dict) and isinstance(e.get("id"), str) and e["id"] not in have and not e.get("bridge"):
                self.data["inbox"].append(dict(e))
                have.add(e["id"])
                added += 1
        self.data["legacy_inbox_adopted"] = True
        self.save()
        return added

    def prune_inbox(self, inbox_done: dict) -> bool:
        before = len(self.data["inbox"])
        self.data["inbox"] = [e for e in self.data["inbox"] if e["id"] not in inbox_done]
        if len(self.data["inbox"]) != before:
            self.save()
            return True
        return False

    # Posted Discord messages, keyed by request id
    def posted(self, rid: str) -> dict | None:
        return self.data["posted"].get(rid)

    def set_posted(self, rid: str, message_id: int, status: str, signature=None):
        self.data["posted"][rid] = {"message_id": message_id, "status": status}
        if signature is not None:
            self.data['posted'][rid]['signature']=signature
        self.save()


# ---------------------------------------------------------------------------
# Change detection
# ---------------------------------------------------------------------------
def request_signature(gd, rid, r, queued=()):
    stock = None
    if gd and r.get('item') and not is_craft(r) and status_of(r) in ('pending','approved'):
        stock = [gd.bank_count(r['item']),gd.request_restock(rid,r,queued)]
    return hashlib.sha256(json.dumps([r,stock],sort_keys=True,ensure_ascii=True).encode()).hexdigest()

def diff(gd: GuildData, state: State) -> dict:
    """What to post or edit in Discord since the last read.

    The first run only records what already exists (plus any still-open
    requests), so connecting the bot doesn't flood the channel with history.
    """
    out = {"new_requests": [], "changed_requests": [], "new_donations": [], "new_feed": [], "news": []}
    primed = state.data.get("primed", False)
    for rid, r in gd.requests.items():
        if not isinstance(r, dict):
            continue
        st = status_of(r)
        posted = state.posted(rid)
        if posted is None:
            if st in ("pending", "approved") or (primed and st != "cancelled"):
                out["new_requests"].append((rid, r))
        elif posted.get("status") != st or (posted.get('signature') is not None and posted['signature']!=request_signature(gd,rid,r,state.data['inbox'])):
            out["changed_requests"].append((rid, r))
    # One thank-you per real gift. A guild bank deposit two officers both
    # logged arrives as two records, perhaps minutes apart (whichever officer's
    # save reached the bot first), and which copy is kept can change once the
    # other arrives, so count what's already been thanked per gift.
    seen = set(state.data.get("donations_seen", []))
    new_seen = []
    raw = {str(k): v for k, v in (gd.g.get("donations") or {}).items()}
    for ids, keep in donation_clusters(raw):
        fresh_ids = [i for i in ids if i not in seen]
        if not fresh_ids:
            continue
        thanked = len(ids) - len(fresh_ids)
        allowance = max(0, len(keep) - thanked)
        candidates = sorted((i for i in keep if i not in seen), key=lambda i: (raw[i].get("t") or 0, i))
        new_seen.extend(fresh_ids)
        if primed:
            out["new_donations"].extend(raw[i] for i in candidates[:allowance])
    if new_seen:
        state.data["donations_seen"] = (state.data.get("donations_seen", []) + new_seen)[-2000:]
    # milestones: post each once; skip old ones (first run, or the bot was off for a while)
    feed_seen = set(state.data.get("feed_seen", []))
    fresh = []
    now = time.time()
    for e in gd.feed():
        if e["id"] in feed_seen:
            continue
        fresh.append(e["id"])
        if primed and now - (e.get("t") or 0) < 2 * 86400:
            out["new_feed"].append(e)
    if fresh:
        state.data["feed_seen"] = (state.data.get("feed_seen", []) + fresh)[-2000:]
    # in-game guild message of the day
    m = gd.motd()
    if m and state.data.get("motd_posted") != m["text"]:
        if primed:
            out["motd"] = m["text"]
        state.data["motd_posted"] = m["text"]
    # announcements: new, edited or removed
    posted = state.data.setdefault("news_posted", {})
    for nid, e in gd.news().items():
        p = posted.get(nid)
        if p is None:
            if not e.get("removed") and (primed or now - (e.get("t") or 0) < 7 * 86400):
                out["news"].append((nid, e))
        elif (e.get("u") or 0) > (p.get("u") or 0):
            out["news"].append((nid, e))
    if not primed:
        state.data["primed"] = True
    out["new_donations"].sort(key=lambda d: d.get("t", 0))
    return out


ITEM_ID_RE = re.compile(r"item[=:](\d+)(?:/([A-Za-z0-9\-]+))?")


def message_to_news(content: str, embeds: list | None = None) -> tuple[str, str]:
    """Turn a Discord post into (title, text) for the game's announcement pop-up.
    The first line becomes the title if there's more than one line."""
    text = (content or "").strip()
    title = ""
    for em in embeds or []:
        et, ed = (em.get("title") or "").strip(), (em.get("description") or "").strip()
        if not text and ed:
            text = ed
        if not title and et:
            title = et
    # WoW's fonts have no emoji: drop them (and the joiners/variation marks that glue them together)
    text = re.sub("[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\uFE0E\uFE0F\u200D\u20E3]", "", text)
    text = re.sub(r"[ \t]{2,}", " ", text)
    # pings mean nothing in game: drop @everyone/@here, and lines that are only pings
    text = re.sub(r"@(everyone|here)\b", "", text)
    text = "\n".join(ln for ln in text.splitlines() if not re.fullmatch(r"\s*(@\S+\s*)+", ln))
    # markdown the game can't show: **bold**, __underline__, headers, >quotes
    text = re.sub(r"(\*\*|__|~~|`)", "", text)
    lines = [re.sub(r"^(#+\s*|>\s*)", "", ln).strip() for ln in text.splitlines()]
    lines = [ln for ln in lines if ln]
    if title:
        title = re.sub("[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\uFE0E\uFE0F\u200D\u20E3]", "", title).strip()
    if not title and len(lines) > 1 and len(lines[0]) <= 60:
        title, lines = lines[0], lines[1:]
    body = "\n".join(lines)
    if len(body) > 400:
        body = body[:370].rstrip() + "... (more on Discord)"
    return (title or "Announcement")[:60], body
    """'pattern-woolen-reagent-bag' -> 'Pattern Woolen Reagent Bag' (Wowhead URL text)."""
    if not slug:
        return None
    words = [w for w in slug.split("-") if w]
    small = {"of", "the", "and", "a", "an", "to", "in", "on"}
    return " ".join(w if (i and w in small) else w[:1].upper() + w[1:] for i, w in enumerate(words)) or None


def resolve_item(text: str, known: dict[int, str]) -> tuple[int | None, str | None]:
    """Item ID and name from autocomplete value, an ID, a Wowhead link, or a known name."""
    text = (text or "").strip()
    if text.startswith("id:") and text[3:].isdigit():
        i = int(text[3:])
        return i, known.get(i) or EXTRA_NAMES.get(i)
    if text.isdigit():
        i = int(text)
        return i, known.get(i) or EXTRA_NAMES.get(i)
    m = ITEM_ID_RE.search(text)
    if m:
        i = int(m.group(1))
        return i, known.get(i) or EXTRA_NAMES.get(i) or name_from_slug(m.group(2))
    want = text.strip("[]").lower()
    for i, name in known.items():
        if name.lower() == want:
            return i, name
    for i, name in EXTRA_NAMES.items():          # the full game item list, if loaded
        if name.lower() == want:
            return i, name
    return None, None


def money_text(copper) -> str:
    copper = int(copper or 0)
    g, s, c = copper // 10000, (copper // 100) % 100, copper % 100
    parts = [f"{g}g" if g else "", f"{s}s" if s else "", f"{c}c" if c and not g else ""]
    return " ".join(p for p in parts if p) or "0c"


# ---------------------------------------------------------------------------
# Full item list from the game's own data (ItemSparse table, via wago.tools)
# ---------------------------------------------------------------------------

EXTRA_NAMES: dict[int, str] = {}      # filled by ItemDB.load(); used when the guild hasn't seen an item
_JUNK = ("deprecated", "[ph]", "test ", " test", "qa ", "monster -", "(old)", "old ", "unused", "zzold", "[dnt]", "dnd ")


def parse_itemsparse_csv(text: str) -> dict[int, str]:
    """ID -> English name from an ItemSparse CSV export."""
    reader = csv.reader(io.StringIO(text))
    header = next(reader)
    cols = {h.strip(): i for i, h in enumerate(header)}
    id_col = cols.get("ID")
    name_col = next((cols[c] for c in ("Display_lang", "Display_lang_enUS", "Display") if c in cols), None)
    if id_col is None or name_col is None:
        raise ValueError(f"unexpected ItemSparse columns: {header[:12]}")
    out = {}
    for row in reader:
        try:
            i, name = int(row[id_col]), row[name_col].strip()
        except (ValueError, IndexError):
            continue
        if name and not any(j in name.lower() for j in _JUNK):
            out[i] = name
    return out


def _vtuple(v: str):
    return tuple(int(x) for x in re.findall(r"\d+", v or ""))


def newest_version(builds: dict | list, prefix: str = "1.60.") -> str | None:
    """Newest build version starting with prefix (1.60. = WoW Forever) in wago.tools' build list."""
    found = []
    groups = builds.values() if isinstance(builds, dict) else [builds]
    for group in groups:
        for b in group if isinstance(group, list) else []:
            v = b.get("version") if isinstance(b, dict) else None
            if isinstance(v, str) and v.startswith(prefix):
                found.append(v)
    return max(found, key=_vtuple) if found else None


class ItemDB:
    """Every item in the game, cached as items.json next to the bot."""
    BUILDS_URL = "https://wago.tools/api/builds"
    CSV_URL = "https://wago.tools/db2/ItemSparse/csv?build={version}"
    UA = "EPU-Guild-Tools Discord companion (guild bank bot)"

    def __init__(self, folder: str):
        self.folder = folder
        self.cache = os.path.join(folder, "items.json")
        self.manual = os.path.join(folder, "items.csv")
        self.items: dict[int, str] = {}
        self.version = None
        self._lower: list[tuple[str, int, str]] = []

    def _set(self, items: dict[int, str], version):
        self.items, self.version = items, version
        self._lower = sorted((n.lower(), i, n) for i, n in items.items())
        EXTRA_NAMES.clear()
        EXTRA_NAMES.update(items)

    def _get(self, url: str, timeout=60) -> bytes:
        req = urllib.request.Request(url, headers={"User-Agent": self.UA})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read()

    def load(self, prefix: str = "1.60.", url_override: str = "", max_age_days: float = 7) -> str:
        """Load items; returns a one-line description of where they came from."""
        if os.path.exists(self.manual):                       # a CSV you downloaded yourself wins
            with open(self.manual, encoding="utf-8-sig", errors="replace") as f:
                self._set(parse_itemsparse_csv(f.read()), "items.csv")
            return f"{len(self.items)} items from items.csv"
        cached = None
        if os.path.exists(self.cache):
            with open(self.cache, encoding="utf-8") as f:
                cached = json.load(f)
            self._set({int(k): v for k, v in cached["items"].items()}, cached.get("version"))
            if time.time() - cached.get("fetched", 0) < max_age_days * 86400:
                return f"{len(self.items)} items (cached, build {self.version})"
        try:
            if url_override:
                version, url = "custom", url_override
            else:
                version = newest_version(json.loads(self._get(self.BUILDS_URL)), prefix)
                if not version:
                    raise ValueError(f"no build starting with {prefix} in wago.tools' build list")
                if cached and cached.get("version") == version:
                    cached["fetched"] = time.time()
                    self._save(cached)
                    return f"{len(self.items)} items (build {version}, still current)"
                url = self.CSV_URL.format(version=version)
            items = parse_itemsparse_csv(self._get(url, timeout=180).decode("utf-8-sig", errors="replace"))
            if len(items) < 1000:
                raise ValueError(f"only {len(items)} items came back; keeping what I had")
            self._set(items, version)
            self._save({"version": version, "fetched": time.time(), "items": {str(k): v for k, v in items.items()}})
            return f"{len(items)} items downloaded (build {version})"
        except Exception as e:
            if self.items:
                return f"{len(self.items)} items (cached; refresh failed: {e})"
            raise

    def _save(self, data: dict):
        tmp = self.cache + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f)
        safe_replace(tmp, self.cache)

    def search(self, text: str, limit: int = 25) -> list[tuple[int, str]]:
        q = " ".join((text or "").lower().split())
        if len(q) < 2:
            return []
        starts, contains = [], []
        for low, i, name in self._lower:
            if low.startswith(q):
                starts.append((i, name))
            elif q in low:
                contains.append((i, name))
            if len(starts) >= limit:
                break
        return (starts + contains)[:limit]

    def find(self, name: str) -> int | None:
        want = name.strip().strip("[]").lower()
        for low, i, _ in self._lower:
            if low == want:
                return i
        return None


# ---------------------------------------------------------------------------
# GitHub releases (announcements and /download)
# ---------------------------------------------------------------------------
def release_info(rel: dict) -> dict:
    """The parts of a GitHub 'latest release' response the bot uses."""
    assets = {a.get("name", ""): a.get("browser_download_url") for a in rel.get("assets") or []}
    def find(prefix):
        for name, url in assets.items():
            if name.lower().startswith(prefix.lower()) and name.lower().endswith(".zip"):
                return url
        return None
    tag = rel.get("tag_name") or ""
    return {
        "tag": tag,
        "version": tag[1:] if tag.lower().startswith("v") else tag,
        "page": rel.get("html_url"),
        "addon": find("EPUGuild-"),
        "updater": find("EPU-Updater"),
        "notes": (rel.get("body") or "").strip(),
        "draft": bool(rel.get("draft")),
        "prerelease": bool(rel.get("prerelease")),
        "published": parse_github_time(rel.get("published_at") or rel.get("created_at")),
    }


def parse_github_time(text) -> float | None:
    """GitHub's '2026-11-24T04:00:31Z' as a Unix time, or None."""
    try:
        return datetime.datetime.strptime(str(text), "%Y-%m-%dT%H:%M:%SZ").replace(
            tzinfo=datetime.timezone.utc).timestamp()
    except (TypeError, ValueError):
        return None


def fetch_latest_release(repo: str, timeout: int = 30) -> dict:
    req = urllib.request.Request(f"https://api.github.com/repos/{repo}/releases/latest",
                                 headers={"User-Agent": "EPU-Guild-Tools-bot", "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return release_info(json.loads(r.read()))


# ---------------------------------------------------------------------------
# CurseForge: announce a release only once CurseForge has approved its file
# ---------------------------------------------------------------------------
# A new file on CurseForge waits for moderation (usually within a day) before
# the CurseForge app offers it. The release announcement waits for that too.
# Two ways to see what's live:
#   - CurseForge's own API (api.curseforge.com), with an API key from
#     console.curseforge.com and the numeric project ID: most reliable; its
#     files carry fileStatus 4 (Approved) and isAvailable.
#   - Otherwise CFWidget (api.cfwidget.com), a public mirror of the project's
#     page that needs no key. It only lists files the public can download, so
#     a file there has been approved. It can trail CurseForge by a little.
CF_APPROVED = 4


def curseforge_slug(url: str) -> str | None:
    m = re.search(r"curseforge\.com/wow/addons/([A-Za-z0-9_-]+)", url or "")
    return m.group(1) if m else None


def mentions_version(text: str, version: str) -> bool:
    """'EPU Guild Tools 0.32.0' or 'EPUGuild-0.32.0.zip' names 0.32.0, but not 0.32.01 or 10.32.0."""
    return bool(version) and re.search(rf"(?<![\d.]){re.escape(version)}(?![\d])(?!\.\d)", text or "") is not None


def curseforge_files_from_api(data: dict) -> list[dict]:
    """Files from CurseForge's /v1/mods/{id}/files response that the CurseForge app offers."""
    out = []
    for f in (data or {}).get("data") or []:
        if not isinstance(f, dict):
            continue
        if f.get("fileStatus") not in (None, CF_APPROVED) or f.get("isAvailable") is False:
            continue
        out.append({"display": str(f.get("displayName") or ""), "name": str(f.get("fileName") or "")})
    return out


def curseforge_files_from_widget(data: dict) -> list[dict]:
    """Files from CFWidget's project response (only publicly downloadable, so approved)."""
    out = []
    for f in (data or {}).get("files") or []:
        if isinstance(f, dict):
            out.append({"display": str(f.get("display") or ""), "name": str(f.get("name") or "")})
    return out


def curseforge_has_version(files: list[dict], version: str) -> bool:
    return any(mentions_version(f.get("display", ""), version) or mentions_version(f.get("name", ""), version)
               for f in files or [])


def curseforge_source(cfg: dict) -> str | None:
    """Where the release check looks for approval: "api", "widget", or None to announce at once."""
    if not cfg.get("announce_after_curseforge", True):
        return None
    if str(cfg.get("curseforge_api_key") or "").strip() and str(cfg.get("curseforge_project_id") or "").strip().isdigit():
        return "api"
    if str(cfg.get("curseforge_project_id") or "").strip().isdigit() or curseforge_slug(cfg.get("curseforge_url", "")):
        return "widget"
    return None


def fetch_curseforge_files(cfg: dict, timeout: int = 30) -> list[dict]:
    """The approved files CurseForge lists for the project, newest first. Raises when it can't tell
    (network trouble, CFWidget still indexing the project), so the caller tries again later."""
    source = curseforge_source(cfg)
    pid = str(cfg.get("curseforge_project_id") or "").strip()
    if source == "api":
        req = urllib.request.Request(f"https://api.curseforge.com/v1/mods/{pid}/files?pageSize=50",
                                     headers={"User-Agent": "EPU-Guild-Tools-bot", "Accept": "application/json",
                                              "x-api-key": str(cfg["curseforge_api_key"]).strip()})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return curseforge_files_from_api(json.loads(r.read()))
    if source == "widget":
        path = pid if pid.isdigit() else "wow/addons/" + curseforge_slug(cfg.get("curseforge_url", ""))
        req = urllib.request.Request(f"https://api.cfwidget.com/{path}",
                                     headers={"User-Agent": "EPU-Guild-Tools-bot", "Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            if r.status != 200:        # 202: CFWidget is still fetching the project
                raise RuntimeError(f"CFWidget answered {r.status}")
            return curseforge_files_from_widget(json.loads(r.read()))
    return []


def release_overdue(published: float | None, wait_hours, now: float) -> bool:
    """True once a release has been on GitHub longer than curseforge_wait_hours.

    CurseForge usually approves a file within a day, but the bot can't always
    see that: CFWidget may not list an unlisted project, and the network can
    fail. After this long the release is announced anyway."""
    try:
        hours = float(wait_hours)
    except (TypeError, ValueError):
        hours = 12.0
    if hours <= 0 or published is None:
        return hours <= 0
    return now - published >= hours * 3600


def release_step(seen: str | None, tag: str, enabled: bool, gated: bool, approved: bool | None,
                 overdue: bool = False) -> str:
    """What the release check does with GitHub's latest release.

    "none": already announced. "remember": note it without a post (first run,
    or announcements off). "wait": CurseForge hasn't approved it yet, or
    couldn't be asked (approved is None); check again later and leave it
    unannounced. "announce": post it now, either because CurseForge approved
    it or because it has waited curseforge_wait_hours (overdue)."""
    if not tag or seen == tag:
        return "none"
    if seen is None or not enabled:
        return "remember"
    if gated and not approved and not overdue:
        return "wait"
    return "announce"
