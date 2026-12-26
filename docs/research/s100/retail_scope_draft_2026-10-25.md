# MERIDIAN Retail — scope draft v0.3 (2026-10-25, S100 discussion; for operator ruling)

Status: DRAFT — nothing here is ruled. Each **[R-n]** carries a **recommended default**, so "all recommended" is a
valid single answer. On adoption this file moves to the retail repo; tracker §2.3 points here. v0.2 added: plan
packaging (§1.1a), broker adapters (§1.2a), production path (§5), timeline (§6), approvals (§7). v0.3 adds:
build-on-open-source policy (§1.0), the paid/free bill (§1.0a), the P0 starter selection spike, the revised
timeline, and session-series governance (§8).

## 0. Stance (ruled or stated)

- **G1 regulatory — RESOLVED (operator, 2026-10-25):** counsel confirms the user-broker → per-user-analysis
  structure invokes no SEBI or broker restriction. Standing constraint: descriptive only — no buy/sell levels, no
  entries, no take-profit, in product or marketing.
- **G2 (S99-F):** computing on a user's own broker data, served to that user only, is not redistribution; each
  broker's API terms re-checked at build. **G3:** MERIDIAN's licensed feed is never shared. **G4:** elastic, start small.
- **Parallel build:** separate AWS account (new-account free plan, ~$200 credits / 6 months), separate Supabase
  project, separate repos. Production box, DB and repo untouched. The engine is never cloned-and-modified; retail
  imports it, and only small reviewed interface commits flow into `meridian-engine` by the box route.

## 1. Two layers, two repos

### 1.0 Build-on-open-source policy

The platform's mundane parts are not written from scratch. `retail-platform` starts from a **permissively licensed
(MIT/Apache only) SaaS starter kit** on our stack (Supabase + React/Next): candidates Makerkit free kit, Vercel's
open-source SaaS starter, BoxyHQ, basejump. **P0's first task is a one-day selection spike** — per candidate:
license text verbatim in the repo (no non-commercial riders) · maintenance (last commit, Supabase SDK version) ·
Stripe coupling depth (billing must be one swappable module — ours is Razorpay) · schema fit for our entitlement
tables and per-user RLS · how much we would delete. Exit: a measured pick, or the verdict that a thin own scaffold
is cheaper (~2 extra days). Heavy open-source billing engines (Kill Bill, Lago) are **rejected**: at our scale
Razorpay Subscriptions is the billing engine and we keep only entitlements. Feature-flag platforms rejected for the
same reason. **OpenAlgo (AGPL-3.0) is reference only, never embedded** — adapters are written over the brokers'
official, permissively licensed SDKs. AGPL anywhere in the shipped service is a hard no.

### 1.0a What is paid, against what we need

| Component | Free route | Paid part | When |
|---|---|---|---|
| Accounts / auth / onboarding UI | Supabase Auth + MIT starter — all of it | — | — |
| Database + RLS | Supabase free tier through build/beta | Supabase Pro ~$25/mo (backups, no pause) | launch |
| Billing engine + payments compliance | — | **Razorpay: ₹0/mo, ~2 % + GST per transaction** (verify exact rate at P0) | revenue only |
| Broker: Zerodha | kiteconnect SDK | **Kite Connect app ≈ ₹2,000/mo** (verify at P0) | from P3 |
| Broker: Dhan | API free to us | users may need Dhan's own Data-API plan (806 class) — onboarding friction, not our cost | matrix |
| App host | AWS $200 credits / 6 months | t4g.small ≈ $13/mo after | post-credits |
| Email / domain / TLS | SES ~$0.10 per 1,000 · certbot | domain ≈ ₹1,000/yr | — |
| One-time paid software | — | **none** | — |

Build phase cost ≈ ₹0 until Kite Connect at P3; production ≈ **$40/mo fixed + ~2 % of revenue**.

### 1.1 `retail-platform` — product-agnostic (the reusable piece)

| Module | Scope v1 |
|---|---|
| Accounts & auth | Email + OTP sign-up; sessions; device list; delete-account flow. Supabase Auth. |
| Onboarding | Declarative step engine: a product registers steps (verify email → terms → product steps…); per-user progress; resumable. |
| Plans & entitlements | §1.1a. Products gate by **feature name**, never plan name. |
| Trials | Time-boxed per plan; one per user per product; expiry → `lapsed` state, not deletion. |
| Subscriptions & billing | Razorpay subscriptions + webhooks (create, renew, fail, retry, cancel, invoice record; GST fields). |
| Coupons | Percent / flat / extended-trial; redemption limits, expiry, per-user-once. |
| Notifications | Transactional email behind one interface (broker-token drop, trial ending, payment failed). |
| Admin | Users, subscriptions, coupons, entitlement overrides, audit log; internal route, own auth. |
| Audit & metering | Append-only events: sign-ups, logins, payments, entitlement checks, API usage. |

### 1.1a Plans = bundles of features and limits (functionality per subscription)

Schema: `features` (name, type flag|limit) · `plans` · `plan_features` (plan, feature, value) · `addons` (a plan
fragment granting one or a few features) · `user_entitlements` (resolved view the product checks). Every product
capability is a named feature; a plan is only a bundle; an **add-on sold à la carte is the same row shape**. The
grocery store later defines its own feature names against unchanged machinery.

Illustrative MERIDIAN packaging (**[R-1]** prices, names, trial length — defaults: trial 7 days full Pro; two paid
tiers at launch):

| Feature | Trial | Basic | Pro | Add-on? |
|---|---|---|---|---|
| `board.gamma.front_expiry` | ✓ | ✓ | ✓ | — |
| `board.panes.full_set` (IV, flows, pin, density) | ✓ | — | ✓ | per-pane add-on possible |
| `compute.cadence_min` | 1 | 5 | 1 | — |
| `history.days` | 90 | 7 | 90 | extended-history add-on |
| `indices` | all | NIFTY | all | per-index add-on |
| `alerts.broker_token_preopen` | ✓ | ✓ | ✓ | — |

### 1.2 `retail-meridian` — the product layer

| Module | Scope v1 |
|---|---|
| Broker connect | `BrokerAdapter` interface (§1.2a); v1 = Dhan + Zerodha Kite. Token custody: encrypted at rest, never logged, never in a bundle; Kite's daily ~06:00 IST expiry has a first-class re-auth UX. |
| Pre-open token watch | Every subscriber's broker token checked before the open; notify on a drop (email/WhatsApp; no calls in v1). |
| Per-user compute | Engine compute functions imported as a library; inputs = the user's broker data; outputs to per-user tables; per-user cycles with a fairness cap; cadence from `compute.cadence_min`. |
| Per-user board | Marketview reduced to the retail feature set, reading only that user's rows. **[R-6]** v1 panes — default: Board core (spot, NET Γ, flip, walls, pin, read sentence) + chain; IV/flows Pro-gated. |
| Data isolation | RLS by `user_id` on every per-user table from the first migration; no anon grants; service keys server-side only. |
| Wording lint | The G1 constraint as a build-time denylist (the Lovable-guard pattern) on every release. |

### 1.2a Broker breadth — adapter architecture

One contract: `auth_flow`, `token_lifecycle`, `fetch_chain`, `fetch_positions`, `fetch_funds`, `rate_profile`,
`error_map`. One **conformance test suite** every adapter must pass (incl. token-expiry and rate-limit behaviour,
mocked + sandbox). Adding a broker = one adapter module + its conformance run; target one broker per short cycle
after v1. Candidate order (re-sequenced by the P0 broker matrix — API quality, cost, terms, approval lag):
Dhan, Zerodha Kite (v1) → Upstox → Angel One → Fyers → 5paisa → Shoonya/Finvasia → AliceBlue → ICICI Breeze →
Kotak Neo → Paytm Money. Constraint is operational: each needs an operator developer-app registration (Kite
Connect ₹2,000/mo; others vary), each with its own lag and terms — registrations start in P0. **[R-4]** default:
Dhan + Kite v1, matrix decides the rest.

### 1.3 What flows INTO `meridian-engine` (the only production-touching work)

1. Compute functions made importable (packaging only, no behaviour change).
2. Any needed view made multi-tenant-safe or duplicated into the retail schema.
3. Contract tests in the offline suite covering the exported surface retail depends on.

Each lands as a normal S-session commit by the box route, suite green.

## 2. Sandbox topology

- **New AWS account** (free plan): one t4g.small (app + staging nginx). **[R-7]** region — default ap-south-1
  (Mumbai: retail users are India; the engine's eu-north-1 placement followed the broker whitelist, which does not
  bind the retail app host).
- **New Supabase project** (free tier): platform + product schemas; synthetic users; a sampled anonymised slice of
  engine output for board dev. Never production credentials, never the licensed feed.
- **Repos:** `retail-platform`, `retail-meridian`, private, under `balannavin-cyber1`. CC commits directly in the
  sandbox (standing ruling, §7-C); Rule 0, pre-registered checks and mutants on guards still apply.
- **CI:** offline-suite pattern per repo; deploy = rebuild from migrations alone (doubles as the BR audit).

## 3. Build phases

| Phase | What | Exit gate |
|---|---|---|
| P0 | **Starter selection spike (§1.0)**; scope ruled; accounts opened (AWS, Razorpay KYC, broker dev apps, domain); sandbox + repos + Supabase up; broker + billing matrix (measured fees) | dry rebuild from migrations passes |
| P1 | Platform skeleton **on the chosen starter**: auth, accounts, onboarding engine, entitlements; admin read-only | synthetic user signs up, onboards, holds entitlements; suite green; **token usage measured → cost extrapolation (§6a)** |
| P2 | Billing: Razorpay test mode end-to-end (trial → subscribe → renew → fail → cancel), coupons | every webhook path tested incl. replay / out-of-order |
| P3 | Broker connect v1 (Dhan, then Kite), token custody, pre-open watch | operator's own accounts connect on staging; drop alerts fire |
| P4 | Per-user compute + reduced board; isolation pen-test | two synthetic users provably isolated (tested, not asserted) |
| P5 | Restricted beta: real brokers, test-mode → live payment keys | **[R-8]** beta size — default: operator + 5 invited |

§2.2 prereq unchanged: BS rows marked "OPEN · retail" close **before P5**, not before P0. Building the retail stack
from `sql/` + repo discharges much of BR en route.

## 4. Rulings owed

[R-1] prices / tier names / trial length (defaults in §1.1a) · [R-2] launch coupon policy (default: one
extended-trial coupon for beta invitees) · [R-3] email provider (default SES) · [R-4] broker v1 pair (default
Dhan + Kite) · [R-5] cadence per tier (default 5-min Basic / 1-min Pro) · [R-6] v1 panes (default §1.2) ·
[R-7] region (default ap-south-1) · [R-8] beta entry (default operator + 5) · **[R-9] billing entity for GST — no
default, operator's call** · [R-10] support channel (default email only) · [R-11] doc home (default: retail repo
owns its docs; meridian-engine keeps only the interface contract).

## 5. Production path (no "move back")

Three facts make the migration a non-event: the Supabase DB is independent of AWS and never moves; the stack
rebuilds from migrations alone; retail never lands on the MERIDIAN production box. So: **before the free period
ends (6 months or credits), upgrade the sandbox account to paid — it becomes retail production.** Nothing migrates;
credits simply stop. If a different account/instance is ever wanted: launch from the rebuild script → point staging
DNS → verify → flip DNS → retire the old instance. The MERIDIAN engine keeps its own box and account permanently;
the only artefacts that ever move into it are §1.3's interface commits, continuously, not at the end.

## 6. Timeline (estimate, not a measurement)

P0 1–2 days (with operator, incl. the spike) · P1 ~3–4 days (on the starter) · P2 ~1 wk · P3 1–2 wks · P4 ~2 wks ·
P5 ~2 wks → **~2 weeks to the finished reusable platform (P0–P2)**, **~5–8 weeks to beta**, parallel to normal
MERIDIAN sessions. Long poles are external and start in P0: Razorpay KYC, broker app approvals.

### 6a. Model policy and cost

Top model: architecture, schema, security review, adapter design, integration debugging. Sonnet-class:
implementation against an agreed spec with tests. Haiku-class: mechanical work (fixtures, formatting, templated
migrations). Expected split ≈ 25 / 65 / 10. **Cost is measured, not recalled:** P1's exit gate includes reading the
actual token consumption and extrapolating P2–P5 from it; no figure is asserted before that measurement.

## 7. Go-aheads to start (one batch)

- **A — Rulings:** R-1…R-11 ("all recommended" valid; R-9 has no default).
- **B — Operator account creation (P0):** new AWS account (fresh email + card) · Razorpay + KYC (start first) ·
  Kite Connect developer app · Dhan API access · domain name · billing entity (R-9).
- **C — Access for CC:** the two repos under `balannavin-cyber1`; SSM/SSH to the sandbox instance; sandbox Supabase
  keys in its `.env`; standing ruling that **CC commits directly inside the sandbox** (box-route paste discipline
  stays for anything touching `meridian-engine`).

P0 is delivered as a numbered runbook in the session style — every click and command in full with its expected PASS
output; browser steps drivable in Chrome with the operator signed in.

## 8. Session series and project knowledge (operator, 2026-10-25)

Retail runs **inside this project** as its own session series: **MR-S1 — <date>**, MR-S2 …, never bare S-numbers, so
engine history is never shadowed. Hygiene: every retail doc in project knowledge lives under `claude/retail/…`;
rulings as `rulings_mr_s<n>.md`; retail sessions never write the engine's generated extracts (`CURRENT.md`, tracker,
`tech_debt_LATEST`, reference — those come only from `pk_extract` at engine closes). Every MR session prompt carries
the scope line: retail repos read-write; `meridian-engine` read-only; the production box and DB are never touched;
interface changes land through an engine S-session by the box route. **Revisit at beta:** when anyone beyond the
operator works on retail, it moves to its own project taking `claude/retail/` with it; the engine project keeps only
the interface contract.
