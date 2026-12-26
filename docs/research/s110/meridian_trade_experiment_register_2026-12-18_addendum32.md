# MERIDIAN TRADE experiment register — addendum 32 (S1 procedure note; S2a registration)

Written Fri 18 Dec 2026 09:30 IST by the engine lane, BEFORE any S2a run. No S2a number exists.

## 1. S1: procedure exception, recorded

S1's results stage ran at about 08:15 IST on 18 Dec before the operator had written "freeze" on its early-stage definition. The consultant's ruling (relayed 09:29 IST) accepts S1 as a reconciled exploratory result and asks that it not be described as frozen before execution. So recorded: **S1 was registered (addendum 30) but not frozen before it ran.** Its result (addendum 31) stands as exploratory. S0, the 2.00× stop, is the benchmark. No put-wall advantage is established.

## 2. S2a registered

| Field | Value |
|---|---|
| ID | S2a — planned close at 13:30 on expiry day in place of 14:30, the 2.00× stop unchanged |
| Source | Consultant's ruling on S1, relayed by the operator 18 Dec 09:29 IST: "Next experiment: S2a only" |
| Text for freeze | `meridian-engine:docs/research/s110/meridian_trade_S2a_expiry_1330_exit_FOR_FREEZE_2026-12-18.md`, sha256 `a275c8ae106229bee5d497d64ecc06a426f734d0e910ea104a85dab3a1db8a80`. **Not frozen. It is not run until the operator writes "freeze".** |
| Patch | `s110_s2a.patch`, sha256 `7A3BD0A04D565E9AC675B2A17A1175AFA6B596DE59BCEADBAE7DBFA9BD691990`, on `main` a4ec536 |
| Data | The quotes stored by S1's `paths` stage on 18 Dec. No database read. No reserved index-day. |
| Arms | S0 (stop at 2.00× the credit; planned close first checkpoint at or after 14:30 on expiry day) and S2a (the same with 13:30). A stop before the planned close is unchanged. |
| Checks | S0 equals S1's printed totals on all six groups; no position closed before 13:30 on expiry day differs between arms. Sandbox, Python 3.13 and 3.10: 5 of 5 cells, 4 of 4 planted defects. |

## 3. Expectations (engine, before the run)

1. S2a's total is at or above S0's in at least three of the four 0.30-delta index-sides.
2. On each index the gain of S2a over S0 is smaller than LIFE-1's no-stop figure (23,411 NIFTY; 28,021 SENSEX).

## 4. Not in S2a

Nights, pre-close rules, other exit times, other stop sizes, market readings, leg changes, added positions. After S2a the consultant asks for an examination of the overnight overrun cases before any pre-close rule is defined.

## 5. Also in the patch

`docs/research/s110/life1/replay_positions_life1_2026-12-17.csv` (sha256 begins `ce148d9c241c3453`), the position list handed to the margin lane, now given its git home.
