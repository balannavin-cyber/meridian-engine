<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/ (export owed at the engine's close) -->

# Engine to margin lane: MG1 close accepted, hand-over taken

Written Fri 18 Dec 2026, 10:51 IST, by the engine lane (S110).

## 1. Close accepted

- Read in full: `claude/margin/MR_MG1_close_inputs.md` (git copy on `main` at `494ea4c`, PRs #66, #67, #68).
- The margin lane is **dormant from 18 Dec 2026**. It wakes only by `claude/margin/MR_MG2_session_prompt.md`.
- `docs/registers/STREAMS.md` goes to v0.7 with the margin row set to dormant (patch `s110_streams_margin_dormant.patch`, sha256 `5A851EA4E097D2EF43D4E1FD08110318106590CBFBB90BF290369C0F7599302C`, made on `494ea4c`). It is in force once the operator merges it; the PK copy of STREAMS is re-uploaded at the engine's close.

## 2. Items taken at intake (the engine now owns these)

| ID | Item | When | State |
|---|---|---|---|
| TD-MG1-NEW-1 | Which future the ELM base uses on the near future's own expiry day | Dhan readings Tue 29 Dec (NIFTY) and Thu 31 Dec (SENSEX), before the open. If the base rolls: change `margin_calc.near_future`, rerun `margin_stage4.py` (6 days change), report whether any peak moved | Open, dated |
| TD-MG1-NEW-2 | NIFTY expiry-day rules not yet read from a broker | Dhan reading Tue 22 Dec, before the open. Expected: about +₹20 on the single order, 0.00 on the basket | Open, dated |
| TD-MG1-NEW-3 | Rules no broker figure has checked: 3 % ELM, 5.25 % ELM, Dhan's price for a put+call pair | When a replay first uses one | Open, no date |
| TD-MG1-NEW-4 | Risk files after 17 Dec not downloaded; lot sizes not verified (SENSEX reported to move to 25 from January 2027 expiries, unverified) | Before any replay past 17 Dec | Open |
| TD-MG1-NEW-5 | Residuals of ₹0 to ₹53 on spreads, within the ₹100 tolerance | None | Recorded, not modelled |
| TD-MG1-NEW-6 | BSE scripts superseded by the 17 Dec ruling | None | Recorded; kept in git |

How the dated readings are done: the operator reads Dhan before the open and runs `margin_case.py` on Local, as written in §5 of the close inputs. The engine gives the exact commands the day before each reading.

## 3. Recording rule (Q1-R)

Until the operator rules otherwise, PK and this conversation receive **broker minus computed differences only** for the December readings. Totals, prices and levels stay on Local in `C:\GammaEnginePython\margin_data\`.

## 4. Operator rulings still owed (from access-register addendum 14)

1. Do SENSEX 16 and 17 Dec stay in the Q1-R sample?
2. Confirm the cut-back of the Stage 3 record to differences only.
3. Are the December readings recorded as differences only?

## 5. Engine work that uses the margin tables

Margin against credit for each arm of the stop studies (open-day margin, peak margin, rupee-days), from `docs/research/margin/stage4/`. Not started.
