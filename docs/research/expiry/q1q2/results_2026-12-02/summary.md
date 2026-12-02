# Q1 / Q2 / Q1-F run summary

Counts: excluded_d13 1, legs_no_w 578389, no_forward 174, no_spot 14, spot_carried 121, stale_dropped 1478077, thinned 540

## Q1 verdicts (index, gate, band)
| Index | Gate | Expiry days | A | B | C | D |
|---|---|---|---|---|---|---|
| NIFTY | a | 1 | NO VERDICT (floor) | NO VERDICT (floor) | NO VERDICT (floor) | NO VERDICT (floor) |
| NIFTY | b1 | 9 | NO VERDICT | NO VERDICT | COMPUTABLE, consistency only | NO VERDICT (NC1: P1 cannot see inconsistent prices in this band) |
| NIFTY | b3 | 12 | NO VERDICT | NO VERDICT | NO VERDICT | NO VERDICT |
| SENSEX | a | 1 | NO VERDICT (floor) | NO VERDICT (floor) | NO VERDICT (floor) | NO VERDICT (floor) |
| SENSEX | b1 | 8 | NOT COMPUTABLE | NOT COMPUTABLE | NOT COMPUTABLE | NO VERDICT |
| SENSEX | b3 | 12 | NOT COMPUTABLE | NOT COMPUTABLE | NOT COMPUTABLE | NO VERDICT |

## Q1-F verdicts (index, gate, band)
| Index | Gate | Expiry days | A | B | C | D |
|---|---|---|---|---|---|---|
| NIFTY | b2 | 13 | COMPUTABLE, consistency only | COMPUTABLE, consistency only | COMPUTABLE, consistency only | NO VERDICT |
| SENSEX | b2 | 12 | COMPUTABLE, consistency only | COMPUTABLE, consistency only | COMPUTABLE, consistency only | NO VERDICT |

Q1 combining: {"A": {"live_use": false, "history_route": false}, "B": {"live_use": false, "history_route": false}, "C": {"live_use": false, "history_route": false}, "D": {"live_use": false, "history_route": false}}

## Q2 (period R1, March to June)
- NIFTY: not a fixed clock (F: not a fixed clock; S: not a fixed clock); NC1 met True
- SENSEX: not a fixed clock (F: not a fixed clock; S: not a fixed clock); NC1 met True
