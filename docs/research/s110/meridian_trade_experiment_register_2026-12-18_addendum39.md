<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_experiment_register_2026-12-18_addendum39.md -->

# MERIDIAN TRADE experiment register, addendum 39: the entry decision becomes the object of research; ENTRY-1 registered

Engine lane, Fri 18 Dec 2026, written 18:40 IST, before the first run of the study below.

## 1. Rulings

**Operator, 16:56 IST (his words):** "if nifty is falling why the insistance on selling puts ... What ... is the point of the the 3 dimensions we have on meridian apha ... WTF was the ... board, tape and futoi telling us? Was it showing any bullish bias thatwe would sell puts. Why would we not begin with a call sell position????"

**Consultant, relayed 18:24 IST.** The research order was wrong: stops, exits and overnight protection were improved on positions MERIDIAN might never have opened. The direction-blind baseline must not be the foundation of the system. The S2b sequence stops. The engine's proposed classifier (five-session return plus the futures build; "sell both when unclear") is rejected: an unclear read must not double exposure, and two indicators are not a market read. Next: at each historical entry, reconstruct what was truly available; examine the case for selling puts, selling calls, a two-sided structure, or staying flat; keep market-state evidence apart from later outcomes; name coverage gaps and do not invent a recommendation. The order of MERIDIAN TRADE is: read the market; decide whether to participate; structure the position; manage and harvest.

**Operator, 18:31 IST:** "1. Yes adopt." The decision on each entry is to be made by written rules ("Cant we do this via read, rules like the consultant suggested?"). Go for the coverage read tonight.

## 2. What stops, what stands

- **Stopped:** the S2b experiment proposed in addendum 38 section 7. It was not frozen and not run. The engine's two-indicator side rule of 16:56 was not built.
- **Stands as measured:** LIFE-1, S1, S2a, S2B-CASES, S2B-STAGE2, the margin view, and the replay machine (`run_s2b.py`, no rule in it). They describe a direction-blind baseline and are used later only to value positions an entry decision would have taken.
- **Engine's error, recorded:** it followed the plan's order (market read last) after the results already pointed at the entry decision, and it led a reply with a table that was not profit and loss.

## 3. Registered: ENTRY-1, steps 1 and 2 (evidence only)

| Field | Entry |
|---|---|
| ID | S110_ENTRY_SHEET |
| Mode | Discovery. Evidence only: no exit, no result, no later price is read or written. |
| Entries | Every entry of the stored positions: per index and weekly expiry, 4, 3, 2 and 1 sessions left, at the 10:00 checkpoint (two SENSEX entries at 10:10) |
| Database read | `run_entry_sheet.py --stage read`, out of market hours. Weeks end before the first reserved Q1-R day (`refuse_reserved` is called); no access-register entry is needed. No position result is read. |
| Readings | READ-1's functions formed at 09:50 on the entry day: net gamma sign (V2), put OI with IV, futures build of the prior day, basis change, put wall state, wall corridor, implied against realised, VIX change, level against the previous close, five-session return. A reading whose last input was stored after the entry time is LATE and not shown. A day with a registered data defect is LEFT OUT. |
| Facts | Five-session and one-session return, the opening gap, the place in the 10-session range, realised volatility, the chain's expected move to expiry, VIX and its previous close; breadth score and regime at 09:20 to 09:55 and at the previous close (by timestamp only: its storage time is not recorded) |
| Premium | For each side's 0.30-delta spread at the entry checkpoint's own quotes: credit, width, credit as a share of width, the sold strike's distance from spot in per cent and in expected moves. Whether a wall put spread existed. |
| Output | `runtime/s1/ENTRY-SHEET-<SYM>.csv`, one row an entry, with its sha256 printed, and a coverage table: for each reading, entries with a state, MISSING, UNKNOWN, LATE, LEFT OUT, and the first entry that has it |
| Known gaps before the read | Tape: none for these weeks. Walls, corridor: from 5 Oct. Intraday futures OI and since-open flow: not stored. |
| Code | `run_entry_sheet.py`, `tests/test_entry_sheet.py` (5 cells, 5 planted defects; asserts the sheet lists no outcome column) |

## 4. Step 3, not yet registered

The decision on each entry (put spread, call spread, two-sided, flat) is made by principles written as text **before the sheet is read**, then applied row by row; outcomes are joined only after the decisions are fixed and the sheet's hash is on record. The principles are drafted by the engine for the operator's and consultant's review and frozen by the operator.

**Limit stated now:** the operator, the consultant and the engine all know how these 13 weeks ended. Rules written today are exposed to that knowledge whatever the procedure. The clean test is forward: from the next entry, the same sheet is written before the outcome exists, with the tape included.
