# MERIDIAN TRADE — Experiment register, addendum 7 (15 Dec 2026)

**Written:** 15 Dec 2026, 18:39 IST (engine lane, S110), **before the first run of CO-1**. Adds to addendum 6.

## CO-1 — build record

| Field | Entry |
|---|---|
| Frozen text | `claude/meridian_trade_CO1_call_overlay_experiment_v1.1_FOR_FREEZE_2026-12-15.md` (rule `OVERLAY-1`) |
| Code | commit `e267eb3` on branch `engine/s110-co1` (patch `s110_co1.patch`, sha256 `776381fe…01b1d9`); runner version `CO1-v1`. Not merged and not run at the time of writing |
| Files | `merdian_compute/situations/campaign.py` (new), `merdian_compute/situations/ladder.py` (call side added), `run_co1_overlay.py` (new), `tests/test_co1_campaign.py` (19 cells, 15 mutants), `tests/test_co1_runner.py` (7 cells, 8 mutants) |
| Parity asserted by test | P0 equals the existing ledger's HOLD; P1 equals its signal exit; P0 through the new runner equals PA-1b's BASE, position by position |
| Data | 26 Aug–26 Nov 2026, both indices, quotes only. No open interest is read from the chain. No Q1-R reserved day |

## How the frozen text was read where it left a choice (fixed now, before any result)

1. **One first action per campaign.** The action cycle is the first cycle with a run after the first trigger. If the call is refused there, no later first entry is attempted: P2 continues as P0, P3 as P1. This keeps the four policies on one common opportunity, which the paired differences need.
2. **The second call (P2) gets one attempt** at the action cycle of the re-formed trigger. Refused: no further attempt.
3. **Consecutive cycles** are adjacent entries of the cycle list, as in PA-1b, so the last cycle of one session and the first of the next are consecutive.
4. **The sensitivity trigger** (spot at or below the short put strike) also needs a run and usable put quotes on each of its two cycles.
5. **At the action cycle** the put's stop is tested first on that cycle's own quotes. If the puts have no usable quote there, the stop cannot be tested and the action goes ahead.
6. **The call long leg:** the listed call nearest short + 1 % of spot and above the short; a tie goes to the higher strike (the mirror of the put side's lower-strike tie).
7. **"Overlay executable before the stop"** (expectation 1) is counted as: P2's first call entry was taken, with the 10 % floor on.
8. **"First call spreads end in a loss"** (expectation 3) is counted on rupees after that spread's own charges, P2, floor on.
9. **"Proposed call entries"** (expectation 4) are the first-call entries taken with the floor off; refused are those among them refused as BELOW_FLOOR with the floor on.
10. **Full-cohort totals** include a position only if it closed under all four policies; the others are counted.

## Gaps against the frozen text, stated before the run

- **Section 8, corridor and futures readings: NOT READ in this version.** No stored value is readable to the read-only role for this window. The output says so. V2 net gamma, the wall known at entry and its distance, ATM implied volatility now and one session earlier, sessions left, spot move in expected moves, and the put's cost over credit are recorded at the action cycle. "Whether the wall is stable" is not recorded.
- **Section 8 asks for the state at every call entry and exit;** this version records it at the action cycle. Events at other times carry value, risk and net delta only.
- **Margin:** the December single-spread readings of 13 Dec (NIFTY ₹49,359; SENSEX ₹48,445) in their own column with the standing note; a policy that held both sides is shown NOT MEASURED.
- **SENSEX:** V2 gamma and the wall are built on open interest and are labelled QUARANTINED in the record (ruling S110-15-3). The stale week (16–19 Nov) is inside the replay; quotes were live in it, and this study decides on quotes only.

## Expectations

Unchanged from addendum 6.
