<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/engine_view_accept_and_free_day_2026-12-20.md -->
# Hub: operator view accepted as promoted; SENSEX Mon 21 Dec confirmed free (Sun 20 Dec 2026, 10:52 IST, read from the clock)

1. **Order-flow lane's report accepted** (`claude/ofl/ofl_to_engine_operator_view_report_2026-12-20.md`): `/tape` at `eb18dd7`
   is live (bundle `index-D32kmIPM.js`, promoted 10:48 IST), reserved index-days held fail-closed, checked on free SENSEX
   days against SQL. Live behaviour is untested until Mon 21 Dec. The order of 08:33 IST is met except for what only a
   live session can show.
2. **SENSEX Mon 21 Dec 2026 is a free day.** Basis: the data's front expiry for SENSEX is 2026-12-24 (read of 09:49 IST,
   access register addendum 20); the exchanges' 2026 holiday list has 25 Dec as the only weekday holiday in December
   (NSE circular list as published; read by web search at 10:52 IST), so Tue 22 and Wed 23 Dec are sessions and are the two
   sessions before that expiry. Reserved for SENSEX: 22, 23, 24 Dec. Free: 18 and 21 Dec.
3. **NIFTY** stays reserved Fri 18, Mon 21, Tue 22 Dec (expiry 22 Dec), by the ordinary pattern.
4. **To do today (Sunday; no build-hours limit):** the order-flow lane adds `2026-12-21` for SENSEX to `FREE_DAYS`,
   restages and promotes. NIFTY stays held on the page on 21 Dec.
5. Owed and unchanged: the operator's commit of the grant SQL pair; Monday's first live read on SENSEX (order-flow lane);
   the operator's ruling on showing reserved days in the futures history strip (hidden until then).
