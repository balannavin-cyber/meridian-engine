<!-- pk: lane=expiry; git=meridian-engine:docs/research/expiry/expiry_q1q2q1f_result_record_2026-12-02.md -->
# Result record: Q1, Q2 and Q1-F, the one look (MR-EXP1, Wed 2026-12-02)

**Run:** box, `~/meridian-exp` at `55ee172`, `run_q.py` `0a511160…`, solver `620c4756…`; started 19:27 IST, ended about 20:35 IST, exit 0. Box test before it: 48 of 48. Results committed by Claude Code: `expiry/q1q2` `a2d1bce` (`docs/research/expiry/q1q2/results_2026-12-02/`): `results_q1.json` `b7b4718b…`, `results_q2.json` `47650d1f…`, `results_q1f.json` `41fc49af…`, `summary.md` `2271c72e…`. A first attempt (18:27) stopped in gate (a) on a code defect before any result was written (TRACKER).

**Frozen texts:** Q1 `expiry_q1_prereg_FROZEN_2026-12-01.md` (with amendment 1), Q2 `expiry_q2_prereg_FROZEN_2026-12-01.md` (amendment 1), Q1-F `expiry_q1f_prereg_FROZEN_2026-12-02.md`. The verdicts below are the pre-registered ones and are not changed by anything in sections 4 and 5, which are descriptive and are labelled so.

## 1. Pre-registered verdicts

**Q1** (per index, gate, band; floors ≥ 4 expiry days and ≥ 30 runs):

| Index | Gate | Expiry days | A | B | C | D |
|---|---|---|---|---|---|---|
| NIFTY | (a) vendor bars | 1 | NO VERDICT (floor) | NO VERDICT (floor) | NO VERDICT (floor) | NO VERDICT (floor) |
| NIFTY | (b1) Mar–Jun snapshots | 9 | NO VERDICT | NO VERDICT | **COMPUTABLE, consistency only** | NO VERDICT (NC1) |
| NIFTY | (b3) own snapshots | 12 | NO VERDICT | NO VERDICT | NO VERDICT | NO VERDICT |
| SENSEX | (a) | 1 | NO VERDICT (floor) | NO VERDICT (floor) | NO VERDICT (floor) | NO VERDICT (floor) |
| SENSEX | (b1) | 8 | **NOT COMPUTABLE** | **NOT COMPUTABLE** | **NOT COMPUTABLE** | NO VERDICT |
| SENSEX | (b3) | 12 | **NOT COMPUTABLE** | **NOT COMPUTABLE** | **NOT COMPUTABLE** | NO VERDICT |

Gate (a) does not block the history route on either index. **Combining (Q1 section 6): live use NO and history route NO in every band.**

**Q1-F** (gate b2, Fyers bars): NIFTY (13 days) and SENSEX (12 days): **A, B, C: COMPUTABLE, consistency only; D: NO VERDICT.**

**Q2** (period R1, March to June): **NIFTY: not a fixed clock. SENSEX: not a fixed clock.** (Both forward specs.) NC1 met on every day (0.0 minutes). Period R2 (August to November) descriptive only.

## 2. What each verdict rests on

**P1, call against put gamma at one strike (R1, median |ln(g_call/g_put)|).** Every gate, band and index, expiry and control alike: **0.002 to 0.009** in bands A–C, i.e. call and put gamma at a strike agree to under 1 %, against a line of 0.10. Band D: 0.006–0.009 on snapshots, 0.021–0.042 on vendor bars.

**P1, pin agreement between the call-only and put-only arms (A1, line ≥ 90 % of non-near-tie runs).** This line decides every NO VERDICT and NOT COMPUTABLE on the snapshot gates:

| Source | NIFTY expiry / control | SENSEX expiry / control |
|---|---|---|
| (b1) Mar–Jun snapshots, bands A–C | 0.90–0.96 / 0.79–0.82 | **0.66–0.73 / 0.55–0.63** |
| (b3) own snapshots, bands A–C | 0.90–0.91 / 0.86–0.87 | **0.66–0.69 / 0.55–0.61** |
| (a) vendor bars, bands A–D | 1.00 (expiry day) | 1.00 (expiry day) |
| (b2) Fyers bars, bands A–C | 1.00 / 1.00 | 1.00 / 1.00 |

On the snapshot gates the A1 rate is **lower on control days than on expiry days**, so the "against controls" line passes everywhere while the absolute line fails. SENSEX's NOT COMPUTABLE is the absolute A1 line failing on ≥ 80 % of days (b1: 7–8 of 8; b3: 11–12 of 12), with NC1 behaving.

**P3, repricing.** **No verdict in any band of any gate**: the control days never pass (ratios 0.56–3.51; FAIL in NIFTY b1 B–D at 2.5–3.5). Expiry-day ratios mostly 0.88–1.29 (PASS in NIFTY b3 C 1.08, SENSEX b3 B 1.00, SENSEX b2 A 1.17 and C 1.06), but by the frozen rule a control that does not pass voids the check. So no gate can reach plain COMPUTABLE; "consistency only" is the ceiling this data allowed.

**σ to the stop.** Usable nowhere, because it needs P3 to pass. Its other condition held on every day in bands A–C on every gate (call and put w within 0.05 at the bracketing strikes), and nearest-strike straddle ÷ 0.798 against F·w_atm read 1.000–1.023 in bands A–C.

**NC1** rose by 0.035–0.058 in bands B–C on every snapshot gate (line ≥ 0.03), so P1 could see inconsistent prices there. **NC2:** own pin equals OI-only pin on 41–89 % of runs, under 95 % everywhere, so pin agreement does carry gamma.

**Counts:** legs with no w 578,389; runs with no forward 174; runs with no spot 14; Fyers runs with a carried spot 121; snapshot legs dropped as stale by the bid–ask screen 1,478,077; snapshot stamps thinned 540; D13 exclusions 1.

**Q2.** The fixed-clock verdict needs three lines. Both indices passed two and failed one:

| Line | NIFTY F / S | SENSEX F / S |
|---|---|---|
| Within-day IQR ≤ 30 min on ≥ 80 % of days | **0 / 4 of 10** | **0 / 7 of 9** |
| Band medians within ±20 min on ≥ 80 % of days | 10 / 10 | 8 / 9 |
| Day medians span ≤ 30 min | 15.0 / 11.2 min | 23.1 / 6.1 min |
| One clock across greeks (vega) | 51 % / 67 % | 53 % / 73 % |

Floors met: NIFTY 10 days, about 8,500 units; SENSEX 9 days, about 12,000 units.

## 3. What the verdicts say, plainly

- **Q1 (gamma from prices):** on the snapshot sources, the pre-registered answer is "computable, consistency only" in one NIFTY band, no verdict elsewhere for NIFTY, and **not computable** for SENSEX in bands A–C. On Fyers bars it is "computable, consistency only" in bands A–C for both indices. The external check (P3) gave no verdict anywhere.
- **Q2 (the vendor's clock):** the pre-registered answer is "not a fixed clock" for both indices.

## 4. Findings about the checks themselves (descriptive; no verdict changes)

1. **The A1 line fails on ordinary days, not only on expiry day.** On the snapshot gates the call-only/put-only pin agreement is lower on dte-1 and dte-2 days (SENSEX 0.55–0.63) than on expiry days (0.66–0.73), while R1 shows the two arms' gammas agree to under 1 %, and A1 is 100 % on the bar sources. So the SENSEX NOT COMPUTABLE is a property of the snapshot source under this statistic, not of expiry day. A likely reason, **not measured**: the two arms see different strike sets (a strike whose call or put has no w, or whose price the bid–ask screen dropped, is absent from one arm only), and SENSEX snapshots have many such strikes. Under the standing rule a mis-specified line is recorded as mis-specified and **never loosened**; the verdict stands as written.
2. **P3's controls cannot pass on these prices.** On dte-1 and dte-2 days the predicted convexity of a 5-minute move is a few ticks, and last-traded prices move by more than that for reasons other than gamma. The rehearsal's synchronous ±0.5-tick noise did not show this. P3 is therefore not an available external check on these sources.
3. **Q2's within-day IQR line.** The 30-minute line was set when the rehearsal's IQR was 1.4 minutes. Real near-money units give 22–38 minutes under spec S and 47–182 under spec F. The line measures unit noise more than clock variation. **Recorded as mis-specified, not loosened.**
4. **Q2's NC3** cannot fail by construction (TRACKER, 2 Dec).

## 5. Descriptive figures (no verdict weight)

- **Q2 day medians, minutes after the stop (spec S):** NIFTY 324–335 (10 days), SENSEX 326–332 (9 days); spec F, NIFTY 313–328, SENSEX 311–334. **In clock time that is about 20:54 to 21:05 IST** on a 15:30 stop. The nearest hypotheses are H-utc / H-utc-seg (21:00); H-2110 is 10 minutes later. Controls: dte-1 medians 324 (NIFTY) and 324 (SENSEX); dte-2 scattered. **Period R2 (August to November, stop 15:40), spec F:** NIFTY 283–330 (median of day medians 325), SENSEX 321–332, i.e. about 21:00–21:12 IST; H-utc and H-2110 coincide there (21:10). M1's "about 340–355 minutes after 15:30" on June–November days is the same instant measured from 15:30 instead of 15:40.
- **Q1-F P2 (Fyers against own snapshots, overlap days):** NIFTY R2 0.020–0.062, A2 0.80–1.00; SENSEX R2 0.006–0.012, A2 0.50–1.00 (bands with 4–31 runs).
- **Gate (a) on the vendor bars:** R1 0.004–0.009 in bands A–C, A1 1.00; P2 (bars against snapshots) R2 0.009–0.030, A2 0.82–1.00.

## 6. What this does not settle

Whether gamma or the pin predicts price; anything about gamma per index point after 15:00; the BSE stop time from 2026-12-07 (D10); Q2's period from 2026-12-07 (from January 2027).

## 7. For E3 (the operator's rulings; the lane's view)

- **A NOT COMPUTABLE resting on a line that fails on ordinary days is not a shown failure of expiry day.** The mandate's bar for keeping a skip is "a shown failure". The lane's view: the SENSEX snapshot verdict does not meet it, and the per-strike evidence (R1 under 1 % on every gate) and the Fyers gate point the other way. This is a view, for ruling; it does not alter the recorded verdict.
- **Q2:** the recorded verdict is "not a fixed clock". The descriptive day medians sit within about ±6 minutes of 21:00 IST in March–June. Restating vendor IV on expiry day (Q2b) can use the own solve, which needs no clock; it does not need Q2 to stand.
- **Any replacement check** (an A1 restricted to strikes where both legs are solved, a P3 on a cleaner price source, a Q2 IQR line derived from unit noise) needs its own pre-registration and **fresh days**: the days read here are now seen.
