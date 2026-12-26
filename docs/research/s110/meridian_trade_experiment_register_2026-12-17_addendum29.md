# MERIDIAN TRADE experiment register — addendum 29 (LIFE-1 result)

Written Thu 17 Dec 2026 20:31 IST by the engine lane from the operator's pasted log. Run on the box 17 Dec about 17:28–18:00 IST, `main` d462a05. DESCRIPTIVE: used weeks (13 an index, 24 Aug to late Nov 2026), overlapping positions, the two indices cover the same weeks. No result word and no rule. Full output on the box: `runtime/life1/life1.log` and `LIFE1-<index>-marks/segs/days/summ.csv`.

## 1. Checks

Parity with CARRY-1's HOLD totals: EQUAL on both indices and both sides (NIFTY puts −22,563, calls −2,151; SENSEX puts −79,461, calls −46,947). Lines that do not add up: 0. Positions with a gap to 14:30: 0. One mark without a usable quote (SENSEX, one put, expiry day 15:15).

## 2. The trade at entry (table A; rupees, one lot, after costs)

| | Credit | Credit / width | Mean result | Share won | Worst | Total |
|---|---|---|---|---|---|---|
| NIFTY puts (46) | 2,711 | 0.168 | −491 | 0.72 | −13,931 | −22,563 |
| NIFTY calls (46) | 2,818 | 0.175 | −47 | 0.85 | −13,733 | −2,151 |
| SENSEX puts (46) | 2,691 | 0.181 | −1,727 | 0.61 | −13,163 | −79,461 |
| SENSEX calls (46) | 2,749 | 0.185 | −1,021 | 0.70 | −13,552 | −46,947 |

A win is about the credit; a full loss is about five times that. Costs in and out: 21,887 in all, about 119 a position.

## 3. Where the money went (table C; before costs; all four index-sides added by the engine from the printed lines)

- **Decay collected against movement paid.** Model split, time and volatility read together (see limit a): decay collected about +225,000; index movement about −339,000 (plus about 12,000 of loss on segments the model could not split). By index-side, decay / movement: NIFTY puts +56,900 / −73,000; NIFTY calls +63,800 / −58,800; SENSEX puts +46,200 / −119,400; SENSEX calls +58,300 / −87,700.
- **Nights.** Negative on all four: −24,030, −8,593, −17,331, −23,892 = −73,846 over 426 position-nights.
- **Sessions before expiry day (open to close).** +15,597, −43,648, +5,175, +23,009: about zero in all.
- **Entry day (10:00 to close).** +5,818, −2,223, +3,647, +2,756.
- **Expiry day.** NIFTY gained on calls (open to 13:30: +69,598) and lost a little on puts; SENSEX lost on both (puts 10:00–13:30: −59,912). Opposite between the indices.
- **13:30 to 15:15 on expiry day.** Negative on all four: −15,393, −13,117, −8,198, −22,971 = −59,679.

## 4. Weeks (table H)

Losses sit in weeks where one side took a near-full loss on every overlapping position. NIFTY: 6 of 13 weeks negative (puts in the weeks of 1, 8, 15 and 29 Sep; calls in the weeks of 3 and 9 Nov). SENSEX: 8 of 13 negative (puts 10 Sep, 24 Sep, 1 Oct, 8 Oct, 22 Oct; calls 15 Oct, 5 Nov, 12 Nov). In the other weeks both sides won. Worst week about −41,000 on each index.

## 5. Available and given back (table D), and one fixed exit (table I)

- 52 positions ended in loss. 26 had been ahead at some close before expiry day; 8 had been ahead by half the credit. "Best close" totals are hindsight and are not a rule.
- One fixed exit for every position, total after costs, both sides: NIFTY close before expiry day −58,729; 10:00 −51,265; 13:30 −1,303; 14:15 −26,033; 14:30 −24,714; 15:15 −29,857. SENSEX −1,699; −30,735; −98,387; −114,287; −126,408; −132,471 (91 positions).
- 13:30 against 14:30: better by 23,411 on NIFTY (14,722 without its biggest week; 7 of 13 weeks) and by 28,021 on SENSEX (17,604; 9 of 13). Not carrying into expiry day: worse by 34,015 on NIFTY, better by 124,709 on SENSEX.

## 6. Inside the day (table E) and the legs (table F)

- On an ordinary day a position's worst point is on average 7 to 9 % of width worse than its start. Days with a dip of 10 % of width that then recovered: 4 to 12 in about 106 (before expiry day). Days swinging over 25 % of width on expiry day: 8 to 14 of 46.
- Among losing positions at 14:30, the bought leg covered 25 % of the sold leg's loss on puts (both indices) and about 60 % on calls. The bought leg was itself in profit at the close before expiry day in 6 to 13 of 46 cases.

## 7. Limits

a. The split into time and volatility uses calendar time, so a night is credited with a full night of decay and most of it is taken back under volatility. The two columns are read as one ("decay collected"). The split is an explanation, not a ledger.
b. Thirteen weeks; the comparability check of CARRY-1 flagged that two-hour moves in these weeks were larger than in the earlier 12 months. Whether the trade is underpaid in an ordinary period cannot be read from quotes, which begin 24 Aug.
c. Sums across the four index-sides in sections 3 and 5 are the engine's additions of printed lines.

## 8. What it says (engine's reading, not a verdict)

In these weeks the 0.30-delta, 1 %-wide spread collected less decay than the index movement cost, at every stage of life except in a few favourable stretches; no stage is reliably profitable. Losses are a few full-loss weeks on one side, not a slow giving back of profit: only 8 of 52 losers were ever ahead by half the credit at a close. Nights and the last two hours of expiry day lost on all four index-sides.

## 9. Output for the margin lane

`replay_positions_life1_2026-12-17.csv`, 184 rows, sha256 `ce148d9c241c34536c4e69f982a46a1221ecc313a69e15b7e410686943b44211`, made from this run; legs, lot size, open and close time; no price. Two SENSEX entries (week of 24 Sep, 2 sessions left) opened at 10:10 because no run was stored at 10:00.
