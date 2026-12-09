# E5: Fyers minute backfill of futures OI — plan and write-route request (8 Dec 2026)

**Lane:** FOI · **Status:** plan. Engine review is needed for the write route (section 4). The pull and a dry run can proceed now; the load waits for the ruling.

## 1. Evidence that Fyers is usable (measured 8 Dec, laptop)

**Probe.** The Fyers history API returns 7-column 1-minute bars with OI for all six live contracts, 30 Nov–4 Dec. OI is never null. The only zeros are 38 bars on SENSEX FEB. Bars run to 15:39 each day.

**4 Dec close.** Fyers' 15:39 bar OI equals our live 15:40 read **exactly on all six contracts**. A second vendor independent of Dhan therefore carries the same live figure. The NIFTY near-month intraday drift above the official end-of-day OI is in the exchange's live OI, not in Dhan or our writer.

**Every minute, 30 Nov–4 Dec (10,112 live rows).** Our HH:MM:30 snapshot against the Fyers bar starting HH:MM (offset 0, the better alignment). d = ours − Fyers, in contracts:

| Contract | exact | median d | 95th pct of the size of d | mean d |
|---|---|---|---|---|
| NIFTY DEC | 50 % | 0 | 71 (0.04 % of ~190k) | −8 |
| NIFTY JAN | 63 % | 0 | 9 | −0.7 |
| NIFTY FEB | 76 % | 0 | 4 | −0.1 |
| SENSEX DEC | 80 % | 0 | 4 | 0.0 |
| SENSEX JAN | 52 % | 0 | 3 | +0.1 |
| SENSEX FEB | 18 % | 1 | 10 | +1.5 (Fyers about 1 contract behind; it caught up late on 3 Dec when OI rose 4 → 17) |

The differences come from **when within the minute** each source reads OI: our snapshot at :30, the Fyers bar's last value. They are not different numbers. Prices differ by 3–5 points on the busy contracts (bar close against a mid-minute LTP) and match exactly on the quiet ones.

## 2. What E5 fills

`fyers_futures_bars_1m` (the existing table from the November backfill) is extended, rather than writing into `futures_oi_1m`:
- **NOV contracts** (expired 23 Nov NIFTY; SENSEX per the expiry list), across their whole life.
- **DEC, JAN and FEB contracts**, across their listed life to today. This also fills the next and far contracts that the table lacks for Sep–Oct (it holds 2 contracts in Sep and 1 in Oct).
- **The 15:30–15:44 minutes.** The old loader dropped every bar starting at or after 15:30 ("content not yet verified"). F&O traded until 15:40 from 3 Aug and until 15:45 from 7 Dec, so those were real trading minutes. The new loader keeps every bar starting before 15:45. Re-running it on the old folder adds the dropped Aug–Oct bars only (`ON CONFLICT DO NOTHING`).

The board view uses the live row where one exists and falls back to the Fyers row for a missing minute, labelled `fyers bar`. Where neither exists, it draws a gap.

## 3. Scripts (laptop, `C:\fyers_test`, no credentials stored)

- `fyers_login.py`: daily login; saves the token to a local file.
- `fyers_pull_futures_e5.py`: the pull above, written to a new folder `fyers_futures_out_e5`, with a per-contract summary including the count of bars at or after 15:30.
- `fyers_load_futures_v2.py`: futures-only loader with the 15:45 cutoff and a per-band report; `--dry-run` touches no database.

The previous loader used a connection string typed at a hidden prompt. It is not stored anywhere, but it was a full-privilege credential.

## 4. Write route (for the engine to rule)

**Proposal:**
- A role **`fyers_bf_w`** with `INSERT, SELECT` on `public.fyers_futures_bars_1m` only: no UPDATE, no DELETE, no other table.
- `NOBYPASSRLS`, `CONNECTION LIMIT 1`, `VALID UNTIL` 12 months, `statement_timeout` 120 s (a batch insert of about 100k rows), revokes by name from `PUBLIC, anon, authenticated`.
- The password is generated on the laptop. Only the SCRAM verifier is applied in the SQL editor; the connection string is typed at the loader's hidden prompt, never stored.
- If `fyers_futures_bars_1m` has RLS enabled, a policy for `fyers_bf_w` (INSERT, plus SELECT for the conflict check). If it does not, the engine decides whether to enable it now.

**Open for the engine:**
- (a) Whether the table should carry a `source` value for this load. All existing rows say `fyers_expired`; live-API rows could say `fyers_history`.
- (b) `merdian_ro` has no SELECT on `fyers_*`. The board view will read the table through definer rights; whether `merdian_ro` should also get SELECT, for verification reads, is the engine's call.
- (c) A data contract for `fyers_futures_bars_1m`, or none while it is a backfill-only table.

## 5. Order

1. Now: the pull and a dry run of both folders (counts only). This needs no database.
2. After the engine's ruling and the role apply: the load, after 15:45 IST, of the new folder and then the old folder.
3. Read-back: counts by contract and day, including bars at or after 15:30 per day.
