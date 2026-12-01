#!/usr/bin/env python3
# pk: lane=engine; git=meridian-engine:scripts/patch_s109_expiry_lane.py
"""S109 (engine lane), Tue 2026-12-01: register the expiry-day lane (PK Protocol P9 step 2).

Inserts one table row after one anchor line, five times, in three files:
  docs/registers/STREAMS.md                    section 1, section 2, section 3 (X14)
  docs/operational/MERDIAN_PK_Protocol_v1.md   P2.1
  docs/session_notes/CURRENT.md                LANES table (Doc Protocol v5.1 Rule 7)

Dry run by default; --apply writes. Refuses (exit 1, nothing written) if any anchor does not
start exactly one line of its file, or if any new row is already present. Keeps each file's
line endings (CRLF or LF) and its trailing newline. Run from the repo root or anywhere: paths
are resolved from this script's parent directory's parent (the repo root).
"""
import hashlib
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

ROW_S1 = ("| **Expiry day** | MR-EXP / **EXP1** in session | opened 2026-12-01; code read done (E0); drafting "
          "pre-registrations; no outcome read until the first is approved | `claude/expiry/` | `meridian-engine` "
          "`docs/research/expiry/` on `main` | `TD-EXP<n>-NEW-k` | — |")

ROW_S2 = ("| Expiry | reads `hist_option_bars_1m`, `hist_option_greeks_1m`, `hist_spot_bars_1m`, "
          "`hist_gamma_metrics`, `gamma_metrics`, `historical_option_chain_snapshots`, `option_chain_snapshots`, "
          "`gex_strike_snapshots`, `gex_strike_v2`, `gex_run_v2`, and the views `v_gex_repriced_flip`, "
          "`v_gex_greeks_l2_*`, `v_dex_repriced_zero`, `v_delta_drift_flow_vs_book`, `v_iv_surface`, "
          "`v_iv_term_structure`, `v_gex_pin_maxpain`, `v_gex_max_pain`, `v_gex_strike_walls`, `v_gex_strike_rank`. "
          "May later need `fyers_chain_bars_3m`, which `merdian_ro` cannot read: no grant is asked now; the "
          "operator decides when its pre-registration names the table | `merdian_ro` | Local for the history "
          "solve; no box tree yet | reads `backfill_hist_greeks.py`, `backfill_gamma_metrics.py`, "
          "`backfill_gamma_metrics_to_main.py`, `fill_gamma_concentration.py`, `diag_1125.py`, "
          "`merdian_compute/gamma_v2.py`, `.claude/rules/sql-views.md`; changes none |")

ROW_X14 = ("| X14 | Expiry → Engine | Step 12 builds the `v_gex2_*` views as one family and is **not held** for "
           "this lane (operator, 2026-12-01). By ADR-033 D4 it creates seven new views (`v_gex2_strike_rank`, "
           "`_strike_pin_zone`, `_strike_accel_zone`, `_concentration`, `_abs_exposure`, `_strike_terrain`, "
           "`_net_gamma_river`, with `_1pct` forms) and changes no existing view. Of the lane's ten objects it "
           "touches **one**: `v_gex_strike_rank`, as the like-for-like template of `v_gex2_strike_rank` (the V1 "
           "view itself is not changed, ADR-033 D7). None of `v_gex_repriced_flip` (V2 has no flip, R6), "
           "`v_gex_greeks_l2_net/_strike/_leg`, `v_dex_repriced_zero`, `v_delta_drift_flow_vs_book`, "
           "`v_iv_surface`, `v_gex_pin_maxpain`, `v_gex_max_pain`, `v_gex_strike_walls`. **Until the lane's H1 "
           "packet, the engine adds no new expiry-day skip that cites S62 as its reason.** Shared question: runs "
           "on expiry day after 15:30 (TD-S108-NEW-4; the lane's Q5). Not yet read: whether the other six V1 "
           "templates carry an expiry-day branch. | Expiry: rule on `v_gex_strike_rank` first, then H1. Engine: "
           "show step 12's expiry-day treatment to the lane before build | **open** |")

ROW_P21 = "| Expiry day | `claude/expiry/` | `meridian-engine` : `docs/research/expiry/` | `main` |"

ROW_CUR = ("| Expiry day | MR-EXP / **EXP1** in session (opened 2026-12-01) | none yet; mandate "
           "`claude/expiry/expiry_lane_mandate_2026-12-01.md` |")

# A row whose first cell already exists in the file means the lane is (partly) registered:
# refuse rather than add a second row, whatever its text.
MARKERS = {ROW_S1: "| **Expiry day** |", ROW_S2: "| Expiry |", ROW_X14: "| X14 |",
           ROW_P21: "| Expiry day |", ROW_CUR: "| Expiry day |"}

EDITS = [
    ("docs/registers/STREAMS.md", "| Parity (reference) | none | build closed", ROW_S1),
    ("docs/registers/STREAMS.md", "| PIN | `v_gex_strike_rank`", ROW_S2),
    ("docs/registers/STREAMS.md", "| X13 | FOI → Engine |", ROW_X14),
    ("docs/operational/MERDIAN_PK_Protocol_v1.md", "| Parity (reference) | `claude/parity_eval/`", ROW_P21),
    ("docs/session_notes/CURRENT.md", "| Parity (reference) | none — build closed", ROW_CUR),
]


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def main() -> int:
    apply = "--apply" in sys.argv[1:]
    files = {}
    for rel, _, _ in EDITS:
        if rel not in files:
            p = ROOT / rel
            if not p.is_file():
                print(f"FAIL {rel}: file not found under {ROOT}")
                return 1
            raw = p.read_bytes()
            files[rel] = {"raw": raw, "eol": "\r\n" if b"\r\n" in raw else "\n",
                          "text": raw.decode("utf-8")}
    for rel, f in files.items():
        f["lines"] = f["text"].split(f["eol"])
    ok = True
    for rel, anchor, row in EDITS:
        lines = files[rel]["lines"]
        hits = [i for i, ln in enumerate(lines) if ln.startswith(anchor)]
        if len(hits) != 1:
            print(f"FAIL {rel}: anchor {anchor!r} starts {len(hits)} lines (need 1)")
            ok = False
            continue
        if any(ln.startswith(MARKERS[row]) for ln in lines):
            print(f"FAIL {rel}: a row starting {MARKERS[row]!r} is already present")
            ok = False
            continue
        lines.insert(hits[0] + 1, row)
        print(f"OK   {rel}: row inserted after line {hits[0] + 1} ({anchor!r})")
    if not ok:
        print("REFUSED: nothing written")
        return 1
    for rel, f in files.items():
        new = f["eol"].join(f["lines"]).encode("utf-8")
        eol_name = "CRLF" if f["eol"] == "\r\n" else "LF"
        print(f"{rel}: {eol_name}; bytes {len(f['raw'])} -> {len(new)}; "
              f"sha256 {sha(f['raw'])[:12]} -> {sha(new)[:12]}")
        if apply:
            (ROOT / rel).write_bytes(new)
    print("APPLIED" if apply else "DRY RUN (nothing written; add --apply)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
