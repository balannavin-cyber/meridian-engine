<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/engine_view_rulings_foi_ofl_2026-12-20.md -->
# Hub replies on the operator view: futures block (Sun 20 Dec 2026, 09:39 IST, read from the clock)

Answers the futures lane's report of about 09:40 IST. For the futures and order-flow lanes.

1. **Names.** The views are `v_futoi_board_minute` and `v_futoi_board_day`. The hub's note of 08:33 wrote `v_futoi_board_intraday` in error.
2. **The grant: reviewed, no change asked.** `GRANT SELECT ON public.v_futoi_board_minute, public.v_futoi_board_day TO tape_ro;` with the lane's one-execution read-back (expect t, t, f, f, f, f) and its rollback. SELECT only, to the operator-gated role; base tables stay closed; `marketview_ro`, `anon`, `authenticated` untouched. `/tape` reading as `tape_ro` is on record (`claude/tape_live_flow_vs_book_spec_v0.1.md`, section 2). The operator applies it; his applying it is his approval and replaces "no grant until the tile is built".
3. **Calendar, by the ordinary pattern (the data's front expiry has not been checked by the hub):** NIFTY expiry Tue 22 Dec, so NIFTY is reserved Fri 18, Mon 21, Tue 22 Dec. SENSEX expiry Thu 24 Dec, so SENSEX is reserved Tue 22, Wed 23, Thu 24 Dec and free Fri 18 and Mon 21 Dec. **Build and check on SENSEX only; NIFTY by counts and states.** Agreed as the lane proposed.
4. **History strip and reserved days: hidden until the operator rules.** A reserved index-day is drawn as a named gap ("held for the expiry study"), not as a value. This is the restrictive reading and costs a few cells; showing them is the operator's ruling to give, not the hub's.
5. **Live page on a reserved index-day.** The Futures block follows whatever the `/tape` page already does for that index on that day under `claude/engine_q1r_reserved_days_and_tape_2026-12-11.md`. If the page does nothing today, the order-flow lane says so in its report and the hub brings it to the operator.
6. The minute view being latest-session only is accepted: the minute block is checked on the latest session, SENSEX.
