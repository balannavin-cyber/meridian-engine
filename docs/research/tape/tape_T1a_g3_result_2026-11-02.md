# Tape T1a - G3 result on live day 1 (2026-11-02)

Source: `process_day` run on Local (engine main a1636b9), `--verify-manifest`, outputs in `C:\tape_data\out_2026-11-02` (tape_minute.csv, g3_report.json/.txt, run_manifest.json).

## Verdict
- G3 PASS on both symbols.
  - NIFTY: 99.43 % classified 09:15-10:00 (gate 50 %), 99.56 % after 10:00 (gate 70 %). 98,777 / 611,075 option deltas.
  - SENSEX: 99.87 % early, 99.96 % late. 102,459 / 604,905 option deltas.
- Invariants OK: rows sum equals volume span (NIFTY 10,944,336,325; SENSEX 314,471,460); every packet accounted (NIFTY 2,214,447; SENSEX 1,566,746). Manifest verified, 166 files, 0 unknown/bad files.

## Rule mix (share of volume)
| Rule | NIFTY | SENSEX |
|---|---|---|
| above ask / below bid | 91.9 % | 78.7 % |
| inside spread, by mid | 5.8 % | 20.3 % |
| tick test | 2.0 % | 0.8 % |
| gap volume (reconnect) | 0.31 % | 0.26 % |
| no quote | 0.01 % | 0.02 % |

- SENSEX leans on the mid rule for about a fifth of volume (wider spreads). Its sign is weaker than NIFTY's. Keep this in mind when reading H-A per symbol.
- Buy and sell are near 50/50 in every hour group, as expected for an unsigned aggregate.

## Gap handling
- The 96 s feed gap (11:00-12:00 hour) is carried as GAP_VOLUME: NIFTY 34.0 M contracts, SENSEX 0.83 M. Including gap volume, the worst hour is still 95.8 % classified. No gap volume in any other hour group.
- Exclusions are small and explained: pre-09:15 stale_date (NIFTY 83, SENSEX 22) and volume_regression (NIFTY 172 pre-09:15, 1 in 09:15-10:00).

## Open items
- G2 (strict "no gap > 60 s"): not met, one 96 s gap, external cause (Kite 502 and handshake timeouts, about 59 s dead-connection detection). Recommended: accept in substance. Operator ruling pending.
- daily_report counts (disconnects 9, reconnects 2) do not reconcile with the processor's control-line events (8 disconnects, 6 reconnects, 3 connects). Probably definitional. Check before citing daily_report counts as gate evidence.
- G3 measures classification coverage only, not sign accuracy. Accuracy has no ground truth in this data. Any contemporaneous check of sign against price must be defined and hashed before it runs (pre-registration v0.2 scoring rule).
