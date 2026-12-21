<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_experiment_register_2026-12-21_addendum106.md (not yet in git; rides in the next engine patch) -->

# MERIDIAN TRADE experiment register — addendum 106 (Mon 21 Dec 2026, 18:18 IST, read from the clock)

**READ-2 stage 1 rerun with the futures one-minute bars. The table of addendum 105 is superseded by the files below. Coverage only; no outcome read.**

## 1. The access ruling

The first run's read of `fyers_futures_bars_1m` failed. Cause, read by the operator at 17:24 IST through `bin/roq.sh`: "permission denied for table fyers_futures_bars_1m". The engine set out the two routes (a grant to the read-only role, or a hashed file export) and recommended the grant. **The operator applied the grant and policy in the Supabase editor between 17:24 and 17:29 IST** (`GRANT SELECT ... TO merdian_ro`; policy `ro_select_merdian`, select, `USING (true)`); the count then read 1,155 bars for NIFTY on 1 Sep. This changes the 8 Dec position ("no `merdian_ro` access") and the earlier ruling R4 to remove the grant; to be entered at the close. Undo statements were given to the operator.

## 2. The rerun

Same code (`READ2-S1-v1`, main `841c64c`), started 17:29 IST, ended before 18:17 IST; exit 0, all checks YES.

| File (stays on the box, `runtime/read2/`) | sha256 |
|---|---|
| `READ2-S1-NIFTY.jsonl` | `8e3e711be4b66c8bb1ead352f6a0d2d16ee9cfbc31244c22e9121a8483f9f74a` |
| `READ2-S1-SENSEX.jsonl` | `2faa5fc7b18438002a2e5eb6e562909e733a8cf5073a454e241ff729311b2964` |

The files of addendum 105 (`8d7bbd76…`, `0d34a7d8…`) are superseded. Only the futures one-minute columns differ; the operator pasted the futures lines, the hashes and the checks line, not the whole report.

## 3. Futures one-minute bars, coverage

| | NIFTY | SENSEX |
|---|---|---|
| Bars read | 72,403 | 71,828 |
| Rows OK of 4,473 | 4,473 | 4,458 (15 MISSING) |
| Sessions | 63 | 63 |
| 30-minute class: SHORT_BUILD | 1,604 | 1,296 |
| LONG_BUILD | 1,398 | 1,093 |
| SHORT_COVER | 643 | 889 |
| LONG_UNWIND | 431 | 670 |
| FLAT | 19 | 131 |
| not formed | 378 | 379 |

## 4. Seen in the counts (not a finding)

Open interest rose over 30 minutes at 3,002 of 4,095 formed NIFTY rows (73 %) and 2,389 of 4,079 SENSEX rows (59 %). NIFTY's near-month open interest is known to drift up within the day and be reset overnight, in both vendors (futures lane, 8 Dec). So NIFTY's within-day "build" classes are overstated by that drift. The atlas must not read a NIFTY build class at face value: it reads the size of the open-interest change against its usual size for that time of day, and shows SENSEX beside it.

## 5. State

Stage 1 for the thirteen weeks is complete with every family except tape. Open: SENSEX 27 and 30 Nov (no V2 gamma stored); the Board's walls before 5 Oct (rebuild). Next: stage 2, the atlas, under the freeze of 16:04.
