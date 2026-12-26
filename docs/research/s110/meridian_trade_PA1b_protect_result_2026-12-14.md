# MERIDIAN TRADE — PA-1b result: the protect rule PROTECT-1

**Written:** 14 Dec 2026, 19:01 IST (engine lane, S110). **Status:** exploratory. Every week here has been used before; nothing in this note is a validation, and nothing in it authorises a trade.

**Registered in:** `claude/meridian_trade_experiment_register_2026-12-14_addendum4.md` (rule PROTECT-1, four expectations, accepted by the operator 08:34 IST).

## 1. What was run

| Item | Value |
|---|---|
| Code | `41cbdaa` (PR #54), runner version `PA1B-v2` |
| Box tests before the run | `PA1B PROTECT PASS (18/18; 16/16)`, `S110 E2 PASS` |
| NIFTY | 13 cycles, 69 positions (23 wall, 46 delta 0.30), peak memory 550 MB |
| SENSEX | 13 cycles, 71 positions (25 wall, 46 delta 0.30), peak memory 491 MB |
| Dates | 26 Aug to 26 Nov 2026. No reserved Q1-R index-day was read. |
| Files | `runtime/x1_put_wall/PA1B-NIFTY.jsonl`, `PA1B-SENSEX.jsonl`; logs `/tmp/pa1b_nifty.log`, `/tmp/pa1b_sensex.log` |

**Deviation, recorded after the fact.** The first run (`PA1B-v1`, 16:35 IST) stopped with `MemoryError` under the 700 MB cap on both indices and wrote no results file. `PA1B-v2` changes only how a day is loaded (every put, calls within 1 % of spot, three numbers per row). Rule PROTECT-1 is unchanged. No result was seen from v1. The register note for the version change was owed before the rerun and is written only now, in register addendum 5.

All figures: rupees per lot after charges, one tick. V2 gamma is historically reconstructed.

## 2. Totals

| Index | Method | n | BASE | HARVEST | DEF-EXIT | DEF-HEDGE | STATE-EXIT | STATE-HEDGE | exit at 1 sign | exit at 3 signs |
|---|---|---|---|---|---|---|---|---|---|---|
| NIFTY | wall | 23 | +33,623 | +13,861 | +17,194 | +21,810 | +11,784 | +14,029 | −4,823 | +28,477 |
| NIFTY | delta 0.30 | 46 | +2,863 | −16,416 | −4,359 | −14,463 | −11,755 | −18,825 | −17,511 | −6,396 |
| SENSEX | wall | 25 | +3,621 | +4,421 | +4,611 | −9,530 | +4,646 | −5,001 | +676 | −1,100 |
| SENSEX | delta 0.30 | 46 | −48,994 | −23,768 | −14,941 | −62,817 | −18,665 | −30,728 | −13,751 | −54,916 |

The positions overlap: up to four entries go into the same expiry. These are 13 weekly cycles per index, not 46 independent trials.

## 3. How often the trigger fired (2 of 4 signs, two cycles in a row)

| Index | Method | Fired | BASE winners it fired on | BASE losers it fired on | Loss avoided | Profit given up |
|---|---|---|---|---|---|---|
| NIFTY | wall | 20 of 23 (87 %) | 17 of 18 | 3 of 5 | 8,101 | 24,530 |
| NIFTY | delta 0.30 | 33 of 46 (72 %) | 25 of 26 | 8 of 20 | 24,355 | 31,578 |
| SENSEX | wall | 20 of 25 (80 %) | 13 of 15 | 7 of 10 | 19,880 | 18,891 |
| SENSEX | delta 0.30 | 32 of 46 (70 %) | 17 of 19 | 15 of 27 | 59,252 | 25,199 |

In all four rows the trigger fired on a larger share of the winners than of the losers. A winner is held to the end, so it has more cycles in which a trigger can happen. A loser often leaves by the risk exit before any trigger: for many losers every policy shows the same figure.

Share of held cycles with each sign on (unknown share in brackets):

| | W1 spot at or below wall | W2 OI at wall lower | W3 gamma negative | W4 put OI and IV up |
|---|---|---|---|---|
| NIFTY wall | 9.8 % (0) | 22.0 % (0) | 18.4 % (25.0) | 68.4 % (16.4) |
| NIFTY delta | 6.1 % (48.6) | 11.5 % (48.6) | 22.6 % (21.7) | 60.2 % (24.9) |
| SENSEX wall | 7.2 % (0) | 17.2 % (0) | 25.4 % (17.4) | 37.7 % (61.8) |
| SENSEX delta | 6.0 % (45.1) | 9.6 % (45.1) | 28.5 % (20.5) | 27.1 % (72.6) |

W4 is on for most NIFTY cycles. With W4 on in the background, "two of four" is in practice "any one other sign".

## 4. The four stated expectations

| # | Expectation | Result |
|---|---|---|
| 1 | The trigger fires on fewer than half of the positions | **Not met.** 70 % to 87 %. |
| 2 | NIFTY 7 Oct (the large wall loss): the trigger comes before the risk exit | **Met.** Trigger 8 Oct 09:25, spot 84 points below the wall. The cost-to-credit column passes 2 between 12:15 and 12:45 that day. BASE −5,038; DEF-EXIT −1,750; DEF-HEDGE −534. |
| 3 | SENSEX 13 Nov (the large wall gain): no trigger at 2 of 4 | **Not met.** Trigger 17 Nov 10:00 with spot 898 points above the wall (signs W2 and W4). BASE +5,094; DEF-EXIT +3,570; DEF-HEDGE +4,371. |
| 4a | DEF-HEDGE loses against BASE | **Met in 4 of 4.** |
| 4b | DEF-EXIT gives up more than it saves | **Met on NIFTY (both methods). Not met on SENSEX** (wall: saves 989 more than it gives up; delta: saves 34,053 more). |

## 5. Reading

1. **PROTECT-1 as written does not separate bad weeks from good ones.** It fires on most positions and more often on winners. It is not adopted.
2. **The hedge loses everywhere.** Buying one more long put after the trigger cost money in all four rows.
3. **The SENSEX gain from exiting is not evidence that the signs work.** On SENSEX the plain hold was poor, so any earlier exit helped: harvest at half the credit, exit at one sign and exit at two signs all improved on it by similar amounts.
4. **On the two studied positions the rule did what was hoped in net:** it saved 3,288 on the NIFTY loser and cost 1,524 on the SENSEX winner. Across all positions that pattern does not hold.
5. **W4 leans "on" by construction.** It compares a put's implied volatility with the previous session's last cycle; the implied volatility of a fixed out-of-the-money strike rises as expiry nears (the log shows it above 0.8 on expiry afternoons), and put open interest builds through a cycle. This is an observation, not a retune.
6. **Many losers show no warning at all.** Example: SENSEX entries of 4, 7, 8 and 9 Sep all ended in a risk exit with no trigger. An intraday sign cannot come before a move that happens at the open.

## 6. Two findings outside the question asked

**6a. The 0.30-delta spread with this exit rule.** BASE on delta 0.30: NIFTY +2,863 on 46 (26 winners), SENSEX −48,994 on 46 (19 winners). PA-1 showed this method collects the steadiest premium; this run shows that with the exit at twice the credit it did not keep it on SENSEX. This is not the registered E2 comparison and is not a verdict on the method. It is recorded so E1 and E2 are read with it in mind.

**6b. SENSEX open interest at the wall strike repeats the day's first value.** In the SENSEX timelines the wall-strike OI returns several times a day to exactly the 09:15 figure (16 Nov: 546,180; 17 Nov: 482,200; 18 Nov: 796,180; 19 Nov: 1,368,920), between cycles that show a different, larger figure. Sign W2 turns on at exactly those cycles. Cause not known. Until it is explained, W2 and W4 on SENSEX are not reliable, and the SENSEX put wall itself (which is built from OI) needs the same check. A counts-only read is owed: per SENSEX day, how many runs carry an OI equal to the day's first run.

## 7. What is not claimed

- No rule is validated. No threshold was changed after seeing results.
- A revised sign (for example a time-neutral W4) would be a new rule, registered before its first run, and exploratory on these weeks.
- No live trading or capital deployment follows from this.
