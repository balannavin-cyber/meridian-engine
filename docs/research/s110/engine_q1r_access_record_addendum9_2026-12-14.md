# Engine lane: accesses to Q1-R sample days, addendum 9

**Written:** Mon 2026-12-14 09:49 IST, engine session S110. Continues addendum 8 of the same day. Earlier records are unchanged.

## 1. Reads run today as entered in addendum 8

| # | Run | Returned |
|---|---|---|
| 8.1 | 09:27 IST, operator, SQL editor | `cycle_health` for the two gross-pin cards: statuses and reason text only (MISSING "no row for scope"; CLOSED before the open). No strike or price in the text |

## 2. Further reads today, all counts, times and statuses (operator-run at the engine's request, 09:29 to 09:43 IST)

Entered here after the fact; each was stated to the operator as "counts, times and flags only" before it was run, and none returned a price, strike, gamma, pin or wall.

| Read | NIFTY 14 Dec (reserved) touched? | Returned |
|---|---|---|
| `gross_pin_parity_log` count for 14 Dec | No (SENSEX rows only) | runs, comparable, last run time |
| `v_gex_pin_gross`: rows, expiries, newest time per index | Yes | 1 row, 1 expiry, a time |
| The same as `service_role` | Yes | a row count and a time |
| `cycle_health` for `gex_strike_snapshots` and `option_chain_snapshots:SENSEX` | Yes (status only) | statuses; SENSEX row counts |
| `gex_strike_snapshots` SENSEX storage times; `cycle_health` write times | No | times and row counts |
| `option_chain_snapshots` SENSEX rows per run, 7 to 14 Dec | No NIFTY. SENSEX 8, 9, 10 Dec are reserved: **row counts only** | counts |
| Checker print (`check_contracts_shadow.py`, print only), all products | Yes | statuses and reasons; for `gex_strike_v2:NIFTY` a row count (118) |

## 3. A disclosure, not an engine read

**09:48 IST.** The operator pasted the text of the Board's Gamma river tile and asked for an explanation. The scale on it (index levels about 23,044 to 25,973) is NIFTY's. The pasted text holds the tile's axis labels over 30 sessions to 11 Dec: the lowest and highest index level on the price scale and the lowest and highest net-gamma figure on the gamma scale, with the session dates. That span includes reserved NIFTY days (27, 30 Nov; 1, 4, 7, 8, 11 Dec). No per-day value was given and the engine did not open the view.

Effect: two range ends of settled net gamma and of the index level over a span containing reserved days are in the conversation record. They are not attributed to any day. They entered no experiment, rule or threshold. To be stated in the Q1-R run record. The engine asked the operator to stay on the SENSEX view for the rest of the day.
