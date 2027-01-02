<!-- pk: lane=data; git=meridian-engine:docs/research/data/DATA1_SENSEX_build_proposal_2027-01-02.md -->
# SENSEX, the older year: build PROPOSAL, 2 January 2027

Data lane (MR-DATA), session DATA1. Asked for by the engine, 2 Jan, 08:47 IST. **Nothing is built, loaded or written in code.** What may be built rests on the seven gates and the engine's rulings (`DATA1_SENSEX_step4_2026-12-31.md`, sections 24 and 26).

## 1. What is built

1 April 2025 to 27 March 2026, into the lane's table `data1_series_5m`, beside NIFTY. 71 marks a day from 09:20 to 15:10, two rows a mark: the front expiry and the next.

| Series | Front row | Next row |
|---|---|---|
| Open interest a side; its change since the previous close, from 10:00, the first session of a new front included; max pain | Yes (S1, S1f, S1v) | **Blank** (G1a) |
| Put and call walls, on our own window | Yes. Ordinary days with `WALL_WINDOW_NOT_PROVEN` (S7) | **Blank** |
| Gross gamma in the 5 % band, pin with `NEAR_TIE`, top share | Yes (S3) | Blank, as for NIFTY |
| ATM IV, expected move | Yes (S6) | Yes (S6) |
| Front less next | Yes, where the next expiry can be solved | - |
| Skew, call side | Yes | Yes, with `SKEW_WEAK_CONTROL` |
| Skew, put side | Yes; ordinary days before 10:00 blank with `SKEW_PUT_OPENING` | Yes, with `SKEW_WEAK_CONTROL` |
| Our own forward | Yes (S5, V) | Stored as an input of the volatility. Not tested on the next expiry, not a reading |
| **Net gamma, its sign, DEX** | **Blank in every row** (S4) | Blank |
| Walls to the stop, on expiry days | **Blank:** not among what the engine allowed | Blank |

**Rows: at most 34,824,** as for NIFTY: 246 sessions, 142 rows a full day, 108 fewer on 21 October 2025. 34,682 if 5 June 2025 has no SENSEX bars at all: it has no front chain at 11:00 (check S01). The count is read before the month is built, and every mark without a row is named.

| Month | Sessions, as NIFTY | Rows at most | Fyers week for check B | Loaded? |
|---|---|---|---|---|
| June 2025 | 21 | 2,982 | 16 to 20 June | Yes |
| September 2025 | 22 | 3,124 | 15 to 19 September | Yes |
| December 2025 | 22 | 3,124 | 15 to 19 December | Yes |
| March 2026, to the 27th | 18 | 2,556 | 9 to 13 March | Yes |
| April 2025 | 19 | 2,698 | 21 to 25 April | **No** |
| May 2025 | 21 | 2,982 | 19 to 23 May | **No** |
| July 2025 | 23 | 3,266 | 14 to 18 July | **No** |
| August 2025 | 19 | 2,698 | 18 to 22 August | **No** |
| October 2025 | 21 | 2,874 | 13 to 17 October | **No** |
| November 2025 | 19 | 2,698 | 10 to 14 November | **No** |
| January 2026 | 20 | 2,840 | 19 to 23 January | **No** |
| February 2026 | 21 | 2,982 | 9 to 13 February | **No** |

## 2. The order

1. **June 2025 alone:** built twice, checked, reported, accepted, loaded, read back. It has the old expiry weekday, Tuesday.
2. **September, December 2025 and March 2026,** in one run. September has the new weekday, Thursday. Their Fyers weeks are loaded, so steps 1 and 2 need no load of bars.
3. **The eight weeks of Fyers bars** into the proof table.
4. **The other eight months,** in one or two runs.
5. **After the last month is accepted:** the proof table is copied out, compressed, with its sha256, and dropped (the engine's ruling of 31 December).

Each step on the engine's separate word.

## 3. Labels

NIFTY's labels keep their rules. `NET_SMALL`, `DEX_NOT_CHECKED` and `WALL_STOP_NOT_CHECKED` cannot occur, because those figures are blank. `SHORT_CARRY` (1 to 16 April) and `SPECIAL_SESSION` (21 October) stand as for NIFTY. **Four new names, for SENSEX only:**

| Label | When | What it does |
|---|---|---|
| `WALL_WINDOW_NOT_PROVEN` | Front row, ordinary day, a wall is given | Label only. No study uses these walls without saying so |
| `SKEW_PUT_OPENING` | Front row, ordinary day, before 10:00 | The put side is blank |
| `SKEW_WEAK_CONTROL` | Next row with a skew | Label only |
| `NEXT_PRICES_ONLY` | Every next row | Open interest and all that rests on it are blank |

**The finer wall label that the engine offered** (would the wall change with a window up to 12 % narrower or wider) **is not proposed now.** It needs a gate of its own in October. It can be added later without building again, if the marked runs are computed apart. The plain label stands until then.

## 4. The code

A third version, `data1_build3.py`, in the manner of the second: the builder `data1_build.py` is imported unchanged, and the rows it makes are then cut to what section 1 allows, with the labels of section 3. **No figure is calculated differently from NIFTY's.** Two inputs are SENSEX's own:
- **28 April 2025** has no stored spot. Fyers' index closes of gate SP1 (`spot_fyers.csv.gz`) are used on that day only, with `fyers_index_candles` in `spot_source` (*engine, 28 Dec*).
- **Sessions** are the days on which the option table has SENSEX bars, weekends too.

**Tests that can fail for the reason they name:** a next row with open interest, a net gamma anywhere, a missing label, the put skew before 10:00, another spot source on any other day, and NIFTY's June rebuilt by the same code equal to the loaded rows.

## 5. The table

One SQL file, for the engine's review, applied by the operator. No row already there is touched; every one is tested against the changed rules.
- **Days:** SENSEX, June 2025 only at first; a second file for the other months.
- **Open interest, its carried share and max pain may be empty,** but only on SENSEX's next row, and there they must be.
- **Net gamma, its sign, DEX and the walls to the stop must be empty on every SENSEX row.**
- **The four labels, each with its rule:** none missing, none where the rule does not hold.
- Rehearsed on a scratch PostgreSQL 16, with good rows that go in and broken rows that are refused by the rule named for them.

## 6. What accepting a month means

As for NIFTY; no line is new or moved.

- **A1** rows and sessions; **A2** built twice, the same file; **A3** the table holds what the file holds; **A4** open interest by another road, front only, equal to the unit.
- **B, the same code on Fyers' bars of the month's week:** front: walls 98 % (either tied strike); max pain 95 %, never more than one strike; change 95 %; gross median 5 % and nine in ten within 10 %; pin 95 %; top share 1 point; ATM IV median 2 % and 95 % within 5 %; skew and front less next median 0.5 points. Next: ATM IV and skew. Net gamma and DEX fall away. The runs it should judge are stated before each run; under 90 % is INCONCLUSIVE.
- **C, reported:** the coverage of every series (90 % of runs on 90 % of days); every label and blank; each THIN blank with its time. **The engine's point on expiry days is stated there: the width of the walls' window is not proven.**
- **D** falls away: it compared net gamma.

**Said beforehand:**
- **The next expiry is thin in the older year** (TD-DATA1-NEW-6). Its volatility, and front less next, may miss the coverage line in some months. Then they are kept and recorded as not usable by themselves.
- Front less next, skew and gamma were proven in October 2026, the open interest's change and the walls in November. For the older year they rest on the same code, on S5's V and on G1b: one month or two of proof for twelve of use.
- Check B compares two vendors on the same window. It does not show S7's miss again.

## 7. Time and size

| Step | Where | Time | Adds to the database |
|---|---|---|---|
| One month, built twice and checked | Production box, read-only, `ulimit -v 700000`, low priority | About 30 minutes, by NIFTY's runs (one build of December 2025 took 10) | 0; a file of about 0.35 MB |
| All twelve months | The same, in four runs | About 6 hours in all | 0 |
| The load of the year's rows | Operator's PC | Minutes | **About 17 MB**, as NIFTY's year |
| The eight weeks of Fyers bars, 1,671,551 rows | Operator's PC | Minutes | **About 313 MB** |
| **Together** | | | **About 330 MB** |
| The proof table's drop, at the end | SQL editor | | Gives back about 1.4 GB |

**Disk:** 54.2 GB of about 89 GB on 31 December, 61 %. With 330 MB it stays at 61 %, far under 80.

**Hours:** on weekdays 15:55 to 05:45, loads outside 08:30 to 15:45, as before. **Asked: on Saturday and Sunday at any time,** if no other heavy job runs. The run script refuses by the clock today and would be changed for that.

## 8. What the engine is asked

1. The content of section 1, the blanks above all.
2. The four label names.
3. The order, June 2025 first.
4. Weekend hours.
5. The word to write the code, the table's SQL and their tests. Each comes for reading before anything runs.

## 9. The engine's answer, 2 January 2027, 09:09 IST, and what was written for it

**Accepted:** the blanks, the four labels and their rules, the order (each step on its separate word, the eight Fyers weeks too), no finer wall label now. **The word to write the code, the SQL and the tests. Nothing runs and no SQL is applied before the engine has read them.**

| The engine's addition | Where it is |
|---|---|
| 1. `SKEW_NOT_CHECKED` stays as for NIFTY on the expiring contract's expiry day (section 3 above did not name it) | The table's rule `data1_series_expiry_day` names no index, so it binds SENSEX as it stands. Rehearsed with SENSEX rows both ways; check A5 reads it in the file |
| 2. The expiry-day limit must be findable in the table | The table's comment: on SENSEX's expiry days the width of the wall window is not proven |
| 3. Keep the two indices apart | Only the loader reads or writes the table, and each of its questions names the symbol. So does every question of the build and the checks (test `n_symbol`). Rehearsed: with a SENSEX month in the table NIFTY's rows, its counts by day and A3 are the same as without. The comment says that every query must name the symbol |
| Weekend hours: by the trading calendar, not the weekday; a special session is a trading day; no start beside another heavy job, which the script names | `data1_month3.py hours`, asked before each month |
| NIFTY's June, rebuilt by the new code, equals the loaded rows | `data1_month3.py compare 2025-06`. It reads the vendor's bars, so the real one runs on the box, on the engine's word. Offline the same comparison passes on the artificial market (tests `n_nifty`, `n_equal`) |

**The files:**

| File | What it is |
|---|---|
| `data1_build3.py` | The third version: the second one imported unchanged, then the cut and the labels, and the spot of 28 April 2025 |
| `data1_month3.py` | The month list (June 2025 alone), the modes `count`, `compare`, `build`, `check`, `hours` |
| `data1_sensex_run.sh` | One month after another, each built twice and checked, as for NIFTY, with the new hours |
| `DATA1_step5_window_sensex_2025-06_PROPOSED.sql` | The table's change |
| `tests/test_data1_month3.py`, `tests/test_data1_sensex_run.sh`, `tests/sql_rehearsal/data1_step5_sensex_rehearsal.py` | Their tests |

**Three things found while writing:**
- **The calendar gate calls a special session on a weekend closed** (ADR-020 Amendment A). Asked alone, it would let a heavy job start on such a day. So the script also reads the calendar's own list of special sessions, and on a listed day nothing starts at all.
- **The gate allows a run when it cannot tell** (no settings, no network). Here that answer counts as a trading day: 15:55 to 05:00. The gate is asked in the production checkout, because its settings are there.
- **A figure that only one side has fails the month,** as for NIFTY (check B). On SENSEX's next expiry, thin in the older year, one THIN blank on one side alone is enough for that. The rule is not loosened; it is said before the run.

**A count before the build:** `count 2025-06` prints each day's expiries, bars and spot minutes, and no price. It settles 5 June, and it shows a day with one expiry only, on which the build would stop.

## 10. After the count, 2 January 2027: 5 June and the change of 6 June (PROPOSED, for the engine)

**The count** (`DATA1_SENSEX_count_2025-06.txt`, sha256 `810114b6`): 20 sessions, at most 2,840 rows, two expiries on every one of them, 71 spot marks on every day. **5 June 2025: no option bar, and a whole day of spot.** So SENSEX traded and the vendor's option table lacks the day. The year has at most 34,682 rows.

**What that does:** the builder takes the change from the last session the table holds. 6 June's change would start from the close of 4 June, two sessions back, with no label. It is the fault of TD-DATA1-NEW-19 once more.

**The cure,** in `data1_build3.py`: where a day with a stored spot lies between a day and the session its change starts from, the change of that day is blank on all its rows, with `NO_PREV_CLOSE`. The label's words already say it: no reading in the previous session. The table's rule `data1_series_prev` holds as it is. Open interest itself, max pain and the walls stay; they use the last reading of the ten sessions before, as for any contract without a bar. NIFTY is not touched. Test `n_gap`; the rehearsal has 6 June in this form.

**It is done before `compare`,** because the code's sha256 changes with it.
