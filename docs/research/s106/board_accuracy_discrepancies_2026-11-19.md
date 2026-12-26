# Marketview board: discrepancies and design findings, 19 Nov 2026

Prepared for the fix-study session; updated 15:35 IST with passes 23 to 25. Source: 25 board passes (09:27 to 15:32 IST, every 15 minutes, plus one interim read at 09:39). Full per-pass readings are in `claude/board_accuracy_log_2026-11-19.md` (the 15:32 pass refreshes it).

Method: each pass read all six tabs (Overview, Pin, Gamma, OI, Flows, IV) for NIFTY (23 Nov expiry) and SENSEX (19 Nov, expiry day), and compared every board value with the same value recomputed from the board's own read API in the same minute. No SQL was run on production.

Nothing here has been changed or fixed. Every fix option below is a candidate for the session, not a decision.

---

## 1. Headline

1. **The board did not mis-display anything.** In 25 passes, every board value matched its source. The problems are upstream (stored data, stale vendor rows, vendor greeks) or in definition and design (what the pin ranks on, what the labels mean).
2. **The pin problem (K2, N5, N9, K3) is the biggest design finding.** The pin ranks on the absolute value of netted call-plus-put γ·OI, so it picks lopsided-OI strikes, away from where gamma actually is, and flips on leads of 0.2 to 0.6 points.
3. **SENSEX ran on frozen OI on 8 of 25 observed passes (D6), and its DEX book was frozen again from 15:10 (N12).** Those runs carried the 09:15 anchor OI, and the board gave no stale signal. This also churned the SENSEX pin all morning.
4. **NIFTY net DEX swings by tens of thousands of Cr on flat OI (D8).** The cause is in the stored delta values, not positioning. It is consistent with the 18 Nov vendor-greeks finding.
5. **Labels disagree with each other (D1, D3, D5, N3, N4, N7, N8)** without any value being wrong.

---

## 2. Data and engine findings (highest weight)

### D6. SENSEX frozen-OI runs (data, recurring)
- **What:** some SENSEX chain runs carried OI identical to the 09:15 anchor: total 688.7L (calls 392.0L / puts 296.7L), ΔOI 0.0L / 0.0L, DEX "0 since 08:30". The board matched source, so the stale data is upstream.
- **Evidence:** observed frozen at 10:00, 10:45, 11:00, 11:15, 11:30, 12:00, 12:30, 12:45. Observed live at the other 17 passes (chain OI; the DEX book is a separate case, N12). Arithmetic check on live runs: total OI = 688.7L + ΔOI calls + ΔOI puts (for example 1,764.4L = 688.7L + 344.8L + 730.9L). Frozen windows between observed passes are inferred from the pin's held-cycle count and the leader-change count. Live from about 12:55 and at every pass since.
- **Effect:** on frozen runs net Γ sign, hedge direction, corridor and the pin all moved. The pin changed 29 times today on SENSEX. Example: hedge direction at 12:30 SELL 42,919 per +1% versus BUY 32,085 at 12:15.
- **Board signal:** none. ΔOI shows "n/a (TD-S84-NEW-4)" because the SENSEX ΔOI tile is withheld by ruling S92-H, so a frozen run looks normal. A quick tell is "Total OI 688.7L" on the SENSEX OI tab.
- **Precedent:** TD-S84-NEW-4 (stale vendor row). S92-H withheld only the ΔOI tile.
- **Needed:** operator-run read of stored SENSEX 19 NOV OI totals per run, roughly 09:55 to 13:00, to confirm the exact set of frozen runs. The board Health tab was not examined.
- **Fix directions to study:** detect "run OI equals anchor OI while spot has moved" and mark the run stale (or skip it); a stale strip for it; whether S92-H should be revisited now that ΔOI is the check.

### D8. NIFTY net DEX level shifts and swings on flat OI (data)
- **What:** net DEX went +8,149 Cr (12:45) to +53,192 (13:00), then +27,314 (13:15), +33,470 (13:30), +50,553 (13:45), +26,280 (14:00), +81,407 (14:15, the day's largest), +85,587 (14:30), +76,714 (14:45).
- **Evidence:** at 14:15 call DEX rose to 1.56L Cr while call OI fell 48L and spot rose 43 points. Rough gamma check says that move should lift call DEX by about 10 to 15%, not 45%. "Flow since 08:30" stayed in a narrow band (−41,741 to −50,087), and the pre-open-OI baseline moved with the total, so this is re-valuation by greeks, not positioning. Board equals source throughout.
- **Cause:** not established. Consistent with `engine_note_pin_basis_and_vendor_greeks_2026-11-18.md` (vendor greeks).
- **Needed:** operator-run per-run read of stored call deltas and call DEX at 25,300 to 25,500, 12:45 to 13:00 and 14:00 to 14:15. Offered during the day, not requested.

### K1. Vendor call/put IV gap (known, engine note 2026-11-18)
- **What:** the board's own "CE−PE parity gap" is large and changes by run.
- **Evidence:** NIFTY front gap −4.89 at 09:25, narrowing to −0.08 at 13:45, +0.43 at 14:15, −0.21 at 14:45. SENSEX front gap −2.89 at 09:25, +4.21 at 14:00 (widest, CE IV 13.49% vs PE IV 9.28%), +3.54 at 14:15, +3.06 at 14:30, +1.53 at 14:45. SENSEX ATM IV fell 14.57% to 10.95% from 12:45 to 14:45 (steepest step 14:30 to 14:45, 12.6% to 10.9%, with VIX flat). On frozen runs the SENSEX gap changes sign against live runs.
- **Effect:** put-side greeks are priced off an IV several points under the call IV at the same strike, so netted γ and DEX lean on the vendor's greeks (tilts toward calls when the gap is negative).

---

## 3. Pin design findings

### K2. Pin sits on a lopsided strike, away from where gamma is (known)
- **Evidence:** NIFTY pin 25,500 at 09:25 on 135L calls vs 41L puts, 1.36% above spot, while the both-sides leader was 25,200 (102L / 98L) at spot. SENSEX at 09:25: pin 81,500 on 3L / 38L, both-sides leader 82,000 on 34L / 29L. As spot rose 215 points, the both-sides leader followed (25,200 to 25,300) and the netted pin did not move until the 12:30 flip. At 14:45 NIFTY pin 25,300 (c56L / p130L) vs both-sides leader 25,500 (c104L / p68L); SENSEX pin 83,000 (c78L / p22L) vs both-sides leader 82,800 (c29L / p56L).
- **Cause (from the engine note):** ranking on abs(netted γ·OI) nominates lopsided OI, where one side dominates.

### N5. Pin and runner-up mix opposite-sign strikes
- NIFTY runner-up was 25,000 (38L calls / 141L puts) next to a call-wall leader at 10:30. Same root cause as K2.

### N9. NIFTY pin outside the board's own pin band; thin-lead flips
- **Evidence:** from 12:30 the pin moved 25,500 to 25,200 (put-dominated, c48L / p138L) on a 0.4-pt lead, outside the pin band (25,500; pin distance −0.64%). It held 13 cycles to 13:40, then moved off and back, then 25,300 from about 14:15. LEADER TODAY showed 25,500 while the pin was 25,200 (it lists the longest holder, not the current leader). At 14:45 the state reads STABLE (held 7 cycles, 35 min) on a 0.2-pt lead with conviction 0.05.
- **Effect:** a near-tie reads as stable; the pin card word flips between "dampening" and "amplifying" with the pin's own strike sign.

### K3. SENSEX pin outside its pin band (known, manual finding F-13)
- Pin and band are different measures. Seen at 09:25, from 10:15 (spot below the band), 11:45, 13:00, 13:15, 13:30, 13:45, 14:00, 14:15. Cleared by artefact on frozen runs (pin 82,500 landed inside the band). At 14:48 the pin (83,000) coincides with the band (83,000 to 83,200) for the first time.

### N8. Regime words flip on a net indistinguishable from zero
- NIFTY net Γ −112 Cr on 56,559 gross (−0.002) flipped the header to "short γ" / "amplifying" while the Pin card said "dampening". Repeated at 11:45 (+74 Cr), 12:00 (−1,903), 12:15 (−4,376). "-0.00 of gross" is displayed with a minus sign.

**Related prior work:** the 13 to 16 Oct parity-target compare saw pin flicker on near-ties (defect-list item 5) and parked the fix as candidate T2 (pin hysteresis plus a tie state, needs ENH-133 replay and pre-registration). See `claude/parity_eval/parity_target_final_report_2026-10-19.md` §5.1, §7.2, §8.

Engine-note fix options (G1 to G3, R1 to R4) in `engine_note_pin_basis_and_vendor_greeks_2026-11-18.md` are still awaiting an operator ruling.

---

## 4. Label, unit and consistency findings

| ID | Symbol | Status at 14:48 | Finding |
|---|---|---|---|
| D1 | NIFTY | Cleared by event 12:15 (not a fix) | PIN STATE "held 79 to 110 cycles" carried from yesterday's session under the header "pin state · this session", against LEADER TODAY showing 2 to 36 cycles. Reappears whenever a long hold crosses sessions on the same expiry. |
| D2 | NIFTY | Cleared 10:00 | Flip, ∂Δ/∂σ, ∂Γ and S* unavailable ("carry unmeasurable") until futures rows accumulated: n_r_rows 4 at 09:45, 7 at 10:00 (12 Oct manual: cleared 09:41 to 09:52). Measured at 10:00. |
| D3 | NIFTY | Open | Days to expiry shown three ways: "2 DTE" / "2 sess" (header, Overview), "4 DTE" / "4 cal d" (IV, Flows), "3+ DTE bucket" (Gamma). Source: dte 4, dte_sessions 2. |
| D4 | NIFTY | Not retested | For at least 6 s after switching symbol, Overview and Pin showed false readings ("no run", "prev close missing", "No ranked strike"). Cleared without action. Also seen 18 Nov 13:30. Not seen when the read waits 5.5 s. |
| D5 | both | Open (definition) | Futures tile second line = futures basis minus a fixed reference carry of +29.3 (NIFTY) and +167.3 (SENSEX), constant from 09:45 on (about 10% a year on the board's days to expiry). Verified in every pass (e.g. 14:45: 28.2 − 29.3 = −1.1; 157.6 − 167.3 = −9.7). Unlabelled. Measured session carry r_sess is +0.055 to +0.064 by the afternoon. Whether a fixed reference is intended is not confirmed from code. |
| D7 | both | Open (unit, to confirm) | The ∂Γ pair is source ÷ 100 (source −52,340.7 vs board −523) while the ∂Δ pair is shown unscaled. The 12 Oct manual's ∂Γ figures were about 100× larger. Unit pending (E-D1). |
| N3 | SENSEX | Observation | Same word used for different measures on one screen: header "dampening pocket (local γ)" with net Γ short, Pin card "amplifying", Gamma tab "amplifying · Σ crosses zero". Agrees on some runs. |
| N4 | SENSEX | Open | Flows tab mixes legs: ∂ tiles and ladder on the 26 NOV leg, DEX on the 19 NOV leg; the ∂ tiles carry values under the line "no flow on expiry day". Labelled, matches manual §3.5, reads contradictory. |
| N6 | SENSEX | Known | "from x at pre-open OI" moves through the morning (+2,640 at 09:45, +18,428 at 10:15, +6,668 at 10:30) because it is valued at each cycle's delta. By design (manual §4.4); noted so it is not read as flow. |
| N7 | both | Open | LEADER TODAY list does not reconcile with its own change count. SENSEX "26 changes" at 14:15 lists 5 strikes (27 expected), unchanged since 13:30; NIFTY "8 changes" lists 2 strikes (25,500 and 25,200) and not the current 25,300. The content changed between passes at an unchanged count (11:15 to 11:30). Cause unknown; possibly a cap of 5 entries that drops the current leader, or row reconciliation ("live · unreconciled"). |
| N10 | NIFTY | Open, unverified | Call OI wall moved 25,500 to 26,000 at the 14:15 run: corridor 25,000 to 25,500 (1.97% wide) became 25,000 to 26,000 (3.93%). 25,500 still carried c104L; the OI at 26,000 was not in the checker output, so the wall change is not independently verified (at 14:45 c155L is visible at 26,000 in the netted ranking). Header sentence changed with it. |
| N1 | SENSEX | Known | ΔOI withheld by ruling S92-H (source returns it). Now live data, so withholding hides the D6 symptom. |
| N2 | both | By design | Board tiles are computed on the 5-min cycle spot; live spot can differ by up to 109 points (SENSEX, 14:00). |

---

## 5. Open requests that need an operator-run query

1. **D6:** stored SENSEX 19 NOV OI totals per run (calls, puts, total) from about 09:55 to 13:00, to confirm which runs were frozen.
2. **D8:** stored NIFTY call deltas and call DEX at 25,300 to 25,500 for the 12:45, 13:00, 14:00 and 14:15 runs.
3. **N10:** call OI at 26,000 and 25,500 on the 14:00 and 14:15 runs.
4. Board Health tab: not examined today.

SQL for these is offered on request; none was run.

---

## 6. What this log cannot say

- Frozen-run windows between observed passes (D6) are inferred, not read.
- Causes of D8, N7 and N10 are not established.
- D4 was not retested after 09:30.
- Source values come from the board's own read API; an error in the stored data itself would not show up as a board-versus-source mismatch.
- Today's market was a trend-up day (NIFTY +0.9%, SENSEX +1.0%), which is the same condition that made our pin look good in the October compare.

---

## 7. Added from passes 23 to 25 (15:02 to 15:32)

| ID | Symbol | Finding |
|---|---|---|
| N11 | NIFTY | At 15:00 the DEX "gap" (OI quantity without greeks) jumped from 17.99L (0.45% of OI) at 14:45 to 213.3L (5.3%), with strikes 134 to 130 and legs 207 to 180. Net DEX fell +76,714 to +28,784 Cr on flat spot and flat OI (call OI 1,680.7L to 1,678.9L). Same class as D8 (stored-greek valuation, not flow). Gap was 5.9% at 15:15. Cause not established. |
| N12 | both | The Flows-tab DEX book stopped updating at 15:10 ("settled 15:10") while the chain clock moved to 15:15 and 15:30. The SENSEX DEX row at 15:10 carries OI 6,88,72,120 qty (688.7L, the 09:15 anchor), "0 Cr since 08:30" and the chip "no badge · a net is zero": the D6 signature, in the DEX row only (chain OI at 15:15 and 15:30 is live and reconciles). SENSEX net DEX +75,981 Cr from 15:10 is therefore not a live reading, and the gap is 58.7% of the quantity. Board equals source; the staleness is upstream. |
| N13 | SENSEX | The 15:30 gamma run was computed past expiry (t_days −0.0000775, ATM IV 0.35%, sigma 18.4). Board shows corridor 83,000–83,000 "above call wall · 0.00% wide" (call wall = put wall = 83,000, state ABOVE_CEILING), IV tile "—", Overview priced move "no run", front IV "EXPIRY — IV SKIPPED" with ATM PE 0.70% and CE "—". Net Γ −88,003 (−0.62 of gross), pin 69.3% share, HHI 0.513 on 50 nonzero strikes. Board equals source. First "no run" text since 09:30. |
| Closing | both | The live-spot feed stops at 15:15. NIFTY SPOT tile read "HELD SINCE 15:15" at 15:17 while SENSEX still read "LIVE 15:14" on a spot 240 s old; by 15:30 both read plain "SPOT". No stale strip and no official close print at 15:32. SENSEX net Γ flipped long (+37,437) at 15:15 and short (−88,003) at 15:30, with the hedge direction reversing each time. This matches the October report's closing-session findings (A1, A2, defect item 1). |
| K2 (late) | NIFTY | Pin 26,000 on c155L/p14L, 1.90% above spot, held from 15:15 to 15:30, with the both-sides leader 25,500 at spot. SENSEX at 15:15: pin 83,100 above the call wall (83,000); at 15:30 pin and both-sides leader agree at 83,000. |
| N8 (late) | NIFTY | Net Γ +264 Cr on 56,431 gross flips the header to "long γ · 0.00 of gross" at 15:30 (−1,654 at 15:15, −4,425 at 15:00). |
| N7 (late) | SENSEX | LEADER TODAY lists a single strike (83,000) against "31 changes". |
| K1 (late) | both | NIFTY vendor gap −2.24 at 15:30 (widest negative since 11:30). SENSEX ATM IV fell 10.2% to 8.1% between 15:00 and 15:15; front IV "skipped" at 15:30. |

Add to section 5 (queries): stored SENSEX DEX book per run from 15:05 to 15:30, and the reason the 15:15 and 15:30 DEX rows did not land.
