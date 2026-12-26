<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/engine_q1r_reserved_days_and_tape_2026-12-11.md -->
# Q1-R reserved days and the tape manifest and backfill: the engine's reading and proposal (Fri 2026-12-11)

**Written** Fri 2026-12-11 about 13:00 IST by the engine lane, which owns Q1-R (operator, 10 Dec 07:47 IST).
**Status: PROPOSAL to the operator. Not a ruling until he says so.** Asked by the OFL lane through the operator
(12:31 IST): which of 27 Nov, 30 Nov and the December days may be added to the raw-recording manifest and the
hand-loaded backfill, per index.

**Read for this:** `claude/expiry/expiry_q1r_prereg_FROZEN_2026-12-03.md`, sections 3, 7 and 9, in full.

## 1. What the frozen text says

- **Source of the study:** `option_chain_snapshots` only (section 3). Section 9 says the result settles nothing about
  any other source.
- **Confirmatory days:** every expiry day from 2026-12-01 to 2027-01-29, per index.
- **Controls:** "the two sessions before each expiry day with the same front expiry".
- **The text names 27 and 30 November itself:** "The control days of the 1 December expiry (27 and 30 November) are
  on the box's disk; no script has loaded them."
- **Section 7:** one extraction, one run, one look after 2027-01-29. "No interim read of any kind."

## 2. A correction to the engine's own records

**NIFTY 27 Nov and NIFTY 30 Nov are reserved days.** They are the two controls of the NIFTY expiry of 1 Dec. The
engine's access records list sample days from 1 Dec only, and design v0.2, the v0.3 amendment and the M2 fixture rule
say "the reserved window opens 1 Dec". That is right for SENSEX and wrong for NIFTY. The OFL lane's plan caught it.

Consequences, applied today:
- The coverage measurements M1 and M2 end at **2026-11-26 for NIFTY** and at 2026-11-30 for SENSEX. The M2 fixture
  rule is amended (dated, before any run).
- The engine checks its access records for any read of NIFTY 27 or 30 Nov and adds what it finds to the register.
  Known so far: counts only (`gex_run_v2` runs per day, 23 to 30 Nov; `tape_live_label` counts from 30 Nov; the
  `gex_cycle_history` span). No read of a price, gamma or pin of those two NIFTY days has been found. This check is
  not complete.

## 3. Which days are reserved, per index (to 14 Dec; the rule continues to 2027-01-29)

| Day | NIFTY | SENSEX |
|---|---|---|
| 2 to 26 Nov | free | free |
| Fri 27 Nov | **reserved** (control for 1 Dec) | free |
| Mon 30 Nov | **reserved** (control for 1 Dec) | free |
| Tue 1 Dec | **reserved** (expiry) | **reserved** (control for 3 Dec) |
| Wed 2 Dec | free | **reserved** (control for 3 Dec) |
| Thu 3 Dec | free | **reserved** (expiry) |
| Fri 4 Dec | **reserved** (control for 8 Dec) | free |
| Mon 7 Dec | **reserved** (control for 8 Dec) | free |
| Tue 8 Dec | **reserved** (expiry) | **reserved** (control for 10 Dec) |
| Wed 9 Dec | free | **reserved** (control for 10 Dec) |
| Thu 10 Dec | free | **reserved** (expiry) |
| Fri 11 Dec | **reserved** (control for 15 Dec) | free |
| Mon 14 Dec | **reserved** (control for 15 Dec) | free |

In an ordinary week NIFTY is reserved Friday, Monday and Tuesday; SENSEX is reserved Tuesday, Wednesday and Thursday.
A holiday moves the pattern: the expiry day and its two controls are always taken from the data's front expiry, not
from the weekday. Each later week is to be checked the same way before any day is treated as free.

## 4. What the rule allows on a reserved index-day (the engine's reading)

The study's source is the chain table. The tape's raw recordings are a different source, so section 7 does not name
them. But they hold prices of the same options on the same days, and the frozen text's own freshness list treats any
sight of a sample day's prices or pins, from any route, as something to disclose. The engine therefore reads the
rule as follows.

| Action on a reserved index-day | Proposal |
|---|---|
| **Manifest metadata:** object counts, bytes, segment labels, `CLOSED` marker, checksum-file line count, minutes live, restarts, feed gaps, watchdog trips, upload failures, the **number** of strikes subscribed, the front expiry date | **Allowed**, entered in the access record first. None of it is a price, a quote, a gamma or a pin |
| **The lowest and highest subscribed strike** | **Left out** for a reserved index-day. The subscription window is centred on the index level, so the range gives the day's level |
| **Deterministic load** of a reserved day into the six end-of-day tables, by the existing frozen transformation, with only counts read back | **Allowed in principle, but not asked for now.** See section 5 |
| **Any read of values** from a reserved index-day: ticks, depth, option prices, wall strikes, label outcomes against later prices | **Not allowed** before the one look |
| **Counts by label, status or reason** | Allowed, entered in the access record first (the working rule since 5 Dec) |

So for the manifest: **every day from 2 Nov may be added, for both indices**, with the strike range left out on
reserved index-days. For free index-days the manifest is as the OFL lane planned it.

## 5. The backfill, and a conflict the operator must rule on

**The days the hand-loaded route is missing (about 6 Nov onward) that are free for both indices run to 26 Nov.**
Those can be loaded now, subject to the manifest. SENSEX 27 and 30 Nov are free as well.

**For reserved index-days the load is not the issue; the scoring is.** The tape's own pre-registered scoring run is
triggered at 6 expiries per index or 30 trading days. Every expiry day from 1 Dec is a Q1-R confirmatory day. A tape
scoring run that includes December therefore reads outcomes on Q1-R's reserved days: a different study, a different
source, but the same days. The framework (section 7) says reserved days are opened "only on an explicit trade-off
put to the operator". This is that trade-off.

| Option | What it does | Cost |
|---|---|---|
| **A** | The tape scoring run uses only index-days that are free under section 3 | Keeps Q1-R untouched. The tape sample loses about three days in five from 27 Nov, and every December expiry day. Its expiry-day trigger cannot be met from December |
| **B** | The tape scoring run uses all days, under its own frozen rule. Its use of reserved days is entered in the Q1-R register as a disclosed exposure. Nobody changes Q1-R's frozen rules or script afterwards | The tape study keeps its sample. Q1-R can no longer say that no outcome of its days was seen before its look; it can still say its rules and script were fixed first. The tape score shows none of Q1-R's own quantities (leg-gamma agreement, price response) |
| **C** | The tape scoring run waits until after Q1-R's look (first days of February 2027) | Both studies stay clean. The tape verdict is about seven weeks later. Nothing in increment 2 waits for it: Wall Encounter version 1 uses tape labels as observations only |

**The engine's recommendation: C if nothing needs the tape verdict before February; otherwise B.** A is the worst of
the three: it damages the tape study's own pre-registered sample. The engine does not know of a decision that needs
the tape verdict before February; the operator and the tape lane may.

**Until the operator rules, no reserved index-day is loaded into the six tables.** Loading them early gains nothing,
since they cannot be scored yet under any option but B.

## 6. Asked of the operator

1. Adopt section 4 (the manifest may cover every day; strike range left out on reserved index-days).
2. Choose A, B or C for the tape scoring run.
3. Note the correction in section 2.
