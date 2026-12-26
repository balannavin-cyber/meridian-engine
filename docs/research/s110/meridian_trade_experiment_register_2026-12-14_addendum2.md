# MERIDIAN TRADE — experiment register, addendum 2 (freeze of Strategy Architecture v1.4; registration of PA-1)

**Written:** Mon 14 Dec 2026, 07:23 IST (engine lane, S110). Follows `meridian_trade_experiment_register_2026-12-13_v2.md` and `..._addendum1.md`. Results of addendum 1's entries: `meridian_trade_X4_X3_R3_DIAG1_result_2026-12-13.md`.

## 1. Rulings (operator, 14 Dec 2026)

| Time (IST) | Ruling | Words |
|---|---|---|
| 00:27 | Strike delta from 0.30 onwards | "I would like us to think of strike delta at 0.3 onwards" |
| 00:39 | Strikes are selected on our own delta | "Our ow calculation" |
| 00:39 | Return on the December margin is shown with a note | "Show it with a note" |
| 00:43–00:44 | Every MERIDIAN parameter is read against the others (the read sheet) | "why cant this be read against other parameteers on Meridian"; "go ahead" |
| 07:18 | Near-zero gamma cut of 0.05 accepted | "Accept, unlessyou have a strong reason to tune it" |
| 07:18 | **Strategy Architecture v1.4 with amendment A1 is FROZEN** | "Freeze" |

The engine has no reason to tune 0.05. It is not to be moved after results exist.

**Frozen text:** `meridian_trade_strategy_architecture_v1.4_FOR_FREEZE_2026-12-14.md` (document id `434084e9-910c-4f58-be44-ce1383cefb6b`) read with `meridian_trade_strategy_architecture_v1.4_AMENDMENT_A1_2026-12-14.md` (document id `dd386273-be1b-4cf8-9d77-996b30684f58`). Consultant reviews of v1, v1.2, v1.3 and v1.4 are taken in. Drafts v1 to v1.3 are superseded.

## 2. PA-1: premium adequacy (registered before its first run)

| Field | Entry |
|---|---|
| Id | PA-1 |
| Question | How is credit ÷ maximum loss of a put credit spread distributed by sessions remaining after the entry session (4, 3, 2, 1) and by strike method? |
| Purpose | The operator sets the minimum-credit floor from it, before any P&L experiment (E1 to E4) runs |
| Outcomes read | **None.** One run per entry point is read (the first grid point with a run from 10:00 to 10:30). No query reads a row stamped after 10:35 of an entry session. No position is opened or followed |
| Code | `run_pa1_premium.py` version `PA1-v1`; `merdian_compute/situations/ladder.py`, model `BLACK76-FWD-UNDISC-1`; patch `s110_pa1.patch`, sha256 `75fbb67ab8e632e27af61354f4dd1742c4dfa470c1acbb52a4e93bf4d5141afd` |
| Tests | `tests/test_pa1_premium.py`: 16 cells, 15 mutants; pass on the engine's machine (Python 3.13 and 3.11; syntax checked for 3.10) |
| Sample | Weekly cycles from `run_x4_x3.cycles_of` (from 24 Aug 2026; unreserved, complete, closed and frozen days removed): 13 per index expected, so up to 52 entry points per index |
| Methods | DIST-0.5, DIST-1.0, DIST-1.5 (short at or below spot less the distance); DELTA-0.30, -0.35, -0.40 (absolute own put delta, strike below spot nearest the target); WALL (first listed strike below the stored put wall, known by the run, only if spot is above it). Long leg nearest 1 % of spot below the short |
| Prices | Credit = short bid − long ask. Maximum loss = width − credit. Usable-quote rule UQ-1 on both legs |
| Output | Per sessions-left and method: entries priced; minimum, quartiles, median, maximum of the ratio; counts in bins fixed here: below 5 %, 5–10, 10–15, 15–20, 20–30, 30 % and above; median own delta and median distance; counts of every non-priced state |
| Reserved days | None read. The cycle list ends before 27 Nov (NIFTY) and 1 Dec (SENSEX) |
| Box | Read-only through `bin/roq.sh`; under `ulimit -v 700000`; about 110 small queries per index |

**Stated before the run (expectations, not measurements):**
1. For the same distance, the ratio falls as sessions remaining fall.
2. With one session remaining, the median ratio of DIST-1.0 is below 5 %.
3. At every entry point the median ratio of DELTA-0.30 is above that of DIST-1.0.
4. WALL is priced on fewer entry points than the others (no stored wall before 5 Oct 2026).

Each is reported as met or not met.

## 3. What follows PA-1

The operator sets the minimum credit. Then E1, E2, E3 and E4 are registered and run in that order. E4's registration includes the counts-only provenance check for the reconstructed V2 history (amendment A1.3).
