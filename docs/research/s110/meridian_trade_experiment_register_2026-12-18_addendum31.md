# MERIDIAN TRADE experiment register — addendum 31 (S1 result)

Written Fri 18 Dec 2026 08:20 IST by the engine lane from the operator's pasted log. `main` a4ec536; quotes stored 07:05–07:40 IST, results computed about 08:15 IST from the stored files. EXPLORATORY: used weeks, 13 an index, overlapping positions. No trading rule. Ledgers on the box: `runtime/s1/S1-<index>-ledger.csv`.

**Procedure note.** The results stage was run before the operator had written "freeze" on the early-stage definition. He ran it himself with the text in hand, and the definition used is the brief's own recommendation; his explicit word is still asked for and is recorded here as owed.

## 1. Checks: all passed

HOLD equals LIFE-1 on all four index-sides. S0 on puts equals PA-1b exactly (0.30-delta +2,863 and −48,994 on 46; wall +33,623 on 23 and +3,621 on 25). New stop code equals the existing ledger on 115 of 115 and 117 of 117 positions.

## 2. Totals after costs (wins of 46 in brackets)

| 0.30-delta | HOLD | S0 (2.00×) | S1a (1.25× day one) | S1b (1.50× day one) |
|---|---|---|---|---|
| NIFTY puts | −22,563 (33) | **+2,863** (26) | −13,828 (14) | −13,619 (19) |
| NIFTY calls | −2,151 (39) | **+20,238** (32) | +3,529 (21) | +12,820 (27) |
| SENSEX puts | −79,461 (28) | **−48,994** (19) | −54,318 (7) | −56,764 (13) |
| SENSEX calls | −46,947 (32) | **−9,129** (26) | −15,109 (15) | −21,508 (19) |
| All four | −151,122 | −35,022 | −79,726 | −79,071 |

Worst week / drawdown over the weeks: NIFTY puts HOLD −45,288 / −93,733; S0 −13,310 / −44,349; S1a −8,163 / −20,218; S1b −10,495 / −30,880. NIFTY calls −51,814 / −86,201; −14,654 / −30,215; −7,132 / −19,612; −10,202 / −24,621. SENSEX puts −37,964 / −130,766; −14,298 / −69,132; −10,101 / −55,094; −13,060 / −57,902. SENSEX calls −51,759 / −100,995; −19,655 / −41,236; −13,788 / −28,257; −17,194 / −39,126.

## 3. The expectations of addendum 30

1. Held. S1a stopped 26, 21, 27 and 24 of 46 on the entry date (46 to 59 %); S1b 19, 15, 16 and 16 (33 to 41 %).
2. Held. Of S1a's entry-date stops, HOLD would have won 18 of 26, 16 of 21, 19 of 27, 16 of 24.
3. Held. S0's total is above S1a's in 4 of 4 index-sides (and above S1b's in 4 of 4).

## 4. What the stops looked like

- Entry-date stops at 1.25×: the price was back under the line within 15 minutes in 10 of 26, 11 of 21, 16 of 27 and 7 of 24. Under S0 about half of those positions would have gone on to win (12, 11, 12, 11).
- Later-session stops at 2.00× are where the line is overrun. SENSEX puts under S0: 21 such stops, 8 at the first checkpoint of a session, mean overrun 22 % (worst 88 %), mean loss at fill 3,715 against a line loss of 2,586, bought leg covering 2 % of the sold leg's loss. SENSEX calls: worst overrun 103 %. NIFTY: 5 of 12 (puts) and 3 of 6 (calls) at the open, mean overrun 11 to 12 %.
- No entry-date stop under S0 came at an open (by construction: entry is at 10:00).

## 5. The wall put spreads (separate cohort)

NIFTY 23: HOLD +58,657 (23 wins of 23), S0 +33,623, S1a +8,177, S1b +10,886. SENSEX 25: HOLD +21,523 (23 of 25), S0 +3,621, S1a −6,237, S1b −7,931. Three SENSEX wall entries fall on days with a registered open-interest defect.

**Correction to the engine's statement of 17 Dec.** Wall trades exist only from the week of 13 Oct (NIFTY, 7 weeks) and 8 Oct (SENSEX, 8 weeks), a rising stretch. In those same weeks the 0.30-delta puts made, by the engine's addition of the printed weekly lines: NIFTY HOLD +64,193 and S0 +39,437; SENSEX HOLD +20,956 and S0 −1,385. So the wall trades did not beat the plain trades in the same weeks on NIFTY and were about level on SENSEX under HOLD. The earlier comparison (+33,623 on 23 against +2,863 on 46) set a rising-weeks subset against all 13 weeks. No wall advantage is shown. 23 wins of 23 is a property of those weeks, not of the wall.

## 6. Reading (engine)

On these weeks a loss limit of 25 % or 50 % of the credit on the first day cost more than it saved on every index-side: it closed about half the positions on day one, most of which would have won, and it cut the worst week and the drawdown further than S0 did. The 2.00× stop is the best of the three in total on every index-side and is the first version in which three of four index-sides are near or above zero. What remains of the loss sits in later-session stops filled well past the line after overnight moves, most of all on SENSEX.

## 7. Smallest next step proposed (not started)

Leave the first day at 2.00× and look at the nights, because that is where the line is overrun. All candidates can be computed from the stored quote files without a new database read.
