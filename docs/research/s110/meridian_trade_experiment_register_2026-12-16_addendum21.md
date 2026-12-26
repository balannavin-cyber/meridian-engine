<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_experiment_register_2026-12-16_addendum21.md -->
# MERIDIAN TRADE experiment register: addendum 21

Engine lane, S110. Written Wed 16 Dec 2026, 12:15 IST, before any run of PIN-1.

## Registered: PIN-1, does a firm pin mark a contained expiry?

| Item | Record |
|---|---|
| Frozen text | `meridian_trade_PIN1_firm_pin_containment_v1.1_FOR_FREEZE_2026-12-16.md`, sha256 `e6b15203d185344da01255a21e945e67ba11e5c07d1abfeee45b1f45ca074e15`. In git at `docs/research/s110/` with the script (patch `s110_pin1.patch`). Kept out of project knowledge for the budget |
| Rulings | S110-16-3, operator, 16 Dec 11:42 IST: "1. OK. Lets execute" (PIN-1 reframed from pin against at-the-money to firmness and containment). S110-16-4, operator, 16 Dec 12:09 IST: "freeze", on v1.1 |
| Consultant | Approved v1 with amendments A, B, C (16 Dec about 12:05 IST); all taken into v1.1; no threshold changed |
| Hypothesis | On expiry day at 10:00, the move to 15:15 in expected-move units is smaller when the textbook pin is FIRM (same strike on eight consecutive scheduled runs, lead 0.05 or more) than when it is not |
| Data | Window A: the pin study's run file of 21 Nov 2026, sha256 `305dc48d…cd9f`, sessions 2025-04-01 to 2026-03-30. No database read. No Q1-R day |
| Test | One-sided rank-sum at 5 %, per index, at least 10 expiries a group; a price-only QUIET benchmark must not explain it |
| Engine's expectation before any read | Not shown |
| Evidence status | A pass is a nomination. The later window is a replication, not independent confirmation |
| Why the question changed | The pin study of 21 Nov found no pin nearer the settle than the at-the-money strike in any bucket or hour; the operator ruled on it that day. PIN-1 does not reopen that |

## Readings made while building (none is a new parameter)

- R1: a session's previous session is the one before it in the file for that index.
- R2: when the first run of the eight is absent or invalid, the QUIET benchmark is UNKNOWN for that expiry; it stays in the FIRM and NOT FIRM groups and is left out of the four benchmark cells, counted.
- R3: the rank-sum p-value is the normal approximation with tie and continuity corrections.
- The "09:30 to 10:00 move" is reported only for the two 10:00 observations.

## Tests before the run

`tests/test_pin1.py`: 10 cells pass and 14 planted defects are caught, on Python 3.13 and 3.10 in the engine's sandbox, commit `60e5771`. One test cell (F2) was wrong as first written: it required every count to be unchanged by runs after one expiry's observation, but those runs lie before the next expiry's observation. The cell was corrected to what the text requires; the code under test was not changed for it.

## Q1-R

The Q1-R frozen text was re-read on 16 Dec. Its days begin 1 Dec 2026 and its section 9 says it will not settle whether the pin predicts price. PIN-1 shares neither its days nor its question.
