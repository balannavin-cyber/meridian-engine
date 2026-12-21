# MERIDIAN TRADE experiment register — addendum 78 (Mon 21 Dec 2026, 06:02 IST, read from the clock)

**PM-1 stage 1, part 2b: first run. NIFTY complete. SENSEX fails one of its own checks; not registered.**

Box on the merge of the part 2b patch, run overnight 20 to 21 Dec, exit 1.

## 1. NIFTY: all eight checks YES

Quote run OK at 262 of 262 moments (age 0 at 257). Fresh spreads quoted at all 262. Baseline entries re-picked: 78;
strikes differ on 0; credit differs on 0. Final answers where a side was proposed (PUT or CALL kept / turned to NO
TRADE as premium thin): 36 kept, 20 thin, of 56. Evidence `2338a153be31376edda0bf82f74446e95b65650b85ba5a7401069b624eda7392`
(with part 1 `3def1d0f…` and part 2a `dd1eff59…`).

## 2. SENSEX: the credit parity check says NO

Strikes agree on 70 of 70 entries; the credit differs on **34 of 70**. So on SENSEX this code and the baseline read
different quotes for the same two strikes at entry on about half the entries. Until that is explained, the SENSEX
fresh credit, premium test and final answers are **not usable and not registered** (file `fd6f9451…` set aside).
The check is not loosened.

## 3. Also seen

- Exposure by expiry: no moment on either index has a next-expiry V2 row at the same point. Reported as unavailable,
  as the frozen text allows ("to be found").
- Skew on the expiry day reaches 47 and 63 volatility points: the solve is unstable in the last hours. A caution for
  stage 2, not a change.

## 4. Expectations (addendum 77)

1 held (age 0 at 257 of 262 and 224 of 228). 2 held on NIFTY, **failed on SENSEX**. 3 held on NIFTY (20 of 56 turned);
SENSEX not scored.

## 5. Next

A diagnostic that prints counts only (Q1-R access addendum 23): for each SENSEX entry, how many chain runs fall in
its five-minute point, whether the first has a V2 row, whether a leg is repeated in a run, and which run's quotes the
baseline's stored quotes equal. No cause is asserted before it is read.
