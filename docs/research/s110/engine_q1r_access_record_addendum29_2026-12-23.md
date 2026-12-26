<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/engine_q1r_access_record_addendum29_2026-12-23.md -->

# Q1-R access register — addendum 29 (23 Dec 2026)

**Written:** Wed 23 Dec 2026. Clock read 11:23 IST (engine lane, S110). Part A is written **after** the access it records. Part B is written **before** the reads it covers. Not yet in git.

## Part A. Reserved-day figures seen by the engine without an entry (found 23 Dec)

| Field | Entry |
|---|---|
| What happened | On Tue 22 Dec the operator pasted Marketview Board tiles into the engine conversation and asked for them to be explained. The engine explained them and compared one day with the other. No entry was made first, and the engine did not stop |
| Index-days | **NIFTY 21 Dec 2026** (tiles as of about 15:10) and **NIFTY 22 Dec 2026** (tiles as of about 09:35, the expiry morning). Both are reserved |
| How the index was identified | Found on 23 Dec when the fix lane asked which index the figures belonged to. A zero-delta level in the 21 Dec tiles is at NIFTY's scale, and 22 Dec was shown as an expiry day, which is NIFTY's Tuesday |
| Kinds of figure seen | Hedge per 1 % (net gamma); the two drift tiles (time and volatility); net, call and put DEX; the "at pre-open" and "since 08:30" split of DEX; the zero-delta level (21 Dec only); open quantity; and, from the Concentration tiles, HHI, top-5 share and the largest strike's share (day not recorded). **No figure is repeated here** |
| Not seen | The index level through either day, any option price, any strike's open interest, the pin, the walls, the day's range or close. The engine asked the operator for that morning's index level, pin and walls; he did not send them |
| Rule broken | Access addendum 25: for a reserved index-day the engine stops, records what kind of figure was seen and repeats none of it. The engine did neither at the time |
| Where the figures now stand | In the engine conversation of 22 Dec. Two of them (the "since 08:30" values for the two days) were also written by the engine into its relay to the fix lane on 23 Dec and now stand, rounded, in `claude/fix/fix_lane_register_v0.2_2026-12-23.md` (item FX-51) |
| Asked of the fix lane | Replace those two values in its register by the words "two near-equal values on two reserved NIFTY days", and write no reserved-day figure for FX-51 until after the Q1-R look |
| For the expiry lane and the operator to rule | Whether NIFTY 21 and 22 Dec are still usable by the engine in Q1-R, given that it has seen positioning figures (not outcomes) for both |
| What the engine does from now | A pasted Board figure is checked for its index and date before it is read. On a reserved index-day the engine stops and says so |

## Part B. Fix lane batch 2 (entered before it runs)

| Field | Entry |
|---|---|
| Purpose | Fix-lane checks for register items FX-11, FX-12, FX-14, FX-18 and FX-19 (`claude/fix/FIX1_checking_pass_2026-12-19.md`, section 4, batch 2) |
| Who runs it | The operator, with the fix lane. The engine sees only the fix lane's summary |
| 2.1 (FX-11) | `eod_health_check.log`: the lines with VERDICT, [FAIL] or [WARN] from the run of 15 Dec, which judged Mon 14 Dec (**NIFTY reserved**) |
| 2.2 (FX-12) | `cycle_health`: product and status at the 09:15 and 09:20 cycles, 14 to 18 Dec, futures-OI and tape products (NIFTY 14, 15, 18 Dec and SENSEX 15, 16, 17 Dec are reserved) |
| 2.3 (FX-14) | Minutes or cycles present per day, 16 and 17 Dec, futures OI and tape (**SENSEX reserved** both days) |
| 2.4 (FX-18) | Breadth row count for 3 Dec (**SENSEX reserved**; breadth holds counts of shares, no index value) |
| 2.5 (FX-19) | Runner statuses 15:05 to 15:30 on 7 Dec (**NIFTY reserved**) |
| What may be returned | Counts, times, product names, script names and statuses only. No price, index level, strike, open interest, greek or volatility. A log line that carries any of those is not pasted; its check name and verdict are written instead |
| When | Outside 08:30 to 15:55 IST on a trading day (the fix lane's own rule for database reads) |
