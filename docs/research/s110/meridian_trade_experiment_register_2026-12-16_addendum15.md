# MERIDIAN TRADE — Experiment register, addendum 15 (16 Dec 2026)

**Written:** 16 Dec 2026, 06:28 IST (engine lane, S110). READ-1 stage 0, first run: NIFTY, explore window. **No outcome was read.**

## 1. Run record

| Field | Entry |
|---|---|
| Code | `5bb216e` (PR #57), `READ1-S0-v1`; box test `READ1 STAGE0 PASS (8/8 cells; mutants caught 16/16)` |
| Run | production box, started 16 Dec 2026 about 00:47 UTC, read-only, peak memory 29 MB; log `/tmp/read1_s0_nifty_explore.log`; file `runtime/x1_put_wall/READ1-S0-NIFTY-explore.jsonl` |
| Window | 24 Aug to 26 Nov 2026; 63 sessions, all used; none left out as contaminated |
| Observations | 252; 56 on 14 expiry days, reported apart; 196 counted, in 15 index-weeks (the first and last are partial) |
| Decision time | median 312 seconds after the grid time; 90th centile 348; longest 377. Outcomes in stage 1 must start after it |
| Cuts (retrospective) | R median among positive readings 0.236; 5-session realised volatility median 0.109 |

## 2. One row per hypothesis

Counts are observations; weeks are index-weeks. "Both" needs both states and at least four valid observations in the week.

| # | Reading | First / second state | UNKNOWN | MISSING | Weeks with first / second / both | Stage-1 comparison |
|---|---|---|---|---|---|---|
| H1 | V2 gamma sign | positive 132 / negative 25 | 39 | 0 | 15 / 9 / 9 | paired |
| H2 | V2 dominance R | upper 66 / lower 66 | 64 | 0 | 13 / 14 / 12 | paired (cut is retrospective) |
| H3 | gamma at a pullback | 0 / 0 | 0 | 0 | none | **not formed: fault F1** |
| H4 | put OI with put IV | for 41 / against 95 | 56 | 4 | 11 / 14 / 11 | paired |
| H5 | futures price with OI | for 8 / against 44 | 144 | 0 | 2 / 7 / 0 | across weeks only; "for" occurs in 2 weeks |
| H6 | basis | rising 88 / falling 80 | 16 | 12 | 13 / 12 / 11 | paired |
| H7 | put wall stable below spot | for 73 / against 8 | 27 | 88 | 8 / 4 / 4 | across weeks only |
| H8 | OI at the put wall | higher 70 / lower 1 | 37 | 88 | 8 / 1 / 1 | **one state only: not testable** |
| H9 | inside the corridor | inside 88 / outside 12 | 8 | 88 | 8 / 5 / 5 | across weeks only |
| H10 | IV against realised | above 160 / below 32 | 0 | 4 | 14 / 7 / 7 | paired (at the minimum of 7) |
| H11 | VIX against previous close | 0 / 0 | 194 | 2 | none | **not formed: fault F1** |
| H12 | gamma at 14:30 | positive 31 / negative 9 | 9 | 0 | 14 / 7 / 2 | across weeks only |
| — | 5-session return | up 88 / down 108 | 0 | 0 | 10 / 11 / 6 | across weeks only |
| — | against previous close | up 113 / down 83 | 0 | 0 | 15 / 12 / 12 | paired |
| — | realised volatility | low 96 / high 100 | 0 | 0 | 9 / 9 / 3 | across weeks only |

Gamma sign by grid time (positive / negative / unknown): 10:00 36 / 2 / 11; 11:30 34 / 4 / 11; 13:00 31 / 10 / 8; 14:30 31 / 9 / 9.

Walls exist from 5 Oct only, so H7, H8 and H9 are MISSING on 88 observations.

## 3. Faults and limits found

- **F1. No official VIX close was read.** `india_vix_daily` returned no row for the window (span NONE). The unit of movement, the pullback test (H3) and H11 all depend on it. Cause not yet known: the table may be empty for these dates, or the read-only role may not see it. A zero from a table is the reader until shown otherwise. To be read next; `india_vix_history` is the other candidate.
- **L1. H8 has one state.** OI at the wall strike was higher than a session earlier on 70 of 71 valid observations. It is the same lean seen in the PA-1b warning signs: open interest builds through a cycle. Set aside as untestable, not as failed. Not redefined.
- **L2. H5 is nearly one state.** Both of its states need futures OI to have risen, and on the front contract it rose on 13 of 49 sessions. Reported across weeks only. Not redefined.
- **L3. H12 cannot be paired as the rule is written.** It has one observation a day, so a week rarely holds four valid ones with both states. It stays an across-week comparison. This is a consequence of the engine's own four-observation rule meeting a once-a-day reading.
- **L4. Negative gamma is thin inside weeks.** H1 passes the pairing rule (9 weeks), but on 25 negative observations in all, mostly from 13:00 on. Stage 1 must show the count beside every figure.
- **L5. Two of the three benchmarks vary mostly between weeks**, not inside them (5-session return: 6 paired weeks; realised volatility: 3). "Holds inside each state of the benchmark" will rest on few weeks for those two.

## 4. Seen in the counts, not a finding

Implied volatility stood above 5-session realised volatility at 160 of 192 observations. This is a count of states; no outcome was read.

## 5. Next

1. Read where the VIX closes are (F1), fix the source, rerun NIFTY explore. No reading's definition changes.
2. NIFTY held-back window.
3. The table above, corrected for F1, is the list stage 1 will run.
