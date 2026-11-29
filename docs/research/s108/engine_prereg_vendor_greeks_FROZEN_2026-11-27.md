# Pre-registration: vendor gamma against Black-Scholes (FROZEN v2)

**Lane:** engine (MR-ENGINE). **v2 written:** Fri 2026-11-27, after the operator's four rulings of 07:28 IST. This is the pin lane's step 12a; it gates the Board move (step 13), not the live writer (step 11). It replaces the measurement-only draft of 19 Nov, whose five queries were never run on production.
**Nothing has been run on production. No outcome has been read.** Claude runs no SQL; the operator does. Read-only, one look, outside 08:30 to 15:40 IST.

**What changed from the first version (the four rulings):**
1. G1 and question (a) use only legs with vendor gamma at or above 2e-4 (section 3, 4).
2. Verdicts are computed under every spec that passes the reference gate; a verdict stands only if all passing specs agree, otherwise "depends on the convention, no verdict". The G1 statistic is reported for all four specs (section 3).
3. Stratum S1 (dte 0 after 15:30 IST) is descriptive only, no verdict (section 4).
4. Question (a) is reported and decided separately for strikes below the forward and above it; no pooled call-against-put verdict (section 4).
Also added: the SQL statement count and expected times (section 7).

## 1. Questions

- **(a)** At a strike where the call leg's and the put leg's vendor gamma disagree, which is nearer the Black-Scholes gamma computed from that leg's own vendor IV? Answered separately below the forward and above it.
- **(b)** For NIFTY legs far from spot whose vendor gamma is above 5e-5, is that gamma consistent with Black-Scholes from the leg's own IV (real), or far above it (artefact)?

Not decided here: any change to the guard limit or the leg-averaging rule. That is rule v1.3 and an ADR-033 amendment, the operator's. No V2 figure goes on the Board or into any view the operator reads for trading before he rules on this study.

## 2. Reference gamma

For a leg with spot S, strike K, IV σ (vendor IV divided by 100), time T in years, forward F:
d1 = [ln(F/K) + σ²T/2] / (σ√T), **G = φ(d1) / (S σ √T)**, φ the normal density (closed form, no solver).

The vendor's convention for T and F is unknown, so four specifications are fixed now:

| Spec | T | F |
|---|---|---|
| P1 | calendar time from the run's `ts` to 15:30 IST on the expiry date, over 365 days | parity forward of the run |
| P2 | same as P1 | spot |
| P3 | calendar time to 24:00 IST on the expiry date | parity forward |
| P4 | same as P3 | spot |

**Parity forward of a run:** the median over strikes with |K/S − 1| ≤ 0.4 % of K + call mid − put mid (mid = (bid + ask)/2 where bid > 0 and ask ≥ bid, else last price). It uses no vendor greek. A run with no such strike pair has no parity forward: it is dropped from P1, P3 and from the below/above split, and the count of dropped runs is reported.

**Below or above the forward** (for question (a)) always uses the run's parity forward, under every spec, so that the sides are the same in all four: below = K < F, above = K ≥ F.

T from the vendor's vega/gamma ratio is not used: it fixes T from the gamma being tested.

## 3. Reference gate, for each spec and each symbol

**Resolution floor.** The vendor's gamma appears to carry five decimals (every median in the 27 Nov read was an exact multiple of 1e-5; observed, cause unverified). At 2e-4 one step is 5 %. G1 and question (a) therefore use only legs with vendor gamma ≥ 2e-4. A strike enters (a) only if **both** legs are at or above the floor; strikes where one leg is below it are not units, and their count is reported.

**G1.** In-band agreeing pairs (|K/S − 1| ≤ 5 %, both legs ≥ 2e-4, larger gamma over smaller ≤ 1.25), dte 1 and more, in session (09:15 to 15:29:59 IST). **G1 statistic** = median of |ln(vendor gamma / G)| over the legs, calls and puts separately. The spec **passes G1** if both are ≤ 0.10. G1 is reported for all four specs and both symbols whether or not they pass.

**G2 (negative control).** For each spec, recompute G with σ multiplied by 1.5. The G1 statistic must then exceed 0.10. A spec for which it does not is **not a passing spec** (the gate cannot tell it from a wrong reference).

**Passing spec** = passes G1 and G2, for that symbol.

**Combining specs.** Each verdict in sections 4 and 5 is computed under every passing spec. **It stands only if all passing specs give the same category.** If they differ, the result is "depends on the convention, no verdict" and the per-spec categories are reported. If no spec passes, there is no verdict on either question ("reference not matched"), and a further study is the route.

**Limit, stated now.** G1 validates the reference where gamma is at least 2e-4. Question (b) concerns legs at 5e-5 and above, much of it below the floor. A pass of G1 does not by itself show the reference is accurate at those small values. The negative control in section 5 uses near-strike legs for that reason, and (b)'s verdict is labelled "conditional on the reference holding at small gamma".

## 4. Question (a): which leg is nearer

**Unit:** a strike in a run (symbol, run, expiry, strike) with both legs' vendor gamma ≥ 2e-4, IV > 0, |K/S − 1| ≤ 5 %, larger gamma more than 2 times the smaller.

**Per unit:** e_call = |ln(γ_call / G_call)|, e_put = |ln(γ_put / G_put)|, each with its own IV. The nearer leg has the smaller e; if |e_call − e_put| < 0.01 the unit is a tie.

**Strata** (never pooled): S2 dte 0 in session; S3 dte 1 to 2; S4 dte 3 and more; each for NIFTY and SENSEX, each for **below the forward** and **above the forward**. That is 12 cells per spec.

**S1 (dte 0 after 15:30 IST): descriptive only, no verdict.** The contracts have expired and any time to expiry is a convention. Reported for information: the distribution of call gamma over put gamma, counts of runs and strikes, and under P3 and P4 the medians of e_call and e_put. No decision rule is applied.

**Statistic per cell:** per day, the count of units where the call is nearer, the put is nearer, and ties; W = call nearer / (call nearer + put nearer).

**Decision rule per cell and spec** (day is the cluster; bootstrap over days, 2,000 resamples, seed 20261127, 95 % interval, done in the sandbox on the pasted day-level counts):
- **Call leg nearer:** W ≥ 0.60 and the interval's lower end above 0.50.
- **Put leg nearer:** W ≤ 0.40 and the interval's upper end below 0.50.
- **Neither:** otherwise.
- **Insufficient:** fewer than 200 decided units or fewer than 5 days: no verdict for that cell and spec.

A cell's verdict stands only under section 3's agreement rule. Twelve cells are read with no multiplicity correction; the thresholds are fixed, and a single cell at the edge of a threshold should be read as such.

**Descriptive second view, no decision rule:** the same W with one common IV (the mean of the two) for both legs, per cell.

**What it says and does not say.** Which leg's reported gamma is closer to the Black-Scholes value its own IV implies, on each side of the forward. It does not say which IV is right (call and put IV at one strike also disagree; the vendor-forward tilt in the 18 Nov engine note), and using each leg's own IV can make both legs look right when the IVs differ.

## 5. Question (b): NIFTY far-strike gammas above 5e-5

**Population:** legs with 5 % < |K/S − 1| ≤ 7.5 %, vendor gamma > 5e-5, IV > 0, in session, dte 3 and more, NIFTY; SENSEX for comparison. Split by distance (5 to 6 %, 6 to 7.5 %). (The stratum of the engine's 27 Nov item-2 read: 41.48 % of NIFTY legs against 3.12 % of SENSEX above the limit.) No resolution floor applies here: the question is about gammas from 5e-5 up.

**Consistent leg:** |γ_vendor − G| ≤ max(1e-5, 0.10 · G) (1e-5 is one vendor step). **Above-reference leg:** γ_vendor > 2 · G.

**Verdict for NIFTY, per distance bin, computed under every passing spec:**
- **Real:** at least 80 % of legs consistent.
- **Artefact:** at least 80 % of legs above-reference.
- **Mixed:** otherwise.
- **Unstable across days:** the category does not hold on at least 80 % of days with 30 or more such legs; reported whatever the pooled figure.
- **Insufficient:** fewer than 200 legs or 5 days.
It stands only if all passing specs agree (section 3); otherwise "depends on the convention, no verdict".

**Negative control (can fail):** the consistent-share on NIFTY near-strike legs (|K/S − 1| ≤ 2 %, dte 3 and more, in session, vendor gamma ≥ 2e-4) must be at least 0.90 under the spec. If not, that spec gives no verdict on (b).

**Descriptive only:** share of these legs with bid = 0 or no last price; IV below 1 or above 100; gamma an exact multiple of 1e-5; median vendor gamma, median G, median ratio; the same for SENSEX legs above the limit (so that "NIFTY is higher" is not read as an artefact finding; NIFTY gammas are about three times SENSEX's, near the spot ratio).

**Illustration, not evidence:** Black-Scholes gamma is not scale-free (it falls with spot and rises as T shrinks), so one fixed absolute cut cannot suit both indices. With assumed inputs (NIFTY near 24,000, IV 13 %, three days) the far-wing reference is of order 1e-7; a wing IV near 20 % at longer dte reaches the 1e-5 to 1e-4 range. Stored rows decide.

## 6. Data and population

- **Table:** `option_chain_snapshots` (columns the 19 Nov draft used: `symbol`, `run_id`, `ts`, `expiry_date`, `option_type`, `strike`, `spot`, `iv`, `gamma`, `vega`, `delta`, `bid`, `ask`, `ltp`, `oi`). **Not verified against production;** Step 0 checks them.
- **Days:** every trading day 2026-09-01 to 2026-11-26 (about three months; a proposal, yours to change).
- **Runs:** in session, runs whose IST minute of the hour modulo 15 is below 5 (one per quarter-hour at a 5-minute cadence); all runs at or after 15:30 IST (for S1). Both indices; every expiry the run stores.
- **dte** = `expiry_date` minus the IST date of `ts`.
- **Outputs:** aggregates per symbol, day, stratum, side and spec. No per-leg rows leave the database.
- **Size, estimated not measured:** about 3,000 sampled in-session runs; at 550 legs per run (the golden fixtures' figure for the front expiry) 1.7 million legs, more if back expiries are stored.

**Step 0 (not an outcome read):** a column check, and a coverage check with a vega unit test: for at-the-money legs at dte 3 and more, the median of vendor vega divided by S·0.3989·√T/100 (T calendar to 15:30). Near 1 means per volatility point; near 100 or 0.01 means another unit. Counts and this one ratio only. A column-name difference found here is fixed in the SQL and recorded before any outcome query.

## 7. SQL: how many statements, and how long

**Nine statements, each run once, one per block, outside 08:30 to 15:40 IST.** (The SQL is written after you freeze this text, rehearsed on a scratch Postgres with synthetic data whose answers are planted (vendor equal to Black-Scholes at a known rate; one leg's gamma doubled; an IV error of 100 times; one side's gamma swapped), and its SHA-256 recorded. A change after that is an amendment.)

| # | Statement | Reads | Expected time |
|---|---|---|---|
| 1 | Step 0: column check, `information_schema` | catalogue | under 1 second |
| 2 | Step 0: coverage and vega unit ratio, whole window | sampled legs, about 1.7 million | 30 to 120 seconds |
| 3 to 5 | (a), G1 and G2: September, October, November, all four specs, both sides | sampled legs of the month | 20 to 90 seconds each |
| 6 to 8 | (b) and the negative control: September, October, November | legs 2 % to 7.5 % from spot | 20 to 90 seconds each |
| 9 | S1 descriptive, all post-close runs of the window | post-close runs only | under 30 seconds |

**Basis of the times, stated plainly.** On a scratch Postgres 16 with 1.89 million synthetic legs (3,150 runs, indexed on `run_id` and `ts`), a statement of the shape of statement 3 (sample runs, parity forward by a call/put self-join, Black-Scholes gamma under four specs, grouped medians) took 5.7 seconds for one month. The production figures above are that number scaled by an allowance of 3 to 15 times for a hosted database, a cold cache and wider rows. **They are planning figures, not measurements on production.** If a statement runs past 10 minutes, cancel it; splitting by half-month is a fixed fallback and counts as one amendment of the statement count, not of the design. Outputs: tens to a few hundred rows each.

## 8. Execution rules

- **One look.** The frozen statements run once. Results are not used to choose a second cut, stratum, threshold or spec. A new question is a new pre-registration.
- **Amendments before any result exists:** only a fix that converts a database text or type to a value, a column-name fix from Step 0, or the half-month split above. At most two, each recorded with its reason.
- **Operator runs** the SQL, pastes outputs back; Claude does the bootstrap and the verdicts on the pasted day-level counts. Nothing is written to production.
- **Report:** counts and verdict per cell; per spec the G1 and G2 statistics (all four specs, both symbols); the passing specs; every cell where specs disagree, with each spec's category; insufficient cells; a plain list of what is not settled.

## 9. What the result will not settle

The vendor's actual time and forward conventions beyond which of four specs matches; which IV (call or put) is right at a strike; whether either gamma predicts price; the back-expiry far wing beyond the sample; anything about Fyers (no stored Fyers row has greeks).

## 10. Freeze

Frozen by: the operator, Fri 2026-11-27 18:35 IST ("all 3 as recco'ed"; the recommendation was to freeze v2 as it stands). Thresholds unchanged from v2.
