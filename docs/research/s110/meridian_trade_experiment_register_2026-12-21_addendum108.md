<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_experiment_register_2026-12-21_addendum108.md (not yet in git; rides in the next engine patch) -->

# MERIDIAN TRADE experiment register — addendum 108 (Mon 21 Dec 2026, 20:00 IST)

**READ-2 stage 2, the atlas, thirteen weeks: run. Discovery; no verdict. Candidates only.**

Run by the operator on the box after the stage 2 patch was merged (box test 45 of 45 before the run); started about 19:32 IST, pasted 19:55 IST; exit checks ALL YES; peak memory 364 MB. Atlas file `runtime/read2/READ2-S2-atlas.json`, sha256 `3caeaf3b1db4910e17a48da1a4feae4f7edf43b648ba6dd1d79b7cde43808ad1` (stays on the box). Index points NIFTY 22,628, SENSEX 23,302; 4,209 cells formed.

**The CHANCE COUNT line** was dropped from the first paste by the engine's own command (`grep -v "dealt"`; the line contains the word) and was pasted separately at 19:58 IST: **stable cells 215 of 1,311; dealt median 184, 95th 224; the observed count is above 180 of 200 deals.**

So by the plain count of stable cells the atlas is above 90 % of the deals and **short of the 95th**. By strength it is clear of chance (section 1: 23 cells no deal matched, against a 95th of 11). Read together: a few strong relations, not many weak ones. The four-quarter sign rule alone is a weak filter on this sample; the per-cell deal count is the one to read.

## 1. What the report shows

Cells that none of the 200 deals matched: **23**. A single deal stands alone on a median of 3 cells (95th 11). So there is more here than chance gives.

By family (stable / matched by 2 deals or fewer / matched by none): price 56 / 9 / 6; gamma 28 / 0 / 0; largest open-interest strikes 30 / 6 / 5; Board 0 / 0 / 0; premium 41 / 13 / 6; futures 34 / 3 / 2; breadth 26 / 5 / 4.

## 2. The engine's reading: the 23 cells are about four facts, not 23

| # | Candidate | Cells behind it (weakest-quarter D) | Caution |
|---|---|---|---|
| A | **When the market is down on the day, the next 30 to 60 minutes are wider.** | breadth net and score against range 30 and 60 (-0.24 to -0.34); move from the open, from the previous close, distance below the day's high, futures price since the open against range 30 and 60 (0.16 to 0.24) | One fact seen through seven readings. Breadth and VIX are the same reading on both indices, so "both indices agree" is one market, not two. 5 to 18 days in the thinner fifth |
| B | **When VIX is up on the day, the rest of the day is wider than the previous close's VIX implied**, with more downside and the call-side strike less often passed. | VIX against the previous close: range to close +0.32, range 30 +0.20, downside to close +0.17 (5 deals), call strike beyond -0.10 | 11 days in the thinner fifth. Overlaps A |
| C | **A day already stretched tends to keep going to the close** in the direction of its last 30 minutes, and does not come back to where it stood an hour earlier. | distance from the open against continuation to close +0.19 (0 deals) and 60 minutes +0.12 (1 deal); range so far against continuation to close +0.18 (0 deals); VIX since the open against continuation +0.13 (1 deal) | The only "which way" candidate. 8 to 12 days in the thinner fifth |
| D | Nearer to the largest open-interest strike, that strike is more often closed beyond. | distance against beyond: put -0.33, call -0.16 | **Geometry** (addendum 107, choice 3). Not a market finding |

## 3. What did not show

- **Gamma: no cell beyond chance** (28 stable, none unmatched, none matched by 2 or fewer). Gamma against gross and the next 60 minutes' range is stable in sign, but 14 deals were as strong, and the fifths are a hump, not a slope (top fifth -0.07 NIFTY, -0.11 SENSEX). On these thirteen weeks the level of gamma does not separate wide from narrow hours beyond chance. Consistent with OPEN-1G (mixed).
- **Futures open-interest change:** against continuation, not stable. Futures price since the open belongs to candidate A.
- **Basis:** nothing.

## 4. Three faults in the build, found on reading the result

1. **The Board family was not tested.** 0 stable cells is thinness, not absence: the Board's walls start on 6 Oct, so the first half of the weeks holds almost no Board days and every Board cell fails the 5-day rule. Fix: halve each family over its own sessions.
2. **The expiry horizon is confounded.** Readings that depend on sessions left to expiry (expected move, volatility less realised, distance to the open-interest strike, change in volatility since yesterday) are graded across all days together, so their cells on the range to expiry (D up to 0.8, 6 days in a fifth) partly compare far-from-expiry days with near ones. Those cells are set aside. Fix: grade the expiry horizon within the same sessions-left.
3. **The "in order" section cannot be read as built.** It takes the signed push against continuation, which measures an up-against-down difference, not whether a push carries. Its figures are set aside. Fix: use the size of the push.

## 5. Expectations (addendum 107, section 4), scored

| # | Expectation | Outcome |
|---|---|---|
| 1 | Observed count above the 95th of the deals | **Wrong:** 215 against a 95th of 224 (above 180 of 200 deals) |
| 2 | Most unmatched cells are "how far", from range so far, realised volatility, expected move, VIX | Half held: 15 of 23 are "how far", but the driver is the day's direction and VIX on the day, not range so far (7 deals as strong) |
| 3 | Gamma against range: negative, not stable in four quarters | Held in substance: stable in sign, not beyond chance |
| 4 | "Which way": no more unmatched cells than one deal gives | Held narrowly: 2 unmatched, both candidate C |
| 5 | Distance to wall against wall broken: negative, stable, geometry | Held on the open-interest strikes; Board not testable (fault 1) |
| 6 | Breadth: no unmatched cell | **Wrong:** 4, all candidate A |
| 7 | Futures open-interest change against continuation: weak | Held |
| 8 | Under 10 minutes; under 400 MB | Memory held (364 MB); time not measured, likely over |

## 6. Standing of this

Thirteen weeks, 63 sessions, 5 to 18 days in the fifths that carry the candidates. A, B and C are candidates for the read written at stage 3; none is evidence for a trade. The hold-out is untouched.
