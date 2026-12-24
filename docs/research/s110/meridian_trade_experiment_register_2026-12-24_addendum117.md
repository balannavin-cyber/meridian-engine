<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_experiment_register_2026-12-24_addendum117.md -->

# MERIDIAN TRADE experiment register, addendum 117 (Thu 24 Dec 2026, 10:42 IST, read from the clock)

**MP-1PM, the managed position with the next sale made at the moment of a pull-back: registered, built and tested. Not frozen, not run. CHAIN-STORE: merged, tested on the box, probe clean, copy running.**

## 1. CHAIN-STORE (access addendum 32), state at 10:10 IST

| Step | Result |
|---|---|
| Pull request #114 (`s110-chainstore`: CHAIN-STORE and MP-1P) | Merged by the operator with a merge commit; `main` at `1373792` |
| Box | Pulled to `1373792` at 10:07 IST; 1,905 MB available, load 0.68 |
| Test on the box | `CHAINSTORE PASS (3/3 cells; mutants caught 44/44)` |
| Probe, 10:08 IST | 13 weeks an index, 59 days each (NIFTY 26 Aug to 23 Nov, SENSEX 28 Aug to 26 Nov); one day timed: 2 queries, 8.0 s, longest 4.6 s; `PROBE OK` |
| Copy | Started 10:09:30 IST in the background, in market hours on the operator's word of 09:48 IST. About 236 queries, expected about 50 minutes |

The copy's end, and the `--verify` result, are to be recorded when the operator pastes them.

## 2. MP-1PM

MP-1P (addendum 116) can judge a pull-back once a day, at 10:00. Operator, 09:48 IST, on that limit: "so lets get it, check resources and safely get tthem". With the chain store on file a sale can be made at any 5-minute checkpoint, in strikes chosen then.

The definition is `meridian_trade_MP1PM_pullback_at_the_moment_v0.1_FOR_FREEZE_2026-12-24.md`, sha256 `802763ab402db4702c377a9834edfa006dafe422e925eaea37465fed0029986d`. The script refuses to run on any other text. It becomes a frozen test only by the operator's word, before the run.

| Field | Entry |
|---|---|
| Kind | Exploratory. The thirteen used weeks. File only: stored paths, the chain store, margin by day. No database, no reserved day |
| Question | If a winning side is sold again at the moment the index has pulled back, in strikes chosen then, what do the same thirteen weeks give? |
| Arms | ONE-H50 (MP-1's, the reference), PBM (after a harvest, the sale is made at the first checkpoint showing a pull-back), NS (no second sale of a stopped side), PBM-NS |
| The pull-back sale | Watched after the harvest at every stored checkpoint from 10:00 to 15:00 on sessions before expiry day. The stored positions' own 0.30-delta spread, chosen from that checkpoint's quotes. Made at the first checkpoint where the index has come back 0.5 of a day's move or more from its best point since the last sale on that side |
| Fixed before any result | The line 0.5, the hours, the 0.30 delta, the margin rule, seven expectations |
| Code | `run_mp1pm.py` (`MP1PM-v1`), `tests/test_mp1pm.py` |
| Test | `MP1PM PASS (5/5 cells; mutants caught 87/87)` on Python 3.10 and 3.13, in the sandbox. Beside it, unchanged: MP1 32/32, MP1P 39/39, CHAINSTORE 44/44 |
| Depends on | The chain store complete and verified. The run checks this itself: every stored path given back, and the stored strikes chosen at every stored entry (92 of 92 an index) |
| Status | **Not frozen. Not run.** |

## 3. How it stands beside MP-1P

MP-1P stays as registered: a file-only look at the stored 10:00 sales, sold or not sold by where the index stood. MP-1PM makes the sale at the pull-back itself. The two can be frozen and run together or apart; neither reads the other's result.

## 4. One thing found while building

The spread rule gives the same strikes whatever the length of time to expiry it is handed, because the delta is formed from the option's own price. So a fault planted in that figure cannot be caught by any test, and it was taken out of the list of planted faults. It is noted here so the count (87) is not read as a dropped check.
