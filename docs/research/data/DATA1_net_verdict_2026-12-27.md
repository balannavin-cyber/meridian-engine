<!-- pk: lane=data; git=meridian-engine:docs/research/data/DATA1_net_verdict_2026-12-27.md -->

# Gates N1 (net gamma), G4 (DEX) and N2 (the forward), NIFTY. Verdict (Sun 27 Dec 2026)

**N1 and G4: PASS on all eight verdicts. N2: PASS on the older vendor (four of four); on our own quotes FAIL on three of four.**

Run by the operator on the production box, read-only, one after the other: `repro` finished 07:51 IST, `forward` 08:55 to 09:23 IST. `data1_net.py` sha256 `e40c0297...` at `59c8ed9`. Definitions: head of that script and plan section 14, accepted by the engine before the run. Full outputs: `DATA1_net_repro_output_2026-12-27.txt`, `DATA1_net_forward_output_2026-12-27.txt`.

## 1. N1 and G4: our solve on the VENDOR'S forward gives the stored figures

**Scope: NIFTY, 2 to 13 November 2026, Fyers bars, stored spot, forward = spot plus 10 % a year.** Gaps in % of the stored gross. No blank run.

| | Runs | Median (line) | Inside the wide line, needs 95 % | Sign right | Control, median | Verdict |
|---|---|---|---|---|---|---|
| N1 ordinary, before 10:00 | 56 | 0.533 (1.0) | 98.21 % within 2.5 | 54 of 54 | 11.868 | **PASS** |
| N1 ordinary, from 10:00 | 441 | 0.516 (1.0) | 100 % | 389 of 389 | 8.576 | **PASS** |
| N1 expiry days, before 10:00 | 16 | 0.606 (2.0) | 100 % within 5.0 | 11 of 11 | 5.016 | **PASS** |
| N1 expiry days, from 10:00 | 122 | 0.699 (2.0) | 100 % | 76 of 76 | 6.376 | **PASS** |
| G4 front, before 10:00 | 56 | 0.778 | 100 % within 3.0 | 56 of 56 | 16.101 | **PASS** |
| G4 front, from 10:00 | 441 | 0.637 | 99.09 % | 440 of 440 | 10.606 | **PASS** |
| G4 next, before 10:00 | 64 | 0.467 | 100 % | 64 of 64 | 17.738 | **PASS** |
| G4 next, from 10:00 | 504 | 0.406 | 99.60 % | 504 of 504 | 15.292 | **PASS** |

The control misses in all eight groups.

- **The sign line says nothing for DEX here:** the control has every sign right too, in all four groups. DEX kept its sign from day to day in these two weeks. The size of the gap carries the result. For N1 before 10:00 the sign says little as well (control 52 of 54 and 11 of 11).
- **What our own forward changes** (shown, no line), median in % of gross: net gamma 2.9 to 3.4, DEX 7.1 to 9.0. So DEX depends on the forward more than net gamma does.
- Expiry-day groups rest on two days, 3 and 9 November.

## 2. N2: our own forward against the future

Days on which the front option and a future expire together. Separate verdicts for V (older vendor, April 2025 to March 2026, 53 days) and Q (our stored quote mids, 9 days).

| | Days inside the line, needs 90 % | Runs within 0.085 %, needs 95 % | Contest: ours nearer than the vendor's | Control | Verdict |
|---|---|---|---|---|---|
| V ordinary, before 10:00 | 41 of 41 | 100 % of 328 | 17 of 17 | misses | **PASS** |
| V ordinary, from 10:00 | 42 of 42 | 100 % of 2,596 | 13 of 13 | misses | **PASS** |
| V expiry days, before 10:00 | 11 of 11 | 100 % of 88 | 2 of 2, not tested | misses | **PASS** |
| V expiry days, from 10:00 | 11 of 11 | 100 % of 671 | none | misses | **PASS** |
| Q ordinary, before 10:00 | **6 of 7** | 98.21 % of 56 | 5 of 5 | misses | **FAIL** |
| Q ordinary, from 10:00 | 7 of 7 | 100 % of 441 | 4 of 4, not tested | misses | **PASS** |
| Q expiry days, before 10:00 | **0 of 2** | 100 % of 16 | none | misses | **FAIL** |
| Q expiry days, from 10:00 | **0 of 2** | 100 % of 122 | none | misses | **FAIL** |

**The failures stay on record and no line is changed.**

- **This is the opposite of what was said beforehand.** The note of 27 December covered a pass on Q with a fail on V. It gives no reading for a pass on V with a fail on Q, so none is claimed.
- **How close V is:** the day median differs from the future by 0.0043 % in the middle (about 1 point), at most 0.0208 % (5.4 points, Muhurat). The vendor's 10 % forward: 0.050 % in the middle and up to 0.18 % (46.5 points).
- **Where Q misses:** on the two expiry days our forward is **below** the future, by 5.3 points (29 September) and 8.6 (23 November); the line is about 5. Two ordinary days lean the same way, by 6.8 (28 September) and 5.3 (18 November), inside their line over the whole day. Which day misses before 10:00 the output does not show.
- **October leaned the same way**, on last trades and not on quotes: 3.1, 5.5 and 2.5 points below the future on 23, 26 and 27 October (`DATA1_G3_verdict_2026-12-26.md`, section 5). So the quotes may not be the cause. October was seen before this gate and is no part of it.
- **Older-year expiry days lean the same way too, but little:** all 11 are below the future, by 1.1 points in the middle and at most 3.3.
- **What it would do to net gamma:** by the script's own scale (one point = 0.5 % of gross on an expiry day), 8.6 points move net by about 4 % of gross. That is inside the 5 % below which the rebuilt series gives no sign (`NET_SMALL`).
- **Cause: not known.** On these days the future and the options are both ours to look at. Whether the future lies inside the options' own bid and ask is a count nobody has made.
- **Limits:** V proves the forward on days near a month-end expiry only. Spot only picks the strikes here, so this is not the check of the older year's spot source, which is still owed. Q expiry days are two.

## 3. What is proven after this, and what is not

| Period | Reproduction | Forward | So |
|---|---|---|---|
| Older year, older vendor's prices | Passed, on Fyers bars | Passed | Still needs G1c for the prices and open interest, and the spot source |
| September to November 2026 | Passed | **Failed on expiry days and before 10:00** | Net gamma and DEX on our own forward are not proven there |

## 4. The engine, 28 Dec 2026, ~07:05 IST

- N1 and G4 accepted as recorded, 8 of 8. N2 on V accepted. N2 on Q: PASS on ordinary days from 10:00, FAIL before 10:00 and on expiry days. No line changes.
- **Accepted as methods, NIFTY, on our own forward: net gamma (with `NET_SMALL`) and DEX.** Older year: all four groups, once the spot check is done. September to November 2026: ordinary days from 10:00 only; the other rows are built with a label (`FWD_NOT_PROVEN`).
- The diagnosis of N2's miss is allowed, with two additions: strikes below and above the forward apart, and the gap against hours to expiry (plan, section 15.2).

## 5. Diagnosis of N2's miss (Mon 28 Dec 2026): the two markets stood apart; no fault found on our side

`data1_fwd_diag.py` sha256 `132db642...` at `5c9242e`, box, read-only, 07:59 to 08:01 IST. It judges nothing: **N2's verdict on Q stays FAIL.** What each answer would mean was written before the run, at the head of the script. Full output: `DATA1_fwd_diag_output_2026-12-28.txt`. Gap = our forward less the future, in points.

| | Median gap | Band width | Future inside the band | Future above / below it, runs | Size of gap at N2's minute | Strikes above less below |
|---|---|---|---|---|---|---|
| 23 Sep | +2.3 | 0.5 | 1.4 % | 21 / 49 | 3.0 | +0.1 |
| 24 Sep | +1.4 | 0.5 | 7.0 % | 23 / 43 | 2.8 | +0.0 |
| 25 Sep | -0.8 | 0.5 | 5.6 % | 40 / 27 | 2.1 | +0.3 |
| **28 Sep** | **-6.8** | 0.4 | 2.8 % | **58 / 11** | 6.8 | -0.1 |
| **29 Sep, expiry** | **-5.3** | 0.3 | 0.0 % | **54 / 15** | 5.4 | +0.2 |
| **18 Nov** | **-5.2** | 0.7 | 2.8 % | **53 / 16** | 6.1 | +0.3 |
| 19 Nov | +1.7 | 0.6 | 5.6 % | 20 / 47 | 2.5 | +0.1 |
| 20 Nov | -2.3 | 0.5 | 7.0 % | 48 / 18 | 3.2 | +0.1 |
| **23 Nov, expiry** | **-8.5** | 0.3 | 0.0 % | **59 / 10** | 8.5 | -0.0 |

1. **Not the options' spread.** The options place the forward within 0.3 to 0.7 points, and the future is outside that on 93 % of runs or more, every day. On the four days in bold it is mostly above.
2. **Not a clock error.** The gap is smallest, or level with the smallest, at the minute N2 used on eight of nine days. The exception is 28 September (5.6 three minutes before, 6.8 at N2's). Runs were stamped 7 seconds after the mark in the middle, 16 at most.
3. **Not one side's quotes** (the engine's addition). Strikes below and above our forward agree within 0.3 points on every day.
4. **Not a carry, and not a fixed difference** (the engine's addition). On expiry days the gap wanders from hour to hour: 29 September -5.3, -5.3, -4.9, -1.3, -11.7, -6.0, -0.4; 23 November -10.8, -5.0, -4.7, -11.9, -10.8, -9.0, -5.4 (from 6 to 7 hours before the stop down to the last hour, which holds four runs).

**Reading, by the rule written beforehand:** the future outside on one side with a right clock means the two markets really stood apart. Our forward is the one the options trade on, to within a point. On those days the future was dearer.

**The engine, 28 Dec, ~08:15 IST:** accepted as read. `FWD_NOT_PROVEN` stays, N2 on Q stays FAIL (plan, section 16).

**What it does not show:** why the future was dearer; what the future's own bid and ask were (only its last trades are held); and whether the future or the options' forward is the better one for a gamma. **The day that missed before 10:00 is 28 September**, at -8.3 points against a line of about 8.
