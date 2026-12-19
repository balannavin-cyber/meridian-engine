<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_experiment_register_2026-12-19_addendum47.md -->

# MERIDIAN TRADE experiment register, addendum 47: operator's ruling on the forward test; the Q1-R wording; ENTRY-1F by pre-commitment; RAND-1 submitted

Engine lane, Sat 19 Dec 2026, written 12:10 IST. Nothing is run by this record.

## 1. The operator's ruling (12:07 IST, his own words, in summary)

Option C (everything sealed; only operational success, times and hashes visible), **conditional on the original frozen Q1-R wording permitting sealed automated processing; if it is prohibited, revert to B. Q1-R's integrity takes precedence.** Investigate classification at entry time within the market-hours rule, otherwise document the limits of evening classification. ENTRY-1 unchanged. Tape and summed futures OI as shadow evidence where permitted. Define the random comparator at once, three comparisons, for his freeze. The SENSEX one-session observation kept for the maturity work. No rule changes.

## 2. What the frozen Q1-R text says (read: `claude/expiry/expiry_q1r_prereg_FROZEN_2026-12-03.md`, sections 3, 7, 8)

- Section 7: "one extraction, one run of a script hashed before it meets the data, one look in the first days of February. **No interim read of any kind.**"
- Section 3: the study's source is `option_chain_snapshots`. Sample days are every expiry day from 2026-12-01 to 2027-01-29 and "the two sessions before each expiry day with the same front expiry". Its list of what has and has not touched the sample states, as a fact that matters: "no script has loaded them".
- The text has no exemption for a sealed or automated read.

**Engine's finding: sealed automated processing is not permitted by the wording.** The ENTRY-1 read loads `option_chain_snapshots` (quotes, open interest) for the entry day; a script doing that on a reserved index-day is a read "of any kind", whoever sees the output, and the text itself counts a script loading the days. Production's own capture and Board cycles are not research reads and are untouched.

**So the condition fails and the ruling's own fallback applies: B.** No ENTRY-1 read, sealed or not, of any day in the Q1-R window before the Q1-R look.

## 3. ENTRY-1F under B, with nothing lost: pre-commitment

Every input of the classifier is stored by production each day with its storage time, and the classifier uses only rows stored by 09:50 on the entry day (a later row is LATE and unusable). So the decision for any entry can be rebuilt exactly, later, from the stored rows. What must be fixed **now** is the code and the rules, before the forward days exist:

| Fixed today | sha256 |
|---|---|
| Principles v0.3 | `b7fd59e3bf6bd565fef3681a02ee28d9e232ab37a8338760f3e25bd51d3dab76` |
| `run_entry_sheet.py` | `e1127bf033715d83cdd0da0fdcb7ec376486559a41dbff9a84d2a9e6ab38182d` |
| `run_entry_apply.py` | `469fe877c45d6e57015eadc7ca3d9bffda5203dadb018477b7f584bacc2964f9` |
| `run_entry_join.py` | `eb3ed9e48469091574880a813bb57e0b490be378f34beb46510faa3f7fc46963` |
| `run_read1_stage0.py` | `4ebc4d7526fe5fe77cee137bcfae309094b29332144bce930dba06634e56e990` |
| `merdian_compute/situations/readsheet.py` | `778a2cb7493b44c932cec5166bdaaa7304cfbc59123262e70afdc64a5c12f7f6` |

All as on `main` at `5bc5bc0`.

**ENTRY-1F, registered:**

- Forward period: every weekly expiry of NIFTY and SENSEX whose first entry day is on or after Mon 21 Dec 2026. First block: to the last expiry on or before 29 Jan 2027.
- One run, after the Q1-R look in early February 2027: positions built, sheet, classification (hashed), then the join, in that order, by the code above. Any change to that code needed to run it (a window constant, a lot size, a holiday) is listed line by line in the run record; no rule line may change.
- Same baseline, exits, comparators and tables as ENTRY-1, plus RAND-1's three comparisons.
- Missing data: as principles v0.3 section 2. Execution: the baseline's quotes plus one tick a leg, as in ENTRY-1.
- Later blocks, after the Q1-R window: classification at entry time becomes possible; how to do it inside the market-hours rule (a light, single-day read at about 10:00) is to be designed and ruled before then.
- Limits: the engine and the operator will have watched these weeks by February; the protection is that the rules and code were fixed and hashed before the weeks existed, the same protection Q1-R itself uses. There is no "evening classification" and so no same-day-stop gap.
- Shadow evidence (no part in any decision): tape and futures OI of every listed month are already stored daily by production; nothing extra is read now.

**One thing to check now:** that nothing deletes the inputs before February. Asked of the operator: the list of scheduled database jobs (names, schedules and commands only; no market row is read).

## 4. RAND-1

Definition and expectations: `meridian_trade_RAND1_random_comparator_v1.0_FOR_FREEZE_2026-12-19.md`, submitted for the operator's freeze. Code and test are delivered with it and are not to be run before the freeze.
