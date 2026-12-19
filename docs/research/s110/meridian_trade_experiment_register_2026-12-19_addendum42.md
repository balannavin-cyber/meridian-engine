<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_experiment_register_2026-12-19_addendum42.md -->

# MERIDIAN TRADE experiment register, addendum 42: ENTRY-1 principles v0.3 frozen; classification registered

Engine lane, Sat 19 Dec 2026, written 10:43 IST. No result has been joined to any sheet.

## 1. The freeze

| Item | Record |
|---|---|
| Text | `docs/research/s110/meridian_trade_ENTRY1_decision_principles_v0.3_FOR_FREEZE_2026-12-19.md` |
| sha256 | `b7fd59e3bf6bd565fef3681a02ee28d9e232ab37a8338760f3e25bd51d3dab76` |
| Consultant | Second review relayed 10:39 IST: v0.2 substantially approved with four amendments (missing data; "lean-aligned side"; premium test wording and UNTESTED; comparators). All four are in v0.3. |
| Operator | 10:39 IST: "I will go with consultant, unless you have some strong contra views". The engine had none. 10:41 IST, quoting the v0.3 file and its hash: "Freezze". **Recorded as the operator's freeze of v0.3.** |
| State at the freeze | PR #76 merged (`e066b2e`). The v2 evidence sheet had not yet been run. No row of any sheet had been seen. No result joined. |

Because the freeze came before the v2 sheet's coverage, one thing is fixed here in advance: the participation family reads the stored breadth regime labels BULLISH and BEARISH; any other label counts as nothing and is printed. That is a reading of the frozen text, not a change to it.

## 2. Classification (registered before it is run)

`run_entry_apply.py --stage classify`: reads only the v2 evidence sheet, applies v0.3 section by section, writes one decision per entry (CALL, PUT, or FLAT with its reason) and prints the classification's sha256 together with the sheet's and the principles'. It opens no result file. Results are joined by a separate stage that is delivered only after the classification hashes are in this register.

Choices of implementation, all from the text: the range thirds are below 1/3 and above 2/3; "overturned" needs both price tests strictly beyond zero; the premium median is over every earlier baseline entry of the same index, side and sessions left with a usable quote; "at or above the median" is RICH.

## 3. Expectations (carried from addendum 41, unchanged)

Fewer than half of the entries end with a position. If the positions fall in only a few expiry weeks, the experiment is thin and that is the finding.
