# Tape subscribed-band history (SENSEX ruling ±25, effective 2026-11-06)

Written Fri 2026-11-06 ~17:15 IST (MR-OFL4). Evidence: last/first `subscriptions_*.json` per day, journal SUBSCRIBE lines, daily reports, cycle row counts. No outcome computed.

Ruling (operator, 2026-11-05): SENSEX subscribed half-width 15 -> 25 listed strikes (CE and PE); NIFTY stays 20. Installed `9107c793f041` (engine main `9107c79`, branch `tape/sensex-band-25` head `ae2b10a`); effective Fri 2026-11-06. `GROW_THRESHOLD` = 12 (absolute, unchanged). Guard `subs-half-width`, mutants M-T0-SENSEX-HALF-15 / M-T0-NIFTY-HALF-25; T0 22/22 guards, 39/39 mutants x5 on retail box.

| Day | NIFTY strikes | SENSEX strikes (last file) | Re-centre (grow) |
|---|---|---|---|
| 11-02 | 41 | 31 (73000-76000), +-15 | none |
| 11-03 | 41 | 44 (74200-78500) | 09:01, d=13 |
| 11-04 | 41 | 31 (75400-78400) | none |
| 11-05 | 41 | 50 (75800-80700) | 09:01, d=19 |
| 11-06 | 41 (23550-25550) | 51 at 09:00 (76800-81800), +-25; 64 after 14:33 (76800-83100) | 14:33, d=13 (214 tokens = 4+82+128) |

Notes
- 11-03/11-05 09:01 grows explained by pre-open REST `kite.ltp()` centre vs websocket ATM (CC read of recorder.py:447-482); not a counting defect (TD-S105-NEW-6: 186 = 4+82+100).
- 11-06: the +-25 band absorbed the open (n_subscribed 188, no 09:01 grow); a mid-session grow at 14:33 followed a 13-strike ATM move. Absolute threshold 12 fires with 12 strikes of cover left at +-25. Unchanged by ruling.
- The scorer reads the subscribed window per cycle from the grow-only record; no v0.4 definition changes. Strikes added mid-day contribute present bins only.
- SENSEX clock-skew max ~3,580-3,590 s on 11-05 and 11-06 (median 0.8 s, verdict OK): a recurring ~1 h outlier on some instrument, not band-related. Housekeeping: identify the token.
- SENSEX contract ceilings were sized for 64 tokens (11-02); expect DEGRADED; reseed from measured days.
