# Engine lane: accesses to Q1-R sample days, addendum 8

**Written:** Mon 2026-12-14 08:33 IST, engine session S110. Continues `claude/engine_q1r_access_record_addendum7_2026-12-12.md`. Earlier records are unchanged.

Reserved index-days in force: NIFTY 27, 30 Nov, 1, 4, 7, 8, 11, 14 Dec; SENSEX 1, 2, 3, 8, 9, 10 Dec. Next expiries: NIFTY 15 Dec (controls 11 and 14 Dec), SENSEX 17 Dec (controls 15 and 16 Dec).

## 1. A disclosure, not an engine read (recorded late)

**Sun 13 Dec, 19:46 IST.** While giving strikes for a margin reading, the operator wrote in chat and showed in two broker screenshots the Friday closes: NIFTY of **11 Dec** (a reserved NIFTY day) and SENSEX of 11 Dec (a free SENSEX day), and the December margin of two put spreads on the 15 Dec and 17 Dec expiries. The engine did not ask for an index level and made no read. The figures are in the conversation record and in `claude/rulings_s110_2026-12-13_part2.md` context only as margin inputs. They were used for one thing: to choose strikes for a margin snapshot. They entered no experiment, no rule and no threshold. The engine said on 13 Dec it would record this and did so only now.

Effect on Q1-R: an index level of a reserved day is known to the engine and the operator outside the study. No option quote, gamma, pin or wall of that day was read. To be stated in the Q1-R run record.

## 2. Reads of unreserved days since addendum 7 (for completeness; no entry was required)

X1, CHK-1, X1c, X4/X3/R3, DIAG-1, PA-1 and PA-1a read NIFTY days to 26 Nov and SENSEX days to 30 Nov only. Their cycle lists refuse any reserved day before a price is read (`replay_situations.refuse_reserved`, asserted by tests).

## 3. Entered before it is run

| # | When | Who runs it | Read | Returns | Reserved day touched |
|---|---|---|---|---|---|
| 8.1 | Mon 14 Dec, about 09:25 IST | Operator, SQL editor | `cycle_health` rows of the two gross-pin rule cards (`v_gex_pin_gross:NIFTY`, `v_gex_pin_gross:SENSEX`) for 14 Dec: product, cycle time, status, reason | Statuses and reason text only. The card judges shape and freshness (rows per symbol, expiries, age); it holds no strike, share or price | NIFTY 14 Dec, statuses only |
| 8.2 | Mon 14 Dec, after the close | Operator, SQL editor | `gross_pin_parity_log` for SENSEX 14 Dec: counts of rows by the four equality flags and `comparable` | Counts of flags | None (SENSEX 14 Dec is free by the engine's record; the job writes no NIFTY row today) |
| 8.3 | Mon 14 Dec, after the close | Operator, SQL editor | `written_at` on today's tape label and wall rows: counts, and the lag from the grid time, per index | Counts and times | NIFTY 14 Dec, counts and times only |

If the reason text of 8.1 is found to carry a strike or a price, the operator does not paste it and says so.
