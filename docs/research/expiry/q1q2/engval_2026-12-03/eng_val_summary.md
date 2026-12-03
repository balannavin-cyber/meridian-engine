# Engineering validation on seen days: inputs, gates, the vendor pin, sources

Mid prices behind the quote filter. Seen days only; an iterated engineering check, not a prospective test.
Lines: E1 pin on >= 95 % of runs; E2 pin unchanged on >= 90 % of quote-noise draws; E3 a gate changes or removes the pin on <= 5 % of runs; E4 own pin = vendor pin on >= 90 % of control-day runs; E5 sources.

## Inputs and gates

| Index | Source | Kind | Band | Runs | Pin on (E1) | Usable legs | Both legs | OI on solved strikes | Near-ties | Margin | Noise: pin unchanged, draws (E2) | G1 floor: legs removed / exposure median, max / pin changed+removed (E3) | G2 sensitivity: same (E3) | Own = vendor pin, runs (E4 on control) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| NIFTY | hocs | expiry | A | 246 | 1.00 meets | 0.99 | 0.88 | 1.00 | 27 | 0.74 | 1.00, 1752 meets | 6128 of 21962 / 0.016, 0.028 / 0+0 of 246 meets | 4274 of 21962 / 0.004, 0.013 / 0+0 of 246 meets | 1.00, 219  |
| NIFTY | hocs | expiry | B | 188 | 1.00 meets | 0.99 | 0.86 | 1.00 | 19 | 0.78 | 1.00, 1352 meets | 6283 of 16656 / 0.026, 0.051 / 0+0 of 188 meets | 6014 of 16656 / 0.009, 0.026 / 0+0 of 188 meets | 1.00, 168  |
| NIFTY | hocs | expiry | C | 102 | 1.00 meets | 0.99 | 0.76 | 1.00 | 7 | 0.69 | 1.00, 760 meets | 4204 of 8537 / 0.051, 0.134 / 0+0 of 102 meets | 4732 of 8537 / 0.020, 0.075 / 0+0 of 102 meets | 0.99, 94  |
| NIFTY | hocs | expiry | D | 44 | 1.00 meets | 0.90 | 0.52 | 0.99 | 2 | 0.33 | 0.99, 336 meets | 1692 of 3046 / 0.640, 0.942 / 3+0 of 44 MISSES | 2278 of 3046 / 0.182, 1.000 / 13+0 of 44 MISSES | 0.90, 40  |
| NIFTY | hocs | control | A | 514 | 1.00 meets | 0.99 | 0.95 | 1.00 | 64 | 0.82 | 1.00, 3600 meets | 106 of 47610 / 0.000, 0.004 / 0+0 of 514 meets | 376 of 47610 / 0.000, 0.000 / 0+0 of 514 meets | 1.00, 448 meets |
| NIFTY | hocs | control | B | 330 | 1.00 meets | 1.00 | 0.96 | 1.00 | 72 | 0.84 | 1.00, 2064 meets | 137 of 30760 / 0.000, 0.003 / 0+0 of 330 meets | 266 of 30760 / 0.000, 0.000 / 0+0 of 330 meets | 1.00, 258 meets |
| NIFTY | hocs | control | C | 182 | 1.00 meets | 1.00 | 0.96 | 1.00 | 13 | 0.83 | 1.00, 1352 meets | 117 of 16955 / 0.000, 0.003 / 0+0 of 182 meets | 121 of 16955 / 0.000, 0.000 / 0+0 of 182 meets | 1.00, 166 meets |
| NIFTY | hocs | control | D | 78 | 1.00 meets | 0.99 | 0.95 | 1.00 | 18 | 0.87 | 1.00, 480 meets | 101 of 7245 / 0.000, 0.003 / 0+0 of 78 meets | 75 of 7245 / 0.000, 0.001 / 0+0 of 78 meets | 1.00, 57 meets |
| NIFTY | ocs | expiry | A | 376 | 1.00 meets | 0.99 | 0.87 | 1.00 | 55 | 0.79 | 1.00, 2568 meets | 8117 of 33383 / 0.013, 0.028 / 0+0 of 376 meets | 5487 of 33383 / 0.003, 0.012 / 0+0 of 376 meets | 1.00, 319  |
| NIFTY | ocs | expiry | B | 288 | 1.00 meets | 0.99 | 0.86 | 1.00 | 41 | 0.80 | 1.00, 1976 meets | 8043 of 25415 / 0.017, 0.033 / 0+0 of 288 meets | 7076 of 25415 / 0.006, 0.016 / 0+0 of 288 meets | 1.00, 245  |
| NIFTY | ocs | expiry | C | 144 | 1.00 meets | 0.99 | 0.81 | 1.00 | 12 | 0.75 | 1.00, 1056 meets | 5065 of 12367 / 0.025, 0.070 / 0+0 of 144 meets | 5252 of 12367 / 0.012, 0.027 / 0+0 of 144 meets | 1.00, 130  |
| NIFTY | ocs | expiry | D | 60 | 1.00 meets | 0.96 | 0.65 | 1.00 | 4 | 0.69 | 1.00, 448 meets | 2266 of 4660 / 0.045, 0.104 / 0+0 of 60 meets | 2462 of 4660 / 0.020, 0.041 / 0+0 of 60 meets | 0.87, 55  |
| NIFTY | ocs | expiry | E | 24 | 0.96 meets | 0.79 | 0.39 | 0.92 | 0 | 0.28 | 1.00, 184 meets | 687 of 1342 / 0.328, 0.978 / 2+0 of 23 MISSES | 950 of 1342 / 0.118, 1.000 / 11+0 of 23 MISSES | 0.52, 23  |
| NIFTY | ocs | control | A | 767 | 1.00 meets | 0.99 | 0.88 | 1.00 | 96 | 0.78 | 1.00, 5368 meets | 973 of 68085 / 0.000, 0.005 / 0+0 of 767 meets | 989 of 68085 / 0.000, 0.001 / 0+0 of 767 meets | 1.00, 665 meets |
| NIFTY | ocs | control | B | 576 | 1.00 meets | 0.99 | 0.90 | 1.00 | 46 | 0.77 | 1.00, 4240 meets | 765 of 51654 / 0.000, 0.005 / 0+0 of 576 meets | 795 of 51654 / 0.000, 0.001 / 0+0 of 576 meets | 1.00, 527 meets |
| NIFTY | ocs | control | C | 288 | 1.00 meets | 0.99 | 0.90 | 1.00 | 30 | 0.78 | 1.00, 2064 meets | 696 of 25794 / 0.000, 0.007 / 0+0 of 288 meets | 415 of 25794 / 0.000, 0.001 / 0+0 of 288 meets | 1.00, 258 meets |
| NIFTY | ocs | control | D | 120 | 1.00 meets | 0.99 | 0.88 | 1.00 | 8 | 0.78 | 1.00, 896 meets | 394 of 10667 / 0.001, 0.006 / 0+0 of 120 meets | 209 of 10667 / 0.000, 0.001 / 0+0 of 120 meets | 1.00, 112 meets |
| NIFTY | ocs | control | E | 48 | 1.00 meets | 0.99 | 0.88 | 1.00 | 1 | 0.79 | 1.00, 376 meets | 192 of 4271 / 0.001, 0.007 / 0+0 of 48 meets | 104 of 4271 / 0.000, 0.002 / 0+0 of 48 meets | 0.98, 46 meets |
| SENSEX | hocs | expiry | A | 240 | 1.00 meets | 0.92 | 0.62 | 1.00 | 16 | 0.76 | 1.00, 1792 meets | 948 of 29510 / 0.000, 0.002 / 0+0 of 240 meets | 315 of 29510 / 0.000, 0.000 / 0+0 of 240 meets | 1.00, 221  |
| SENSEX | hocs | expiry | B | 180 | 1.00 meets | 0.92 | 0.63 | 1.00 | 23 | 0.80 | 1.00, 1256 meets | 2666 of 22287 / 0.000, 0.010 / 0+0 of 180 meets | 1581 of 22287 / 0.000, 0.004 / 0+0 of 180 meets | 1.00, 152  |
| SENSEX | hocs | expiry | C | 95 | 1.00 meets | 0.92 | 0.59 | 1.00 | 12 | 0.76 | 1.00, 664 meets | 3577 of 11446 / 0.006, 0.025 / 0+0 of 95 meets | 2742 of 11446 / 0.001, 0.011 / 0+0 of 95 meets | 1.00, 83  |
| SENSEX | hocs | expiry | D | 39 | 1.00 meets | 0.83 | 0.43 | 0.98 | 3 | 0.47 | 1.00, 288 meets | 2206 of 3863 / 0.076, 0.775 / 1+0 of 39 meets | 2414 of 3863 / 0.034, 1.000 / 3+0 of 39 MISSES | 0.65, 34  |
| SENSEX | hocs | control | A | 414 | 1.00 meets | 0.91 | 0.63 | 1.00 | 56 | 0.77 | 1.00, 2864 meets | 0 of 51426 / 0.000, 0.000 / 0+0 of 414 meets | 76 of 51426 / 0.000, 0.000 / 0+0 of 414 meets | 1.00, 354 meets |
| SENSEX | hocs | control | B | 298 | 1.00 meets | 0.92 | 0.67 | 1.00 | 55 | 0.77 | 1.00, 1944 meets | 0 of 37836 / 0.000, 0.000 / 0+0 of 298 meets | 65 of 37836 / 0.000, 0.000 / 0+0 of 298 meets | 1.00, 239 meets |
| SENSEX | hocs | control | C | 170 | 1.00 meets | 0.93 | 0.68 | 1.00 | 15 | 0.77 | 1.00, 1240 meets | 6 of 21692 / 0.000, 0.000 / 0+0 of 170 meets | 51 of 21692 / 0.000, 0.000 / 0+0 of 170 meets | 0.99, 155 meets |
| SENSEX | hocs | control | D | 74 | 1.00 meets | 0.93 | 0.68 | 1.00 | 5 | 0.78 | 1.00, 552 meets | 18 of 9451 / 0.000, 0.000 / 0+0 of 74 meets | 22 of 9451 / 0.000, 0.000 / 0+0 of 74 meets | 1.00, 69 meets |
| SENSEX | ocs | expiry | A | 384 | 1.00 meets | 0.93 | 0.64 | 1.00 | 99 | 0.87 | 1.00, 2280 meets | 2648 of 48157 / 0.000, 0.004 / 0+0 of 384 meets | 597 of 48157 / 0.000, 0.001 / 0+0 of 384 meets | 1.00, 282  |
| SENSEX | ocs | expiry | B | 288 | 1.00 meets | 0.95 | 0.65 | 1.00 | 51 | 0.86 | 1.00, 1896 meets | 3744 of 36295 / 0.001, 0.009 / 0+0 of 288 meets | 1402 of 36295 / 0.000, 0.002 / 0+0 of 288 meets | 1.00, 235  |
| SENSEX | ocs | expiry | C | 144 | 1.00 meets | 0.95 | 0.61 | 1.00 | 22 | 0.86 | 1.00, 976 meets | 4202 of 17741 / 0.003, 0.019 / 0+0 of 144 meets | 3046 of 17741 / 0.001, 0.007 / 0+0 of 144 meets | 1.00, 119  |
| SENSEX | ocs | expiry | D | 60 | 1.00 meets | 0.94 | 0.53 | 1.00 | 12 | 0.86 | 1.00, 384 meets | 2800 of 6985 / 0.006, 0.036 / 0+0 of 60 meets | 2507 of 6985 / 0.003, 0.020 / 0+0 of 60 meets | 0.96, 46  |
| SENSEX | ocs | expiry | E | 24 | 1.00 meets | 0.82 | 0.34 | 0.97 | 2 | 0.70 | 0.98, 176 meets | 1319 of 2179 / 0.085, 0.999 / 4+0 of 24 MISSES | 1391 of 2179 / 0.083, 1.000 / 9+0 of 24 MISSES | 0.59, 22  |
| SENSEX | ocs | control | A | 727 | 1.00 meets | 0.91 | 0.61 | 1.00 | 94 | 0.79 | 1.00, 5064 meets | 0 of 89770 / 0.000, 0.000 / 0+0 of 727 meets | 169 of 89770 / 0.000, 0.000 / 0+0 of 727 meets | 1.00, 624 meets |
| SENSEX | ocs | control | B | 552 | 1.00 meets | 0.93 | 0.64 | 1.00 | 64 | 0.79 | 1.00, 3904 meets | 2 of 69355 / 0.000, 0.000 / 0+0 of 552 meets | 162 of 69355 / 0.000, 0.000 / 0+0 of 552 meets | 1.00, 486 meets |
| SENSEX | ocs | control | C | 276 | 1.00 meets | 0.93 | 0.64 | 1.00 | 23 | 0.77 | 1.00, 2024 meets | 0 of 34625 / 0.000, 0.000 / 0+0 of 276 meets | 108 of 34625 / 0.000, 0.000 / 0+0 of 276 meets | 1.00, 251 meets |
| SENSEX | ocs | control | D | 115 | 1.00 meets | 0.93 | 0.65 | 1.00 | 11 | 0.79 | 1.00, 832 meets | 0 of 14488 / 0.000, 0.000 / 0+0 of 115 meets | 48 of 14488 / 0.000, 0.000 / 0+0 of 115 meets | 1.00, 104 meets |
| SENSEX | ocs | control | E | 46 | 1.00 meets | 0.94 | 0.65 | 1.00 | 5 | 0.79 | 1.00, 328 meets | 6 of 5818 / 0.000, 0.000 / 0+0 of 46 meets | 19 of 5818 / 0.000, 0.000 / 0+0 of 46 meets | 1.00, 41 meets |

## Sources (last trade against the snapshot mid, time-matched)

| Index | Pair | Days | Band | Paired runs | Median gamma gap R2 (n) | Pin the same (n, not near-tie) | E5 |
|---|---|---|---|---|---|---|---|
| NIFTY | bars_vs_snapshot_mid | 2026-03-24, 2026-03-23 | A | 35 | 0.010 (35) | 1.00 (24) | meets |
| NIFTY | bars_vs_snapshot_mid | 2026-03-24, 2026-03-23 | B | 24 | 0.009 (24) | 1.00 (24) | meets |
| NIFTY | bars_vs_snapshot_mid | 2026-03-24, 2026-03-23 | C | 7 | 0.011 (7) | 1.00 (7) | meets |
| NIFTY | bars_vs_snapshot_mid | 2026-03-24, 2026-03-23 | D | 3 | 0.009 (3) | 1.00 (2) | meets |
| NIFTY | fyers_vs_snapshot_mid | 2026-06-01, 2026-06-02, 2026-08-26, 2026-08-28 | A | 125 | 0.021 (125) | 1.00 (111) | meets |
| NIFTY | fyers_vs_snapshot_mid | 2026-06-01, 2026-06-02, 2026-08-26, 2026-08-28 | B | 95 | 0.017 (95) | 0.99 (84) | meets |
| NIFTY | fyers_vs_snapshot_mid | 2026-06-01, 2026-06-02, 2026-08-26, 2026-08-28 | C | 48 | 0.016 (48) | 0.98 (46) | meets |
| NIFTY | fyers_vs_snapshot_mid | 2026-06-01, 2026-06-02, 2026-08-26, 2026-08-28 | D | 20 | 0.030 (16) | 0.94 (16) | meets |
| NIFTY | fyers_vs_snapshot_mid | 2026-06-01, 2026-06-02, 2026-08-26, 2026-08-28 | E | 2 | 0.019 (2) | 1.00 (2) | meets |
| SENSEX | bars_vs_snapshot_mid | 2026-03-25, 2026-03-23, 2026-03-24 | A | 67 | 0.008 (67) | 1.00 (36) | meets |
| SENSEX | bars_vs_snapshot_mid | 2026-03-25, 2026-03-23, 2026-03-24 | B | 47 | 0.008 (47) | 1.00 (37) | meets |
| SENSEX | bars_vs_snapshot_mid | 2026-03-25, 2026-03-23, 2026-03-24 | C | 19 | 0.017 (19) | 1.00 (17) | meets |
| SENSEX | bars_vs_snapshot_mid | 2026-03-25, 2026-03-23, 2026-03-24 | D | 7 | 0.081 (5) | 1.00 (7) | meets |
| SENSEX | fyers_vs_snapshot_mid | 2026-06-01, 2026-06-02, 2026-08-26, 2026-08-28 | A | 126 | 0.012 (126) | 1.00 (117) | meets |
| SENSEX | fyers_vs_snapshot_mid | 2026-06-01, 2026-06-02, 2026-08-26, 2026-08-28 | B | 96 | 0.011 (96) | 1.00 (91) | meets |
| SENSEX | fyers_vs_snapshot_mid | 2026-06-01, 2026-06-02, 2026-08-26, 2026-08-28 | C | 48 | 0.012 (48) | 1.00 (41) | meets |
| SENSEX | fyers_vs_snapshot_mid | 2026-06-01, 2026-06-02, 2026-08-26, 2026-08-28 | D | 20 | 0.020 (20) | 1.00 (19) | meets |
| SENSEX | fyers_vs_snapshot_mid | 2026-06-01, 2026-06-02, 2026-08-26, 2026-08-28 | E | 2 | 0.027 (2) | 1.00 (2) | meets |
