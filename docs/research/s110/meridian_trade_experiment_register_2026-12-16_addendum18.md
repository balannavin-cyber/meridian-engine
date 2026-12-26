# MERIDIAN TRADE — Experiment register, addendum 18 (16 Dec 2026)

**Written:** 16 Dec 2026, 07:34 IST (engine lane, S110), before the first run of READ-1 stage 1. Operator's word for stage 1: "go", 07:30 IST (ruling S110-16-2).

## 1. Check 6.4 of the frozen text, completed: earlier uses of these windows

Read from the repository's research records (`docs/research/s92_priority`, `s94_priority`, `futoi`) and the roadmap.

| Earlier study | What it read | Effect on READ-1 |
|---|---|---|
| **P1** (S93, 9 Oct 2026; pre-registered) | NIFTY day highs and lows against gamma strikes, the pin and walls; 85 sessions from 25 May 2026. Result: levels do not beat the null | The wall readings H7 and H9 overlap it: **previously explored** |
| **P1c** (S94, 10 Oct 2026; pre-registered) | The same 85 NIFTY sessions from 25 May (56 calibration, 29 held out). Morning V1 net gamma and concentration against the day's range in volatility units. Verdict INCONCLUSIVE (held-out group of 6, under its minimum of 8). Its descriptive line: mean range 0.899 on positive-gamma days (56) against 0.775 on the others (29) | **The gamma hypothesis has been looked at on READ-1's held-back window, and on the explore window up to early October.** H1, H2 and H12 there are **previously explored**, not independent. The earlier descriptive figure leaned against the dampening hypothesis. Differences: V1 gamma there, V2 here; one morning reading and the day's range there, four readings a day and three horizons here |
| **Futures lane, Stage 1** (17 Nov 2026) | Futures price × OI classes against 30-minute continuation; design period Apr 2025 to Mar 2026; rule not met. **Its holdout, futures data from April 2026 on, is sealed and unread** | **H5 (futures price with OI) on Sep to Nov 2026 is the same class on the sealed months.** It is **not read** in stage 1. Opening it needs the operator's ruling and belongs to the futures lane's own pre-registration |
| **Futures lane, M1 and M2** (17–19 Nov 2026) | Change in basis against spot moves scaled by gamma; its April to August 2026 holdout is spent | H6 (basis) on the held-back window: **previously explored, related hypothesis** |
| Guard study; flip study; expiry lane | Arithmetic; flip against gamma sign; expiry days for its own questions | No outcome of READ-1 read |
| No record found | VIX change against the next return | H11 held-back: **independent as far as the records read** |

**Consequence, stated plainly.** Addendum 17 said a held-back confirmation was possible for H1, H2, H6 and H11. After this check only **H11** has an independent held-back window. For H1, H2 and H6 a held-back run is a **repeat on days already looked at with a related measure**; it can weaken a nomination and cannot confirm one. A confirmation for those waits for weeks after the Q1-R look.

## 2. What stage 1 runs (explore window, NIFTY)

Outcome marked * is primary. All outcomes start at the first spot point after the decision time and are in one-day implied moves, except H10's.

| Reading | States (first is the hypothesised-favourable) | Outcomes | Hypothesis |
|---|---|---|---|
| H1 | positive / negative | size to 10:00 next session *; size to close; size over 30 minutes; fall of 1.5 units or more | smaller after positive |
| H2 | upper / lower R | as H1 | smaller in the upper half |
| H4 | for / against | return to 10:00 next session *; return to close | higher after "for" |
| H6 | rising / falling | as H4 | higher after rising |
| H7 | for / against | deepest fall to 10:00 next session *; to close; fall of 1.5 units or more | smaller after "for" |
| H9 | inside / outside | size to 10:00 next session *; size to close | smaller inside |
| H10 | above / below | move to 14:30 on expiry day ÷ the chain-implied move to expiry at the decision time * | smaller when IV is above |
| H11 | lower / higher | return to 10:00 next session *; return to close; overnight gap (14:30 observation) | higher after lower; smaller gap |
| H12 | positive / negative, 14:30 only | overnight gap *; gap of 1 unit or more | smaller after positive |
| Benchmarks alone | 5-session return; against previous close; realised volatility | return and size to 10:00 next session | reported beside the readings |

Not run: **H3, H8** (one state in stage 0); **H5** (sealed, above).

**Rules, from the frozen text section 7:** paired within index-weeks holding both states and at least four valid observations; nominated when the count of weeks with the hypothesised sign reaches the binomial number (7 of 7 or 8; 8 of 9; 9 of 10 or 11; 10 of 12 or 13) **and** the pooled effect is positive inside every state of every benchmark; "adds nothing" when the count is within one of half; the across-week contrast is always shown and cannot nominate. Outcomes that end at the session close are shown by grid time.

## 3. Build readings made for stage 1 (fixed before the run)

1. The start price is the price at the first spot point after the decision time, not the base run's spot.
2. A price "at" a time is the last point at or before it and no older than 5 minutes. The session close is the last point at or before 15:30:00.
3. An observation on the last free day (26 Nov) has no next-session outcome; the spot read stops before the first reserved day.
4. H10's outcome needs the expiry day inside the free window; the last cycle (expiry 1 Dec) has none.
5. The reversal outcome is not built: its only reading, H3, was set aside.
6. A benchmark cell with no observation in one of the reading's states counts as "direction not shown", so the reading cannot be nominated on it.
7. Stage 0 is rerun at `READ1-S0-v3`, which only adds the stored chain-implied move; states are unchanged and the run prints the same table.

## 4. Build record

Branch `engine/s110-read1-stage1`, commit `2eae028` on `57b047e`; patch `s110_read1_stage1.patch`, sha256 `adbb4db6b4be71b0a7010ab8c6ab3c422c2a7310aa8c04b3531a85ab944bfd4a`. New: `merdian_compute/situations/readtest.py` (pure), `run_read1_stage1.py` (`READ1-S1-v1`), `tests/test_read1_stage1.py`. Tests: `READ1 STAGE1 PASS (6/6 cells; mutants caught 11/11)`, `READ1 STAGE0 PASS (9/9 cells; mutants caught 19/19)`; Python 3.13 and 3.11. The prefix cell alters every price at and before the decision time and requires every outcome unchanged.

## 5. What the engine expects, stated before the run

- **H1 and H2:** no nomination. P1c's earlier descriptive figure leaned the other way, and negative gamma is 25 observations.
- **H11:** no nomination; a one-day VIX change is a weak, well-known signal.
- **H10:** the direction holds across weeks (higher implied against realised goes with a smaller move relative to the implied move), but it pairs in only 7 weeks and will not reach the count.
- **H4, H6:** adds nothing.
- At twelve readings and several outcomes, one nomination by chance would not be surprising. A nomination is a lead only.
