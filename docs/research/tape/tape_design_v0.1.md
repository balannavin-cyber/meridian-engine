# Tape (order-flow layer) — design v0.1 and pre-registration skeleton

**Status:** DRAFT for operator ruling, written Sat 2026-10-31 18:15 IST from the S104-side chat. Supersedes `claude/retail/orderflow_recorder_decisions.md` (D-OF-1 kept; D-OF-2 and D-OF-3 re-ruled below). Not a plan with PASS lines yet — that is the day-0 CC prompt, written after this is ruled.

**Operator's framing (stated 2026-10-31):** the order-flow read is core to MERIDIAN; build it in MERIDIAN, develop and run it on the retail box for the POC, move the runner to the production box after the test reports; operator-only view, words free; no retail tape now; retail may later gain conviction from the tape only when each user's tape is computed from that user's own broker session (hidden mechanism is fine, hidden provenance is not); get it going as fast as the retail buildout showed is possible.

---

## 0. Rulings (operator agreed 2026-10-31 18:09 IST — "agree to all")

| # | Ruling |
|---|---|
| T-1 | Tape **code** lives in `meridian-engine`: `merdian_compute/tape/` (pure library) and `services/tape_runner/` (the only process with a websocket). Tape **rows** live in MERIDIAN's Supabase as sidecar tables `tape_*` (own RLS, `merdian_ro` readable, ADR-031 provenance). Raw ticks live in S3, never in the database. |
| T-2 | The **retail box** hosts a development clone of the engine and the runner for the POC. Carve-out from the retail scope line: that clone may push `tape/*` branches only (GitHub branch rule); `main` is reached only by the operator's merge from Local. The runner never calls Dhan. D-OF-2 is replaced by this row. |
| T-3 | Runner fencing: own Linux user, own systemd unit, `MemoryMax` / CPU weight / nice, `ulimit -v`, local disk cap 2 GB with a hard stop, S3 upload every 5 min, heartbeat row the health check reads. |
| T-4 | Operator-only view = a **`/tape` page in Marketview** (already Google-auth gated to the operator), via the normal Lovable → staging → guard → promote path. Existing board pages untouched. Not subject to the retail UI freeze (TD-MR-38), which covers the retail app. |
| T-5 | Move of the runner to the production box is a later ruled step: after G5 reports and the box is resized (t3.small → t3.medium). The move is one systemd unit and one credential; code, tables and board do not change. |
| T-6 | The pre-registration (§6) is hashed and committed before the first live recording minute. |
| T-7 | **Speed:** compress the retail-style buildout; raw recording goes live on the first market day after day-0 setups; everything downstream is built from recorded data in parallel. |

**Open for ruling (needed before day 0):**

| # | Question | Recommendation |
|---|---|---|
| O-1 | Kite credential for the runner before retail P3b exists | Use the operator's personal Kite Connect app and daily token now (connection 2 of the 3 Kite allows per token; production breadth feed holds 1); MALPHA's 03:00 UTC cron pushes the token to the retail box the way it pushes it to MERIDIAN's `.env`. When P3b lands, switch the runner to the operator's own retail session token. Decide the separate-app question (₹500/month) then, not now. |
| O-2 | S3 bucket account and region | New bucket in the **MERIDIAN** AWS account, `eu-north-1` (same account and region as the deploy bucket and the future runner host). |
| O-3 | Strike window | ATM ± 20 (NIFTY) / ± 15 (SENSEX) at 09:00; strikes added when spot crosses ± 12, never removed. |

---

## 1. Where it runs and where it lives

```
 retail box (ap-south-1, ubuntu@ip-172-31-30-166)       MERIDIAN account (eu-north-1)
 ┌──────────────────────────────────────────┐           ┌──────────────────────────────┐
 │ ~/meridian-tape-dev  (engine dev clone)  │  tape/*   │ GitHub meridian-engine       │
 │   CC worktrees, tests, mutants           │──────────▶│   main ← operator merge only │
 │                                          │           └──────────────────────────────┘
 │ tape_runner (systemd, user tape)         │  PutObject ┌──────────────────────────────┐
 │   Kite ws ──▶ raw ticks ──▶ local ──────────────────▶│ s3://meridian-tape-raw/       │
 │              └▶ library ──▶ tape_minute ─────────────▶│ Supabase: tape_* sidecar     │
 │                 (classification OFF until G4)        │ Marketview /tape (operator)  │
 └──────────────────────────────────────────┘           └──────────────────────────────┘
 after G5 + resize: the same unit starts on ssm-user@ip-172-31-35-90, stops here.
```

**Cadence:** capture tick-by-tick (every Kite packet, as received); classify per tick, accumulate to **1-minute** rows (`tape_minute`, the storage grain); roll up to the **5-minute** γ-run clock for the board (`tape_strike_cycle`). Nothing below one minute enters the database.

---

## 2. Spec v0

### 2.1 Instruments and feed
- NIFTY and SENSEX, front expiry; strike window per O-3; plus front future and the index.
- Kite Connect websocket, **full mode**: LTP, last traded qty, cumulative volume, OI, 5×5 depth, exchange timestamp. ~100 instruments per index, one connection.
- Session 09:00–15:40 IST on trading days (calendar from `trading_calendar`; CLOSED on holidays, not MISSING).

### 2.2 Raw capture (replay source of truth)
- One record per packet: `recv_ts` (box clock, UTC), `exch_ts` (Kite's), instrument token, all full-mode fields.
- Files: per instrument-hour, newline-delimited, gzipped; shipped to `s3://meridian-tape-raw/<symbol>/<IST date>/` every 5 min; a daily `MANIFEST.sha256` plus `subscriptions.json` (instrument list and the minute each was added). Files are immutable once uploaded. Retention indefinite.
- Local cap 2 GB → runner stops and alerts; the site is untouched.

### 2.3 Classification v0 (`merdian_compute/tape/classify.py`)
- Quantity = delta of cumulative volume between consecutive packets of the same instrument.
- Side by the quote at the previous packet: price ≥ ask → BUY; ≤ bid → SELL; inside the spread: above mid BUY, below mid SELL; at mid → tick test vs the previous trade price; else UNCLASSIFIED (counted, never dropped).
- Pure: `(prev_packet, packet) → (qty, side)`; no clock, no I/O.

### 2.4 Tables
| Table | Grain | Columns (v0) |
|---|---|---|
| `tape_minute` | instrument × minute | buy_qty, sell_qty, uncl_qty, trades, vwap, bid_qty_5, ask_qty_5, oi, oi_delta, exch_ts_max, run_id, code_sha, config_version |
| `tape_strike_cycle` | symbol × strike × γ-run ts | balance_5 / 15 / 30 = (buy−sell)/(buy+sell), dw_balance (Δ-weighted), resting_imb = (bid−ask)/(bid+ask), classified_share, signed_gex_cr (writer side = passive side: γ × (buy − sell) × spot² in Cr), cum_since_open |
| `tape_events` | event | ts, symbol, strike, kind ∈ {WALL_HIT, RUNNERUP_CONC, WALL_THIN, PERSIST_OPP, CLASSIFIED_COLLAPSE}, magnitude, run_id |
| `tape_daily_report` | symbol × day | completeness, gaps_gt_60s, classified_share_by_hour, tick_count, vs_prev_day |

### 2.5 Contract (ADR-031)
- Product `tape_minute` per symbol in `data_contracts`: expected rows per minute = subscribed instruments; freshness 90 s; movement check on volume; status OK / DEGRADED / STALE / MISSING / CLOSED into `cycle_health`; heartbeat row every minute.

### 2.6 Non-functional
- RAM ≤ 300 MB, CPU niced; reconnect with exponential backoff; token-expiry detection (page); exchange-vs-receive clock skew logged; one process, one connection; no Dhan.

### 2.7 Replay and paper-trade hooks (designed in now, built later)
- Because every record carries `exch_ts` and `recv_ts`, and each day has `subscriptions.json`, a replay driver can feed a day into the same library and the `/tape` page at any speed with a scrubbable clock; the chain side replays as-of from `gex_strike_snapshots` / `option_chain_snapshots` (ADR-008). Paper fills price off the recorded bid/ask + 0.15 % slippage (R6.2), only for instruments inside that day's window; outside the window the replay refuses, never guesses.

---

## 3. Harness (built while building; Loop D: every check has a fixture where it must fire)

| Layer | Proves | Fixture | Mutant |
|---|---|---|---|
| Unit | Classification on synthetic streams with planted answers; buy+sell+uncl = Σ volume deltas; signed γ reconstructs from parts | Generator with seeds | Flip the mid rule; drop UNCLASSIFIED |
| Replay | Day through the library is bit-for-bit; no wall clock | Day-1 raw files | Inject `now()` |
| Contract | Expected set / continuity / freshness / movement fire on seeded defects | Gap, frozen quote, closed day | Disable one check |
| Integration | Runner → local → S3 → table; manifest hashes match | One recorded hour | Corrupt a file |
| Chaos | Socket drop and reconnect; token expiry; disk cap hit stops only the runner | Killed socket; forced 403; 50 MB cap | Remove the cap |

Build method as retail: Opus plans and reviews, Sonnet builds, one CC process in its own worktree, `/clear` per phase, `/cost` at each close, every PR with checks that have PASS lines and a mutant per check, merged only through the operator.

---

## 4. Fastest path (fail-fast gates)

| When | Build | Gate — stop if it fails |
|---|---|---|
| **Day 0 — this weekend** | Operator setups (§5); CC phase 1: runner raw-only + fences + contract heartbeat + unit/mutant suite for `classify.py` (library exists, not wired live); pre-registration hashed | **G1** library classifies ≥ 80 % of synthetic volume correctly; invariants hold; fences proven by chaos tests |
| **Day 1 — Mon 2 Nov** | Raw recording live from 09:00 on the operator's token | **G2** completeness ≥ 99 % of minutes, no gap > 60 s, tick counts plausible |
| Day 2–3 | Replay Monday through the library offline → `tape_minute`; daily report | **G3** classified share ≥ 50 % by 10:00, ≥ 70 % after; replay bit-for-bit |
| Day 4–5 | `tape_strike_cycle` on the γ clock; events v0; Lovable prompt for `/tape`; staging read | **G4** page reads sensibly on three recorded days (qualitative) |
| Week 2 | Classification ON live (shadow); `/tape` promoted; daily reports accrue | — |
| Weeks 2–6 | Record 6–8 expiries per index | **G5** pre-registered H-A / H-B scored; NO is a valid outcome (DECLINED-ON-EVIDENCE) |

Build time to a working operator view: about one week. Time to G5 is bounded by expiries, not build.

---

## 5. Operator setups (day 0)

1. **S3 bucket** (MERIDIAN account, eu-north-1): `meridian-tape-raw`, versioning off, default encryption on, no lifecycle rule, block public access on.
2. **IAM user** `tape-runner-retail` with one inline policy: `s3:PutObject`, `s3:ListBucket` on `arn:aws:s3:::meridian-tape-raw` and `/*` only; no Get, no Delete. Keys to the password manager, then to the retail box `/etc/tape/env` (mode 600, owner `tape`). Never in chat or a repo.
3. **Kite token path** per O-1: extend MALPHA's 03:00 UTC cron to push the token to the retail box (`/etc/tape/kite.env`).
4. **GitHub**: branch protection on `meridian-engine` allowing the retail box's deploy key to push `tape/*` only.
5. **Retail box**: user `tape`, `~/meridian-tape-dev` clone, systemd unit installed by CC, `/etc/tape/` owned by `tape`.
6. **Marketview**: no change until day 4.

Exact commands are given in the day-0 CC prompt and in a setup block for the operator, one step at a time, each with the output that means PASS.

---

## 6. Pre-registration skeleton (to be completed and hashed before the first recording minute)

**Dataset:** every recorded trading day from the first; expiries counted per index; the first 45 minutes of each session excluded from H-B (classification is thin before ~10:00, per the parity target founder's own note); days with completeness < 95 % quarantined.

**H-A — sign on the book.** Per symbol per γ run per strike in the window: unsigned sign (`gex_cr` sign, OI arithmetic) vs tape sign (`signed_gex_cr` sign, cumulative since open). Metric 1: agreement rate, with the base rate under independence. Metric 2: realised 30-minute range after the run, conditioned on agree / disagree, against a null of no difference. Metric 3 (expiry days): close vs the pin zone, conditioned on whether the tape sign at the pin agreed. **n:** ≥ 6 expiries per index before scoring. **NO:** agreement no better than the base rate AND no conditional range difference at the stated level → tape sign adds nothing to the label; DECLINED-ON-EVIDENCE.

**H-B — early warning (lead time).** For each chain event at a strike (wall ΔOI move ≥ x % of wall OI, leader step, flow-vs-book flip), find the first tape event of a matching kind at that strike in the preceding 60 minutes. Metric: lead time in minutes (chain event ts − tape event ts). **NO:** median lead ≤ 5 minutes (one cycle) or the tape fires before fewer than half of chain events → not an early warning; at most a confirmation.

**Both:** thresholds x and the event definitions are written here before data is seen; the scoring SQL is committed with the pre-registration; the hash of this file is recorded in the ledger; nothing in §2.4 event definitions changes after the hash without a new pre-registration.

---

## 7. Retail stance (unchanged, recorded here so the design honours it)
- No retail tape now.
- Retail may later gain conviction from the tape only when the tape is computed per user from that user's own broker session, with the same library. Mechanism hidden, provenance never. Wording stays descriptive (counsel's limit).
- The library is therefore written from day one as a per-session component (`ticks in → classified minutes out`), not a box-bound script.

## 8. What this does not do
- Does not place orders. Does not touch the production box, its token chain, or Dhan. Does not alter any existing board page or label. Does not enter the state vector or the read sentence before G5 and a separate ruling (§8.5 of the roadmap).
