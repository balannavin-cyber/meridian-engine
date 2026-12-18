<!-- pk: lane=margin; git=meridian-engine:docs/research/margin/margin_feasibility_2026-12-16.md -->

# Margin lane: Task 1, feasibility (brief §4)

Written Wed 16 Dec 2026, 08:15 IST, by the margin lane. **Status: COMPLETE. Both exchanges usable for the whole period. For the hub to read before Stage 1 (brief §5).** Sources are files downloaded by the operator on Local on 16 Dec (07:56 to 08:12 IST), with `margin_probe_nse.py` and PowerShell, plus exchange pages. Per Q1-R, this page states no option price and no index level for any day. It records only structure, counts and ratios.

## Verdict per exchange

| Exchange | Verdict | Basis |
|---|---|---|
| **NSE (NIFTY)** | **Usable for the whole period**, 24 Aug to 15 Dec 2026 | A SPAN file exists for all 77 trading days. The 5 missing weekdays are all exchange holidays. |
| **BSE (SENSEX)** | **Usable for the whole period**, 24 Aug to 15 Dec 2026 | Beginning-of-day and final files for all 77 trading days (154 of 154) downloaded to Local, 16 Dec 2026. BSE's own API listed no files on exactly the 5 NSE holidays. |

## Q1. Do the historical files exist, free and without a login?

**NSE.** Public archive at `nsearchives.nseindia.com`, with no login and no cookie (the home page refused the script, the archive did not). Probe of 82 weekdays, 24 Aug to 15 Dec 2026:

| File | Address pattern | Found | Size range |
|---|---|---|---|
| SPAN, end of day | `/archives/nsccl/span/nsccl.YYYYMMDD.s.zip` | 77 / 82 | 6.9 to 10.4 MB zipped (one day unzipped: 54.6 MB) |
| SPAN, first file (`i01`) | `/archives/nsccl/span/nsccl.YYYYMMDD.i1.zip` | 77 / 82 | 8.3 to 10.4 MB zipped |
| Exposure limits `ael` | `/archives/exp_lim/ael_DDMMYYYY.csv` | 77 / 82 | 11 to 12 KB |
| Per-contract ELM `F_AEL_OPT_CONTRACTS` | `/content/nsccl/F_AEL_OPT_CONTRACTS_DDMMYYYY.csv` (guessed) | 0 / 82 | not public at this address; probably member extranet only |

All five misses (14 Sep, 2 Oct, 20 Oct, 10 Nov, 24 Nov) are NSE trading holidays on the published 2026 list. Not probed: the Muhurat session on Sun 8 Nov 2026, to be checked only if a replayed position was open that day.

**BSE.** A public page (`bseindia.com/markets/Derivatives/DeriReports/Riskparameternew.aspx`) offers a beginning-of-day file in XML and SPN formats, by date range. Files per day: beginning of day, four intraday (11:00, 12:30, 14:00, 15:45) and final (16:35), each in XML and SPN. The operator downloaded 16 Dec BOD (`BSERISK20261216-00.XML`, 60,159,218 bytes, created 00:49 IST) and **25 Aug 2026 BOD (`BSERISK20260825-00`)**, 16 Dec 2026 08:20 IST, with no login. How the files were obtained (16 Dec 2026, Local):
- BSE's page asks its API `api.bseindia.com/BseIndiaAPI/api/LoadData/w?date=YYYYMMDD&flag=0|1` for each date's files, then downloads from `https://www.bseindia.com/bsedata/Risk_Automate/BSERISK<YYYYMMDD>-<part>.ZIP` (`00` beginning of day, `01`-`04` intraday, `FINAL`). The API's own `File_Path` (`notices.bseindia.com/...`) is not a public host name.
- The site sits behind a bot filter (Akamai): the API refuses scripts outright; the file server admits a script only with the risk-parameter page as Referer, and starts refusing (HTTP 406) when requests come quickly.
- So the run was in two passes: `margin_bse_console_fetch.js` in the browser console (file names from the API, 3 s apart; 137 of 154 saved), then `margin_bse_refetch.py` for the 17 that returned 404 inconsistently (17 of 17 recovered). Every file was checked to be a real ZIP.
- Zipped sizes: 7.4 to 10.6 MB per file.
- The beginning-of-day file is published about 04:30 IST on the day (server timestamp and API insert time agree).

## Q2. Format, and are the risk arrays included?

Both exchanges use the **standard SPAN XML, file format 4.00**. **Risk arrays are included per contract**, so the engine sums scenario losses and does not reprice options.

- Each option: contract id, type, strike, price (for net option value), delta, the series volatility, and `<ra>` with 16 scenario values plus a composite delta.
- Each expiry series: expiry date, time to expiry, one volatility for the whole series, `scanRate` (price scan in points, volatility scan).
- **BSE SENSEX options:** product `BSXOPT` ("BSE 30 SENSEX OPTIONS"), European, Black-Scholes. Price scan on the 17 Dec series = **9.30 %** of the underlying (the brief's 9.3 % floor, confirmed for this series). Volatility scan 0.04 (consistent with the 4 % floor, to be confirmed against the rule).
- **The risk arrays behave as SPAN specifies.** For a delta-1 call, scenarios 3 to 14 equal ±1/3, ±2/3 and ±1 of the price scan. Scenarios 15 and 16 equal twice the scan times 35 %.
- **Further expiries are scanned on their own inputs:** each series carries its own volatility and its own time to expiry (addendum 1, A2).
- **Spread charges and the short-option minimum** are in the file (BSE: `somTiers` and `dSpread` blocks, from about line 2,070,066). Their layout is read in Stage 1.
- **Lot size is not in the file** (risk arrays are per unit; no `<lot>` tag). Lot sizes come from a contract master, checked per date, never recalled.
- **NSE timing:** the `i01` file for a date is created the evening before (15 Dec file: 22:58 on 14 Dec). It is what a broker uses before the open. The end-of-day file is created at 17:30 on the day.

## Q3. Where is the per-contract extreme loss margin?

- NSE's public `ael` file covers **stock derivatives only**; it has no index rows.
- The per-contract ELM file named in NCL circular 070/2025 was not found at a public address.
- **So for NIFTY and SENSEX options, ELM is computed from the published rule:** 2 % normally, 3 % for strikes more than 10 % out of the money from the previous close, 5.25 % beyond 9 months, plus 2 % on the contract's own expiry day (SEBI, from 20 Nov 2024). Still open: whether the expiry-day 2 % is taken on the strike or on the underlying (addendum 1, A1). The Stage 3 broker cases check the rule.
- BSE's equivalent ELM source: not yet found.

## Q4. What does a broker add?

Not yet measured. The broker's "SPAN" should equal the exchange SPAN from the same file. The broker's "Exposure margin" should equal ELM plus any broker add-on. Stage 3 separates the two: the broker figure is read before 09:00 IST against the `i01` file (NSE) or the BOD file (BSE).

## Volume

About 55 to 60 MB unzipped per exchange per day, so about 4.5 to 5 GB per exchange for the period. The reader keeps only NIFTY and SENSEX index options and their parameters, and discards the rest. Everything runs on Local; nothing on the production box.

## Open items

1. **NSE bulk download:** the files were only probed, not kept. A small downloader fetches `i01` and end-of-day for the 77 days into the same Local folder as BSE (next step, no blocker).
5. **Storage on Local:** move all risk files out of Downloads into one folder outside git (operator to name it); about 1.3 GB zipped per exchange.
2. Read the spread-charge and short-option-minimum blocks (Stage 1).
3. ELM base on expiry day: strike or underlying (circular; then Stage 3).
4. A lot-size source per date.
