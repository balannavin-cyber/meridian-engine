#!/usr/bin/env python3
"""S109 engine doc-close: register edits (Doc Protocol v5.1 Rule 3, doc-close skill order).

Run from the repository root, in a worktree on branch engine/s109-close cut from origin/main.

    python scripts/patch_s109_docclose.py            # dry run: checks every anchor, writes nothing
    python scripts/patch_s109_docclose.py --apply    # writes

Every edit asserts its anchor occurs exactly once. Files are read and written as bytes; the end-of-line
style and the absence of a BOM are preserved. Nothing is written unless every edit of every file passed.
The payload texts are in scripts/s109_docclose_payload/.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

try:  # a Windows console may not be UTF-8; never let a print stop the run
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:  # noqa: BLE001
    pass

ROOT = Path.cwd()
if not (ROOT / "CLAUDE.md").exists() or not (ROOT / "docs" / "registers").is_dir():
    print("STOP: run this from the repository root")
    sys.exit(2)
PAY = Path(__file__).resolve().parent / "s109_docclose_payload"
APPLY = "--apply" in sys.argv


def die(msg: str) -> None:
    print("STOP:", msg)
    sys.exit(2)


def pay(name: str) -> str:
    p = PAY / name
    if not p.exists():
        die(f"payload file missing: {p}")
    t = p.read_bytes().decode("utf-8")
    if "\r" in t:
        die(f"payload has CR characters: {name}")
    return t


class Doc:
    """One file, held as LF text; written back with its original EOL."""

    def __init__(self, rel: str, must_exist: bool = True):
        self.rel = rel
        self.path = ROOT / rel
        self.new = not self.path.exists()
        if self.new and must_exist:
            die(f"file missing: {rel}")
        raw = b"" if self.new else self.path.read_bytes()
        if raw[:3] == b"\xef\xbb\xbf":
            die(f"unexpected BOM: {rel}")
        self.raw0 = raw
        self.crlf = raw.count(b"\r\n")
        lone_lf = raw.count(b"\n") - self.crlf
        if self.crlf and lone_lf:
            die(f"mixed line endings: {rel} (crlf={self.crlf}, lf={lone_lf})")
        self.text = raw.decode("utf-8").replace("\r\n", "\n")
        self.notes: list[str] = []

    def _one(self, anchor: str) -> None:
        n = self.text.count(anchor)
        if n != 1:
            die(f"{self.rel}: anchor occurs {n} times, expected 1: {anchor[:90]!r}")

    def replace(self, anchor: str, new: str, note: str) -> None:
        self._one(anchor)
        self.text = self.text.replace(anchor, new)
        self.notes.append(note)

    def before(self, anchor: str, ins: str, note: str) -> None:
        self._one(anchor)
        self.text = self.text.replace(anchor, ins + anchor)
        self.notes.append(note)

    def after(self, anchor: str, ins: str, note: str) -> None:
        self._one(anchor)
        self.text = self.text.replace(anchor, anchor + ins)
        self.notes.append(note)

    def append(self, ins: str, note: str) -> None:
        if not self.text.endswith("\n"):
            die(f"{self.rel}: does not end with a newline")
        self.text += ins
        self.notes.append(note)

    def absent(self, marker: str) -> None:
        if marker in self.text:
            die(f"{self.rel}: already contains {marker!r} (applied before?)")

    def out_bytes(self) -> bytes:
        t = self.text.replace("\n", "\r\n") if self.crlf else self.text
        return t.encode("utf-8")

    def report(self) -> None:
        b = self.out_bytes()
        l0, l1 = self.raw0.count(b"\n"), b.count(b"\n")
        print(f"  {self.rel}: {'NEW' if self.new else 'edit'}  lines {l0} -> {l1} ({l1 - l0:+d})  "
              f"bytes {len(self.raw0)} -> {len(b)} ({len(b) - len(self.raw0):+d})  "
              f"eol={'CRLF' if self.crlf else 'LF'}  sha256 {hashlib.sha256(b).hexdigest()[:16]}")
        for n in self.notes:
            print(f"      - {n}")


docs: list[Doc] = []


def open_doc(rel: str, must_exist: bool = True) -> Doc:
    d = Doc(rel, must_exist)
    docs.append(d)
    return d


# ---------------------------------------------------------------- helpers
def swap_row(doc: Doc, prefix: str, payload: str, note: str) -> None:
    lines = doc.text.split("\n")
    hits = [i for i, ln in enumerate(lines) if ln.startswith(prefix)]
    if len(hits) != 1:
        die(f"{doc.rel}: {len(hits)} rows start with {prefix!r}, expected 1")
    new_rows = pay(payload).rstrip("\n").split("\n")
    lines[hits[0]:hits[0] + 1] = new_rows
    doc.text = "\n".join(lines)
    doc.notes.append(note)


# ---------------------------------------------------------------- 1. Decision Index (no ADR filed or amended)
di = open_doc("docs/decisions/MERDIAN_Decision_Index.md")
di.absent("*Session 109 (2026-11-30")
di.before("*MERIDIAN Decision Index — established Session 23, 2026-05-09.", pay("di_session.md"), "Session 109 paragraph")
di.replace(
    "Last maintenance: **Session 108, 2026-11-29 —",
    "Last maintenance: **Session 109, 2026-12-05 — ADRs_NEW=0 · ADRs_AMENDED=0 · two owed and named (ADR-034 for ENH-151 / ENH-152; an amendment to ADR-022) · next-free marker unchanged `ADR-034+`.** Before that: **Session 108, 2026-11-29 —",
    "footer: last maintenance")

# ---------------------------------------------------------------- 2. tech_debt.md
td = open_doc("docs/registers/tech_debt.md")
td.absent("### TD-S109-NEW-1 ")
td.before("### S108 status changes to existing entries (doc-close run for Session 108;",
          pay("td_new.md") + pay("td_status.md"), "14 open entries and the S109 status paragraph")

# ---------------------------------------------------------------- 3. Assumption Register
ar = open_doc("docs/registers/MERDIAN_Assumption_Register.md")
ar.absent("## D.64 ")
ar.append(pay("ar_d64.md"), "section D.64 (17 rows) appended")

# ---------------------------------------------------------------- 4. Enhancement Register
enh = open_doc("docs/registers/MERDIAN_Enhancement_Register.md")
enh.absent("**ENH-150, update at the S109 close")
enh.absent("### ENH-151 ")
swap_row(enh, "| ENH-150 | Gamma V2 beside V1 (ADR-033)", "enh_rows.md", "index rows: ENH-150 state; ENH-151 and ENH-152 added")
enh.before("*Part 13 (Sessions 98–103; written at the S103 close, 2026-11-01)", pay("enh_bodies.md"),
           "ENH-150 dated update; ENH-151 and ENH-152 blocks")
enh.append(pay("enh_part17.md"), "Part 17 footer")

# ---------------------------------------------------------------- 4b. System Map, Topology, Data Inventory, STREAMS, intake
sm = open_doc("docs/registers/MERDIAN_System_Map.md")
sm.absent("## §S109 ")
sm.append(pay("system_map_s109.md"), "section S109 appended")
tp = open_doc("docs/registers/MERDIAN_Deployment_Topology.md")
tp.absent("## §S109 ")
tp.append(pay("topology_s109.md"), "section S109 appended")
dinv = open_doc("docs/registers/MERDIAN_Data_Inventory.md")
dinv.absent("## 15. Hand-added at the S109 doc-close")
dinv.append(pay("data_inventory_15.md"), "section 15 appended")

st = open_doc("docs/registers/STREAMS.md")
st.absent("| X15 |")
swap_row(st, "| **Engine (hub)** |", "streams/lane_engine.md", "lane row: engine")
swap_row(st, "| **Expiry day** |", "streams/lane_exp.md", "lane row: expiry day")
swap_row(st, "| X3 | Engine → OFL |", "streams/x3.md", "X3: E-4 done")
swap_row(st, "| X14 | Expiry → Engine |", "streams/x14_x15.md", "X14 updated; X15 added")
st.replace("**Status: v0.4 (rows updated at the S108 engine close, 2026-11-29; v0.3 at the S107 close, 2026-11-26); v0.2 ruled",
           "**Status: v0.5 (rows updated at the S109 engine close, 2026-12-05; the expiry-day lane added 2026-12-01; v0.4 at the S108 close, 2026-11-29; v0.3 at the S107 close, 2026-11-26); v0.2 ruled",
           "status line v0.5")

i5 = open_doc("docs/registers/intake/I005.md", must_exist=False)
if not i5.new:
    die("docs/registers/intake/I005.md already exists")
i5.text = pay("I005.md")
i5.notes.append("new file")

# ---------------------------------------------------------------- 5. CURRENT roll
cur = open_doc("docs/session_notes/CURRENT.md")
curh = open_doc("docs/registers/CURRENT_history.md")
cur.absent("**S109 — Monday 2026-11-30")
PREV = "## Previous session S107\n"
cur._one(PREV)
cut = cur.text.index(PREV)
moved = cur.text[cut:]
if not moved.endswith("\n"):
    die("CURRENT.md: the S107 block does not end with a newline")
moved_b = moved.encode("utf-8")
moved_sha = hashlib.sha256(moved_b).hexdigest()
curh.append(
    "\n<!-- moved verbatim from CURRENT.md at the S109 doc-close (2026-12-05): the S107 block "
    f"({len(moved_b)} B, sha256 {moved_sha}) -->\n\n" + moved,
    f"S107 block appended verbatim ({len(moved_b)} B, sha256 {moved_sha[:12]}…)")
if not curh.text.endswith(moved):
    die("CURRENT_history.md: appended block is not byte-identical to what left CURRENT.md")
head = cur.text[:cut]
LAST = "## Last session\n"
if head.count(LAST) != 1:
    die("CURRENT.md: '## Last session' not found exactly once in the kept part")
i = head.index(LAST)
s108 = head[i:].replace(LAST, "## Previous session S108\n", 1)
note_s108 = ("> *The `NEXT SESSION PICKS UP` list inside this block is as written at the S108 close and is superseded "
             "by the S109 list above. Its items 1, 2 and 3 are done except the box measurement (stage-one check clean; flag on "
             "2026-12-01 06:11 IST; checks 3 and 4 closed 2026-12-05). Item 5 is done for the two V2 tables (the gross views "
             "still have no contract row). Item 7's first live day passed; one HTTP 429 was the engine's own (TD-S109-NEW-5). "
             "The E-4 INSERTs of item 8 are done. Items 4, 6 and the rest of 8 are carried in the S109 list, items 8 and 10. "
             "This close's merge was `44ac6f6` (PR #9, 2026-11-30).*\n\n")
s108 = s108.replace("## Previous session S108\n\n", "## Previous session S108\n\n" + note_s108, 1)
if note_s108 not in s108:
    die("CURRENT.md: could not place the S108 note")
LANES = "## LANES (Doc Protocol v5.1 Rule 7"
if s108.count(LANES) != 1:
    die("CURRENT.md: the S108 part does not hold exactly one LANES section")
old_lanes = s108[s108.index(LANES):]
if old_lanes.count("\n## ") != 0:
    die("CURRENT.md: the old LANES section is not the last section of the S108 part")
s108 = s108[: s108.index(LANES)]
preamble = head[:i]
ROLL = "This file carries the current session and one predecessor, and nothing else."
if preamble.count(ROLL) != 1:
    die("CURRENT.md: preamble sentence not found exactly once")
preamble = preamble.replace(
    ROLL,
    f"**S107 ({len(moved_b)} B, sha256 `{moved_sha[:8]}…`) moved at the S109 close**, asserted byte-identical on both sides. " + ROLL)
cur_new = pay("current_s109.md")
if "@@" in cur_new:
    die("current_s109.md still holds a placeholder")
cur.text = preamble + cur_new + s108
cur.notes.append("S109 block written; S108 demoted to Previous (its LANES table replaced by the S109 one, which sits above it); S107 moved to CURRENT_history.md")

# ---------------------------------------------------------------- 6. session_log
sl = open_doc("docs/session_notes/session_log.md")
slh = open_doc("docs/registers/session_log_history.md")
sl.absent("Session 109 —")
parts = sl.text.split("\n\n")
header, entries = parts[0], [p for p in parts[1:] if p.strip()]
if not header.startswith("**History.**"):
    die("session_log.md: unexpected header")
if len(entries) != 10:
    die(f"session_log.md: expected 10 entries, found {len(entries)}")
if not all(e[:4] == "2026" for e in entries):
    die("session_log.md: an entry does not start with a date")
oldest = entries[-1].rstrip("\n")
new_entry = pay("session_log_entry.md").strip("\n")
if "\n" in new_entry:
    die("session_log_entry.md is not one line")
kept = [new_entry] + [e.rstrip("\n") for e in entries[:-1]]
sl.text = header + "\n\n" + "\n\n".join(kept) + "\n"
sl.notes.append("S109 entry added at the top; oldest entry rolled out (10 kept)")
if not slh.text.endswith("\n"):
    die("session_log_history.md: does not end with a newline")
slh.text = slh.text.rstrip("\n") + "\n\n" + oldest + "\n\n"
slh.notes.append(f"oldest entry appended verbatim (starts {oldest[:24]!r})")

# ---------------------------------------------------------------- 7. merdian_reference.json
rj = open_doc("docs/registers/merdian_reference.json")
rj.absent('"_s109_addendum"')
try:
    before = json.loads(rj.text)
except Exception as e:  # noqa: BLE001
    die(f"merdian_reference.json does not parse before the edit: {e}")
add = json.loads(pay("addendum.json"))
block = json.dumps(add, indent=2, ensure_ascii=False)
block = "\n".join(("  " + ln) if k else ln for k, ln in enumerate(block.split("\n")))
if not rj.text.endswith("\n  }\n}\n"):
    die("merdian_reference.json: unexpected tail")
rj.text = rj.text[: -len("\n}\n")] + ',\n  "_s109_addendum": ' + block + "\n}\n"
rj.notes.append("_s109_addendum added")
for key, old, new in (("version", "v86", "v87"),
                      ("last_updated_session", "Session 108", "Session 109"),
                      ("last_updated_date", "2026-11-29", "2026-12-05")):
    if before.get(key) != old:
        die(f"merdian_reference.json: {key} is {before.get(key)!r}, expected {old!r}")
    a = f'"{key}": "{old}"'
    if rj.text.count(a) != 1:
        die(f'merdian_reference.json: {a} does not occur exactly once')
    rj.text = rj.text.replace(a, f'"{key}": "{new}"')
    rj.notes.append(f"{key} {old} -> {new}")
try:
    after = json.loads(rj.text)
except Exception as e:  # noqa: BLE001
    die(f"merdian_reference.json does not parse after the edit: {e}")
if after["_s109_addendum"] != add or after["version"] != "v87":
    die("merdian_reference.json: addendum or version did not land as written")
if set(after) - set(before) != {"_s109_addendum"}:
    die("merdian_reference.json: unexpected change in top-level keys")
for k in before:
    if k not in ("version", "last_updated_session", "last_updated_date") and before[k] != after[k]:
        die(f"merdian_reference.json: key {k} changed")

# ---------------------------------------------------------------- 7b. tracker
tr = open_doc("docs/registers/agentic_layer_roadmap_S90.md")
tr.absent("| v2.25 |")
tr.replace("**Status: v2.24 — LIVE TRACKER", "**Status: v2.25 — LIVE TRACKER", "status line v2.25")
tr.before("| v2.24 | 2026-11-29 | **S108 close", pay("tracker_row.md"), "changelog row v2.25")

# ---------------------------------------------------------------- 8. CLAUDE.md footer (no rule changed)
cm = open_doc("CLAUDE.md")
cmh = open_doc("docs/registers/CLAUDE_history.md")
cm.absent("*CLAUDE.md v1.82 ")
lines = cm.text.rstrip("\n").split("\n")
footer = lines[-1]
if not footer.startswith("*CLAUDE.md v1.81 — 2026-11-29") or not footer.endswith("*"):
    die("CLAUDE.md: the last line is not the v1.81 footer")
if cmh.text.count(footer):
    die("CLAUDE_history.md already holds the v1.81 footer")
cmh.text = cmh.text.rstrip("\n") + "\n\n" + footer + "\n"
cmh.notes.append("v1.81 footer appended verbatim")
lines[-1] = pay("claude_footer.md").strip("\n")
cm.text = "\n".join(lines) + "\n"
cm.notes.append("footer v1.81 -> v1.82 (no rule changed)")

# ---------------------------------------------------------------- report and write
print(("APPLY" if APPLY else "DRY RUN (nothing is written)") + f" — {len(docs)} files")
for d in docs:
    d.report()
print(f"CURRENT roll: S107 block {len(moved_b)} B sha256 {moved_sha}")
if APPLY:
    for d in docs:
        d.path.parent.mkdir(parents=True, exist_ok=True)
        d.path.write_bytes(d.out_bytes())
    print("WRITTEN. Next: git status --porcelain, then stage by explicit path.")
else:
    print("ALL ANCHORS OK. Re-run with --apply to write.")
