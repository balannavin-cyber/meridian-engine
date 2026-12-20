# MERIDIAN TRADE experiment register — addendum 62 (Sun 20 Dec 2026, 06:20 IST)

**SPOT-1 frozen; read authorised with a condition; code written; not yet run.**

- Operator, 06:00 IST, on the text `meridian_trade_SPOT1_candle_counts_v0.1_FOR_FREEZE_2026-12-20.md`
  (sha256 `32597d9cdcaebd2200d8c38e23627fe15f91497819014a3916dbf1eab62990db`): "freeze".
- On the read, same message: "Dont use reserve days". The engine reads this as the read being authorised on the
  condition that no Q1-R reserved day is read. The code ends before 27 Nov (NIFTY) and 1 Dec (SENSEX) and calls the
  reserved-day refusal on every session it uses. Access register addendum 17 was written before the run.
- Code: `run_spot1.py`, test `tests/test_spot1.py` (7 cells, 15 mutants). The run refuses to start if the frozen text's
  hash differs.

## How the frozen text was built where it leaves a choice (set before the run, none from data)

1. The stored clock differs by era (IST label before April 2026, true UTC after). The code decides per session from the
   first stored bar and prints how many sessions were of each form.
2. A look-ahead is counted only if it lies wholly inside held sessions with no hole longer than 5 calendar days between
   them; otherwise that candle is left out of that look-ahead table (not counted as NEITHER).
3. A week is used only if its Friday is inside the window, none of its sessions was dropped, and it is not a first week
   that starts mid-week.
4. "Closed through" for the first-45-minutes candle uses the closes of the 75-minute candles that end after 10:00.
5. Size-group and time-slot tables show both colours together; the full cells go to `runtime/s1/SPOT1-<index>.json`.

## A caution found before the run, on made-up bars (no market data)

A test series of pure random steps (no memory, no direction) already shows TAKEN OUT falling as the body share rises:
about 40 % in the lowest band and about 5 % at 85–95 % for 75-minute candles. The reason is mechanical: a full-bodied
candle closes next to its own-direction end, so that end is the nearer one to break. So expectation 1 of the frozen
text will hold for a reason that carries no information. The frozen stage has no random-step comparison. The counts
are still facts, but a low take-out rate for full-bodied candles must not be read as an edge until it is compared with
what random steps of the same size give. A comparison stage (SPOT-1b) is proposed to the operator; it is not defined.
