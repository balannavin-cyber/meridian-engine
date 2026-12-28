<!-- pk: lane=engine; git=meridian-engine:docs/research/s111/meridian_trade_experiment_register_2026-12-28_addendum127.md -->

# MERIDIAN TRADE experiment register, addendum 127 (Mon 28 Dec 2026, 21:00 IST). DIM-1R: the result. P9 is weakened

Registered in addendum 126. Operator, 28 Dec 16:47 IST: **"Freeze"**. Run once, production box, 20:06:58 to 20:07:00 IST, exit 0. Output sha256 `1b24bfafbce7c55ff119ddcdb1c27704b66cbd54e638a07aee64911410bfa9df` (`~/DIM1R_output_20261228T143658Z.txt` on the box). An attempt at 16:48 IST stopped before it ran, because the data lane's job was on the box. Files only: no database, no reserved day.

**All checks passed:** the definition, `run_dim1.py` and the four inputs are the registered ones; P9 alone reads -29.0 NIFTY and -25.8 SENSEX, as DIM-1 printed it; the other three read YES. 60 market days in 14 calendar weeks.

## 1. The four lines

D is the share stopped, upper half of P9 less lower, in points.

| Line | Result | |
|---|---|---|
| **L1** weeks dealt, at most 10 of 1,000 | **34 of 1,000** as strong (strength 25.8) | **FAILS** |
| **L2** each side alone, all four below zero and 5 points or more | NIFTY put -25.2, call -24.0; SENSEX put -17.7, call -29.9 | HOLDS |
| **L3** thirds, all six below zero | NIFTY -20.4, -23.9, -43.4; SENSEX -41.5, **+3.1**, -37.9 | **FAILS** |
| **L4** a week left out, all below zero and 5 points or more | 14 rows; the weakest strength is 19.1 (without 2026-W45) | HOLDS |

**Verdict: P9 IS WEAKENED, on L1 and L3.** No line is moved.

Shown, not judged: beside direction D is -26.3 and -30.0, 37 of 1,000 deals as strong. Put sales are 40 % (NIFTY) and 44 % (SENSEX) of P9's upper half. A deal leaves out 27.5 of the 60 days on average, so L1 is a coarse test.

## 2. Against the six expectations

| # | Expected | Seen |
|---|---|---|
| 1 | L1 fails | Right |
| 2 | L2 holds, the call side the weaker on both | L2 holds. The call side is weaker on NIFTY only: **half wrong** |
| 3 | L3 holds, SENSEX's late third nearest zero | **Wrong**: it fails, on SENSEX's middle third |
| 4 | L4 holds | Right |
| 5 | Put sales over 60 % of P9's upper half on both | **Wrong**: 40 % and 44 % |
| 6 | Weakened on L1 alone | **Wrong**: on L1 and L3 |

## 3. How it is read

1. **DIM-1's "no deal of 1,000 matched it" was partly the deal.** Dealing single days flattered a slow reading, as addendum 125 feared.
2. **The second doubt is not borne out.** P9 is not only sorting put sales from call sales: it holds inside each side.
3. **It is not steady on SENSEX.** The effect is absent in the middle third.
4. The direction is right in all but one of the cuts. That makes P9 a weakened lead, not a rule and not a refuted idea.

## 4. What follows

- **The older-year test for P9 is not built on this evidence.** Addendum 126 made it worth building if P9 stood; it did not stand. The engine's recommendation, given to the operator on 28 Dec.
- P9 keeps its CTX-1 column marked "weakened lead".
- Next: **DIM-2**, drafted and registered before it runs.
