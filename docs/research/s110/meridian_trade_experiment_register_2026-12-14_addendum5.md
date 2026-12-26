# MERIDIAN TRADE — Experiment register, addendum 5 (14 Dec 2026)

**Written:** 14 Dec 2026, 19:01 IST (engine lane, S110). Adds to addendum 4; changes nothing in it.

## PA-1b — run record

| Field | Entry |
|---|---|
| Rule | PROTECT-1, as registered in addendum 4. Unchanged. |
| First run | `PA1B-v1`, code `bee3239`, 14 Dec 16:35 IST. **Failed**: `MemoryError` under the 700 MB cap, both indices. No results file, no result seen. |
| Change | `PA1B-v2`, PR #54, merge `41cbdaa`. Load only: per run, every put of the expiry and the calls within 1 % of spot, each as bid, ask and open interest. Tests 18 cells, 16 mutants. |
| Second run | `PA1B-v2`, 14 Dec, NIFTY finished 17:15 IST, SENSEX 17:37 IST. Complete. |
| **Late entry** | This note of the version change was owed **before** the second run. It is written after it. The rule text and the four expectations were fixed in addendum 4 before either run, and no v1 output existed. |
| Result | `claude/meridian_trade_PA1b_protect_result_2026-12-14.md` |
| Outcome against expectations | 1 not met; 2 met; 3 not met; 4a met (4 of 4); 4b met on NIFTY, not met on SENSEX. |
| Decision | PROTECT-1 is **not adopted**. Recorded whether favourable or not. |

## Open items raised by the run (not experiments yet)

1. SENSEX open interest at a strike repeats the day's first value on some runs (result note §6b). A counts-only read is owed before any SENSEX sign or wall built on OI is used again.
2. Any revised warning sign is a new rule: register first, exploratory on used weeks.
