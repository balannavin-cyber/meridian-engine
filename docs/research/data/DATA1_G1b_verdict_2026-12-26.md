<!-- pk: lane=data; git=meridian-engine:docs/research/data/DATA1_G1b_verdict_2026-12-26.md -->

# Gate G1b, the older vendor against Fyers. Verdict

## 1. NIFTY (Sat 26 Dec 2026): FAIL, front and next, on one cell each

Run by the operator on the production box, read-only, finished 20:45 IST, with `data1_g1b.py` at `28c79c8`. Definitions: plan section 11, confirmed by the engine before the run. Four weeks (June, September, December 2025, March 2026), 40 cells. Full output: `DATA1_G1b_NIFTY_output_2026-12-26.txt`.

| | Front | Next |
|---|---|---|
| Open-interest lines, cells passed of judged | **15 of 16** | 14 of 14 |
| Minute test, cells passed of tested | 20 of 20 | **19 of 20** |
| Control misses its line | 12 of 12 | 16 of 16 |
| **Verdict** | **FAIL** | **FAIL** |

**The two cells:**
- **Front, 16 December 2025 (expiry day):** call side 0.556 %, line 0.3 %. Its leg gap passes (0.307 %, line 1.0 %) and its put side is 0.000 %. The same contract shows 0.709 % on the call side the day before, which is not judged.
- **Next, 12 March 2026:** the open-interest half of the minute test. Sum of differences 686,855 a minute earlier, 69,615 at the same minute, **27,625 a minute later**. At the same minute 99.1 % of 1,068 readings are exactly equal. Price passes: 100.0 % equal.

**The rest is close to identical:**
- Leg gap at most 0.013 % on the other 15 judged front cells, and at most 0.017 % on 10 of the 14 next cells; the largest that passes is 0.431 % (next, 17 December 2025, line 1.5 %).
- At the same minute, price is exactly equal on 99.2 % of readings or more in every cell, and open interest on 98.6 % or more.
- The control gap is 8.86 % or more everywhere.

**So the two vendors' minutes and prices line up.** That is a reading, not a verdict: the gate failed and no line is changed.

**Script error, found 26 Dec, 21:30 IST, by this lane.** `data1_g1b.py` as run read the older vendor only up to that day's next expiry. An expiry that became "next" during the week therefore had no carried readings on that side, although the definition says both vendors carry. Fed with two identical vendors, the script fails the "next" rank. It can touch seven judged cells: NIFTY next on 17, 18, 19 September and 17, 18, 19 December 2025, and SENSEX next on 13 March 2026. **It does not touch either NIFTY miss**, any front cell or any minute test. The definition is unchanged; the script is corrected, with a test that fails on the old one.

## 2. What makes the two NIFTY misses: diagnosis

`data1_g1b_legs.py` at `37c29cf`, 21:05 to 21:10 IST. Full output: `DATA1_G1b_NIFTY_legs_output_2026-12-26.txt`.

- **Front, 16 December: the hole is at Fyers.** *(Wrong. Corrected 27 Dec, section 5: the hole is in our pull.)* The pull holds no reading of the 27,400 and 27,450 calls. The older vendor does: 1.53 million and 0.17 million open interest on average. They are 100 % of the gap; without contracts that only one vendor holds, both sides are 0.000 %. The same two make the gap on the 15th.
- **Next, 12 March: 10 of 1,068 readings differ at the same minute.** On 8 of the 10 the older vendor already has the figure that Fyers shows a minute later. One reading (23,500 call, 13:00, 60,645) is 87 % of the sum.
- The third contract missing at Fyers for the 16th is the 27,400 put; for 30 December it is the 17,000 call. The pull log recorded five NIFTY December contracts as "error -99"; to be matched by name. **26 Dec, 22:13 IST: the pull kept no names.** Its files hold the number of contracts (442 for 16 December, 529 for 30 December) and only counts of empty answers. Whether Fyers refuses these contracts for good or failed once can be shown only by asking for them again.

The cells stand failed.

## 3. SENSEX (Sat 26 Dec 2026): front PASS, next FAIL as run

Run by the operator on the box, read-only, 21:20 to 21:25 IST, same script (sha256 `9c287939...`). Full output: `DATA1_G1b_SENSEX_output_2026-12-26.txt`.

| | Front | Next |
|---|---|---|
| Open-interest lines, cells passed of judged | **16 of 16** | 12 of 13 |
| Minute test, cells passed of tested | 20 of 20 | 20 of 20 |
| Control misses its line | 12 of 12 | 16 of 16 |
| **Verdict** | **PASS** | **FAIL as run** |

- Front: leg gap at most 0.024 % on every judged cell.
- Next: the other 12 judged cells are at most 0.079 %. **The failing one is 13 March 2026 (contract of 25 March): leg gap 10.003 %, sides 7.144 and 16.620 %.** It is the one SENSEX cell the script error touches. Whether the error is the whole reason is not shown until the corrected script has run.
- At the same minute, price is exactly equal on 98.6 % of readings or more in every cell, open interest on 99.2 % or more.

**Order of the runs, against the engine's word:** the NIFTY contract diagnosis ran at 21:05, before SENSEX at 21:20; the engine had asked for SENSEX first. Script and definitions were the same file on the box in both, fixed before either.

## 4. Rerun on the corrected script, both indices (Sat 26 Dec 2026)

Allowed by the engine; `data1_g1b.py` sha256 `4aeca17f...`, box, read-only, NIFTY 22:20 to 22:24 IST, SENSEX to 22:34 IST. Every cell: `DATA1_G1b_NIFTY_rerun_output_2026-12-26.txt`, `DATA1_G1b_SENSEX_rerun_output_2026-12-26.txt`. The first tables stay on record (sections 1 and 3).

| | Open-interest lines | Minute test | Control misses | **Verdict** |
|---|---|---|---|---|
| NIFTY front | 15 of 16 | 20 of 20 | 12 of 12 | **FAIL**, as before: 16 December |
| NIFTY next | 14 of 14 | 19 of 20 | 16 of 16 | **FAIL**, as before: 12 March |
| SENSEX front | 16 of 16 | 20 of 20 | 12 of 12 | **PASS**, as before |
| SENSEX next | 13 of 13 | 20 of 20 | 16 of 16 | **PASS** (was FAIL as run) |

**Only the seven cells named in section 1 changed.** Leg gap before and after, %:

| Cell (all "next") | First run | Rerun |
|---|---|---|
| NIFTY 17, 18, 19 Sep 2025 | 0.095, 0.017, 0.012 | 0.001, 0.002, 0.002 |
| NIFTY 17, 18, 19 Dec 2025 | 0.431, 0.101, 0.083 | 0.085, 0.084, 0.082 |
| SENSEX 13 Mar 2026 | 10.003 | 0.022 |

What is left on the three December cells is the 17,000 call of 30 December, which the pull does not hold. SENSEX's next expiry stays without an open-interest series all the same: it failed G1a (TD-DATA1-NEW-7), which this gate does not touch.

## 5. The missing contracts: OUR PULL WAS INCOMPLETE, not Fyers (Sun 27 Dec 2026)

`data1_ask.py`, allowed by the engine, run by the operator on the Local PC at 07:12 IST. Nothing loaded. **All four contracts came back with bars:**

| Contract | Bars | First | Last |
|---|---|---|---|
| 16 Dec 27,400 call | 750 | 15 Dec 09:15 | 16 Dec 15:29 |
| 16 Dec 27,400 put | 245 | 16 Dec 11:25 | 16 Dec 15:29 |
| 16 Dec 27,450 call | 750 | 15 Dec 09:15 | 16 Dec 15:29 |
| 30 Dec 17,000 call | 649 | 15 Dec 11:00 | 19 Dec 15:29 |

**So this lane's reading of 26 December, "the hole is at Fyers", was wrong.** Fyers holds these contracts; our pull lost them. "Error -99" is a passing failure. The shared puller retries network errors and rate limits, but files every other answer without bars under "empty", next to real "no data", and marks the expiry as finished.

- **Would a retry have filled all six?** It filled the four that could be named. The first pull counted five for NIFTY in December and one for SENSEX's 15 October 2026 expiry. The other two have no name on record, so for them it is likely and not shown.
- **What it changes:** the NIFTY front cell of 16 December stands failed on the data that was compared, but the cause is a gap in our copy of Fyers, not a disagreement between the vendors.
- **Fixed for this lane:** `data1_pull.py` asks again after an "error" answer, three times in all, then counts it as failed, so the expiry is not marked finished; the contract is written by name to `data1_refused.csv`.
- **Checked, 27 Dec, 07:18 IST: `fyers_chain_bars_1m` (30 March to 28 August 2026) lost none.** Same puller, without the fix; its log holds 50 expiries and no such error. None either in the November pull, the August top-up, part C, parts B1, B2 and B4, or the two older chain pulls on the PC. All six are in the pull of 26 December: NIFTY 16 Dec 2025 four (three named), NIFTY 30 Dec 2025 one (named), SENSEX 15 Oct 2026 one (no name).
- **The engine's count, 27 Dec, by index and month of expiry** (`fyers_chain_1m_out`, counts only; contracts asked, lost): NIFTY March 614, 0; April 2,088, 0; May 2,012, 0; June 2,445, 0; July 1,862, 0; August 1,874, 0; September 1,464, 0. SENSEX April 2,740, 0; May 1,800, 0; June 1,566, 0; July 1,872, 0; August 1,404, 0; September 718, 0. Together 50 expiries, 22,459 contracts, **none lost**.
- **The SENSEX pull of 15 Dec for 16 to 19 Nov** (`fyers_chain_1m_repair_1116`): 2 expiries, 1,028 contracts, **none lost**; 666,130 bars, the figure loaded. The other older folder, `fyers_chain_out`, is a 3-minute pull of June to August 2026.
- **Limit:** a contract wrongly answered as plain "no data" leaves no trace in a log. G1c's count of legs Fyers lacks is what would show it.
- **The engine, 27 Dec:** correction accepted; no re-pull; lost contracts are not patched into the proof table. The verdict stays FAIL on record.
