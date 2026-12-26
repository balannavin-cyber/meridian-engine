<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/engine_q1r_access_record_addendum33_2026-12-24.md -->

# Engine Q1-R access record, addendum 33 (Thu 24 Dec 2026, 11:28 IST, from the operator's pasted box output of 11:26 IST)

**CHAIN-STORE (entry in addendum 32): the copy is complete and verified. No reserved day was read. No result was computed.**

| Item | Record |
|---|---|
| Code | `run_chain_store.py` (`CHAINSTORE-v1`), `main` at `1373792` (PR #114); box test `CHAINSTORE PASS (3/3 cells; mutants caught 44/44)` |
| Probe, 10:08 IST | NIFTY 13 weeks, 59 days, 26 Aug to 23 Nov 2026; SENSEX 13 weeks, 59 days, 28 Aug to 26 Nov 2026; `PROBE OK` |
| Copy | Started 10:09:30 IST, last week written 11:08:39 IST, in market hours on the operator's word of 09:48 IST |
| Reads | 292 queries as `merdian_ro`, 1,109 s of query time, longest 6.8 s (limit 12 s); waited 35 minutes for the quiet part of cycles; no slow query, no stop |
| Written | 26 files in `runtime/chain_store/` on the production box (13 an index) and `INDEX.json`; log line `COMPLETE` |
| Proof (`--verify`, file only) | NIFTY 115 of 115 stored positions' paths equal the store, row for row; SENSEX 117 of 117; weeks 13 of 13 on each; `VERIFIED` |
| Box during the run | 1,805 to 1,931 MB available, load 0.42 to 0.70 at the look-ins |
| Reserved days | None read: the tool refuses any day at or after the window's end (NIFTY 27 Nov, SENSEX 1 Dec 2026) and every day passes `refuse_reserved`. The last days read are NIFTY 23 Nov and SENSEX 26 Nov |

The 115 and 117 are every stored position of each index (the 92 chosen by delta and the wall positions).

The files stay on the box. They hold quotes of used weeks only. Later tests that read them are file-only and need no further access entry for these weeks.
