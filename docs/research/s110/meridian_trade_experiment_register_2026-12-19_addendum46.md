<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_experiment_register_2026-12-19_addendum46.md -->

# MERIDIAN TRADE experiment register, addendum 46: consultant's view of the ENTRY-1 result; observations and workstreams; the forward test and Q1-R

Engine lane, Sat 19 Dec 2026, written 12:04 IST. Nothing is run by this record. No rule is changed.

## 1. Consultant's view (relayed by the operator 12:03 IST), logged as the consultant's view

Proceed with the forward test at once; register the rest as separate work. Corrections to the engine's reading of addendum 45, and the engine's reply:

| Consultant | Engine |
|---|---|
| The one-session-left entries carry the loss: MERIDIAN -2,413 NIFTY and -10,164 SENSEX on 8 positions; the 13 entered with two or more sessions left made +17,066 and +1,439 | Accepted; the engine listed it and did not weigh it. Added from the same output: both sides blind, entered with one session left, made +1,125 on NIFTY and lost -22,453 on SENSEX; with two left, +12,532 and -32,954. So the late-entry damage on SENSEX is in the blind baseline too, not made by the read |
| The 91 % fall in losses is mostly from trading 89 % less; per position the loss burden fell about 22 % (1,163 against 1,494) | Accepted. The engine's headline overstated it |
| The gain over calls-only (+2,298) rests on five entries where puts were chosen | Accepted |
| "SENSEX's problem is not the entry read" is premature | Accepted; withdrawn. SENSEX is diagnosed apart, with selection as one of the candidates |
| A random selection of the same size is a missing comparator | Accepted (RAND-1 below) |
| Do not change the futures reading in the frozen rules; record summed open interest and tape as shadow evidence only | Accepted. The engine's line in addendum 43 ("should use open interest summed over all months") applies to shadow evidence only |
| Leave the premium test frozen | Accepted |

## 2. Observations registered (not rules, not to be acted on)

- **OBS-E1.** Entries made with one session left lost in both indices under the frozen rules (8 positions, -12,577). Hypothesis for independent test: a uniform 2 x stop and the 0.30-delta strike do not suit the last session. Found after the result; exploratory.
- **OBS-E2.** The four entries dropped as premium THIN all won on the lean-aligned side (+9,506). Hypothesis: credit over width measures priced risk as much as generosity.
- **OBS-E3.** Entries with no lean made +18,620 on NIFTY and lost -13,716 on SENSEX on both sides blind. "No lean" is not shown to mean range-bound.

## 3. Workstreams registered by name (each needs its own definition before any run)

| Name | Question | State |
|---|---|---|
| ENTRY-1F | The frozen v0.3 rules forward, on paper | Blocked on the ruling in section 4 |
| RAND-1 | Does the read beat a random choice of the same number of entries and the same side mix? | File only, used weeks; to be defined next |
| SX-DIAG | Why SENSEX loses: maturity, costs, quote width, hedge leg, stop fills, selection | To be defined |
| RANGE-1 | Can the Board positively identify conditions for two-sided selling? | To be defined |
| PREM-1 | Premium against the risk taken, not against past premium | To be defined |
| OBS-E1 test | Stops and strikes by sessions left | Joins the existing stop research (S0 to S4) |

## 4. The forward test collides with Q1-R (needs the operator's ruling)

Q1-R's frozen pre-registration allows no interim read of a reserved index-day until the single run about 21 Jan 2027; the window runs to 29 Jan 2027. The code enforces it: every index-day from the start of the window is refused unless it is listed as free. A forward ENTRY-1 entry reads that day's level, quotes and later its profit and loss, and a rupee result gives the level back.

Options:

- **A. Record sealed, open later.** Each trading evening one box command stores that day's readings and writes and hashes the classification. It prints only counts, the decision labels and the hash. No level, quote or rupee figure is printed, pasted or put in PK. Results are joined after the Q1-R look in early February 2027. Each run is entered in the Q1-R access register first. Needs a ruling that a decision label (call spread, put spread, flat and its reason) counts as a classification under Q1-R.
- **B. Start after 29 Jan 2027.** Clean for Q1-R; six weeks of forward entries are lost.
- **C. Sealed with nothing printed but the hash.** As A, but decisions are not seen either until February.

Engine's recommendation: **A**. Also to be ruled with it: the forward read runs after 15:55 IST on the entry day (the box rule forbids heavy reads in market hours), using only rows stored by 09:50; so the classification is hashed the same evening, before the position's exit except for a same-day stop.
