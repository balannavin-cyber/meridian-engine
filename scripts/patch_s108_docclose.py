#!/usr/bin/env python3
"""S108 engine doc-close: register edits (Doc Protocol v5.1 Rule 3, doc-close skill order).

Run from the repository root, in a worktree on branch engine/s108-close cut from origin/main.

    python scripts/patch_s108_docclose.py            # dry run: checks every anchor, writes nothing
    python scripts/patch_s108_docclose.py --apply    # writes

Every edit asserts its anchor occurs exactly once. Files are read and written as bytes; the end-of-line
style and the absence of a BOM are preserved. Nothing is written unless every edit of every file passed.
The payload texts are in scripts/s108_docclose_payload/.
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
PAY = Path(__file__).resolve().parent / "s108_docclose_payload"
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


# ---------------------------------------------------------------- 1. ADR-033 and the Decision Index
adr = open_doc("docs/decisions/ADR-033-gamma-v2-versioned-isolation.md")
adr.absent("## 10. State at the S108 close")
adr.replace(
    "| Status | **PROPOSED; carried out in part on the operator's step-by-step approvals — see section 9** (S107, Wed 2026-11-25; section 9 added Thu 2026-11-26).",
    "| Status | **ACCEPTED by the operator Sun 2026-11-29 14:03 IST (ruling S108-G), with the scope stated in section 10.** Before that: PROPOSED; carried out in part on the operator's step-by-step approvals — see section 9 (S107, Wed 2026-11-25; section 9 added Thu 2026-11-26).",
    "status line: ACCEPTED with scope, points to section 10")
adr.append(pay("adr033_s10.md"), "section 10 appended")

di = open_doc("docs/decisions/MERDIAN_Decision_Index.md")
di.absent("*Session 108 (2026-11-26")
swap_row(di, "| ADR-033 | Gamma V2 alongside V1 — versioned isolation (`gamma_v2.py`", "di_row.md",
         "status-table row ADR-033 annotated ACCEPTED (text before the annotation unchanged)")
di.before("*MERIDIAN Decision Index — established Session 23, 2026-05-09.", pay("di_session.md"), "Session 108 paragraph")
di.replace(
    "Last maintenance: **Session 107, 2026-11-26 —",
    "Last maintenance: **Session 108, 2026-11-29 — ADRs_NEW=0 · ADRs_AMENDED=0 · ADR-033 status PROPOSED → ACCEPTED (status-table row annotated) · next-free marker unchanged `ADR-034+`.** Before that: **Session 107, 2026-11-26 —",
    "footer: last maintenance")

# ---------------------------------------------------------------- 2. tech_debt.md
td = open_doc("docs/registers/tech_debt.md")
td.absent("### TD-S108-NEW-1 ")
td.before("### S107 status changes to existing entries (doc-close run for Session 107;",
          pay("td_new.md") + pay("td_status.md"), "7 open entries and the S108 status paragraph")

# ---------------------------------------------------------------- 3. Assumption Register
ar = open_doc("docs/registers/MERDIAN_Assumption_Register.md")
ar.absent("## D.63 ")
ar.append(pay("ar_d63.md"), "section D.63 (11 rows) appended")

# ---------------------------------------------------------------- 4. Enhancement Register
enh = open_doc("docs/registers/MERDIAN_Enhancement_Register.md")
enh.absent("**ENH-150, update at the S108 close")
swap_row(enh, "| ENH-150 | Gamma V2 beside V1 (ADR-033)", "enh_row.md", "index row ENH-150: state")
enh.before("*Part 13 (Sessions 98–103; written at the S103 close, 2026-11-01)", pay("enh_update.md"),
           "ENH-150 dated update table after its block")
enh.append(pay("enh_part16.md"), "Part 16 footer")

# ---------------------------------------------------------------- 4b. System Map, Topology, Data Inventory, STREAMS, intake, PK Protocol
sm = open_doc("docs/registers/MERDIAN_System_Map.md")
sm.absent("## §S108 ")
sm.append(pay("system_map_s108.md"), "section S108 appended")
tp = open_doc("docs/registers/MERDIAN_Deployment_Topology.md")
tp.absent("## §S108 ")
tp.append(pay("topology_s108.md"), "section S108 appended")
dinv = open_doc("docs/registers/MERDIAN_Data_Inventory.md")
dinv.absent("## 14. Hand-added at the S108 doc-close")
dinv.append(pay("data_inventory_14.md"), "section 14 appended")

st = open_doc("docs/registers/STREAMS.md")
st.absent("| X13 |")
swap_row(st, "| **Engine (hub)** |", "streams/lane_engine.md", "lane row: engine")
swap_row(st, "| **Futures OI** |", "streams/lane_foi.md", "lane row: futures OI")
swap_row(st, "| **Board pin** |", "streams/lane_pin.md", "lane row: Board pin")
swap_row(st, "| FOI | `fyers_futures_bars_1m`", "streams/obj_foi.md", "objects row: FOI")
swap_row(st, "| X2 | PIN ↔ FOI |", "streams/x2.md", "X2: study done, no verdict")
swap_row(st, "| X9 | OFL, FOI, PIN ↔ Engine |", "streams/x9.md", "X9: market-hours rule (S108-J)")
swap_row(st, "| X11 | Engine ↔ PIN |", "streams/x11.md", "X11 updated")
swap_row(st, "| X12 | OFL, PIN, Engine |", "streams/x12_x13.md", "X12 updated; X13 added")
st.replace("**Status: v0.3 (rows updated at the S107 engine close, 2026-11-26); v0.2 ruled",
           "**Status: v0.4 (rows updated at the S108 engine close, 2026-11-29; v0.3 at the S107 close, 2026-11-26); v0.2 ruled",
           "status line v0.4")

i4 = open_doc("docs/registers/intake/I004.md", must_exist=False)
if not i4.new:
    die("docs/registers/intake/I004.md already exists")
i4.text = pay("I004.md")
i4.notes.append("new file")

pk = open_doc("docs/operational/MERDIAN_PK_Protocol_v1.md")
pk.absent("ruling S108-J")
pk.replace("- Production-box rules still apply: no box analysis 08:30–15:40 IST Mon–Fri. `git ls-files` and `git fetch` count as light checks, but confirm the box time first.\n",
           pay("pk_p8.md"), "P8 last bullet: market-hours rule as ruled S108-J")

# ---------------------------------------------------------------- 5. CURRENT roll
cur = open_doc("docs/session_notes/CURRENT.md")
curh = open_doc("docs/registers/CURRENT_history.md")
cur.absent("**S108 — Thursday 2026-11-26")
PREV = "## Previous session S106\n"
cur._one(PREV)
cut = cur.text.index(PREV)
moved = cur.text[cut:]
if not moved.endswith("\n"):
    die("CURRENT.md: the S106 block does not end with a newline")
moved_b = moved.encode("utf-8")
moved_sha = hashlib.sha256(moved_b).hexdigest()
curh.append(
    "\n<!-- moved verbatim from CURRENT.md at the S108 doc-close (2026-11-29): the S106 block "
    f"({len(moved_b)} B, sha256 {moved_sha}) -->\n\n" + moved,
    f"S106 block appended verbatim ({len(moved_b)} B, sha256 {moved_sha[:12]}…)")
if not curh.text.endswith(moved):
    die("CURRENT_history.md: appended block is not byte-identical to what left CURRENT.md")
head = cur.text[:cut]
LAST = "## Last session\n"
if head.count(LAST) != 1:
    die("CURRENT.md: '## Last session' not found exactly once in the kept part")
i = head.index(LAST)
s107 = head[i:].replace(LAST, "## Previous session S107\n", 1)
note_s107 = ("> *The `NEXT SESSION PICKS UP` list inside this block is as written at the S107 close and is superseded "
             "by the S108 list above. Its item 3 is done (step 9 ran 2026-11-26; the eight-check gate was shown; the hook "
             "is deployed with its flag off) and the first of item 7's decisions is made (ADR-033 ACCEPTED 2026-11-29); "
             "the box-memory decision of item 7 is made too (resized 2026-11-28). Items 1, 2, 4, 5, 6 and 8 and the rest of "
             "item 7 are carried in the S108 list, items 5 and 8. This close's merge was `84fbe14` (PR #7).*\n\n")
s107 = s107.replace("## Previous session S107\n\n", "## Previous session S107\n\n" + note_s107, 1)
if note_s107 not in s107:
    die("CURRENT.md: could not place the S107 note")
LANES = "## LANES (Doc Protocol v5.1 Rule 7"
if s107.count(LANES) != 1:
    die("CURRENT.md: the S107 part does not hold exactly one LANES section")
old_lanes = s107[s107.index(LANES):]
if old_lanes.count("\n## ") != 0:
    die("CURRENT.md: the old LANES section is not the last section of the S107 part")
s107 = s107[: s107.index(LANES)]
preamble = head[:i]
ROLL = "This file carries the current session and one predecessor, and nothing else."
if preamble.count(ROLL) != 1:
    die("CURRENT.md: preamble sentence not found exactly once")
preamble = preamble.replace(
    ROLL,
    f"**S106 ({len(moved_b)} B, sha256 `{moved_sha[:8]}…`) moved at the S108 close**, asserted byte-identical on both sides. " + ROLL)
cur_new = pay("current_s108.md")
if "@@" in cur_new:
    die("current_s108.md still holds a placeholder")
cur.text = preamble + cur_new + s107
cur.notes.append("S108 block written; S107 demoted to Previous (its LANES table replaced by the S108 one, which sits above it); S106 moved to CURRENT_history.md")

# ---------------------------------------------------------------- 6. session_log
sl = open_doc("docs/session_notes/session_log.md")
slh = open_doc("docs/registers/session_log_history.md")
sl.absent("Session 108 —")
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
sl.notes.append("S108 entry added at the top; oldest entry rolled out (10 kept)")
if not slh.text.endswith("\n"):
    die("session_log_history.md: does not end with a newline")
slh.text = slh.text.rstrip("\n") + "\n\n" + oldest + "\n\n"
slh.notes.append(f"oldest entry appended verbatim (starts {oldest[:24]!r})")

# ---------------------------------------------------------------- 7. merdian_reference.json
rj = open_doc("docs/registers/merdian_reference.json")
rj.absent('"_s108_addendum"')
try:
    before = json.loads(rj.text)
except Exception as e:  # noqa: BLE001
    die(f"merdian_reference.json does not parse before the edit: {e}")
add = json.loads(pay("addendum.json"))
block = json.dumps(add, indent=2, ensure_ascii=False)
block = "\n".join(("  " + ln) if k else ln for k, ln in enumerate(block.split("\n")))
if not rj.text.endswith("\n  }\n}\n"):
    die("merdian_reference.json: unexpected tail")
rj.text = rj.text[: -len("\n}\n")] + ',\n  "_s108_addendum": ' + block + "\n}\n"
rj.notes.append("_s108_addendum added")
for key, old, new in (("version", "v85", "v86"),
                      ("last_updated_session", "Session 107", "Session 108"),
                      ("last_updated_date", "2026-11-26", "2026-11-29")):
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
if after["_s108_addendum"] != add or after["version"] != "v86":
    die("merdian_reference.json: addendum or version did not land as written")
if set(after) - set(before) != {"_s108_addendum"}:
    die("merdian_reference.json: unexpected change in top-level keys")
for k in before:
    if k not in ("version", "last_updated_session", "last_updated_date") and before[k] != after[k]:
        die(f"merdian_reference.json: key {k} changed")

# ---------------------------------------------------------------- 7b. tracker
tr = open_doc("docs/registers/agentic_layer_roadmap_S90.md")
tr.absent("| v2.24 |")
tr.replace("**Status: v2.23 — LIVE TRACKER", "**Status: v2.24 — LIVE TRACKER", "status line v2.24")
tr.before("| v2.23 | 2026-11-26 | **S107 close", pay("tracker_row.md"), "changelog row v2.24")

# ---------------------------------------------------------------- 8. CLAUDE.md: rule 23 annotation and footer
cm = open_doc("CLAUDE.md")
cmh = open_doc("docs/registers/CLAUDE_history.md")
cm.absent("*CLAUDE.md v1.81 ")
cm.after("**The hours bind trading days only; the `ulimit -v` clause always applies** (ruling **S95-A**, `docs/research/s92_parity/rulings_s95.md`).",
         pay("rule23_add.md").rstrip("\n"), "rule 23 annotated (ruling S108-J)")
lines = cm.text.rstrip("\n").split("\n")
footer = lines[-1]
if not footer.startswith("*CLAUDE.md v1.80 — 2026-11-26") or not footer.endswith("*"):
    die("CLAUDE.md: the last line is not the v1.80 footer")
if cmh.text.count(footer):
    die("CLAUDE_history.md already holds the v1.80 footer")
cmh.text = cmh.text.rstrip("\n") + "\n\n" + footer + "\n"
cmh.notes.append("v1.80 footer appended verbatim")
lines[-1] = pay("claude_footer.md").strip("\n")
cm.text = "\n".join(lines) + "\n"
cm.notes.append("footer v1.80 -> v1.81 (rule 23 annotated)")

# ---------------------------------------------------------------- report and write
print(("APPLY" if APPLY else "DRY RUN (nothing is written)") + f" — {len(docs)} files")
for d in docs:
    d.report()
print(f"CURRENT roll: S106 block {len(moved_b)} B sha256 {moved_sha}")
if APPLY:
    for d in docs:
        d.path.parent.mkdir(parents=True, exist_ok=True)
        d.path.write_bytes(d.out_bytes())
    print("WRITTEN. Next: git status --porcelain, then stage by explicit path.")
else:
    print("ALL ANCHORS OK. Re-run with --apply to write.")
