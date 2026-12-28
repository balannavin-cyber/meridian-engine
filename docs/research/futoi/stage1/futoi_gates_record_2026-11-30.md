<!-- pk: lane=futoi; git=meridian-engine:docs/research/futoi/stage1/futoi_gates_record_2026-11-30.md -->
# FOI3: Stage 1 gate record (updated Wed 2 Dec 2026, 16:53 IST, day 3 closed)

Branch `foi/live-ingest`.

## Current state

- **Installed:** **`7b17c79e383b3c6f4667852b0425bd0225867910`** in `~/futoi-1m-code` (`.code_sha`).
- **Gates on 7b17c79:**
  - **G3** `ANCHORS 169 / 38 / 0 bad`.
  - **G4** `FUTOI MUTANTS PASS (168/168 caught x1, 1 skipped (DISTINCT-LTP-FROM-TALLY), 38/38 controls x1)`.
  - **G7** `FUTOI MUTANTS PASS (168/168 caught x5, 1 skipped (DISTINCT-LTP-FROM-TALLY), 38/38 controls x5)`,
    EXIT 0, 11:19 wall (clean single run, 1 Dec ~05:50–06:04).
  - **G9** `OFFLINE PASS`, EXIT 0, 20:51 wall (30 Nov, after hours).
- **Unit and timer** are installed with the timer still **disabled**, so each day starts by hand. The
  kill switch is on. No latch.
- **G13/G14 (live days):** day 1 FAIL (correct, outage); **day 2 PASS; day 3 PASS**. Two consecutive
  clean days.

## Commit history

| sha | What |
|---|---|
| 2b56c54 | G1 accepted: 17 guards |
| b00e124 / f49895b / a3098ea / 988969e | G2 / G2b live wiring / G2c / G2d |
| 1a91342 | Engine-approved DDL; applied 29 Nov |
| 14c9247 | First G3–G7 pass: `162/162 x5` |
| 87ace84 | Template: CPUQuota `%%` → `%` |
| d181281 | Hotfix 1: URL-decode the DSN user and password |
| ce237d9 | Hotfix 2: `connect` is skip-tier (plan §9.2) |
| **7b17c79** | **G2e:** verdict written to the heartbeat; run-log rows for refusals before the ledger existed; `peak_rss_kb`; a full §9.2 tier-map guard; new mutants; SKIP-TIER-WIDENED re-targeted |

## Live days

| Day | Start | Contracts | Verdict | Rows | Peak RSS |
|---|---|---|---|---|---|
| Mon 30 Nov | 09:11:47, then a restart at 12:53:34 | 4 | **FAIL** `row_count_mismatch` (correct: the 11:02 outage) | 1064 | n/a |
| Tue 1 Dec | 09:08:14 | **6** (the Feb contracts were added by the 1 Dec scrip-master reload) | **PASS** | **2262 = 377 × 6** | 33600 KB |
| Wed 2 Dec | 09:05:10 | 6 | **PASS** | **2262 = 377 × 6** | 33508 KB |

### Day 1 (30 Nov): two defects found and fixed

- **09:06:** exit 2, `scripmaster_read_failed`. The percent-encoded RO password wasn't decoded.
  Fixed by hotfix 1.
- **11:02:** exit 4. One connect failure was treated as stop-tier. Fixed by hotfix 2. Down about
  1 h 45 min unseen (Q-EN-7).

### Day 2 (1 Dec)

- Token check at 08:31: HTTP 200. Start at 09:08:14. 10:44 health check: 90 / 540 / 0, HEALTHY.
- **Table:** 6 contracts × 377.

  | Symbol | Rank | Expiry | Lot |
  |---|---|---|---|
  | NIFTY | 1 | 2026-12-29 | 65 |
  | NIFTY | 2 | 2027-01-25 | 65 |
  | NIFTY | 3 | 2027-02-23 | 65 |
  | SENSEX | 1 | 2026-12-31 | 20 |
  | SENSEX | 2 | 2027-01-28 | 25 |
  | SENSEX | 3 | 2027-02-25 | 25 |

### Day 3 (2 Dec)

- **Pre-start check, 08:31:** `.env` 08:20 IST; no latch; code 7b17c79; service inactive; HTTP 200,
  valid until 03/12 08:20.
- **Start:** 09:05:10, PID 786454.
- **09:39 health check:** 24 / 144 / 0, HEALTHY.
- **Close:** `verdict pass 2262`, peak 33508 KB.

## G6a: the live memory figures now exist (an operator decision is pending)

- **Observed live peaks:** 33600 KB and 33508 KB, so max **P = 32.8 MB**, with 6 contracts.
- **The plan's formula:** `--rss-cap-mb` = ceil(1.5 × 32.8) = **50**; MemoryMax = max(2P, 256) = **256M**.
- **Current values:** 150 MB and 256M. They are safe and have not been binding on any day.
- **Choice for the operator:** keep 150, or set 50 per the formula. Either way, the template and the
  installed unit need the same edit, plus `systemctl daemon-reload` and an anchor check (no mutant
  touches `--rss-cap-mb`'s value).

## Open items carried

- **Row 12**, DISTINCT-LTP-FROM-TALLY: deferred (OPEN, GUARD-WEAK).
- **C-class:** GATE-FAILS-CLOSED and COUNT-ONLY-COMPARE.
- **TD-FOI3-NEW-1:** filled on 1 Dec by the scheduled loader. The next reload is 15 Dec. The loader
  writes no ExecutionLog, so a failed reload would show only as a drop in C.
- **Engine items:**
  - Q-EN-2;
  - **Q-EN-7**, no monitor: cost about 1 h 45 min on day 1;
  - the calendar gate fails open on any error;
  - `service_role` holds full write on the table;
  - the Stockholm → Sydney pooler path is a likely source of connect blips;
  - STREAMS X13 should read "applied; live from 30 Nov; clean days 1 Dec and 2 Dec".
- **Timer:** still disabled. Automating the 09:10 start is now reasonable to consider, after two clean
  days with manual starts. It is the operator's decision.
- **Lane close:** still to do.
  - Commit the `stage0/` artefacts and `g7_mutants_x5.log`.
  - Write the `MR_FOI3_close_inputs.md` engine intake.
  - Write the `MR_FOI4_session_prompt.md` PK block.
  - Prune the executed `cc_prompt_*` files.

## Ruling, 30 Nov 2026 (operator)

The cut-off for CPU-heavy box work was extended from 08:30 to 08:45 IST, for that day only. It was
not used.

## Retirement of `futoi-unchanged` (28 Dec 2026)

**Ruling.** The engine, 28 Dec 2026, on PR #170: retire it from the guards the suite runs. One edit to the G1-frozen `tests/test_futoi_1m.py` is allowed for this purpose only: the guard's line in `GUARDS` is replaced by a one-line comment giving the reason and the date. No hash pins `tests/test_futoi_1m.py`; none was found in the repo, so none is updated.

**What it guarded.** Plan §12 (`futoi_stage1_writer_plan.md`, the `futoi-unchanged` row): while the writer was built on its own branch, every file tracked at `b24ff39`, except the new files and `tests/run_offline.sh`, had to stay byte-identical, compared by sha256. It proved that the FOI writer branch moved no existing engine file. Inventory: `g1_guard_inventory.md`, `futoi-unchanged (2)`.

**Its red-first evidence, kept.** It was green from the first run, so its red-first was a scratch-copy edit:
- `redcheck_unchanged()` makes a one-byte edit in a `git archive` copy of `b24ff39`, and the guard must catch it;
- selftest case 9, `DIGEST-NOT-COMPARED`, shows a weakened existence-only check misses that same edit while the real `g_unchanged` catches it;
- `g1_red_first.log`.

Both functions stay in the file and still run after the guard list. They print `REDCHECK …` and the selftest line, and they read only the scratch copy, not the working tree. `g_unchanged` itself also stays, unused by the guard list.

**Why it was retired.** Its job ended when the writer branch merged to `main` (#35, #36). On shared `main` it fails because other lanes edit their own files: 28 files differed on 25 Dec, 30 on 28 Dec. Each merge by any lane adds to the count. A check that fails for a reason other than the one it names is not a check (CLAUDE.md rule 0). A guard that fails on every run also keeps the suite at 16/17, which hides the next real failure. Moving the base forward would pass only until the next merge.

**After.** `tests/test_futoi_1m.py` runs 16 guards and reads `FUTOI GUARDS PASS (16/16)`. `futoi-monitor-gap` stays. The file's docstring still says "17 guards"; it was left alone, because the ruling allows only the one edit.
