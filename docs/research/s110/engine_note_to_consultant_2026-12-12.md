<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/engine_note_to_consultant_2026-12-12.md -->
# Engine note to the consultant: premium contract freeze candidate, and the first results for SC-1 and SC-2

Written Sat 2026-12-12 07:28 IST (read from the clock) by the engine lane. The operator asked that you see this before he decides. Nothing here is frozen, built or deployed. All figures are from unreserved history, counts and shares only.

**Asked of you:** your view on the three decisions in section 2, and on the four points in section 4.

## 1. What was measured since your review of v0.2 / v0.3

**M2, structure-level coverage** (your four mechanical definitions; specification frozen 11 Dec 12:37 IST before any query existed). Three fixtures per expiry, fixed at the day's first cycle at or after 09:15: a call credit spread and a put credit spread (short leg nearest spot ± 1 %, long leg 2 steps out), and an iron fly (wings 4 steps out). Two expiries, two indices. NIFTY 24 Aug to 26 Nov, SENSEX 24 Aug to 30 Nov 2026; 63 and 65 days with a valid anchor. A mark is complete when every leg has a usable quote from one chain run (bid above 0; ask at or above bid; spread at most 0.20 or 5 % of mid). Session stop read from the dated rule (15:40 throughout this period).

| | Complete marks, share of formed |
|---|---|
| Front expiry, NIFTY | F1 99.5 %, F2 99.5 %, F3 99.4 % |
| Front expiry, SENSEX | F1 99.6 %, F2 99.4 %, F3 99.5 % |
| Front expiry, last 30 minutes before the stop | NIFTY 96.0 %, SENSEX 96.9 % (all shortfall is unusable quotes) |
| Front expiry, expiry day | NIFTY 97.7 %, SENSEX 99.1 % |
| Second expiry, NIFTY | 99.9 % (7 unusable of 7,623 marks) |
| Second expiry, SENSEX, 8 or more days to expiry | **90.7 %** (732 unusable of 7,854); 4 to 7 days: 99.0 % |

- No mark anywhere has a leg row missing. Every shortfall is a missing chain run or an unusable quote, and the two are counted apart.
- **SENSEX second expiry is getting worse:** unusable marks per fixture were 7 to 54 in the first window, 17 to 80 in October, 101 to 201 in November, with one run of 77 consecutive marks. The cause is not measured.
- **The second expiry is not in the chain table before late September** (formable on 6 of 27 days in the first window, both indices). So a two-expiry history starts in October.
- Days with every mark complete, front expiry: NIFTY 47 to 49 of 63, SENSEX 46 to 52 of 65.
- Limits: the first NIFTY window's figures were typed from the operator's pasted output, not read from a file. One October trading day has no chain run for either index; the date is not yet identified in M2 (see section 3, M7).

M1 (single legs) you have not seen either; its result file is `meridian_trade_m1_coverage_result_2026-12-11.md`. In short: NIFTY within 3 % of spot 96 to 100 %; SENSEX thins quickly with distance and with days to expiry.

## 2. The freeze candidate and the operator's three decisions

`meridian_trade_sc3_premium_contract_FREEZE_CANDIDATE_2026-12-12.md` is one self-contained text: v0.2 sections 5 and 6 as amended by v0.3 section 4 (operator-named anchors only; selection anchor and price anchor apart; `SUSPENDED_NO_QUOTE` instead of a hindsight Resolved; the wider-spread movement test; price evidence and execution status as two properties; per-leg record). Added from the measurements:
- a **coverage warning at selection** for low-coverage cells (a leg more than 3 % from spot on SENSEX or 5 % on NIFTY; any SENSEX second-expiry instrument; any later expiry, which is unmeasured). It never blocks;
- the **cohort table** now splits the quote cohort by expiry, dates the second expiry from October, and flags SENSEX second expiry.

Decisions pending:
1. Freeze it as SC-3 version 1 and premium data contract version 1.
2. SENSEX second expiry: allowed with the warning, flagged so that no pre-registered test rests on it (engine's proposal), or excluded from version 1.
3. Last 30 minutes and expiry day: no rule beyond abstention and the stated figures (engine's proposal).

## 3. First results for SC-1 and SC-2 (not yet a freeze candidate)

| Measure | Result | Still open |
|---|---|---|
| **M6 parity, first check.** The reconstruction (v0.3 section 2.2, written from the view's own text including its tie-break: larger gross, then nearer to spot, then lower strike) against `v_gex_pin_gross` on the latest SENSEX run (11 Dec, a free SENSEX day) | Leader strike, runner-up strike and both shares equal, exactly. Before the run, the query was rehearsed against the real view text on synthetic data, and two deliberate errors (a wrong tie-break, a wrong band) were each reported as unequal | One run of one index. The gate you set is every run of a full session per index. The live view shows only the latest run, so the gate needs a small per-cycle comparison log (flags only). That is a new database object; the operator has not been asked yet |
| **As-of read.** Write-time columns | Every source table has one: chain `created_at`, per-strike gamma `created_at`, per-cycle history `created_at`, spot `created_at`, futures `captured_at` / `loaded_at`, tape `as_of` | — |
| Write lag on one free day per index (write time minus the run's own time) | Per-strike gamma: median 12.9 s, max 23.9 s (NIFTY); median 22.3 s, max 30.3 s (SENSEX). Per-cycle history: median 47.9 s, max 58.2 s; median 59.1 s, max 64.0 s | The chain table's own lag was not measured (no index by symbol; left out to keep the read small) |
| Tape label `as_of` | Equal to the 5-minute grid point on every row (lag 0.0 on 150 rows per index) | **So `as_of` is the cycle's nominal time, not a write clock.** Whether a label was available before a same-cycle situation record cannot be shown from it. The tape lane's records give the slowest cycle as 49 s. Question goes to the tape lane |
| **M7.** Weekdays with no per-cycle history, 5 Oct to 10 Dec | 4 days: 20 Oct, 10 Nov, 24 Nov are calendar holidays. **21 Oct is marked open in the calendar and has no history.** | 21 Oct unexplained: a wrong calendar row or a lost day. Probably the same day as M2's no-chain day; not confirmed |
| **M5.** Wall encounters by tape label | **No result.** The first query matched the tape's chain run to the history table on the chain time and matched nothing (0 of 1,190 points). Corrected query written and rehearsed; not yet run | Sample is 4 free days per index, since labels exist only from 30 Nov |

**A fact the tape lane reported today that bears on SC-2:** the tape computes its own walls, the largest OI over every strike of the front expiry with no band. The Board's walls (`v_gex_strike_walls`) are the largest OI inside a sigma band, or inside the expiry-day window of ADR-034. The two can name different strikes on the same cycle. v0.3 section 3.2 already says a label is used only if its wall strike agrees with the record's wall; this means "no agreeing label" will be an ordinary case, not a rare one, and how often is not measured.

## 4. Points where the engine wants your view

1. **Parity gate.** Is a per-cycle flags-only log over one full session per index the right form, or would you accept parity by construction (the reconstruction is the view's text with the latest-run filter replaced) plus spot checks?
2. **Tape availability time.** With `as_of` on the grid, the engine's proposal is: treat a label as available at its grid point plus a stated delay taken from the tape lane's measured cycle times, and emit SC-2 one cycle later when the label is not yet there. Or ask the tape lane to add a true write time.
3. **Two walls.** Should Wall Encounter follow the Board's wall and report the tape label only when the tape's wall is the same strike (v0.3 as written), or should the tape's wall be a second, separately named entity?
4. **SENSEX second expiry.** Whether one more counts-only read (no bid, against spread too wide) should come before the freeze, or after.

## 5. State of the rest (for context; nothing asked)

- Rule cards: the two SENSEX row ranges were recalibrated today on measured counts (chain 900 to 1,150; per-strike gamma 110 to 270). No rule card exists for any view yet; the gross-pin card will be the first.
- Daily breadth: not a fault. Rows exist through 9 Dec; the publisher lags up to 3 trading days. v0.3's "stale since 4 Dec" is withdrawn.
- Tape: recorder build to 15:45 / 15:55 installed today; first full day Mon 14 Dec. Tape scoring run waits for February (operator's ruling, option C).
- NIFTY expiry-day wall window switches on Tue 15 Dec, SENSEX Thu 17 Dec (operator's ruling).
