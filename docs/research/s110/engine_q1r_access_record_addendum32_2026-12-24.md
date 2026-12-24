<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/engine_q1r_access_record_addendum32_2026-12-24.md -->

# Q1-R access register — addendum 32 (24 Dec 2026)

**Written:** Thu 24 Dec 2026, 10:00 IST, read from the clock (engine lane, S110), **before** the read below.

| Field | Entry |
|---|---|
| Purpose | CHAIN-STORE: copy the thirteen weeks' option quotes from the database into files on the box, so that a replay can open a position at any 5-minute checkpoint and not only at 10:00. It computes no result. Asked for by the operator at 09:48 IST: "so lets get it, check resources and safely get tthem" |
| Script | `run_chain_store.py`, version `CHAINSTORE-v1`; `tests/test_chain_store.py` (3 cells, 44 planted faults, all caught on Python 3.10 and 3.13) |
| Index-days read | NIFTY 24 Aug to 26 Nov 2026; SENSEX 24 Aug to 30 Nov 2026 (SENSEX 27 and 30 Nov are free days). The thirteen complete weekly cycles an index that the stored baseline paths were built from. **No reserved index-day** |
| How that is enforced | The weeks come from `run_x4_x3.cycles_of`, which stops at `run_x1_put_wall.WINDOW_END` and calls `replay_situations.refuse_reserved` on every day. The script checks every day again before a week is fetched (`allowed`): a day at or after the window's end, or a reserved day, ends the run before any query. Both refusals are tested with planted faults |
| Tables | `option_chain_snapshots` (run id, time, index level; bid and ask of puts and calls within 5 % of the week's lowest and highest index, front expiry only), through the existing loader `run_co1_overlay.week_data`, unchanged. Small reads: `gamma_metrics` (the list of weeks), `trading_calendar`, `expiry_contract_stop`, `contract_lot_sizes`, `trade_charge_rates`. Read-only, as `merdian_ro` through `bin/roq.sh` |
| Tape | Not read |
| What leaves the box | The printed log: counts, times and sizes. No quote, index level or strike. The week files stay in `runtime/chain_store/` on the box |
| Check on the copy | `--verify`, file only: every stored baseline position's path is rebuilt from the store and compared with the stored path, row for row. Each week is also read back and compared with what the database gave before it is written |

## The run in market hours (the operator's exception)

The rule is that research reads of the database run outside market hours. The operator asked for this one now, with a resource check. The conditions the script keeps, all tested:

| Condition | Value |
|---|---|
| Queries | One at a time, each bounded to one index, one expiry and one day; the reader's own 30-second statement limit |
| When a query may start | In market hours (weekdays 08:30 to 15:55 IST): only from 2 min 20 s to 4 min 20 s after each 5-minute mark, after the live cycle's own work is done. A query can therefore not run across a mark |
| The box | 800 MB of memory available and a 1-minute load of 2.0 or less before each query; otherwise it waits 30 s, and after ten waits it stops. The caller sets `ulimit -v 700000`, lowest CPU and disk priority |
| A slow database | A query over 12 s makes it sit out the next cycle; three in a row stop the run; a failed query stops it |
| Stopping and resuming | A week is written whole or not at all. A stopped run keeps its weeks and resumes with the same command |
| Before the run | `--probe`: the list of weeks and one timed day; it says PROBE SLOW and the run is not started in market hours if any query took over 12 s |
