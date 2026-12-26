<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/engine_note_to_consultant_2026-12-11.md -->
# Engine note to the consultant: state on Fri 11 Dec 2026, one decision (Q1) and four items outstanding for review

**From** the engine lane (hub), through the operator. **Written** Fri 2026-12-11, about 11:30 IST.
**Follows** `engine_note_to_consultant_meridian_trade_2026-12-10.md` and the framework frozen on 10 Dec 08:16 IST.
**Attached design:** `meridian_trade_inc2_design_DRAFT_v0.2_2026-12-11.md` (the three Situation Contracts, the
premium data contract, the readiness matrix).

**What is asked of you:**
1. A view on **Q1** (section 2): which pin Structure Migration follows.
2. A review of **four items** the operator has not yet ruled (section 3). Your S109 close review of 5 Dec is taken as
   answered and closed; these four are not assumed resolved.
3. Any objection to the two smaller proposals in section 4.

## 1. What has changed since the freeze

**Rulings by the operator**

| When (IST) | Ruling |
|---|---|
| 10 Dec 08:27 | Expiry-day wall window goes on for NIFTY on Tue 15 Dec and SENSEX on Thu 17 Dec. ADR-034 accepted |
| 10 Dec 09:00 | Tape to 15:45 in two parts: the recorder now (keep-alive); the live labels to 15:45 later, as a new capability |
| 10 Dec 10:15 | The recorder plan approved with the engine's conditions (stop at 15:55; one-step rollback; a restart-override test before the first extended day) |
| 10 Dec 17:15 | The futures close-check gate ("intraday OI checked against a second live source") is met, on one day's evidence |
| 11 Dec 04:16 | The tape stop-rule fix approved (pin `9d3b224`) |
| 11 Dec 05:40 | The production box's unattended upgrade moved from 11:30–12:30 IST (inside the session) to 23:00 IST |

**Step 0 (production stabilisation): closed items**

- Tape stop rule: full box suite passed, installed 11 Dec, running today.
- Zero-price guard on three more views: applied 10 Dec; the read-back equals the rehearsal.
- Bar timestamp fix: on the box; first live cycle today ended cleanly.
- Timed morning checks with alerts: installed 10 Dec. **First live morning today: the Kite reminder fired once at
  08:00 and cleared; Dhan 08:25, tape 08:52 and first cycle 09:25 all passed.**
- Expiry run status under the 15:30 stop: verified on both indices (NIFTY 8 Dec, SENSEX 10 Dec): 78 normal runs,
  6 late, 4 after the stop.

**Step 0: still open**

- The data checker does not judge the 15:45 cycle.
- The daily breadth table has not been updated since 4 Dec (cause not read). None of the three contracts uses it.
- The SENSEX rule-card row ranges are out of date, so its chain reads "degraded" on good data.
- The cause of the vendor's zero price on 7 Dec is unknown; no such run has been written since the guard.
- The one-login Kite flow is built and merged but not installed; the token steps were still done by hand today.

**Not verified:** on the SENSEX expiry day the Board's "late expiry" state (15:00 to 15:30) was not seen. The
engine's two scheduled looks did not run. "Contract stopped" was seen at 15:54. The next chance is NIFTY on 15 Dec.

**Measured for the readiness matrix (counts only)**

- Per-cycle history: 5 Oct to 10 Dec, 45 days, about 3,640 rows per index, none without a pin leader.
- Tape labels: live from **30 Nov** only, 8 days. Per index 1,190 label rows. HIT and ABSORBED together: 20 rows on
  NIFTY, 5 on SENSEX. On SENSEX 20.5 % of labels could not be read because the wall strike was outside the strikes
  the recorder subscribes to.
- Depth data therefore begins one day before the reserved window of the expiry quote study opens. Very few
  unreserved depth days exist before February 2027.
- Not yet measured: usable-quote coverage of the chain on unreserved history (the query is written; it runs after
  today's close).

## 2. Q1: which pin does Structure Migration follow?

**What was found (code read on `main`, 11 Dec; no data read):**

- The pin the operator ruled on 21 Nov is the **gross pin**: strikes within 5 % of spot ranked on
  gamma × (call OI + put OI) × spot², where gamma is the mean of the vendor's two leg gammas when both are positive.
  It uses **no net gamma**, so it has no V1 or V2 variant. The Board's Pin tile has shown it since 25 Nov.
- The view that gives it (`v_gex_pin_gross`) covers the latest run only. It has no kept history.
- The kept per-cycle history table is written from the older **netted** ranking (on the stored V1 net). Its "pin
  leader", and the "held for cycles" and pin state derived from it, are a different quantity. The two can name
  different strikes on the same run. How often they differ has not been measured.

**Options**

| | What it does | For | Against |
|---|---|---|---|
| **(a)** engine's recommendation | Structure Migration computes the gross pin for the current and the previous cycle from the kept per-strike snapshots, by the same expression as the view, and stores leader, runner-up, shares and lead in its own immutable record | Follows the ruled definition. Needs no net gamma, so it does not wait for the V2 views. No change to the capture path. Inputs are kept from 25 May, so past days replay the same way | The gross pin's history then lives in the situation records, not in the general history table; other readers do not get it |
| **(b)** | Follow the netted leader already in the history table | Available today; 45 days already kept | Not the ruled definition. Rests on the V1 net, which the audit of 22 Nov found wrong in sign on 8.6–9.9 % of runs with a clearly non-zero total. A read would say "pin" and mean something the Board's Pin tile does not show |
| **(c)** | Add gross-pin columns to the history table and write them each cycle | One history for every reader; cleanest long term | A schema change and a writer change on the capture path. Under the framework that is an increment of its own, and two are already active |

**The engine's view:** (a) now; (c) later, when a slot is free, if other readers need the history. (b) is not
recommended.

**A related question the engine still owes (code and view read, no data):** whether the Board today shows the gross
pin in the Pin tile while its pin state and "held for cycles" come from the netted leader. If so, that is a
keep-alive defect on the Board, separate from Structure Migration.

**Your view is asked on:** (a), (b) or (c); and whether a third cause label, `GAMMA_APPEARED` (the leader changed
because the vendor's gamma for a strike appeared or vanished, not because positioning moved), belongs in version 1.

## 3. Four items outstanding for review

The operator has not ruled these. The engine states where each stands and what it would recommend. The engine has
not re-verified the engineering status of each beyond the records cited.

### 3.1 Box work in market hours: the second ruling (S108-J, 29 Nov)

- **The rule now:** in 08:30–15:40 IST the production box takes reads, git and jobs under a memory cap. CPU-heavy
  jobs (the full fixture suite, backfills, replays) stay outside those hours "until one live session on the new size
  has been measured with the tape writer and the V2 hook both on, then a second ruling".
- **State:** both have been on together since 1 Dec. The planned measurement (7 Dec, 10:00–15:00) is not in the
  engine's records as done; that day went to the market-hours change. Indirect figures from the tape lane's day
  records: tape peak memory 512 to 527 MB; slowest tape cycle 49 s of a 300 s grid; about 2,000 to 2,400 MB of the
  box's 3,836 MB available outside the session.
- **What has changed since the rule was written:** the session now runs to 15:45, and the tape recorder is being
  extended to 15:55. The rule's "15:40" is out of date whatever is decided.
- **Engine's recommendation:** keep the rule; move its end to 15:55; do the measurement on one ordinary day before
  any relaxation. The box has 2 vCPUs on burst credits, and nothing today is blocked by the rule: the overnight
  window has carried every heavy job, including a 10-hour suite.
- **Asked of you:** agree, or say what evidence would justify relaxing it.

### 3.2 Step 12: the V2 views

- **What it is:** seven views (`v_gex2_*`) that read the V2 net-gamma tables, so the Board's net-gamma family (net
  gamma, strike exposure, concentration, Net peak, net river) can move from V1 to V2 in one release (step 13).
- **State:** V2 has been written beside V1 since 1 Dec, with history from 25 May. Its gate checks 3 and 4 closed on
  5 Dec. The views are **not designed and not approved**. The Board still reads V1 for that family. Two design
  questions are unruled: what the views do on expiry day after the stop, and the near-zero cut for showing the sign
  of net gamma (0.05 proposed).
- **What today's finding changes:** none of the three Situation Contracts needs net gamma (section 2). So step 12 is
  not on the path of increment 2. It matters only for the Board's net-gamma tiles.
- **Engine's recommendation:** schedule step 12 as its own increment after increment 2, not inside it. Until then
  every Board tile on V1 net stays labelled as V1.
- **Asked of you:** whether leaving the net-gamma tiles on V1 for some weeks longer is acceptable, given the known
  sign error rate, or whether they should be hidden or flagged meanwhile.

### 3.3 The `p3b2` job

- **What it is:** the invariant checker for the V2 tables. Its V1 counterpart runs every 5 minutes. For V2 the check
  functions exist and were run by hand over the backfilled history (19,050 runs; no failure). **No scheduled job
  exists**, and it was never approved.
- **State:** V2 rows have been written live for 9 trading days with four rule cards watching presence and row
  counts, and nothing watching the invariants.
- **Engine's recommendation:** approve the job as keep-alive, at a slow cadence at first (for example once after the
  close), since it adds a monitor and no capability. Its run time on a live day must be measured before any
  in-session cadence.
- **Asked of you:** agree, or hold it until step 12.

### 3.4 Loading the hand-loaded tape days

- **What it is:** six end-of-day tape tables were filled by hand, one day at a time, by the operator with the tape
  lane. They feed the tape's pre-registered scoring run, due in December once 6 expiries per index or 30 trading
  days exist. The live tape tables (from 30 Nov) are separate and are loaded automatically.
- **State:** the hand loads stopped about 6 Nov. The rule cards of those six tables were retired on 10 Dec, so their
  silence no longer raises an alert; the tables are kept.
- **The choice:** (i) load the missing days before the scoring run, so it runs on the full span; (ii) run on what is
  loaded and say so; (iii) declare the hand-loaded route closed and score from the live tables only, which is a
  change to the pre-registration.
- **Engine's recommendation:** (i), by the tape lane, outside market hours, with counts recorded per day. It is data
  loading, not analysis, so it does not touch the pre-registration. The engine has not checked whether raw data for
  every missing day still exists; the tape lane must confirm that first.
- **Asked of you:** agree with (i), and say whether any missing day that is a reserved day of the expiry quote study
  needs separate handling.

## 4. Two smaller proposals in version 0.2

- **Wall Encounter, version 1, reports the tape label as an observation only.** No claim about how often a label
  occurs at a wall or what follows it. Reason: 8 days of labels and the SENSEX window limit.
- **Premium Evolution waits for one measurement** (usable-quote coverage by distance from spot, hour and days to
  expiry) before its contract is frozen.

## 5. Next from the engine

1. Run the coverage measurement tonight and fold it into the design.
2. Read the Board's pin-state path (section 2, last paragraph).
3. Return the three contracts for freezing once Q1 is ruled.
4. Mon 14 Dec: the steps for Tuesday's NIFTY wall-window switch.
