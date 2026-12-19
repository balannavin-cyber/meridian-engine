<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_experiment_register_2026-12-19_addendum40.md -->

# MERIDIAN TRADE experiment register, addendum 40: ENTRY-1 evidence sheet written; coverage

Engine lane, Sat 19 Dec 2026, written 09:34 IST. Evidence only. No result has been joined to the sheet and no row of it has been shown in the conversation.

## 1. Procedure

| Step | Record |
|---|---|
| Registered | Addendum 39, 18 Dec 18:40 IST, before the read |
| Code | PR #75, merge commit `96ae1af` |
| Tests | Box, under `ulimit -v 700000`: 5 of 5 cells, 5 of 5 planted defects caught |
| Read | Box, Sat 19 Dec about 09:25 IST (a closed day). 46 entries stored for each index. Breadth readable: 21,760 and 21,741 rows. No position result read. |
| Sheet | Box, about 09:32 IST, file only |
| NIFTY sheet | 46 entries, 26 Aug to 20 Nov 2026. sha256 `95029db5251265fa59f041a6494136a9ba5c332c1a36083e5bcf9e2bef56630d` |
| SENSEX sheet | 46 entries, 28 Aug to 25 Nov 2026. sha256 `e1387f0b0d9e86f4a53af826ca0c460dc9feefffcf30f785eb597cf2f86ef0a5` |

No reading was stored after its entry time on either index. Six SENSEX entries fall on days with a registered data defect and are LEFT OUT; one more has no run.

## 2. Coverage (entries with a state, of 46)

| Reading | NIFTY | States | SENSEX | States | First entry with it |
|---|---|---|---|---|---|
| Five-session return | 46 | DOWN 26, UP 20 | 39 | DOWN 20, UP 19 | first entry |
| Against previous close | 46 | DOWN 21, UP 25 | 39 | DOWN 14, UP 25 | first entry |
| VIX change | 46 | HIGHER 30, LOWER 16 | 39 | HIGHER 26, LOWER 13 | first entry |
| Implied against realised | 46 | ABOVE 39, BELOW 7 | 39 | ABOVE 38, BELOW 1 | first entry |
| Net gamma sign (V2) | 41 | POS 38, NEG 3 | 29 | POS 20, NEG 9 | 27 and 28 Aug |
| Basis change | 40 | FALLING 21, RISING 19 | 36 | FALLING 25, RISING 11 | 1 and 2 Sep |
| Put OI with IV | 32 | AGAINST 24, FOR 8 | 27 | AGAINST 26, FOR 1 | 27 and 31 Aug |
| Futures build, prior day | 12 | AGAINST 11, FOR 1 | 12 | AGAINST 7, FOR 5 | 3 and 4 Sep |
| Put wall state | 14 | FOR 12, AGAINST 2 | 16 | FOR 15, AGAINST 1 | 7 and 12 Oct |
| Inside wall corridor | 23 | INSIDE 20, OUTSIDE 3 | 21 | INSIDE 21 | 6 and 7 Oct |
| Breadth (by timestamp) | 40 | | 35 | | first entry |
| VIX level, expected move | 46 | | 39 | | first entry |
| Put and call spread quoted | 46 | | 46 | | first entry |

A wall put spread existed at 23 NIFTY and 25 SENSEX entries.

## 3. What the coverage says about the readings (from the evidence columns only)

- **Futures build is silent on about three entries in four** (34 and 27 UNKNOWN). As defined it speaks only when futures OI rose; a day on which OI fell is unclassified.
- **Put OI with IV is nearly one-way** (24 against 8; 26 against 1). At 09:50 it compares the morning's put IV with the previous close, and a weekly option's IV tends to read higher the next morning. It may be measuring the clock, not positioning. Shown, but its use as a vote for the lean is questioned.
- **Implied above realised and positive net gamma hold on most entries** (39 of 46 and 38 of 41 on NIFTY), so as conditions they exclude little on NIFTY.
- **Walls and corridor begin in October**, as expected.
- **Tape: none.** Intraday futures OI and since-open flow: none.

## 4. Open before the principles are frozen

Whether the futures reading is widened to all four cases of price and OI; whether put OI with IV stays in the lean. Either change is decided from the evidence columns and their meaning, before any result is joined.
