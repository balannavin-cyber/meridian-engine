# MERIDIAN TRADE experiment register — addendum 66 (Sun 20 Dec 2026, 07:05 IST)

**SPOT-1b frozen; code written; not yet run.**

- Operator, 06:40 IST, on `meridian_trade_SPOT1b_chance_comparison_v0.1_FOR_FREEZE_2026-12-20.md`
  (sha256 `7ac60e9bca52cd7492fb094f8ad4fdb91bad5281302dd77b1637b5c28f43ba5d`): "freeze". The engine had stated that the
  freeze would be taken as covering the re-read of the same table with the same end dates; no objection was made.
  Access register addendum 18 was written before the run.
- Code: `run_spot1b.py`, test `tests/test_spot1b.py` (7 cells, 15 planted faults). It reuses SPOT-1's sessions and
  candles and checks at run time that the session count equals SPOT-1's and that its closed-through agrees with
  SPOT-1's own function on every candle.
- Choices the frozen text leaves open, set before the run: the baseline for a candle is every candle of the same kind
  and time slot that has a size reference and a complete look-ahead, any body, the candle itself included; a candle
  whose open equals its close is in the baseline but is not a subject; a mirror cell with fewer than 4 one-sided
  breaks is CANNOT TELL.
- On made-up steps with no memory (two seeds, taken as first written) the code gives no HOLDS BETTER or HOLDS WORSE in
  any primary cell and section 7 reads STOPS; on a made-up series in which far ends are never traded beyond in the
  session it gives HOLDS BETTER and CONTINUES. So the comparison neither invents the effect nor misses it.
