<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_experiment_register_2026-12-19_addendum51.md -->

# MERIDIAN TRADE experiment register, addendum 51: RAND-1 result

Engine lane, Sat 19 Dec 2026, written 12:37 IST. **EXPLORATORY: used weeks; 21 positions; description, not proof.** Recorded as it came. Nothing in ENTRY-1 changes.

## 1. Procedure

Frozen 12:12 IST (addendum 49). Run on the box about 12:37 IST on `78f2705` (PR #79); box test 5 of 5 cells, 7 of 7 planted defects. Both classification files matched their registered hashes. Seed 20261219; 20,000 draws per index for A and B; every deal for C (165, 45, and 7,425 pairs). Exit 0.

## 2. Place of MERIDIAN among random outcomes (per cent of random outcomes it beat)

| Measure | NIFTY A | NIFTY B | NIFTY C | SENSEX A | SENSEX B | SENSEX C | Both A | Both B | Both C |
|---|---|---|---|---|---|---|---|---|---|
| Rupees | 89.9 | 89.8 | 81.2 | 36.0 | 32.5 | 42.2 | 72.2 | 70.3 | 75.6 |
| Sum of losses | 87.6 | 88.4 | 81.8 | 51.9 | 46.6 | 71.1 | 79.7 | 76.4 | 84.6 |
| Largest fall | 76.1 | 72.8 | 79.4 | 55.4 | 54.8 | 75.6 | not combined | | |
| Rupees per lakh-day | 90.6 | 92.1 | 86.7 | 27.2 | 29.0 | 37.8 | 73.8 | 71.2 | 77.4 |
| Positions stopped | 60.8 | 60.2 | 42.4 | 12.1 | 9.7 | 22.2 | 35.2 | 32.1 | 32.2 |

A: random participation. B: matched entries. C: side selection on MERIDIAN's own entries.

Random medians of rupees, for scale: NIFTY A +3,552 (5th to 95th: -11,716 to +17,376) against MERIDIAN +14,653; SENSEX A -4,918 (-21,215 to +9,906) against -8,725; both A -1,724 (-23,607 to +19,267) against +5,928.

## 3. Reading by the frozen lines

- **No measure, in any comparison or scope, reaches 95 ("above random").**
- **NIFTY: "above most random draws"** on rupees, sum of losses and rupees per lakh-day in all three comparisons (81 to 92). Largest fall and stops: not told apart.
- **SENSEX: "not told apart from random" on every measure**, and below the random median on rupees and capital use. It was stopped more often than about nine random draws in ten (A 12.1, B 9.7).
- **Both indices: "not told apart from random"** on every measure but one (C, sum of losses, 84.6).

## 4. Against the five frozen expectations

| # | Expectation | Result |
|---|---|---|
| 1 | A rupees: NIFTY 80 to 95; SENSEX below 50 | **Held** (89.9; 36.0) |
| 2 | A sum of losses: NIFTY above 50; SENSEX near 50 | **Held** (87.6; 51.9) |
| 3 | C rupees: NIFTY 75 or more; SENSEX below 50 | **Held** (81.2; 42.2) |
| 4 | B rupees: NIFTY between 50 and 95; SENSEX below 50 | **Held** (89.8; 32.5) |
| 5 | Both A rupees 60 to 90; nothing for both reaches 95 | **Held** (72.2) |

## 5. What it says

- The ENTRY-1 gain over the blind baseline is, for both indices together, within what choosing 21 positions at random would often give. Most of the headline was trading less.
- On NIFTY the read sat near the 90th place on money, losses and capital use, in all three comparisons. That is consistent with a real but unproven benefit; on these weeks it cannot be separated from luck.
- On SENSEX the read did worse than a typical random choice and was stopped unusually often. The engine's withdrawn claim that SENSEX's problem is not the entry read is now contradicted as well as premature.
- The draws treat positions as independent; true random spread is wider, so every place here is, if anything, flattering.

## 6. Also done (operator, 12:36 IST)

`select cron.unschedule('gross_pin_parity');` returned true. `cron.job` now holds jobs 39, 46 and 47 (not re-read after the removal).
