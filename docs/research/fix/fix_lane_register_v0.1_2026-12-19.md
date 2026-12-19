<!-- pk: lane=engine; git=meridian-engine:docs/research/fix/fix_lane_register_v0.1_2026-12-19.md -->

# Fix lane (MR-FIX): defect register v0.1

Engine lane (project manager), Sat 19 Dec 2026, 13:16 IST. Built from `claude/engine_not_behaving_as_built_list_2026-12-18.md` (its A to D numbers are kept in the "was" column) plus what was found on 19 Dec. **States are from the last record read; nothing was re-tested for this register.** Re-testing is the lane's first job (FIX1). Every item is keep-alive (tag KA): it restores or maintains existing behaviour and adds no capability.

**Priority:** P0 dated or can stop the system; P1 can corrupt data or research without anyone noticing; P2 known wrong, contained; P3 Board presentation; P4 small or cosmetic. **R** in the last column marks an item that can compromise research now running or planned.

## 1. P0: dated, or can stop the system

| ID | was | Item | Owner | Closes on | R |
|---|---|---|---|---|---|
| FX-01 | C4 | The recorder has no weekday or holiday rule. Hard date **Fri 25 Dec** (closed day). Until fixed: no Kite login that morning, no retail-box reboot 08:50 to 15:55 with a valid token on it | Fix lane designs; OFL lane owns the recorder code; engine applies | A closed-day start refuses to record, shown on a test; in force before 25 Dec, or the manual rule confirmed in writing for that day | |
| FX-02 | new | Supabase shows outstanding invoices and warns of service disruption (seen 19 Dec 12:15) | Operator | The banner gone | R |
| FX-03 | new | Three old Supabase functions were still deployed on 19 Dec and a secret that opens them was shown in the engine conversation; deletion not yet confirmed | Operator | The Edge Functions list shown empty, or the secret changed | |

## 2. P1: silent, can corrupt data or research

| ID | was | Item | Owner | Closes on | R |
|---|---|---|---|---|---|
| FX-10 | B5 | No writer for official VIX closes; they stopped on 11 Mar 2026 unnoticed; history was filled by hand to 26 Nov; `india_vix_daily` is empty | Fix lane | A scheduled writer with a data contract; rows for every session from 27 Nov; the empty table removed or explained | R (ENTRY-1F reads official VIX closes as context) |
| FX-11 | C3 | `eod_health_check` failed on 15 Dec; cause not read | Fix lane | Cause named; a failing check reaches the operator | R |
| FX-12 | C1 | The health checker calls futures OI and tape MISSING at 09:15 every day because it does not know each feed's start time; the false alarm hides real ones | Fix lane | Each feed judged from its own first grid point; one clean 09:15 on a live day | |
| FX-13 | B1, B2 | SENSEX runs with frozen open interest and no stale signal (25 to 29 Sep, 16 to 19 Nov, registered); derived tables for 16 to 19 Nov not rebuilt (167 runs); no guard stops a repeat | Fix lane; engine runs the rebuild | A stale-OI signal at ingest; the rebuild done and counted | R (SENSEX diagnosis) |
| FX-14 | B14 | Futures OI and tape miss one or two of 79 cycles on ordinary days | Fix lane with FOI and OFL | Cause named for 16 and 17 Dec; a miss is recorded as a miss | R |
| FX-15 | B3 | 21 Oct 2026: a trading day with no capture at all; cause not read | Fix lane | Cause named; the day filled from Fyers or registered as lost | R |
| FX-16 | C2 | The Kite token was cancelled during the day on 16 Dec (likely the 07:30 flush); the note for the retail lane was never passed on | Engine passes the note; retail lane fixes | The note delivered; five clean mornings | |
| FX-17 | C6 | The futures-OI services run from an unmerged branch (`foi/live-ingest`) | FOI lane; engine merges | The running code is on `main` | R |
| FX-18 | B12 | Breadth for 3 Dec is 31 rows short; the gap-fill cannot repair a partly filled date | Fix lane | The fill repairs a partial date; 3 Dec complete | |
| FX-19 | B10, B11 | 7 Dec: a vendor zero price reached the pipeline; runner failures 15:05 to 15:30. Guards are in; causes unknown | Fix lane | Causes named, or closed as not reproducible with the evidence listed | |
| FX-20 | B13 | October: a SENSEX second-expiry no-bid episode, days not identified | Fix lane | The days listed and registered if they qualify | R |

## 3. P2: known wrong, contained

| ID | was | Item | Owner | Closes on |
|---|---|---|---|---|
| FX-30 | B9 | The Board still reads V1 net gamma, which drops legs with blank vendor gamma; V2 runs beside it | Engine (step 13; needs the operator's approval) | The Board on V2 |
| FX-31 | B7 | Since-morning flow and the DEX flow/book split are not stored per cycle | Operator's ruling, then engine | Ruled; stored or declined |
| FX-32 | B15 | Tape labels carry no expiry column; the tape writer re-sends at the newest grid point | OFL lane | Their close |
| FX-33 | C7 | The protected-branch rule on `main` does not bind administrators | Operator | The setting changed, or accepted in writing |
| FX-34 | B6 | The 11 Mar VIX row differs from the official close by 0.145 | Fix lane (with FX-10) | Corrected or explained |
| FX-35 | new | The futures reading follows the nearest contract only, so rolling reads as unwinding (register addendum 43). Not to be changed in ENTRY-1; a shadow reading over all months is owed | Engine | A shadow column, outside every frozen rule |

## 4. P3: what the Board shows (worked last)

| ID | was | Item | Needs |
|---|---|---|---|
| FX-40 | A1 | Pin-state labels come from the netted ranking while the Pin tile shows the gross pin | Operator's ruling: relabel or note |
| FX-41 | A2 | Two different concentration numbers under one name | A tech-debt row; a rename |
| FX-42 | A3 | Regime words flip on a net gamma that cannot be told from zero; "-0.00 of gross" | Re-check; a near-zero band already exists in V2 |
| FX-43 | A4 | "Leader today" list does not reconcile with its own change count | Re-check; cause |
| FX-44 | A5 | On a SENSEX expiry day the Flows tab mixes two expiries | Fix |
| FX-45 | A6 | Pin and corridor can stay put while modelled net gamma changes sign ten minutes apart; nothing marks it | Design decision |
| FX-46 | A7 | Net DEX swings on flat open interest (stored vendor deltas); the DEX "gap" jumps late in the day | Re-check; a label that it is a modelled proxy |
| FX-47 | A8 | Loading states drawn as values ("no errors", "0 (0.00%)", "no run") | Fix (TD-S100-NEW-2) |
| FX-48 | A9 | The 3D IV surface still draws after the `authenticated` revoke | Operator's look |
| FX-49 | A10 | Board gamma is not time-scaled the way the parity target's is | Operator's ruling (R26) |
| FX-50 | A11 | Closing minutes: live spot stops at 15:15, no official close print, SENSEX net gamma flipped twice 15:15 to 15:30 | Re-check under the 7 Dec hours |

## 5. P4: small

| ID | was | Item |
|---|---|---|
| FX-60 | C5 | The Kite callback writes four journal lines for five steps |
| FX-61 | C8 | `run_read1` exploration script crashes with no argument |
| FX-62 | D1 | The System Map says `expiry.status.enabled` exists; no such row |
| FX-63 | D2 | Older documents cite the bare-IP Board address |

## 6. Closed or not defects

- **C9** (`gross_pin_parity` job): removed 19 Dec 12:36 IST. Twenty-five dead scheduled jobs removed the same day (register addendum 50).
- **A12** (rule card cannot judge "unchanged across cycles"), **B4** (2 Oct frozen cycles, excluded by rule), **B8** (history starts 5 Oct): accepted limits, not worked.
- Not defects: the Board is computed on the 5-minute cycle spot; SENSEX ΔOI is withheld by ruling; `equity_intraday_last` reads "not auditable" by design.

## 7. What can compromise research, in one place

| Research | Items |
|---|---|
| ENTRY-1F (forward, run in February from stored rows) | FX-02 (a suspended project stores nothing), FX-10, FX-11, FX-14, FX-17 |
| SENSEX diagnosis (used weeks) | FX-13, FX-15, FX-20 |
| Q1-R (window to 29 Jan) | FX-02, FX-11. **No fix may read a reserved index-day's values; see the brief** |

## 8. Order of work

1. **FIX1, the checking pass:** every P0 to P2 item re-tested read-only; "not re-checked" replaced by a dated state with its evidence; a one-paragraph fix plan for each.
2. FX-01 before 25 Dec.
3. Quick safe items (FX-12, FX-18, FX-61, FX-62).
4. Silent-death items (FX-10, FX-11, FX-14).
5. Data repairs (FX-13, FX-15, FX-20).
6. Board items, after the operator's rulings.
