# MERIDIAN TRADE experiment register — addendum 81 (Mon 21 Dec 2026, 07:20 IST, read from the clock)

**PM-1 stage 2: frozen, built, not yet run.**

- Text: `meridian_trade_PM1_stage2_v0.6_FOR_FREEZE_2026-12-21.md`, sha256 `60e410e86a9076748df90217cc9dae6ace6234a30e4b4e212cc6eb39364785ff`. Operator, 21 Dec 07:14 IST: "freeze". Pair (i) on the previous day's candle level: operator, 07:11 IST: "yes".
- Code: `run_pm1_stage2.py` v1; test 5 cells, 22 planted faults. It refuses any stage 1 file whose sha256 is not addendum 80's. No database.

## Choices the text leaves to the build, made before any outcome was joined

1. C6 and pair (iii) use the previous day's candle level, as C4 and C5 do.
2. Pair (ii) is the stored reading "first 45 minutes of the entry day against the entry's lean": AGREE against OPPOSE, one table a point type.
3. E2 compares the value at the observation with the value at the checkpoint 30 minutes earlier; no such checkpoint, no state.
4. "Still so with any one expiry week left out" means the same criterion, the same direction and 8 positions a state after the week is removed.
5. Question 3 uses the thresholds and 8 positions a state inside each half; no week is left out there.
6. The shuffles also count one-index leads. That count is printed for information; the frozen verdict uses both-index leads only.

## What the engine saw on made-up data before the run (no real outcome)

On random readings and random outcomes of the same size, about 27 of 279 cells earn a one-index lead and about one shuffle in seven earns a single both-index lead. So a one-index lead is close to worthless on its own, and one both-index lead is what chance gives.

The expectations are those of the frozen text, section 8.
