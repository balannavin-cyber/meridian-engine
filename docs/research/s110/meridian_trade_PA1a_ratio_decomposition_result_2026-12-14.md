# MERIDIAN TRADE — PA-1a step 1: what explains the premium ratio (result)

**Written:** Mon 14 Dec 2026, 08:19 IST (engine lane, S110).
**Registered in:** `claude/meridian_trade_experiment_register_2026-12-14_addendum3.md`.
**Run:** production box, 14 Dec 02:48 UTC, from `runtime/x1_put_wall/PA1-NIFTY.jsonl` and `PA1-SENSEX.jsonl` only (code `4dcc571`). No database read. No outcome read in this step. Output kept at `/tmp/pa1a.log`.
**Evidence status:** exploratory; used weeks; 23 (NIFTY) and 25 (SENSEX) wall entries, up to four from one week.

## 1. The three statements made before the run

| # | Statement | Result |
|---|---|---|
| 1 | Across wall entries the ratio rises with the short strike's own delta; rank correlation above 0.8 on each index | **Met.** NIFTY 0.940; SENSEX 0.984. Over all methods: 0.930 (299 entries) and 0.941 (301) |
| 2 | The highest wall ratio has an own delta of 0.40 or more; the lowest 0.10 or less | **Met.** SENSEX 48.6 % at delta 0.422, 3.7 % at 0.085. NIFTY 42.9 % at 0.440, 4.1 % at 0.083 |
| 3 | Inside a 0.05 delta band the ratio's range is under a third of the full range | **Not met above a delta of 0.30.** Met in every band up to 0.25–0.30 (at most 0.29 of the full range). In 0.30–0.35, 0.35–0.40 and 0.40–0.45 the share is 0.46, 0.44, 0.56 (NIFTY) and 0.39, 0.44, 0.46 (SENSEX) |

## 2. The four extreme wall entries

| Index | Day | Sessions left | Spot | Wall | Short | Below spot | In expected moves | Own delta | Wall ratio | 0.30-delta ratio, same run |
|---|---|---|---|---|---|---|---|---|---|---|
| SENSEX | 13 Nov | 4 | 81,710.9 | 81,500 | 81,400 | 0.38 % | 0.17 | 0.422 | **48.6 %** | 27.3 % |
| SENSEX | 18 Nov | 1 | 82,269.1 | 81,000 | 80,900 | 1.66 % | 1.49 | 0.085 | **3.7 %** | 18.7 % |
| NIFTY | 7 Oct | 4 | 22,612.5 | 22,600 | 22,550 | 0.28 % | 0.16 | 0.440 | **42.9 %** | 23.3 % |
| NIFTY | 8 Oct | 3 | 22,472.5 | 22,000 | 21,950 | 2.33 % | 1.54 | 0.083 | **4.1 %** | 24.3 % |

All are unreserved days.

## 3. What it shows

1. **The 4-versus-49 range is mostly where the wall sat, not how well the market paid.** In the rich cases the wall was almost at spot (0.16 to 0.17 of an expected move away; on 7 Oct, 12.5 points under NIFTY). In the thin cases it was about one and a half expected moves away. At the same four moments a 0.30-delta spread paid 18.7 % to 27.3 %.
2. **The two NIFTY extremes are consecutive days of one week.** On 7 Oct the wall was 22,600 with spot at 22,612.5. By the 10:00 run of 8 Oct spot was 22,472.5, below that wall, and the stored wall was 22,000. This is the 13 Oct expiry week, whose wall entry of 7 Oct is the largest wall-arm loss in X1 (−5,038 a lot, risk exit; `meridian_trade_X4_X3_R3_DIAG1_result_2026-12-13.md`).
3. **The richest SENSEX case went the other way.** The 13 Nov entry (19 Nov expiry week) is the largest wall-arm gain in the same record (+5,094 a lot, held to the planned close).
4. So the two richest wall premiums were both near-the-money positions: one the largest loss, one the largest gain. Two cases; no rate can be taken from them. What they show is that "the wall is just under spot" produced a large premium because the strike was close, and by itself did not say whether the level would hold.
5. **The wall's distance is not stable from day to day**: NIFTY 0.28 % then 2.33 % (7 and 8 Oct), 2.86 % then 0.43 % (28 and 29 Oct). The wall method is therefore a different trade each day.
6. **There is a second, real source of variation, which statement 3 found.** At the same delta the ratio still varies widely near the money (NIFTY 14.1 % to 36.2 % in the 0.30–0.35 band). With width fixed at 1 % of spot, the ratio at a given delta scales with the size of the expected move against that width. The expected move implied by the four cases runs from about 1.0 % to 2.2 % of spot. That size is part time remaining (mechanical) and part implied volatility (market). The market-state question is the second part.

## 4. What follows for step 2 and for the frozen design

- **Richness must be read at a constant delta and a constant sessions-left**, or it mixes strike position, time and volatility. Step 2's target stays the DELTA-0.30 ratio, compared within the same sessions-left.
- **Two descriptors to add to every entry row (recording only, no vote):** the wall's distance from spot in expected moves; and whether the wall lies between spot and the 0.30-delta strike or beyond it.
- **A point for the consultant on E3.** The frozen E3 (wall strike against 1 % below spot) compares two positions whose deltas differ from 0.08 to 0.44, so it mostly measures strike distance. A wall question that holds the strike constant is: for the 0.30-delta spread, do entries with the wall between spot and the short strike differ from entries without it? This would be an amendment to a frozen text and needs a ruling; it is not adopted here.
- Hypotheses carried to step 2, stated before any state is read: (a) at a constant delta and sessions-left, a higher ratio goes with higher front ATM IV, and the question is whether IV was high against realised volatility; (b) a wall closer than the short strike is a different condition from a wall beyond it, in outcomes, direction unknown.
