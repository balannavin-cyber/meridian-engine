# MERIDIAN TRADE experiment register — addendum 74 (Sun 20 Dec 2026, 18:30 IST, read from the clock)

**PM-1 stage 1: the rule for time is restated on the operator's word. Part 2a's first run is set aside; parts 1 and 2a are to be rerun.**

## 1. Part 2a, first run (18:00 to about 18:24 IST, box on `592ca11`, exit 0, six checks YES)

| | NIFTY | SENSEX |
|---|---|---|
| Distinct moments | 262 | 270 |
| Reading OK / LATE / MISSING / on a defect day | 98 / 160 / 4 / 0 | 78 / 148 / 2 / 42 |
| V2 net gamma sign against the earlier stored figure, where both exist | agree 91, disagree 6 | agree 74, disagree 4 |
| Answer rule against the frozen entry rules on the stored sheet | 46 of 46 | 46 of 46 |

Evidence files of that run: NIFTY `01e21b8b…3942d5`, SENSEX `06b1b117…526a6e`. **Set aside**, for the reason below.

## 2. Why so many were LATE (measured from the evidence file, minutes only)

Every LATE reading had its last input stored **5 to 7 minutes** after the checkpoint (NIFTY 160 of 160; SENSEX 147 of
148, one within 15); every OK reading within 3. Nothing was hours late. The checkpoint labelled T is valued on the first
run stamped in [T, T + 5 min); on most days that run fires late in the window and is stored a minute or two after. The
engine's rule (stored by T + 5 min) was therefore stricter than the clock of the valuation it is compared with. The
engine's first guess (no step back) was half right; the measurement is what settled it.

## 3. The rule from now (operator, 18:28 IST: "yes")

A reading is formed on **the run the position was valued on**, and counts if everything it used was stored **within
five minutes of that run's own stamp**. This restates section 2 of the frozen text ("stored by that checkpoint's
time") with the checkpoint's time taken as the valuation run's time. It was proposed after coverage was seen and before
any outcome was joined. Part 1 keeps its step back of up to three runs for a row that is missing or late by its own clock.

- `run_pm1_stage1a.py` v1.3 and `run_pm1_stage1b.py` v1.1; tests 6 cells / 22 planted faults and 4 cells / 15.
- Part 1's registered hashes of addendum 72 are **superseded** by the rerun; part 2a now requires a part 1 file written
  by v1.3 and prints its hash.
- A first run stamped at or after T + 5 min is not the valuation run: MISSING.
