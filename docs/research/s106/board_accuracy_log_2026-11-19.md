# Marketview board accuracy log, 2026-11-19

Board: https://marketview.meridianalpha.in/board. Each pass reads all six tabs for NIFTY and SENSEX and compares them with the board's own read API (the views and tables behind each tile). Times are IST. A reading is the board's value; "source" is the value recomputed from the API in the same minute.

Passes are every 15 minutes. Discrepancy IDs persist across passes: NEW, OPEN, CLEARED.

---

## Pass 1 (baseline). Read 09:27 to 09:30. Board cycle 09:25.

### Readings

| Item | NIFTY (23 Nov) | SENSEX (19 Nov, expiry day) |
|---|---|---|
| Spot, live | 25,122.0 at 09:29 | 81,749.6 at 09:29 |
| Spot, board cycle | 25,157.6 at 09:25 | 81,860.7 at 09:25 |
| Day change (live) | −106.0 · −0.42 % | −282.3 · −0.34 % |
| Open gap | −0.13 % (final 25,196, prev 25,228) | −0.07 % (final 81,975, prev 82,032) |
| Net Γ per 1 % | +15,344 Cr · long · 0.31 of gross | −1,677 Cr · short · −0.01 of gross |
| Gross Γ per 1 % | 49,731 Cr | 1.2L Cr (source 1,21,143) |
| Flip | carry unmeasurable | skipped · expiry day |
| Corridor | 25,000 to 25,500 · inside · 1.99 % | 81,000 to 82,500 · inside · 1.83 % |
| Pin (γ-conc) | 25,500 · 10.1 % · dampening · ≡ call OI wall | 81,500 · 11.1 % · amplifying |
| Runner-up · lead | 25,400 · #2/#1 0.82 · 1.8 pts | 82,500 · #2/#1 0.71 · 3.3 pts |
| Pin state | STABLE · held 79 cycles · 395 min | SHIFTING · held 2 cycles · 10 min |
| Conviction | 0.31 | 1.09 |
| Leader today | 25,500 · 2 cycles · 09:20 to 09:25 | 81,500 · 2 cycles · 09:20 to 09:25 |
| HHI · top-5 share | 0.045 · 38.0 % | 0.050 · 36.3 % |
| Pin band · pin distance | 25,500 · +1.36 % | 82,000 to 82,700 · −0.44 % |
| Contributing strikes | 136 / 158 (86 %) | 91 / 213 (43 %) |
| IV front (ATM) | 13.35 % · CE 10.91 · PE 15.80 · gap −4.89 | 16.83 % · CE 15.39 · PE 18.28 · gap −2.89 |
| IV back | 13.62 % · gap −4.32 | 14.08 % · gap −4.15 |
| VIX · priced move | 15.93 · ±299 · ±1.19 % | 15.93 · ±403 · ±0.49 % |
| Net DEX (OI proxy) | −6,928 Cr (call +74,480, put −81,409) | −22,457 Cr (call +55,569, put −78,026) |
| DEX since 08:30 | +4,881 Cr | −7,012 Cr |
| Hedge per 1 % | SELL 15,344 on +1 % | BUY 1,677 on +1 % |
| ∂Δ/∂t, ∂Δ/∂σ, ∂Γ/∂t, ∂Γ/∂σ, S* | unmeasurable r | skipped expiry |
| Max pain · distance | 25,100 · −0.23 % | 82,000 · +0.17 % |
| Total OI | 3,698.5L (calls 1,999.8L, puts 1,698.7L) | 1,112.5L (calls 602.7L, puts 509.7L) |
| ΔOI since 09:15 | C +157.0L · P +123.7L | n/a on board (TD-S84-NEW-4) |
| Futures tile | "futures from 09:30"; last row 16:00 yesterday | same |

### Board against source: matched

Net Γ, gross Γ, net ÷ gross, per-strike sum of Net Γ, spot at cycle, pin strike and share, runner-up ratio, lead, HHI, top-5 share, corridor walls, IV front and CE/PE legs, parity gap, DEX call/put/net and the since-08:30 differences, total OI by side, ΔOI (NIFTY), max pain, hedge ladder (equals Net Γ × move), pin distance, net-long γ strike distance, open gap, corridor width, priced move %. Both symbols. Data age at read: gamma run 4.6 min, live spot under 1 min.

### Discrepancies

| ID | Status | Symbol | What | Detail |
|---|---|---|---|---|
| D1 | NEW | NIFTY | Pin "held" count contradicts "leader today" | PIN STATE says held 79 cycles · 395 min under the header "pin state · this session". LEADER TODAY on the same tab says 25,500 · 2 cycles · 09:20 to 09:25. The count is carried from yesterday's session on the same expiry. SENSEX reads 2 and 2 because its leader changed. |
| D2 | NEW | NIFTY | Flip, all four second-order greeks and S* unavailable | Source status UNMEASURABLE_R, r_sess null, 0 legs. Board says "carry unmeasurable" / "unmeasurable r". Yesterday at 13:05 the flip read 25,040. To recheck once futures snapshots start (09:30). |
| D3 | NEW | NIFTY | Days-to-expiry shown three ways | Header "2 DTE" and Overview "2 sess" (sessions); IV tab "4 DTE" and Flows "4 cal d" (calendar); Gamma tab "3+ DTE bucket". Source: dte 4, dte_sessions 2. |
| D4 | NEW | NIFTY | False readings while loading | For at least 6 seconds after switching symbol, Overview and Pin showed PIN "no run", "prev close missing", RUNNER-UP "no #2", "No ranked strike". They cleared without action. Also seen on 18 Nov at 13:30. Not seen when the read waits 5.5 s. |
| D5 | NEW | both | Futures tile second line not reconciled | Tile shows ▼−22.9 (NIFTY) and ▼−102.8 (SENSEX) beside "vs spot … @ 16:00". Source basis at 16:00 yesterday was +6.3 and +64.5. I do not know what the tile's figure measures. |
| K1 | KNOWN | both | Vendor call/put IV gap | Board's own "data quality · CE−PE parity gap": NIFTY −4.89 front, −4.32 back; SENSEX −2.89 front, −4.15 back. Call γ ÷ put γ near the money: NIFTY 1.41, SENSEX 1.13. Tilts every netted figure toward calls. See engine_note_pin_basis_and_vendor_greeks_2026-11-18.md. |
| K2 | KNOWN | both | Pin sits on a lopsided strike, away from where gamma is | NIFTY pin 25,500 (135L calls / 41L puts), +1.36 % from spot. Counting both sides the leader is 25,200 at 14.6 % (102L / 98L). SENSEX pin 81,500 (3L / 38L); both-sides leader 82,000 at 15.5 % (34L / 29L). Same engine note. |
| K3 | KNOWN | SENSEX | Pin outside its pin band | Pin 81,500, band 82,000 to 82,700. Different measures (manual finding F-13). |
| N1 | NOTE | SENSEX | ΔOI withheld on board by ruling S92-H | Source view returns C +210.7L, P +213.0L, fresh. |
| N2 | NOTE | both | Board cycle lags live spot by up to 5 minutes | At 09:29 NIFTY live was 35 points below the 09:25 cycle spot the tiles are computed on. By design. |

---
## Interim read 09:39 IST (SENSEX Flows tab, board cycle 09:35) — operator question on D-4 badge
- SENSEX spot live 81,951.8 | Net Γ +18,371 Cr (long; was −1,677 at 09:25) | pin 81,500 10.2% lead 0.2 | FUT 81,764 basis −34.5 (futures now present) | hedge per 1% SELL 18,371.
- Flows tab: ∂Δ/∂t, ∂Δ/∂σ, ∂Γ/∂t, ∂Γ/∂σ "skipped expiry"; S* "expiry day — not computed"; flip skipped. By design (expiry day).
- D-4 badge: permanent, DECLINED-ON-EVIDENCE (rulings_s96 S96-I, 2026-10-12). Not a defect.

---
## Pass 2 — 09:47:58 IST (board cycle 09:45)
Freshness: gamma run age 176 s (NIFTY) / 179 s (SENSEX); live spot 62 s / 64 s; futures 09:45:05 age 178 s. All within limits.
Board vs source: every compared value matches (net Γ, gross, strike-sum, pin share, runner-up, lead [rounding only], corridor, IV legs, DEX call/put/net, total OI, ΔOI NIFTY, max pain, walls) on both symbols, all six tabs.

| | NIFTY (23 Nov) | SENSEX (19 Nov, expiry) |
|---|---|---|
| Spot live 09:47 / board 09:45 | 25,237.9 / 25,229.2 | 82,112.7 / 82,052.4 |
| Net Γ per 1% | +17,082 Cr (0.31 of gross 55,702) | −13,715 Cr (−0.09 of gross 1,57,308) |
| Pin (netted) | 25,500 · 10.3% · c130L/p40L | 82,500 · 10.0% · c47L/p4L |
| Runner-up · lead | 25,400 (9.8%) · 0.5 pts | 81,500 (9.8%) · 0.1 pts (near tie) |
| Pin state | STABLE · held 83 | SHIFTING · held 1 (leader changed 81,500→82,500) |
| Both-sides leader | 25,200 · 14.4% (c99L/p114L) | 82,000 · 14.1% (c31L/p37L) |
| Net DEX | +8,574 Cr (was −6,928 at 09:25) | −109 Cr (was −22,457) |
| IV front CE / PE · gap | 11.17 / 14.88 · −3.71 | 18.07 / 17.20 · +0.87 |
| Futures px · basis | 25,213.3 · −15.8 | 82,026.1 · −27.6 |
| Max pain | 25,150 | 82,000 |
| Walls | call 25,500 / put 25,000 | call 82,500 / put 81,500 (put wall was 81,000) |

Discrepancies:
- D1 OPEN: NIFTY "held 83 cycles · 415 min" vs "Leader today … 6 cycles · 09:20–09:45". Carried from yesterday.
- D2 OPEN, refined: futures now arriving, source r_sess now measured (NIFTY −0.054, n_r_rows 4; SENSEX −0.0085, n_r_rows 3), but NIFTY flip still null with status UNMEASURABLE_R, n_legs 0, n_strikes 0, so flip/∂Δ/∂σ/∂Γ/S* still unavailable; tiles show "unmeasurable r" and "flow · different run — not drawn". Recheck each pass (12 Oct manual: cleared between 09:41 and 09:52).
- D3 OPEN: NIFTY 2 DTE (header) / 4 (IV, Flows) / "3+ DTE bucket" (Gamma).
- D4 not tested this pass (no symbol switch timing).
- D5 OPEN, narrowed: tile first line (25,213 · −15.8; 82,026 · −27.6) now matches source basis. Second line (NIFTY −45.0, SENSEX −194.9) does not equal futures px minus spot, minus prev spot or minus last stored 16:00 futures; its definition is still unknown.
- K1 KNOWN: vendor CE/PE IV gap NIFTY −3.71 (front) / −4.32..−3.69 (back); SENSEX front gap now +0.87 (sign flipped from −2.89), back −3.54. Gamma CE/PE near ATM 1.32 NIFTY, 0.97 SENSEX.
- K2 KNOWN: NIFTY pin 25,500 sits 1.07% above spot on 130L calls vs 40L puts; both-sides leader 25,200 at 14.4% is at spot. SENSEX pin now 82,500 (47L/4L) while both-sides leader is 82,000 at 14.1%, next to spot.
- K3 CLEARED for now: SENSEX pin 82,500 is inside pin band 82,100–82,700 (spot 82,052 just below band).
- N1 KNOWN: SENSEX ΔOI n/a (S92-H). N2 KNOWN: board cycle lags live spot by 1–3 min.
- N3 NEW (observation): SENSEX Pin card reads "dampening" (pin strike's own local sign) while Gamma tab reads "amplifying · Σ crosses zero 3×" (total net short). Consistent by definition, but wording on the two tabs differs.
- Pin stability: SENSEX leader/runner-up 82,500/81,500 separated by 0.1 pt, so expect flips each cycle. NIFTY lead fell from 1.8 to 0.5 pts.

---
## Pass 3 — 10:02:33 IST (board cycle 10:00)
Freshness: gamma age 150 s / 153 s; live spot 34 s / 37 s; futures 10:00 age 151 s. OK.
Board vs source: all compared values match. NIFTY flip 25,193 (src 25,192.86, −90.04 = −0.36%), ∂Δ/∂t −8,861 (src −8,861.2), ∂Δ/∂σ +5,024 (src 5,024.4), net Γ, pin, DEX, OI, IV, walls, max pain all equal. Not verifiable by the checker: SENSEX ∂ tiles on the 26 NOV leg (checker prints the front-leg l2 row only), S* 25,285.

| | NIFTY | SENSEX (expiry) |
|---|---|---|
| Spot live 10:02 / board 10:00 | 25,295.0 / 25,282.9 | 82,300.9 / 82,250.8 |
| Net Γ | +15,491 Cr (0.27 of 57,110) | +24,166 Cr (0.43 of 56,388) — was −13,715 at 09:45 |
| Pin (netted) | 25,500 · 10.6% · c124L/p42L | 82,500 · 13.2% · c18L/p3L |
| Runner-up · lead | 25,400 (9.5%) · 1.1 | 82,700 (7.7%) · 5.5 |
| Pin state | STABLE · held 86 | SHIFTING · held 4 (1 change today) |
| Both-sides leader | 25,200 · 13.7% (25,300 10.6%) | 82,000 · 13.6% (82,500 10.8%) |
| Flip | 25,193 (−0.36%) | skipped, expiry |
| Net DEX | +16,633 Cr | +20,252 Cr |
| Total OI | 3,886.6L | 688.7L (was 1,260.1L at 09:45) |
| Futures · basis | 25,272 · −11.5 | 82,250.3 · +0.4 |
| IV front CE/PE · gap | 11.26/14.71 · −3.44 | 16.63/17.63 · −1.00 |
| Corridor | 25,200–25,500 (put wall 25,000→25,200) | 81,000–83,500 (call wall 82,500→83,500) |

Discrepancies:
- D2 CLEARED (NIFTY): flip, ∂Δ/∂t, ∂Δ/∂σ, ∂Γ/∂t, ∂Γ/∂σ, S* all measured at the 10:00 run; source n_r_rows 7, n_strikes 131, n_legs 160. At 09:45 n_r_rows was 4 and the status was UNMEASURABLE_R. So the carry rate needs more futures rows than 4; cleared between the 09:45 and 10:00 runs.
- D1 OPEN: NIFTY held 86 cycles · 430 min vs leader today 9 cycles 09:20–10:00.
- D3 OPEN: unchanged (2 / 4 / 3+).
- D5 OPEN, hypothesis: second line −40.8 (NIFTY) and −166.9 (SENSEX). Implied reference level moves with spot: NIFTY ≈ spot +29 to +30, SENSEX ≈ spot +166 to +169, which equals about 10% a year carry over days to expiry. If so, the tile compares futures with a fixed ~10% carry fair value, while the measured session carry (r_sess) is negative (−0.039 NIFTY, −0.0075 SENSEX). Not confirmed from code.
- D6 NEW (SENSEX data): total OI 1,260.1L (09:45) → 688.7L (10:00), call OI 616.4L → 392.0L, put 643.7L → 296.7L; gross Γ 1.57L Cr → 56,388 Cr. Source ΔOI is 0.0L/0.0L (was 224.4L/347.0L), and DEX reads "from +20,252 at pre-open OI · 0 since 08:30", pre-open equal to now (was +2,640 at 09:45). Board matches source, so the break is in the data or the baseline, not the board. The "no badge · a net is zero" chip follows from it. Needs the stored SENSEX 19 NOV OI per run 09:40–10:00 (operator-run query).
- D7 NEW (unit, to confirm): the board's ∂Γ pair is the source value ÷ 100 (∂Γ/∂σ source −52,340.7 vs board −523; ∂Γ/∂t source 31,193.x vs board +312), while the ∂Δ pair is shown unscaled (5,024.4 = 5,024). The manual's 12 Oct figures for ∂Γ were ~100× larger (+60,256 / 5.3L). Whether this is the intended unit change is not known (unit pending, E-D1).
- N4 NEW (observation): SENSEX Flows tab mixes legs: ∂ tiles and ladder on the 26 NOV leg, DEX on the 19 NOV leg; the ∂ tiles carry values and also the line "no flow on expiry day". Labelled ("EXPIRY LEG 26 NOV", "front skipped · expiry day"), matches manual §3.5 but reads contradictory.
- K1 KNOWN: vendor CE/PE gap NIFTY −3.44, SENSEX −1.00; gamma CE/PE near ATM 1.31 / 1.03.
- K2 KNOWN: NIFTY pin 25,500 sits 0.86% above spot on 124L calls vs 42L puts; both-sides leader 25,200 at 13.7%. SENSEX pin 82,500 is 0.30% above spot; both-sides leader 82,000.
- K3 CLEAR: SENSEX pin 82,500 inside band 82,200–82,800. NIFTY pin 25,500 is the band.
- N1, N2, N3 as before (N3: Pin card "dampening" now agrees with Gamma tab "dampening" since net Γ is long).
- Overnight chip: NIFTY DEX chip reads "no badge · sign depends on the delta used" again (was "same sign as book" at 09:45).

---
## Pass 4 — 10:18:07 IST (board cycle 10:15)
Freshness: gamma age 183 s / 187 s; live spot 7 s / 10 s; futures 10:15 age 184 s. OK.
Board vs source: all compared values match (NIFTY flip 25,240 vs src 25,239.72; ∂Δ/∂t −8,796 vs −8,795.6; ∂Δ/∂σ 4,952 vs 4,952.5; SENSEX net Γ, pin, DEX, OI, walls, max pain, IV legs). ∂Γ/∂σ board −292 vs src −29,172 (÷100, D7 persists).

| | NIFTY | SENSEX (expiry) |
|---|---|---|
| Spot live 10:18 / board 10:15 | 25,294.3 / 25,280.8 | 82,279.3 / 82,230.5 |
| Net Γ | +9,020 Cr (0.17 of 54,403) | −34,327 Cr (−0.18 of 1,94,249) |
| Pin (netted) | 25,500 · 10.6% · c123L/p42L | 82,000 · 10.8% · c15L/p61L |
| Runner-up · lead | 25,400 (8.5%) · 2.1 | 82,500 (9.4%) · 1.4 |
| Pin state | STABLE · held 89 | SHIFTING · held 2 (2 changes today: 81,500→82,500→82,000) |
| Both-sides leader | 25,200 · 13.4% (25,300 11.3%) | 82,200 · 11.9% (82,000 11.6%) |
| Flip · S* | 25,240 (−0.16%) · 25,300 (+19) | skipped · not computed |
| Net DEX | +7,037 Cr (flow since 08:30 against book) | −11,240 Cr (call +91,274 / put −1.0L) |
| Total OI | 3,887.3L | 1,507.7L |
| Futures · basis | 25,274.4 · −6.8 | 82,287.6 · +52.9 |
| Max pain · corridor | 25,200 · 25,000–25,500 | 82,200 · 81,500–83,000 |
| IV front gap | −3.16 | −0.64 |

Discrepancies:
- D6 EXPLAINED (SENSEX 10:00 run): the 10:00 run carried OI identical to the 09:15 anchor. Check: 10:15 total OI 1,507.7L = 688.7L (10:00 total) + ΔOI 259.5L + 559.5L; 09:45 1,260.1L = 688.7L + 224.4L + 347.0L. So 688.7L is the anchor-equivalent OI, the 10:00 ΔOI read 0.0L/0.0L and DEX "0 since 08:30". The 10:00 SENSEX chain was a stale-vendor-row case, the failure that TD-S84-NEW-4 describes. Consequence: the 10:00 SENSEX readings (net Γ +24,166, gross 56,388, pin 82,500 lead 5.5, call wall 83,500, hedge SELL 24,166) were computed on stale OI and are artefacts. Board shows 10:15 normally. Open: whether runs 10:05 and 10:10 were also affected, and whether `gex_cycle_history` kept the 10:00 pin row (would show as a leader change at 10:00). Needs an operator-run read of SENSEX 19 NOV OI totals per run 09:55–10:15. Not in the checker output.
- D1 OPEN: NIFTY held 89 cycles · 445 min vs leader today 12 cycles.
- D2 CLEARED stays clear. NIFTY flip moved 25,193 → 25,240 in 15 minutes with spot flat (net Γ 15,491 → 9,020).
- D3 OPEN (2 / 4 / 3+).
- D5 OPEN, hypothesis supported: implied reference above spot 25,274.4+36.0 = 25,310.4 vs spot 25,281.2 = +29.2 (NIFTY); 82,287.6+114.4 = 82,402.0 vs 82,234.7 = +167.3 (SENSEX). Offsets stable across 09:45 / 10:00 / 10:15 (+29.1/+29.9/+29.2 and +168.6/+166.3/+167.3), scaling with spot × days to expiry. Consistent with a fixed ~10% a year carry. Not confirmed from code.
- D7 OPEN: ∂Γ pair ÷100 vs ∂Δ pair unscaled.
- K3 REOPENED (SENSEX): pin 82,000 sits outside its pin band 82,300–82,800 (spot 82,230 is also below the band; pin distance −0.28%).
- N4 OPEN: SENSEX Flows ∂ tiles on the 26 NOV leg (stable across runs: ∂Δ/∂t −225 → −222), DEX on the 19 NOV leg.
- K1 KNOWN: vendor gap NIFTY −3.16, SENSEX −0.64; gamma CE/PE near ATM 1.27 / 1.03.
- K2 KNOWN: NIFTY pin 25,500 is 0.87% above spot, 123L calls vs 42L puts; both-sides leader 25,200 at 13.4%. SENSEX pin 82,000 is 15L calls / 61L puts, below spot.
- N1, N2 KNOWN. N3: SENSEX Pin card "amplifying" agrees with Gamma tab again.
- Note: tried a direct REST read from the tab; the base URL pulled from the checker source returned HTML, so no extra history was read.

---
## Pass 5 — 10:32:54 IST (board cycle 10:30)
Freshness: gamma age 168 s / 172 s; live spot 54 s / 58 s; futures 10:30 age 170 s / 172 s. OK.
Board vs source: all compared values match (NIFTY flip 25,268 vs src 25,267.64, +20.34 = +0.08%; ∂Δ/∂t −9,300 vs −9,300.2; ∂Δ/∂σ 5,230 vs 5,230.5; ∂Γ/∂σ +167 vs src 16,690.8 ÷ 100; SENSEX net Γ, pin, DEX, OI, walls, max pain, IV).

| | NIFTY | SENSEX (expiry) |
|---|---|---|
| Spot live 10:32 / board 10:30 | 25,248.5 / 25,247.3 | 82,135.8 / 82,115.1 |
| Net Γ | +2,047 Cr (0.04 of 54,255) | −78,404 Cr (−0.36 of 2,19,761) |
| Pin (netted) | 25,500 · 9.8% · c123L/p42L | 82,000 · 12.5% · c15L/p67L |
| Runner-up · lead | 25,000 (9.0%, c38L/p141L) · 0.8 | 81,800 (9.0%, c4L/p50L) · 3.5 |
| Pin state | STABLE · held 92 | SHIFTING · held 5 (2 changes today: 81,500→82,500→82,000) |
| Both-sides leader | 25,200 · 13.0% (25,300 11.6%) | 82,200 · 12.9% (82,000 12.7%) |
| Flip · S* | 25,268 (+0.08%) · 25,300 (+53, +0.31σ) | skipped · not computed |
| Net DEX | −6,235 Cr | −58,683 Cr (call +74,647 / put −1.3L) |
| Total OI | 3,911.5L | 1,603.2L |
| Futures · basis | 25,244.9 · −3.4 | 82,151.0 · +34.2 |
| Max pain · corridor | 25,200 · 25,000–25,500 | 82,200 · 81,500–82,500 |
| IV front gap | −2.68 | −1.14 |

Net Γ trend (board cycles): NIFTY 15,344 (09:25) → 17,082 → 15,491 → 9,020 → 2,047 (10:30). SENSEX −1,677 → −13,715 → [+24,166 artefact] → −34,327 → −78,404.

Discrepancies:
- D1 OPEN: NIFTY held 92 cycles · 460 min vs leader today 15 cycles.
- D2 CLEARED (stays clear). NIFTY flip now +0.08% above spot as net Γ falls toward zero.
- D3 OPEN (2 / 4 / 3+).
- D5 OPEN, stable: implied reference above spot +29.2 (NIFTY: 25,244.9+32.7 vs spot 25,248.4... computed on 25,277.6 − 25,248.4) and +167.3 (SENSEX: 82,284.1 − 82,116.8). Same offsets at 09:45, 10:00, 10:15, 10:30.
- D6 follow-up: SENSEX OI arithmetic holds again (1,603.2L = 688.7L + 288.1L + 626.4L). The pin history shows no extra leader change at 10:00 (82,500 was already leader at 09:45), so the stale 10:00 run did not add a leader change. Runs 10:05 and 10:10 still unverified.
- D7 OPEN: ∂Γ pair ÷100 vs ∂Δ pair unscaled.
- K3 OPEN (SENSEX): pin 82,000 outside pin band 82,300–82,800 (spot 82,115 also outside).
- N4 OPEN: SENSEX ∂ tiles on the 26 NOV leg (∂Δ/∂t −181, was −225 / −222).
- N5 NEW (observation): NIFTY runner-up is now 25,000, a put-dominated strike (38L calls vs 141L puts, net short γ), next to a call-wall leader. The pin and runner-up pair mixes opposite-sign strikes because ranking is on abs(net). SENSEX runner-up 81,800 is also put-dominated (4L/50L). Same root cause as K2.
- N6 NEW (observation): SENSEX "from x at pre-open OI" is not a fixed number across the morning (+2,640 at 09:45, +18,428 at 10:15, +6,668 at 10:30) because pre-open OI is valued at each cycle's delta, and 0-DTE deltas move with spot. By design (manual §4.4: the split reflects OI change only, not repricing); noted so the swings are not read as flow.
- K1 KNOWN: vendor gap NIFTY −2.68, SENSEX −1.14; gamma CE/PE near ATM 1.22 / 1.05.
- K2 KNOWN: NIFTY pin 25,500 is 1.00% above spot on 123L calls vs 42L puts; both-sides leader 25,200 at 13.0%.
- N1, N2, N3 KNOWN.

---
## Pass 6 — 10:47:49 IST (board cycle 10:45)
Freshness: gamma age 165 s / 169 s; live spot 50 s / 54 s; futures 10:45 age 164 s / 170 s. OK.
Board vs source: all compared values match (NIFTY flip 25,266 vs src 25,265.93, −16.4 = −0.06%; ∂Δ/∂t −9,102 vs −9,101.6; ∂Γ/∂σ −119 vs src −11,852 ÷ 100). SENSEX board equals source, but the SENSEX source row is itself stale (D6 below).

| | NIFTY | SENSEX (expiry) — STALE OI RUN |
|---|---|---|
| Spot live 10:47 / board 10:45 | 25,298.3 / 25,282.4 | 82,242.6 / 82,205.0 |
| Net Γ | +6,223 Cr (0.11 of 55,378) | +20,919 Cr (0.38 of 55,074) — was −78,404 at 10:30 |
| Pin (netted) | 25,500 · 10.3% · c123L/p42L | 82,500 · 13.4% · c18L/p3L |
| Runner-up · lead | 25,000 (8.8%, c38L/p143L) · 1.5 | 82,700 (7.3%) · 6.1 |
| Pin state | STABLE · held 95 | SHIFTING · held 3; 3 changes today: 81,500→82,500→82,000→82,500 |
| Both-sides leader | 25,200 · 12.3% (25,300 12.0%) | 82,000 · 14.9% (82,500 10.6%) |
| Flip · S* | 25,266 (−0.06%) · 25,299 (+17) | skipped · not computed |
| Net DEX | +8,578 Cr (flow since 08:30 against book) | +16,810 Cr, "0 Cr since 08:30", chip "no badge · a net is zero" |
| Total OI | 3,936.1L | 688.7L (calls 392.0L, puts 296.7L) |
| Futures · basis | 25,286.6 · +4.1 | 82,278.2 · +70.8 |
| Max pain · corridor | 25,200 · 25,000–25,500 | 82,000 · 81,000–83,000 |
| IV front gap | −2.32 | +0.02 |

Discrepancies:
- D6 RECURRED (SENSEX, 10:45 run): total OI 688.7L, calls 392.0L, puts 296.7L, ΔOI 0.0L / 0.0L, DEX since 08:30 = 0 — the same totals as the 10:00 run and as the 09:15 anchor (09:25 total 1,112.5L less ΔOI 423.7L = 688.8L). Two runs 45 minutes apart carry one frozen snapshot, while 10:15 (1,507.7L) and 10:30 (1,603.2L) were live. Consequence this time: the pin history records it. Leader-today list now reads 81,500 → 82,500 → 82,000 → 82,500, and the pin has held 82,500 for 3 cycles (since 10:35, so 10:35 and 10:40 may also be stale; not verified). Net Γ sign and hedge direction reversed (10:30 BUY 78,404 per +1%, now SELL 20,919), gross Γ fell from 2.2L to 55,074, corridor changed to 81,000–83,000. The board shows none of this as stale: no label, ΔOI just "n/a". Needs operator-run read of SENSEX 19 NOV OI totals per run, 09:55–10:50.
- D1 OPEN: NIFTY held 95 cycles · 475 min vs leader today 18 cycles.
- D3 OPEN (2 / 4 / 3+).
- D5 OPEN, constant: implied reference minus spot +29.2 (NIFTY: 25,286.6 + 25.1 − 25,282.5 = +29.2) and +167.3 (SENSEX: 82,278.2 + 96.6 − 82,207.5 = +167.3), identical to 09:45, 10:00, 10:15, 10:30. With the board's own days to expiry (4.198 and 7.198) this is a carry of about 10.0% a year (NIFTY) and 10.3% a year (SENSEX).
- D7 OPEN: ∂Γ pair ÷100.
- K3 CLEAR on this run (SENSEX pin 82,500 inside band 82,200–82,800), by artefact.
- N4 OPEN: SENSEX ∂ tiles on the 26 NOV leg (∂Δ/∂t −240, was −181).
- N5 KNOWN: NIFTY runner-up 25,000 is put-dominated.
- K1 KNOWN: vendor gap NIFTY −2.32 (narrowing through the morning: −4.89, −3.71, −3.44, −3.16, −2.68, −2.32), SENSEX +0.02; gamma CE/PE near ATM 1.19 / 1.00.
- K2 KNOWN: NIFTY pin 25,500 is 0.86% above spot, 123L calls vs 42L puts; both-sides leader 25,200 at 12.3%.
- N1, N2, N3, N6 KNOWN.

---
## Pass 7 — 11:03:00 IST (board cycle 11:00)
Freshness: gamma age 176 s / 180 s; live spot 60 s / 64 s; futures 11:00 age 175 s / 181 s. OK.
Board vs source: all compared values match (NIFTY flip 25,321 vs src 25,321.19, +26.3 = +0.10%; ∂Δ/∂t −9,188 vs −9,187.5; ∂Δ/∂σ 5,222 vs 5,222.3; ∂Γ/∂σ +249 vs src 24,937 ÷ 100). SENSEX board equals source, source row stale again.

| | NIFTY | SENSEX (expiry) — STALE OI RUN |
|---|---|---|
| Spot live 11:03 / board 11:00 | 25,306.6 / 25,294.9 | 82,257.5 / 82,223.3 |
| Net Γ | +903 Cr (0.02 of 55,633) | +21,681 Cr (0.39 of 55,258) |
| Pin (netted) | 25,500 · 9.9% · c118L/p40L | 82,500 · 14.0% · c18L/p3L |
| Runner-up · lead | 25,000 (9.3%, c37L/p149L) · 0.7 | 82,700 (7.5%) · 6.5 |
| Pin state | STABLE · held 98 | SHIFTING · held 1; "5 changes" |
| Both-sides leader | 25,300 · 12.6% (25,200 11.6%) | 82,000 · 14.8% (82,500 11.1%) |
| Flip · S* | 25,321 (+0.10%) · 25,316 (+21, +0.13σ) | skipped · not computed |
| Net DEX | +4,323 Cr (flow since 08:30 against book) | +18,232 Cr, "0 since 08:30", "a net is zero" |
| Total OI · ΔOI | 3,931.5L · C +1.6L / P +512.1L | 688.7L (392.0L / 296.7L) · 0.0 / 0.0 |
| Futures · basis | 25,304.4 · +9.9 | 82,285.6 · +63.5 |
| Max pain · corridor | 25,200 · 25,000–25,500 | 82,000 · 82,000–83,000 |
| IV front gap | −1.71 | +0.83 |

Discrepancies:
- D6 RECURRED a third time (SENSEX 11:00 run): OI 688.7L / 392.0L / 296.7L, ΔOI 0.0, DEX "0 since 08:30", identical to the 10:00 and 10:45 runs and the 09:15 anchor. Observed at 10:00, 10:45, 11:00 of seven passes; 09:25, 09:45, 10:15, 10:30 were live. The pin churn follows it: 5 pin changes since 09:20 on SENSEX, at least three of them toward 82,500 on frozen runs. Quick tell on the board: SENSEX OI tab "Total OI 688.7L". Operator-run read still owed.
- N7 NEW (observation, likely a display cap): "LEADER TODAY · 5 changes" lists 5 strikes (81,500, 82,500, 82,000, 82,500, 82,000) where 6 would be expected (5 changes = 6 leaders), and the list ends on 82,000 while the pin card shows 82,500. At 10:45 the list had 4 values for 3 changes, consistent. Suggests the list is capped at 5 entries and drops the current leader. Not confirmed.
- D1 OPEN: NIFTY held 98 cycles · 490 min vs leader today 21 cycles.
- D3 OPEN (2 / 4 / 3+).
- D5 OPEN, constant: +29.2 (NIFTY: 25,304.4 + 19.3 − 25,294.5) and +167.3 (SENSEX: 82,285.6 + 103.8 − 82,222.1), same at all passes since 09:45.
- D7 OPEN: ∂Γ pair ÷100.
- K3 CLEAR by artefact on this run (SENSEX pin 82,500 inside band 82,200–82,800).
- N4 OPEN: SENSEX ∂ tiles on the 26 NOV leg.
- K1 KNOWN: NIFTY vendor gap −1.71 (−4.89 at 09:25 → −1.71), SENSEX +0.83; gamma CE/PE near ATM 1.14 / 0.97.
- K2 KNOWN: NIFTY pin 25,500 is 0.81% above spot (118L calls / 40L puts) while the both-sides leader moved to 25,300, at spot. Supports the netting finding: with spot up 170 pts since 09:25, the both-sides leader followed it (25,200 → 25,300) and the netted pin did not move.
- NIFTY net Γ +903 Cr (0.02 of gross) is near zero; flip is 0.10% above spot.
- N1, N2, N3, N5, N6 KNOWN.

---
## Pass 8 — 11:17:29 IST (board cycle 11:15)
Freshness: gamma age 146 s / 149 s; live spot 30 s / 34 s; futures 11:15 age 144 s / 150 s. OK.
Board vs source: all compared values match (NIFTY flip 25,325 vs src 25,325.05, +19.65 = +0.08%; ∂Δ/∂t −9,402 vs −9,402.0; ∂Δ/∂σ 5,304 vs 5,304.3; ∂Γ/∂σ +153 vs src 15,290 ÷ 100). SENSEX board equals source; source row stale (D6).

| | NIFTY | SENSEX (expiry) — STALE OI RUN |
|---|---|---|
| Spot live 11:17 / board 11:15 | 25,309.2 / 25,305.4 | 82,295.9 / 82,265.2 |
| Net Γ | +1,842 Cr (0.03 of 56,516) | +27,612 Cr (0.48 of 57,554) |
| Pin (netted) | 25,500 · 10.0% · c120L/p40L | 82,500 · 14.8% · c18L/p3L |
| Runner-up · lead | 25,000 (9.1%, c36L/p151L) · 0.9 | 82,700 (7.9%) · 6.9 |
| Pin state | STABLE · held 101 | SHIFTING · held 2; "7 changes" |
| Both-sides leader | 25,300 · 12.9% (25,200 11.5%) | 82,000 · 14.1% (82,500 11.8%) |
| Flip · S* | 25,325 (+0.08%) · 25,316 (+11, +0.07σ) | skipped · not computed |
| Net DEX | +8,788 Cr (flow since 08:30 against book) | +20,697 Cr, "0 since 08:30", "a net is zero" |
| Total OI · ΔOI | 3,970.3L · C +20.3L / P +532.2L | 688.7L (392.0L / 296.7L) · 0.0 / 0.0 |
| Futures · basis | 25,323.0 · +17.7 | 82,350.0 · +83.1 |
| Max pain · corridor | 25,200 · 25,000–25,500 | 82,000 · 82,000–83,000 |
| IV front gap | −1.48 | −0.98 |

Discrepancies:
- D6 CONTINUES (SENSEX 11:15 run): OI 688.7L / 392.0L / 296.7L, ΔOI 0.0, DEX "0 since 08:30" again; conviction 1.71 identical to 11:00 (frozen OI profile). Stale at the 10:45, 11:00 and 11:15 passes in a row, so every SENSEX readout since 10:45 except possibly intervening live runs is unreliable. Pin changes since 09:20: 7. From the held counts, 11:05 was probably a live run (pin 82,000) and 11:10 and 11:15 frozen. Operator-run read still owed.
- N7 UPDATE: "LEADER TODAY · 7 changes" lists 6 strikes (81,500, 82,500, 82,000, 82,500, 82,000, 82,500) where 8 would be expected. The list does not reconcile with the change count (5 changes listed 5 strikes at 11:00; 7 changes lists 6 now). Cause unknown.
- D1 OPEN: NIFTY held 101 cycles · 505 min vs leader today 24 cycles.
- D3 OPEN (2 / 4 / 3+).
- D5 OPEN, constant: +29.2 (NIFTY: 25,323.0 + 11.5 − 25,305.3) and +167.3 (SENSEX: 82,350.0 + 84.3 − 82,267.0).
- D7 OPEN: ∂Γ pair ÷100.
- K3 CLEAR by artefact (SENSEX pin 82,500 inside band 82,200–82,800).
- N4 OPEN: SENSEX ∂ tiles on the 26 NOV leg (∂Δ/∂t −249).
- K1 KNOWN: NIFTY vendor gap −1.48 (from −4.89 at 09:25); SENSEX −0.98; gamma CE/PE near ATM 1.11 / 1.04.
- K2 KNOWN: NIFTY pin 25,500 is 0.77% above spot, 120L calls / 40L puts; both-sides leader 25,300 at spot. NIFTY runner-up 25,000 is put-dominated (N5).
- NIFTY net Γ +1,842 Cr (0.03 of gross); flip +0.08% above spot.
- N1, N2, N3, N6 KNOWN.

---
## Pass 9 — 11:32:34 IST (board cycle 11:30)
Freshness: gamma age 148 s / 153 s; live spot 34 s / 38 s; futures 11:30 age 147 s / 154 s. OK.
Board vs source: all compared values match (NIFTY flip 25,349 vs src 25,348.65, +31.6 = +0.12%; ∂Δ/∂t −9,419 vs −9,418.9; ∂Δ/∂σ 5,347 vs 5,346.8; ∂Γ/∂σ +304 vs src 30,393 ÷ 100). SENSEX board equals source; source row stale (D6).

| | NIFTY | SENSEX (expiry) — STALE OI RUN |
|---|---|---|
| Spot live 11:32 / board 11:30 | 25,336.9 / 25,317.1 | 82,368.8 / 82,314.7 |
| Net Γ | −112 Cr (−0.00 of 56,559) | +31,564 Cr (0.53 of 59,146) |
| Pin (netted) | 25,500 · 9.7% · c118L/p41L | 82,500 · 15.5% · c18L/p3L |
| Runner-up · lead | 25,000 (8.9%, c35L/p152L) · 0.7 | 82,700 (8.7%) · 6.8 |
| Pin state | STABLE · held 104 | SHIFTING · held 5; "7 changes" |
| Both-sides leader | 25,300 · 13.2% (25,200 11.4%) | 82,000 · 13.0% (82,500 12.7%) |
| Flip · S* | 25,349 (+0.12%) · 25,320 (+3, +0.02σ) | skipped · not computed |
| Net DEX | +10,656 Cr (flow since 08:30 against book) | +27,298 Cr, "0 since 08:30", "a net is zero" |
| Total OI · ΔOI | 3,973.9L · C +8.9L / P +547.2L | 688.7L (392.0L / 296.7L) · 0.0 / 0.0 |
| Futures · basis | 25,339.9 · +23.1 | 82,440.0 · +125.3 |
| Max pain · corridor | 25,200 · 25,000–25,500 | 82,000 · 82,000–83,000 |
| IV front CE/PE · gap | 12.12 / 12.92 · −0.80 | 15.00 / 15.01 · −0.01 |

Discrepancies:
- D6 SUSTAINED (SENSEX 11:30 run): OI 688.7L / 392.0L / 296.7L, ΔOI 0.0, DEX "0 since 08:30" for the fourth observed pass in a row (10:45, 11:00, 11:15, 11:30; 11:05 live by inference). The pin has held 82,500 for 5 cycles (since 11:10) on the same frozen profile (conviction 1.63 vs 1.71 at 11:15; similar OI, moving spot). Every SENSEX figure on the board is based on 09:15 OI since about 11:10 (inferred) and the SENSEX expiry-day board is not usable now. Operator-run read of stored SENSEX OI per run is still owed; the board Health tab was not examined.
- N7 UPDATE: "LEADER TODAY · 7 changes" now lists 81,500 | 82,500 | 82,000 | 82,500 | 82,500 (5 values, two identical in a row). At 11:15 the same count (7) listed 81,500 | 82,500 | 82,000 | 82,500 | 82,000 | 82,500. The list content changed between passes with an unchanged count, so it is not a stable history. Row reconciliation ("live · unreconciled") is one possible cause; unconfirmed.
- N8 NEW (observation): NIFTY net Γ −112 Cr on gross 56,559 (−0.002) flips the header words to "short γ", pocket "amplifying (local γ)" and Gamma tab "amplifying · Σ crosses zero 1×", while the pin card still says "dampening". Regime words change on a value indistinguishable from zero; "-0.00 of gross" is displayed with a minus sign.
- D1 OPEN: NIFTY held 104 cycles · 520 min vs leader today 27 cycles.
- D3 OPEN (2 / 4 / 3+).
- D5 OPEN, constant: +29.2 (NIFTY: 25,339.9 + 6.2 − 25,316.9) and +167.4 (SENSEX: 82,440.0 + 42.1 − 82,314.7).
- D7 OPEN: ∂Γ pair ÷100.
- K3 CLEAR by artefact (SENSEX pin 82,500 inside band 82,200–82,800).
- N4 OPEN: SENSEX ∂ tiles on the 26 NOV leg (∂Δ/∂t −250).
- K1 KNOWN, closing: NIFTY vendor gap −0.80 (from −4.89 at 09:25; CE 12.12, PE 12.92); SENSEX −0.01; gamma CE/PE near ATM 1.07 / 1.01. The call/put disagreement has largely closed during the session.
- K2 KNOWN: NIFTY pin 25,500 is 0.72% above spot, 118L calls / 41L puts; both-sides leader 25,300 at spot. Spot is up 215 points since 09:25 (25,122 → 25,337).
- N1, N2, N3, N5, N6 KNOWN.

---
## Pass 10 — 11:47:58 IST (board cycle 11:45)
Freshness: gamma age 174 s / 177 s; live spot 59 s / 62 s; futures 11:45 age 172 s / 178 s. OK.
Board vs source: all compared values match (NIFTY flip 25,354 vs src 25,354.24, +24.99 = +0.10%; ∂Δ/∂t −9,628 vs −9,628.2; ∂Δ/∂σ 5,415 vs 5,415.0; ∂Γ/∂σ +170 vs src 17,013 ÷ 100). SENSEX board equals source and the source row is LIVE again.

| | NIFTY | SENSEX (expiry) — live OI |
|---|---|---|
| Spot live 11:48 / board 11:45 | 25,349.9 / 25,329.3 | 82,423.6 / 82,359.8 |
| Net Γ | +74 Cr (0.00 of 57,337) | −30,118 Cr (−0.12 of 2,58,459) |
| Pin (netted) | 25,500 · 9.5% · c116L/p42L | 82,000 · 13.4% · c11L/p92L (≡ put OI wall) |
| Runner-up · lead | 25,000 (8.7%, c35L/p153L) · 0.8 | 82,500 (10.8%, c58L/p14L) · 2.6 |
| Pin state | STABLE · held 107 | SHIFTING · held 3; "8 changes" |
| Both-sides leader | 25,300 · 13.3% (25,200 11.0%) | 82,300 · 13.8% (82,200 11.4%) |
| Flip · S* | 25,354 (+0.10%) · 25,328 (−1, −0.01σ) | skipped · not computed |
| Net DEX | +10,861 Cr (flow since 08:30 against book) | +9,520 Cr (call +1.2L / put −1.1L; flow −23,122 against book) |
| Total OI · ΔOI | 3,997.3L · C +2.2L / P +577.3L | 1,764.4L = 688.7L + 344.8L + 730.9L · board ΔOI n/a |
| Futures · basis | 25,346.7 · +15.0 | 82,450.0 · +88.6 |
| Max pain · corridor | 25,200 · 25,000–25,500 | 82,300 · 82,000–82,500 |
| IV front CE/PE · gap | 11.93 / 13.09 · −1.16 | 14.68 / 14.90 · −0.22 |

Discrepancies:
- D6 RECOVERED: SENSEX OI reconciles again at 11:45 (1,764.4L = 688.7L + ΔOI 344.8L + 730.9L). Pin held 82,000 for 3 cycles, so live from the 11:35 run. Frozen windows, from observed passes and held counts (inferred where noted): 10:00; about 10:35–10:45 (inferred); 11:00; 11:10–11:30 (inferred from "held 5" at 11:30). 11:05 live by inference. Live: 09:25, 09:45, 10:15, 10:30, 11:35 onward. Operator-run read of stored SENSEX OI per run still owed to confirm the exact set; cause not established (TD-S84-NEW-4 is the named precedent).
- K3 REOPENED (SENSEX, on live data): pin 82,000 is outside its pin band 82,400–82,800; pin distance −0.44%; spot 82,360.
- N7 UPDATE: "LEADER TODAY · 8 changes" lists 6 strikes (81,500 | 82,500 | 82,000 | 82,500 | 82,500 | 82,000). Count and list still do not reconcile.
- D1 OPEN: NIFTY held 107 cycles · 535 min vs leader today 30 cycles.
- D3 OPEN (2 / 4 / 3+).
- D5 OPEN, constant: +29.3 (NIFTY: 25,346.7 + 14.3 − 25,331.7) and +167.3 (SENSEX: 82,450.0 + 78.7 − 82,361.4). Measured session carry r_sess (NIFTY) has gone from −0.054 (09:45) to +0.014 now while this reference stays at about +10% a year.
- D7 OPEN: ∂Γ pair ÷100.
- N4 OPEN: SENSEX ∂ tiles on the 26 NOV leg (∂Δ/∂t −256).
- N8 KNOWN: NIFTY net Γ +74 Cr, "0.00 of gross"; header back to "long γ" on a value indistinguishable from zero.
- K1 KNOWN: NIFTY vendor gap −1.16 (was −0.80 at 11:30), SENSEX −0.22; gamma CE/PE near ATM 1.09 / 1.01.
- K2 KNOWN: NIFTY pin 25,500 is 0.67% above spot, 116L calls / 42L puts; both-sides leader 25,300 at spot. On live SENSEX data the pin (82,000) is 0.44% below spot and the both-sides leader (82,300) is at spot.
- N1, N2, N3, N5, N6 KNOWN.

---
## Pass 11 — 12:03:04 IST (board cycle 12:00)
Freshness: gamma age 173 s / 174 s; live spot 6 s / 9 s; futures 12:00 age 183 s / 183 s. OK.
Board vs source: all compared values match (NIFTY flip 25,410 vs src 25,410.19, +40.19 = +0.16%; ∂Δ/∂t −9,608 vs −9,607.9; ∂Δ/∂σ 5,344 vs 5,344.4; ∂Γ/∂σ +280 vs src 27,951 ÷ 100). SENSEX board equals source; source row FROZEN again.

| | NIFTY | SENSEX (expiry) — FROZEN OI RUN |
|---|---|---|
| Spot live 12:03 / board 12:00 | 25,358.7 / 25,370.0 | 82,455.8 / 82,491.9 |
| Net Γ | −1,903 Cr (−0.03 of 56,477) | +44,649 Cr (0.68 of 65,639) |
| Pin (netted) | 25,500 · 8.8% · c110L/p43L | 82,500 · 15.4% · c18L/p3L |
| Runner-up · lead | 25,200 (8.7%, c51L/p136L) · 0.1 | 82,700 (10.6%) · 4.8 |
| Pin state · conviction | STABLE · held 110 · 0.02 | SHIFTING · held 1 · 1.14; "11 changes" |
| Both-sides leader | 25,300 · 12.6% (25,200 10.4%) | 82,500 · 14.3% (82,000 9.1%) |
| Flip · S* | 25,410 (+0.16%) · 25,311 (−59, −0.35σ) | skipped · not computed |
| Net DEX | +35,131 Cr (call +1.1L / put −77,940; flow since 08:30 −32,393 against book) | +45,628 Cr, "0 since 08:30", "a net is zero" |
| Total OI · ΔOI | 3,963.8L · C −56.4L / P +602.4L | 688.7L (392.0L / 296.7L) · 0.0 / 0.0 |
| Futures · basis | 25,396.0 · +27.0 | 82,600.0 · +120.6 |
| Max pain · corridor | 25,200 · 25,000–25,500 | 82,000 · 82,000–83,500 |
| IV front CE/PE · gap | 12.41 / 12.97 · −0.56 | 15.30 / 14.14 · +1.16 |

Discrepancies:
- D6 RECURRED (SENSEX 12:00 run): OI 688.7L / 392.0L / 296.7L, ΔOI 0.0, DEX "0 since 08:30" again after live runs at 11:35–11:45. Held count 1 and "11 changes" (3 since 11:45) imply 11:50 frozen, 11:55 live, 12:00 frozen (inferred). Observed passes: frozen at 10:00, 10:45, 11:00, 11:15, 11:30, 12:00 (6 of 11); live at 09:25, 09:45, 10:15, 10:30, 11:45. Pin 82,500, net Γ +44,649 (0.68 of gross), corridor 82,000–83,500, legacy pin-risk 63/100 on this run are artefacts. Operator-run read of stored SENSEX OI per run still owed; Health tab still not examined.
- N7 UPDATE: "LEADER TODAY · 11 changes" lists the same 6 strikes (81,500 | 82,500 | 82,000 | 82,500 | 82,500 | 82,000) as at 11:45, when the count was 8. The count rose by 3 in 15 minutes and the list did not change. The list does not follow the history.
- D1 OPEN: NIFTY held 110 cycles · 550 min vs leader today 33 cycles (the session is 3.5 hours old).
- D3 OPEN (2 / 4 / 3+).
- D5 OPEN, constant: +29.3 (NIFTY: 25,396.0 + 2.3 − 25,369.0) and +167.3 (SENSEX: 82,600.0 + 46.8 − 82,479.5).
- D7 OPEN: ∂Γ pair ÷100.
- N4 OPEN: SENSEX ∂ tiles on the 26 NOV leg (∂Δ/∂t −174).
- N8 KNOWN: NIFTY net Γ back to "short γ · -0.03 of gross"; regime words changed again on a net of −1,903 Cr against 56,477 Cr gross.
- K1 KNOWN: NIFTY vendor gap −0.56, SENSEX +1.16; gamma CE/PE near ATM 1.05 / 0.95.
- K2 KNOWN: NIFTY pin 25,500 is 0.51% above spot, 110L calls / 43L puts, with a 0.1-pt lead over 25,200 (c51L/p136L, put-dominated, N5), conviction 0.02. Both-sides leader 25,300.
- NEW reading: NIFTY call OI is falling (ΔOI C −56.4L since 09:15, first negative) while puts add +602.4L; total put OI 2,177.4L against calls 1,786.4L.
- NIFTY net DEX moved from +10,861 (11:45) to +35,131 Cr on a 40-point rise in spot; "pre-open OI" baseline moved +35,108 → +67,524 (valued at current delta, N6).
- K3: SENSEX pin 82,500 inside band 82,400–82,800 on this frozen run (artefact).
- N1, N2, N3, N5, N6 KNOWN.

---
## Pass 12 — 12:18:01 IST (board cycle 12:15)
Freshness: gamma age 179 s / 182 s; live spot 63 s / 6 s; futures 12:15 age 178 s / 183 s. OK.
Board vs source: all compared values match (NIFTY flip 25,413 vs src 25,412.71, +57.06 = +0.23%; ∂Δ/∂t −10,038 vs −10,037.8; ∂Δ/∂σ +5,535 vs 5,535.0; ∂Γ/∂t −662 vs src −66,219 ÷ 100; ∂Γ/∂σ +347 vs src 34,681 ÷ 100). SENSEX board equals source and the source row is LIVE (1,780.6L = 688.7L + 298.6L + 793.2L).

| | NIFTY | SENSEX (expiry) — live OI |
|---|---|---|
| Spot live 12:18 / board 12:15 | 25,368.0 / 25,355.7 | 82,489.4 / 82,462.2 |
| Net Γ | −4,376 Cr (−0.08 of 58,182) | −32,085 Cr (−0.12 of 2,70,533) |
| Pin (netted) | 25,500 · 9.1% · c111L/p43L | 82,000 · 11.8% · c9L/p100L (≡ put OI wall) |
| Runner-up · lead | 25,200 (8.8%, c48L/p137L) · 0.3 | 82,200 (8.5%, c12L/p56L) · 3.3 |
| Pin state · conviction | SHIFTING · held 1 · 0.07 | SHIFTING · held 3 · 1.03; "12 changes" |
| Both-sides leader | 25,300 · 12.5% (c77L/p119L; 25,200 10.3%) | 82,500 · 13.4% (c55L/p27L; 82,400 12.2%) |
| Flip · S* | 25,413 (+0.23%) · 25,360 (+4, +0.03σ) | skipped · not computed |
| Net DEX | +7,269 Cr (call +90,499 / put −83,230; flow since 08:30 −35,823 against book) | +5,627 Cr (call +1.1L / put −1.1L; flow −33,780 against book) |
| Total OI · ΔOI | 4,000.1L (1,780.0L / 2,220.1L) · C −62.8L / P +645.1L | 1,780.6L (690.6L / 1,090.0L) · board ΔOI n/a (src dC +298.6L / dP +793.2L) |
| Futures · basis | 25,368.5 · +12.5 | 82,550.9 · +85.8 |
| Max pain · corridor | 25,200 · 25,000–25,500 | 82,400 · 82,000–82,500 |
| IV front CE/PE · gap | 11.85 / 13.14 · −1.29 | 13.88 / 15.38 · −1.50 |

Discrepancies:
- D6 RECOVERED again: SENSEX live at 12:15. Pin 82,000 held 3 cycles and "12 changes" (11 at 12:00) imply 12:05 and 12:10 live too, so the 12:00 run was the only frozen one in the last 30 minutes (inferred). Observed frozen passes stay at 6 of 12 (10:00, 10:45, 11:00, 11:15, 11:30, 12:00). Operator-run read of stored SENSEX OI per run still owed; Health tab not examined.
- D1 CLEARED by event: NIFTY pin state now reads held 1 cycle · 5 min (was held 110 · 550 min carried from yesterday). The NIFTY leader changed in the last two runs and came back (LEADER TODAY "2 changes", 36 cycles · 09:20–12:15), so the carried count no longer shows. Not a fix: the carry will show again the next time a long hold begins at the open of a session on the same expiry.
- N7 UPDATE: NIFTY "2 changes" lists one strike (25,500). SENSEX "12 changes" lists 7 strikes (81,500 | 82,500 | 82,000 | 82,500 | 82,500 | 82,000 | 82,000), 13 expected. List still does not reconcile with the count.
- D3 OPEN: NIFTY 2 DTE (header, Overview 2 sess) / 4 DTE (IV, Flows 4 cal d) / "3+ DTE bucket" (Gamma). NIFTY back leg now reads 01 Dec · 12 DTE.
- D5 OPEN, constant: +29.3 (NIFTY: 25,368.5 + 16.8 − 25,356.0) and +167.4 (SENSEX: 82,550.9 + 81.6 − 82,465.1). r_sess is now +0.0229 (NIFTY, 33 rows) and +0.0414 (SENSEX, 34 rows), so this ~10%/yr reference is still unrelated to the measured carry.
- D7 OPEN: ∂Γ pair ÷100 vs ∂Δ pair unscaled.
- K3 REOPENED (SENSEX, live data): pin 82,000 outside pin band 82,500–83,000; pin distance −0.56%.
- N3 NOTE: SENSEX header says "dampening pocket (local γ)" with net Γ short; Pin card says "amplifying"; Gamma tab says "amplifying · Σ crosses zero 2×". Different measures, same words used in opposite senses on one screen.
- N4 OPEN: SENSEX ∂ tiles on the 26 NOV leg (∂Δ/∂t −263, was −174), DEX on the 19 NOV leg, with "no flow on expiry day" under tiles that carry values.
- N8 KNOWN: NIFTY net Γ −4,376 (−0.08 of gross) holds "short γ" this pass; Gamma tab "amplifying · Σ crosses zero 1×" while the pin card says "dampening".
- K1 KNOWN: NIFTY vendor gap −1.29 (widened from −0.56 at 12:00), SENSEX −1.50 (was +1.16 on the frozen run); gamma CE/PE near ATM 1.10 / 1.06.
- K2 KNOWN: NIFTY pin 25,500 is 0.57% above spot (111L calls / 43L puts), lead 0.3 over 25,200 (c48L/p137L, put-dominated, N5), conviction 0.07; both-sides leader 25,300. SENSEX pin 82,000 is 0.56% below spot on 9L calls / 100L puts; both-sides leader 82,500 at spot.
- NIFTY call OI still unwinding (C −62.8L since 09:15) while puts add +645.1L; net DEX fell from +35,131 (12:00) to +7,269 Cr while spot eased 14 points.
- N1, N2, N5, N6 KNOWN.

---
## Pass 13 — 12:32:55 IST (board cycle 12:30)
Freshness: gamma age 172 s / 175 s; live spot 56 s / 59 s; futures 12:30 age 171 s / 176 s. OK.
Board vs source: all compared values match (NIFTY flip 25,426 vs src 25,425.60, +64.20 = +0.25%; ∂Δ/∂t −10,143 vs −10,142.8; ∂Δ/∂σ +5,585 vs 5,584.7; ∂Γ/∂σ +372 vs src 37,165 ÷ 100). SENSEX board equals source; source row FROZEN again.

| | NIFTY | SENSEX (expiry) — FROZEN OI RUN |
|---|---|---|
| Spot live 12:33 / board 12:30 | 25,371.7 / 25,361.4 | 82,512.0 / 82,476.2 |
| Net Γ | −6,010 Cr (−0.10 of 59,180) | +42,919 Cr (0.65 of 65,580) — was −32,085 at 12:15 |
| Pin (netted) | 25,200 · 9.0% · c48L/p138L (put-dominated) | 82,500 · 15.5% · c18L/p3L |
| Runner-up · lead | 25,500 (8.6%, c111L/p44L) · 0.4 | 82,700 (10.3%) · 5.1 |
| Pin state · conviction | SHIFTING · held 1 · 0.07 | SHIFTING · held 1 · 1.22; "15 changes" |
| Both-sides leader | 25,300 · 12.5% (c76L/p124L; 25,200 10.2%) | 82,500 · 14.3% (82,000 9.3%) |
| Flip · S* | 25,426 (+0.25%) · 25,362 (+1, +0.01σ) | skipped · not computed |
| Net DEX | +6,372 Cr (call +90,621 / put −84,250; flow since 08:30 −37,237 against book) | +42,108 Cr, "0 since 08:30", "no badge · a net is zero" |
| Total OI · ΔOI | 4,016.8L (1,775.1L / 2,241.7L) · C −67.7L / P +666.6L | 688.7L (392.0L / 296.7L) · 0.0 / 0.0 |
| Futures · basis | 25,379.0 · +17.8 | 82,590.0 · +117.1 |
| Max pain · corridor | 25,200 · 25,000–25,500 | 82,000 · 82,000–83,500 |
| IV front CE/PE · gap | 12.25 / 13.04 · −0.79 | 15.47 / 14.06 · +1.41 |

Discrepancies:
- D6 RECURRED (SENSEX 12:30 run): OI 688.7L / 392.0L / 296.7L, ΔOI 0.0, DEX "0 since 08:30" again, after live 12:15. "15 changes" (12 at 12:15) fits 12:20 frozen (82,500), 12:25 live (82,000), 12:30 frozen (82,500) (inferred from pin history). Observed frozen at 7 of 13 passes (10:00, 10:45, 11:00, 11:15, 11:30, 12:00, 12:30); live at 09:25, 09:45, 10:15, 10:30, 11:45, 12:15. The frozen runs are now alternating with live ones, so the SENSEX pin, net Γ sign, hedge direction (SELL 42,919 per +1% now, BUY 32,085 per +1% at 12:15) and corridor flip each cycle. Operator-run read of stored SENSEX OI per run still owed; Health tab not examined.
- N7 UPDATE: NIFTY "3 changes" lists one strike (25,500). SENSEX "15 changes" lists 4 strikes (81,500 | 82,500 | 82,000 | 82,500). The list is not a history and does not reconcile with the count.
- N9 NEW (NIFTY): pin 25,200 (put-dominated, c48L/p138L) sits outside the board's own pin band 25,500 (pin distance −0.64%, below spot), the same pattern as K3. The pin changed from 25,500 to 25,200 on a 0.4-pt lead; at 12:15 and 12:30 the pin state read "held 1" and the lead was 0.3 / 0.4 pt. LEADER TODAY card reads "3 changes · 25,500 · 39 cycles" while the pin is 25,200 (the strike shown is the longest holder, not the current leader). Pin card now says "amplifying", header "amplifying pocket (local γ)" (was "dampening" at 25,500).
- D1 stays CLEARED by event (NIFTY held 1 cycle · 5 min).
- D3 OPEN (2 / 4 / 3+).
- D5 OPEN, constant: +29.2 (NIFTY: 25,379.0 + 11.4 − 25,361.2) and +167.4 (SENSEX: 82,590.0 + 50.3 − 82,472.9). r_sess is +0.0376 (NIFTY, 36 rows) and +0.0456 (SENSEX, 37 rows).
- D7 OPEN: ∂Γ pair ÷100.
- K3 CLEAR by artefact (SENSEX pin 82,500 inside band 82,400–82,800).
- N3 NOTE: SENSEX Pin card "dampening" agrees with Gamma tab "dampening" (net Γ long, frozen run).
- N4 OPEN: SENSEX ∂ tiles on the 26 NOV leg (∂Δ/∂t −262).
- K1 KNOWN: NIFTY vendor gap −0.79 (−1.29 at 12:15); SENSEX +1.41 (−1.50 at 12:15). The SENSEX gap changes sign between live and frozen runs. Gamma CE/PE near ATM 1.07 / 0.95.
- K2 KNOWN: NIFTY both-sides leader 25,300 (c76L/p124L) is 61 points under spot; the netted pin 25,200 is 0.64% under spot; call wall 25,500 / put wall 25,000.
- NIFTY call OI still falling (C −67.7L since 09:15), puts +666.6L; total OI 4,016.8L.
- N1, N2, N5, N6, N8 KNOWN.

---
## Pass 14 — 12:47:33 IST (board cycle 12:45)
Freshness: gamma age 149 s / 152 s; live spot 34 s / 37 s; futures 12:45 age 148 s / 154 s. OK.
Board vs source: all compared values match (NIFTY flip 25,439 vs src 25,439.25, +76.85 = +0.30%; ∂Δ/∂t −10,118 vs −10,118.2; ∂Δ/∂σ +5,591 vs 5,590.9; ∂Γ/∂σ +507 vs src 50,724 ÷ 100). SENSEX board equals source; source row FROZEN.

| | NIFTY | SENSEX (expiry) — FROZEN OI RUN |
|---|---|---|
| Spot live 12:47 / board 12:45 | 25,360.9 / 25,362.4 | 82,471.1 / 82,485.7 |
| Net Γ | −8,014 Cr (−0.13 of 59,641) | +46,441 Cr (0.69 of 67,140) |
| Pin (netted) | 25,200 · 9.1% · c45L/p137L (put-dominated) | 82,500 · 16.2% · c18L/p3L |
| Runner-up · lead | 25,000 (8.2%, c34L/p157L) · 0.9 | 82,700 (10.7%) · 5.4 |
| Pin state · conviction | SHIFTING · held 4 · 0.18 | SHIFTING · held 1 · 1.24; "17 changes" |
| Both-sides leader | 25,300 · 12.4% (c71L/p127L; 25,200 10.0%) | 82,500 · 15.0% (82,000 8.9%) |
| Flip · S* | 25,439 (+0.30%) · 25,359 (−4, −0.02σ) | skipped · not computed |
| Net DEX | +8,149 Cr (call +93,597 / put −85,448; flow since 08:30 −41,741 against book) | +44,792 Cr, "0 since 08:30", "no badge · a net is zero" |
| Total OI · ΔOI | 4,008.2L (1,748.3L / 2,259.9L) · C −94.5L / P +684.9L | 688.7L (392.0L / 296.7L) · 0.0 / 0.0 |
| Futures · basis | 25,385.6 · +23.8 | 82,577.1 · +88.5 |
| Max pain · corridor | 25,250 · 25,000–25,500 | 82,000 · 82,000–83,500 |
| IV front CE/PE · gap | 12.20 / 12.96 · −0.77 | 14.80 / 14.03 · +0.78 |

Discrepancies:
- D6 RECURRED (SENSEX 12:45 run): OI 688.7L / 392.0L / 296.7L, ΔOI 0.0, DEX "0 since 08:30". "17 changes" (15 at 12:30) with pin 82,500 held 1 fits 12:35 frozen, 12:40 live (82,000), 12:45 frozen (inferred). Observed frozen at 8 of 14 passes (10:00, 10:45, 11:00, 11:15, 11:30, 12:00, 12:30, 12:45); live at 09:25, 09:45, 10:15, 10:30, 11:45, 12:15. Hedge per +1% is SELL 46,441 on this run (BUY 32,085 on the 12:15 live run). Operator-run read of stored SENSEX OI per run still owed; Health tab not examined.
- N9 CONTINUES (NIFTY): pin 25,200 held 4 cycles (since 12:30), lead 0.9 over 25,000 (also put-dominated, c34L/p157L). The pin card reads "amplifying". 25,200 sits outside the board's pin band 25,500 (pin distance −0.64%). The call wall 25,500 has slipped to third (8.1%, c109L/p46L) from first (9.1% at 12:15). Pin and runner-up are now both put-dominated strikes.
- N7 UPDATE: NIFTY "3 changes" lists 2 strikes (25,500 | 25,200), 4 expected. SENSEX "17 changes" lists 4 strikes (81,500 | 82,500 | 82,000 | 82,500).
- D1 stays CLEARED by event (NIFTY held 4 cycles · 20 min, consistent with 12:30).
- D3 OPEN (2 / 4 / 3+).
- D5 OPEN, constant: +29.3 (NIFTY: 25,385.6 + 5.5 − 25,361.8) and +167.4 (SENSEX: 82,577.1 + 78.9 − 82,488.6). r_sess +0.0435 (NIFTY, 39 rows), +0.0511 (SENSEX, 40 rows), rising through the day while the tile reference stays fixed.
- D7 OPEN: ∂Γ pair ÷100.
- K3 CLEAR by artefact (SENSEX pin 82,500 inside band 82,400–82,800).
- N4 OPEN: SENSEX ∂ tiles on the 26 NOV leg (∂Δ/∂t −175, was −262).
- K1 KNOWN: NIFTY vendor gap −0.77 (−0.79 at 12:30); SENSEX +0.78 (frozen run); gamma CE/PE near ATM 1.07 / 0.98.
- K2 KNOWN: NIFTY both-sides leader 25,300 (c71L/p127L) is 61 points under spot; netted pin 25,200 is 0.64% under spot.
- NIFTY call OI unwinding faster: ΔOI C −94.5L since 09:15 (−67.7L at 12:30), P +684.9L. Max pain moved 25,200 → 25,250.
- N1, N2, N3, N5, N6, N8 KNOWN.

---
## Pass 15 — 13:03:03 IST (board cycle 13:00)
Freshness: gamma age 180 s / 183 s; live spot 64 s / 7 s; futures 13:00 age 182 s / 182 s. OK.
Board vs source: all compared values match (NIFTY flip 25,446 vs src 25,446.07, +71.22 = +0.28%; ∂Δ/∂t −9,940 vs −9,939.9; ∂Δ/∂σ +5,541 vs 5,540.9; ∂Γ/∂σ +515 vs src 51,450 ÷ 100; NIFTY net DEX +53,192 vs src 53,192). SENSEX board equals source and the source row is LIVE (1,846.5L = 688.7L + 304.6L + 853.2L).

| | NIFTY | SENSEX (expiry) — live OI |
|---|---|---|
| Spot live 13:03 / board 13:00 | 25,372.2 / 25,374.9 | 82,519.4 / 82,522.6 |
| Net Γ | −7,353 Cr (−0.12 of 59,407) | −51,386 Cr (−0.18 of 2,82,505) |
| Pin (netted) | 25,200 · 9.3% · c47L/p139L (put-dominated) | 82,000 · 10.1% · c8L/p103L (≡ put OI wall) |
| Runner-up · lead | 25,000 (8.0%, c33L/p158L) · 1.3 | 82,300 (9.9%, c16L/p62L) · 0.2 |
| Pin state · conviction | STABLE · held 7 · 0.25 | SHIFTING · held 1 · 0.07; "20 changes" |
| Both-sides leader | 25,300 · 12.2% (c72L/p128L; 25,500 10.0%, 25,200 9.9%) | 82,500 · 15.7% (c50L/p50L; 82,400 11.1%) |
| Flip · S* | 25,446 (+0.28%) · 25,272 (−103, −0.61σ) | skipped · not computed |
| Net DEX | +53,192 Cr (call +1.37L / put −84,160; flow since 08:30 −42,571 against book) | +8,203 Cr (call +1.2L / put −1.1L; flow −40,420 against book), chip "sign depends on the delta used" |
| Total OI · ΔOI | 4,028.6L (1,752.2L / 2,276.3L) · C −90.6L / P +701.3L | 1,846.5L (696.6L / 1,149.9L) · board ΔOI n/a (src dC +304.6L / dP +853.2L) |
| Futures · basis | 25,398.4 · +23.6 | 82,650.0 · +124.9 |
| Max pain · corridor | 25,250 · 25,000–25,500 | 82,500 · 82,000–83,000 |
| IV front CE/PE · gap | 12.61 / 12.78 · −0.17 | 15.09 / 14.05 · +1.04 |

Discrepancies:
- D8 NEW (NIFTY, data, to explain): net DEX +8,149 Cr (12:45) → +53,192 Cr (13:00) with spot +13 points and call OI about flat (1,748.3L → 1,752.2L). Call DEX +93,597 → +1,37,351 Cr (+43,754), put DEX −85,448 → −84,160. The "pre-open OI" baseline moved the same way (+49,890 → +95,762 Cr) and "flow since 08:30" barely moved (−41,741 → −42,571), so this is re-valuation by the greeks, not OI flow. S* moved 25,359 → 25,272 (−103 pts below spot, −0.61σ), the ∂Δ/∂t net/gross went −1.00 → −0.99 and n_legs 176 → 197. Vendor CE/PE IV gap narrowed −0.77 → −0.17 in the same window. Board equals source, so it is in the stored delta values or the delta source for that run. Intermediate runs 12:50 and 12:55 not read. Needs an operator-run per-run read of call delta / call DEX at 25,300–25,500 for 12:45–13:00 (offer pending; not requested).
- D6 RECOVERED (SENSEX live at 13:00). "20 changes" (17 at 12:45) and pin 82,000 held 1 fit 12:50 live, 12:55 frozen (82,500), 13:00 live (inferred). Observed frozen at 8 of 15 passes; live at 09:25, 09:45, 10:15, 10:30, 11:45, 12:15, 13:00 (last frozen observation was 12:45). Operator-run read of stored SENSEX OI per run still owed; Health tab not examined.
- K3 REOPENED (SENSEX, live data): pin 82,000 is outside pin band 82,600–83,000 (pin distance −0.63%).
- N9 CONTINUES (NIFTY): pin 25,200 held 7 cycles (since 12:30, STABLE), lead 1.3 over 25,000 (also put-dominated), pin card "amplifying", pin outside pin band 25,500 (−0.69% from spot). Call wall 25,500 is third on the netted ranking (8.0%) and second on the both-sides ranking (10.0%).
- N7 UPDATE: NIFTY "3 changes" lists 2 strikes (25,500 | 25,200). SENSEX "20 changes" lists 4 strikes (81,500 | 82,500 | 82,000 | 82,500).
- D1 stays CLEARED by event (held 7 cycles · 35 min, consistent with 12:30).
- D3 OPEN (2 / 4 / 3+).
- D5 OPEN, constant: +29.2 (NIFTY: 25,398.4 + 5.7 − 25,374.9) and +167.4 (SENSEX: 82,650.0 + 42.5 − 82,525.1). r_sess +0.0460 (NIFTY, 43 rows), +0.0522 (SENSEX, 42 rows).
- D7 OPEN: ∂Γ pair ÷100.
- N4 OPEN: SENSEX ∂ tiles on the 26 NOV leg (∂Δ/∂t −269).
- N3 NOTE: SENSEX header "amplifying pocket", Pin card "amplifying", Gamma tab "amplifying" agree on this run (net Γ short).
- K1 KNOWN: NIFTY vendor gap −0.17 (−4.89 at 09:25), SENSEX +1.04; gamma CE/PE near ATM 1.01 / 0.97.
- K2 KNOWN: NIFTY both-sides leader 25,300 (c72L/p128L) is 75 points under spot; SENSEX both-sides leader 82,500 (50L / 50L) at spot while the netted pin 82,000 is 0.63% below.
- NIFTY call OI still lower than the 09:15 anchor (C −90.6L), puts +701.3L, total OI 4,028.6L.
- N1, N2, N5, N6, N8 KNOWN.

---
## Pass 16 — 13:18:20 IST (board cycle 13:15)
Freshness: gamma age 198 s / 202 s; live spot 22 s / 25 s; futures 13:15 age 197 s / 202 s. OK.
Board vs source: all compared values match (NIFTY flip 25,439 vs src 25,439.20, +81.80 = +0.32%; ∂Δ/∂t −9,935 vs −9,935.1; ∂Δ/∂σ +5,608 vs 5,607.8; ∂Γ/∂σ +594 vs src 59,424 ÷ 100; ∂Γ/∂t −1,263 vs src −12,632.. ÷ 100). SENSEX board equals source; source row LIVE (1,845.1L = 688.7L + 295.7L + 860.7L).

| | NIFTY | SENSEX (expiry) — live OI |
|---|---|---|
| Spot live 13:18 / board 13:15 | 25,362.4 / 25,357.4 | 82,466.5 / 82,457.8 |
| Net Γ | −9,119 Cr (−0.15 of 60,236) | −87,727 Cr (−0.30 of 2,89,216) |
| Pin (netted) | 25,200 · 9.1% · c46L/p138L (put-dominated) | 82,000 · 12.0% · c8L/p107L (≡ put OI wall) |
| Runner-up · lead | 25,500 (8.3%, c112L/p46L) · 0.8 | 82,300 (11.6%, c16L/p65L) · 0.4 |
| Pin state · conviction | STABLE · held 10 · 0.16 | SHIFTING · held 4 · 0.11; "20 changes" |
| Both-sides leader | 25,300 · 12.4% (c71L/p131L; 25,500 10.0%, 25,200 9.9%) | 82,500 · 16.1% (c52L/p49L; 82,400 12.6%) |
| Flip · S* | 25,439 (+0.32%) · 25,311 (−46, −0.28σ) | skipped · not computed |
| Net DEX | +27,314 Cr (call +1.15L / put −88,182; flow since 08:30 −44,215 against book) | −23,270 Cr (call +1.0L / put −1.3L; flow −65,332, "same sign as book") |
| Total OI · ΔOI | 4,045.7L (1,758.0L / 2,287.7L) · C −84.8L / P +712.7L | 1,845.1L (687.7L / 1,157.5L) · board ΔOI n/a (src dC +295.7L / dP +860.7L) |
| Futures · basis | 25,377.5 · +20.0 | 82,562.6 · +104.8 |
| Max pain · corridor | 25,250 · 25,000–25,500 | 82,500 · 82,000–83,000 |
| IV front CE/PE · gap | 12.18 / 12.85 · −0.66 | 14.13 / 13.65 · +0.48 |

Discrepancies:
- D8 UPDATE (NIFTY net DEX): +8,149 (12:45) → +53,192 (13:00) → +27,314 Cr (13:15) with spot at 25,362 / 25,375 / 25,357 and call OI at 1,748.3L / 1,752.2L / 1,758.0L. Call DEX +93,597 / +1,37,351 / +1,15,496 Cr; baseline valued at pre-open OI +49,890 / +95,762 / +71,529 Cr; "flow since 08:30" −41,741 / −42,571 / −44,215 Cr. Call DEX moves by tens of thousands of Cr per run on near-flat OI and spot, and the pre-open-OI baseline moves with it, so the swings are in the delta values used, not in positioning. S* 25,359 / 25,272 / 25,311. Vendor CE IV at ATM 12.20 / 12.61 / 12.18 is directionally in step with call DEX at the first two readings but not at the third; cause not established. Board equals source throughout. A per-run read of stored call deltas (operator-run) would settle it. Not requested yet.
- D6 QUIET (SENSEX): live at 13:15, pin 82,000 held 4 cycles (13:00–13:15 all live since a frozen run would give 82,500), "20 changes" unchanged since 13:00. No frozen run observed or inferred since 12:55 (3 board passes in a row). Total observed frozen: 8 of 16 passes. Operator-run read of stored SENSEX OI per run still owed; Health tab not examined.
- K3 OPEN (SENSEX, live data): pin 82,000 outside pin band 82,600–83,000 (pin distance −0.56%).
- N9 CONTINUES (NIFTY): pin 25,200 held 10 cycles (since 12:30, STABLE), lead 0.8 over 25,500, pin card "amplifying", pin outside pin band 25,500 (−0.62% from spot).
- N7 UPDATE: NIFTY "3 changes" lists 2 strikes (25,500 | 25,200). SENSEX "20 changes" (unchanged since 13:00) now lists 5 strikes (81,500 | 82,500 | 82,000 | 82,500 | 82,000), 21 expected.
- D1 stays CLEARED by event (held 10 cycles · 50 min, consistent with 12:30).
- D3 OPEN (2 / 4 / 3+).
- D5 OPEN, constant: +29.2 (NIFTY: 25,377.5 + 9.3 − 25,357.6) and +167.3 (SENSEX: 82,562.6 + 62.5 − 82,457.8). r_sess +0.0520 (NIFTY, 45 rows), +0.0548 (SENSEX, 46 rows).
- D7 OPEN: ∂Γ pair ÷100.
- N4 OPEN: SENSEX ∂ tiles on the 26 NOV leg (∂Δ/∂t −276).
- N3 NOTE: SENSEX header "dampening pocket (local γ)" with net Γ short; Pin card and Gamma tab "amplifying".
- K1 KNOWN: NIFTY vendor gap −0.66, SENSEX +0.48; gamma CE/PE near ATM 1.06 / 1.00. SENSEX term structure reads FLAT (slope −0.01).
- K2 KNOWN: NIFTY both-sides leader 25,300 is 57 points under spot; SENSEX both-sides leader 82,500 (52L / 49L) at spot while the netted pin 82,000 is 0.56% below.
- SENSEX net Γ on live runs: −32,085 (12:15), −51,386 (13:00), −87,727 Cr (13:15), the most negative of the day; gross 2.89L Cr.
- N1, N2, N5, N6, N8 KNOWN.

---
## Pass 17 — 13:33:04 IST (board cycle 13:30)
Freshness: gamma age 179 s / 183 s; live spot 64 s / 8 s; futures 13:30 age 180 s / 182 s. OK.
Board vs source: all compared values match (NIFTY flip 25,437 vs src 25,437.10, +70.15 = +0.28%; ∂Δ/∂t −10,086 vs −10,086.2; ∂Δ/∂σ +5,715 vs 5,714.8; ∂Γ/∂σ +447 vs src 44,714 ÷ 100; ∂Γ/∂t −983 vs src −9,826.. ÷ 100). SENSEX board equals source; source row LIVE (1,833.9L = 688.7L + 329.7L + 815.5L).

| | NIFTY | SENSEX (expiry) — live OI |
|---|---|---|
| Spot live 13:33 / board 13:30 | 25,378.2 / 25,367.0 | 82,532.6 / 82,508.6 |
| Net Γ | −7,836 Cr (−0.13 of 60,865) | −22,007 Cr (−0.07 of 3,01,383) |
| Pin (netted) | 25,200 · 9.0% · c45L/p136L (put-dominated) | 82,300 · 10.0% · c15L/p62L |
| Runner-up · lead | 25,500 (8.5%, c114L/p46L) · 0.4 | 82,700 (9.7%, c46L/p8L) · 0.2 |
| Pin state · conviction | STABLE · held 13 · 0.09 | SHIFTING · held 2 · 0.09; "21 changes" |
| Both-sides leader | 25,300 · 12.4% (c71L/p130L; 25,500 10.2%, 25,400 10.1%) | 82,500 · 19.3% (c58L/p53L; 82,400 13.5%) |
| Flip · S* | 25,437 (+0.28%) · 25,308 (−59, −0.36σ) | skipped · not computed |
| Net DEX | +33,470 Cr (call +1.19L / put −85,314; flow since 08:30 −41,962 against book) | +6,408 Cr (call +1.1L / put −1.0L; flow −36,175 against book) |
| Total OI · ΔOI | 4,067.0L (1,766.7L / 2,300.3L) · C −76.1L / P +725.2L | 1,833.9L (721.7L / 1,112.2L) · board ΔOI n/a (src dC +329.7L / dP +815.5L) |
| Futures · basis | 25,390.4 · +22.4 | 82,613.0 · +105.3 |
| Max pain · corridor | 25,250 · 25,000–25,500 | 82,500 · 82,000–83,000 |
| IV front CE/PE · gap | 12.04 / 12.60 · −0.56 | 11.61 / 13.28 · −1.67 |

Discrepancies:
- D6 QUIET (SENSEX): live again at 13:30. Pin history (82,000 held through 13:20, then one change to 82,300 at 13:25) shows 13:20 to 13:30 live as well; every run since 12:55 (inferred) has been live. Observed frozen 8 of 17 passes. Operator-run read of stored SENSEX OI per run still owed; Health tab not examined.
- D8 UPDATE (NIFTY net DEX): +8,149 (12:45), +53,192 (13:00), +27,314 (13:15), +33,470 Cr (13:30). Call DEX +1,18,784, put −85,314; baseline at pre-open OI +75,432 (was +49,890 at 12:45); flow since 08:30 −41,962. The 12:45 level has not returned; since 13:00 the net has stayed between about +27,000 and +53,000 on flat OI (call OI 1,748.3L → 1,766.7L). S* 25,308 (−59 pts, −0.36σ). Still a valuation difference rather than flow. Cause not established; per-run call delta read still not requested.
- K3 OPEN (SENSEX): pin 82,300 outside pin band 82,500–83,000 (pin distance −0.25%).
- N9 CONTINUES (NIFTY): pin 25,200 held 13 cycles (since 12:30, STABLE), lead 0.4 over 25,500, pin card "amplifying", pin outside pin band 25,500 (−0.66% from spot).
- N7 UPDATE: NIFTY "3 changes" lists 2 strikes (25,500 | 25,200). SENSEX "21 changes" lists 5 strikes (81,500 | 82,500 | 82,000 | 82,500 | 82,000) and ends on 82,000 while the pin is 82,300, so the newest leader is not in the list.
- D1 stays CLEARED by event (held 13 cycles · 65 min, consistent with 12:30).
- D3 OPEN (2 / 4 / 3+).
- D5 OPEN, constant: +29.2 (NIFTY: 25,390.4 + 6.9 − 25,368.1) and +167.3 (SENSEX: 82,613.0 + 62.0 − 82,507.7). r_sess +0.0536 (NIFTY, 49 rows), +0.0549 (SENSEX, 48 rows).
- D7 OPEN: ∂Γ pair ÷100.
- N4 OPEN: SENSEX ∂ tiles on the 26 NOV leg (∂Δ/∂t −275).
- K1 KNOWN, with a swing: SENSEX front ATM IV 13.89 → 12.44 in 15 minutes; CE IV 14.13 → 11.61 (−2.5 pts), PE IV 13.65 → 13.28; parity gap +0.48 → −1.67; term structure FLAT → CONTANGO +1.25. NIFTY gap −0.56; gamma CE/PE near ATM 1.04 / 1.02. The priced move on SENSEX narrowed to ±243 (±0.29%).
- K2 KNOWN: SENSEX both-sides leader 82,500 at 19.3% (c58L/p53L) is at spot and more concentrated than the netted pin 82,300 (10.0%); NIFTY both-sides leader 25,300 is 67 points under spot.
- SENSEX net Γ on live runs: −32,085 (12:15), −51,386 (13:00), −87,727 (13:15), −22,007 Cr (13:30). Gross 3.01L Cr, contributing strikes 79 of 213.
- N1, N2, N3, N5, N6, N8 KNOWN.

---
## Pass 18 — 13:47:54 IST (board cycle 13:45)
Freshness: gamma age 171 s / 174 s; live spot 55 s / 58 s; futures 13:45 age 172 s / 173 s. OK.
Board vs source: all compared values match (NIFTY flip 25,445 vs src 25,445.45, +59.55 = +0.23%; ∂Δ/∂t −9,951 vs −9,951.3; ∂Δ/∂σ +5,732 vs 5,731.7; ∂Γ/∂σ +361 vs src 36,119 ÷ 100; ∂Γ/∂t −755 vs src −7,554.. ÷ 100). SENSEX board equals source; source row LIVE (1,819.6L = 688.7L + 330.1L + 800.7L).

| | NIFTY | SENSEX (expiry) — live OI |
|---|---|---|
| Spot live 13:47 / board 13:45 | 25,391.7 / 25,385.9 | 82,592.1 / 82,569.6 |
| Net Γ | −6,645 Cr (−0.11 of 60,831) | −35,956 Cr (−0.12 of 2,98,526) |
| Pin (netted) | 25,200 · 9.1% · c44L/p136L (put-dominated) | 82,400 · 11.8% · c21L/p64L |
| Runner-up · lead | 25,500 (8.4%, c115L/p47L) · 0.6 | 82,800 (9.6%, c48L/p5L) · 2.2 |
| Pin state · conviction | SHIFTING · held 2 · 0.13; "5 changes" | SHIFTING · held 1 · 0.69; "23 changes" |
| Both-sides leader | 25,300 · 12.2% (c69L/p131L; 25,400 10.7%, 25,500 10.5%) | 82,500 · 19.3% (c45L/p68L; 82,600 13.6%) |
| Flip · S* | 25,445 (+0.23%) · 25,292 (−94, −0.59σ) | skipped · not computed |
| Net DEX | +50,553 Cr (call +1.32L / put −81,116; flow since 08:30 −42,116 against book) | +27,136 Cr (call +1.2L / put −93,842; flow −27,224 against book), chip "sign depends on the delta used" |
| Total OI · ΔOI | 4,062.0L (1,759.9L / 2,302.1L) · C −82.9L / P +727.1L | 1,819.6L (722.1L / 1,097.4L) · board ΔOI n/a (src dC +330.1L / dP +800.7L) |
| Futures · basis | 25,420.0 · +33.3 | 82,739.1 · +171.0 |
| Max pain · corridor | 25,250 · 25,000–25,500 | 82,500 · 82,000–83,000 |
| IV front (ATM strike) CE/PE · gap | 12.12 (25,400) · 12.08 / 12.16 · −0.08 | 11.91 (82,600) · 12.76 / 11.07 · +1.69 |

Discrepancies:
- D5 NARROWED, arithmetic now confirmed: with the basis above the fixed reference for the first time, the tile's second line turned positive (NIFTY ▲+4.0, SENSEX ▲+3.7). It equals basis minus a constant in every pass: NIFTY 33.3 − 29.3 = +4.0 (and 12.5 − 29.3 = −16.8 at 12:15); SENSEX 171.0 − 167.3 = +3.7 (and 85.8 − 167.4 = −81.6 at 12:15). So the tile shows the futures premium against a fixed fair carry of about +29.3 points (NIFTY) and +167.3 points (SENSEX), unchanged since 09:45 (about 10% a year on the board's days to expiry). The board does not label this; the measured session carry r_sess is +0.0554 (NIFTY) and +0.0551 (SENSEX). Whether a fixed 10% reference is intended is not confirmed from code. Stays OPEN as a labelling and definition question.
- D6 (SENSEX): live at 13:45 (1,819.6L reconciles; pin 82,400, not the frozen-run pin 82,500). "23 changes" is 2 more than at 13:30 with the pin held 1 cycle, so the pin changed at 13:40 and again at 13:45; the 13:40 leader is not known, so whether 13:40 was a frozen run cannot be told from the board. No frozen run observed. Observed frozen 8 of 18 passes. Operator-run read of stored SENSEX OI per run still owed; Health tab not examined.
- D8 UPDATE (NIFTY net DEX): +8,149 (12:45), +53,192 (13:00), +27,314 (13:15), +33,470 (13:30), +50,553 Cr (13:45). Call DEX 93,597 / 1,37,351 / 1,15,496 / 1,18,784 / 1,31,669; baseline at pre-open OI +49,890 / +95,762 / +71,529 / +75,432 / +92,670; S* 25,359 / 25,272 / 25,311 / 25,308 / 25,292. Reading all five together, 12:45 is the outlier: every run since 13:00 sits in a band of call DEX 1.15–1.37L Cr and S* 25,272–25,311, with the call DEX rising and falling with spot (spot 25,375 → 25,357 → 25,367 → 25,386). So the step is a level shift that entered between 12:45 and 13:00, not a swing. Still in the stored deltas, not flow (flow since 08:30 −41,741 to −44,215). Cause not established; the per-run call-delta read has not been requested.
- N9 CONTINUES (NIFTY): "5 changes" (3 at 13:30) with the pin 25,200 held 2 cycles means the leader moved off 25,200 at 13:35 and came back at 13:40 on a 0.4–0.6-pt lead. The 13-cycle hold ended. Pin card "amplifying"; pin outside pin band 25,500 (−0.73% from spot).
- K3 OPEN (SENSEX): pin 82,400 outside pin band 82,600–83,000 (pin distance −0.21%).
- N7 UPDATE: NIFTY "5 changes" lists 2 strikes (25,500 | 25,200). SENSEX "23 changes" lists the same 5 strikes as at 13:30 (81,500 | 82,500 | 82,000 | 82,500 | 82,000), 24 expected.
- D1 stays CLEARED by event (held 2 cycles · 10 min, consistent with the 13:40 return).
- D3 OPEN (2 / 4 / 3+).
- D7 OPEN: ∂Γ pair ÷100.
- N4 OPEN: SENSEX ∂ tiles on the 26 NOV leg (∂Δ/∂t −276).
- K1 KNOWN: NIFTY vendor gap −0.08 (smallest of the day; ATM strike moved 25,350 → 25,400); SENSEX +1.69 (ATM strike moved 82,500 → 82,600), front ATM IV 11.91%, CE 12.76 / PE 11.07, term CONTANGO +1.81; gamma CE/PE near ATM 1.00 / 1.14.
- K2 KNOWN: SENSEX both-sides leader 82,500 (19.3%, c45L/p68L) is 70 points under spot; netted pin 82,400 is 0.21% under spot. NIFTY both-sides leader 25,300 is 86 points under spot.
- SENSEX net Γ on live runs: −32,085 (12:15), −51,386 (13:00), −87,727 (13:15), −22,007 (13:30), −35,956 Cr (13:45).
- N1, N2, N3, N5, N6, N8 KNOWN.

---
## Pass 19 — 14:02:35 IST (board cycle 14:00)
Freshness: gamma age 151 s / 154 s; live spot 34 s / 38 s; futures 14:00 age 153 s / 153 s. OK.
Board vs source: all compared values match (NIFTY flip 25,454 vs src 25,453.74, +59.84 = +0.24%; ∂Δ/∂t −10,533 vs −10,533.1; ∂Δ/∂σ +5,946 vs 5,946.1; ∂Γ/∂σ +204 vs src 20,365 ÷ 100; ∂Γ/∂t −486 vs src −48,640.. ÷ 100). SENSEX board equals source; source row LIVE (1,832.4L = 688.7L + 335.5L + 808.2L).

| | NIFTY | SENSEX (expiry) — live OI |
|---|---|---|
| Spot live 14:02 / board 14:00 | 25,424.8 / 25,393.9 | 82,684.8 / 82,576.1 |
| Net Γ | −7,133 Cr (−0.12 of 61,744) | −81,707 Cr (−0.25 of 3,24,309) |
| Pin (netted) | 25,200 · 8.7% · c44L/p133L (put-dominated) | 82,500 · 17.9% · c39L/p82L |
| Runner-up · lead | 25,500 (7.9%, c110L/p48L) · 0.8 | 82,400 (13.5%, c18L/p67L) · 4.4 |
| Pin state · conviction | SHIFTING · held 1 · 0.16; "7 changes" | SHIFTING · held 1 · 0.91; "24 changes" |
| Both-sides leader | 25,300 · 12.3% (c68L/p136L; 25,400 11.3%, 25,500 10.4%) | 82,500 · 21.0% (c39L/p82L; 82,600 17.0%) |
| Flip · S* | 25,454 (+0.24%) · 25,348 (−46, −0.29σ) | skipped · not computed |
| Net DEX | +26,280 Cr (call +1.07L / put −81,164; flow since 08:30 −42,775 against book) | +25,056 Cr (call +1.2L / put −92,474; flow −29,386 against book), chip "sign depends on the delta used" |
| Total OI · ΔOI | 4,095.4L (1,765.2L / 2,330.3L) · C −77.6L / P +755.2L | 1,832.4L (727.5L / 1,105.0L) · board ΔOI n/a (src dC +335.5L / dP +808.2L) |
| Futures · basis | 25,416.3 · +22.8 | 82,700.0 · +120.8 |
| Max pain · corridor | 25,250 · 25,000–25,500 | 82,500 · 82,000–83,000 |
| IV front (ATM strike) CE/PE · gap | 12.04 (25,400) · 11.90 / 12.18 · −0.28 | 11.39 (82,600) · 13.49 / 9.28 · +4.21 |

Discrepancies:
- D8 UPDATE (NIFTY net DEX): +8,149 (12:45), +53,192 (13:00), +27,314 (13:15), +33,470 (13:30), +50,553 (13:45), +26,280 Cr (14:00). Call DEX 93,597 / 1,37,351 / 1,15,496 / 1,18,784 / 1,31,669 / 1,07,444; S* 25,359 / 25,272 / 25,311 / 25,308 / 25,292 / 25,348. Since 13:00 the net moves between about +26,000 and +53,000 from run to run on near-flat call OI (1,748L to 1,766L); the 12:45 level has not returned. Flow since 08:30 is steady (−41,741 to −44,215, −42,775 now). Still stored deltas, not flow. Cause not established; per-run call-delta read not requested.
- K1 SWING (SENSEX, vendor IV): front ATM (82,600) CE IV 13.49% vs PE IV 9.28%, parity gap +4.21 vol pts, the widest SENSEX gap of the day (it was −2.89 at 09:25 and +1.69 at 13:45). ATM IV has fallen every pass since 12:45 (14.57 → 14.41 → 13.89 → 12.44 → 11.91 → 11.39%). Board equals source. Gamma CE/PE near ATM 0.92. Put-side greeks are priced off a put IV four points under the call IV at the same strike, so the SENSEX net Γ and DEX on this run lean on the vendor's greeks.
- D5 formula holds again: NIFTY 22.8 − 29.2 = −6.4; SENSEX 120.8 − 167.3 = −46.5 (tile ▼−6.4 / ▼−46.5). Stays OPEN as a labelling and definition question (see pass 18).
- D6 (SENSEX): live at 14:00 (1,832.4L reconciles). "24 changes" (23 at 13:45) with the pin held 1 cycle fits a single move off 82,400 earlier and the pin arriving at 82,500 now. No frozen run observed. Observed frozen 8 of 19 passes. Operator-run read of stored SENSEX OI per run still owed; Health tab not examined.
- N2 NOTE: SENSEX live spot 82,684.8 vs board cycle spot 82,576.1, a 109-point (0.13%) gap two minutes after the 14:00 cycle; NIFTY 31 points. The tiles are computed on the cycle spot; by design.
- N9 CONTINUES (NIFTY): "7 changes" (5 at 13:45) and the pin held 1 cycle at 25,200 fit the pin moving to 25,500 at about 13:50–13:55 and back to 25,200 at 14:00 (inferred), lead 0.8. Pin card "amplifying"; pin outside pin band 25,500 (−0.76% from spot). Third on the netted ranking is now 25,300 (7.5%, c68L/p136L).
- K3 OPEN (SENSEX): pin 82,500 outside pin band 82,700–83,000 (pin distance −0.09%).
- N7 UPDATE: NIFTY "7 changes" lists 2 strikes (25,500 | 25,200). SENSEX "24 changes" lists the same 5 strikes as at 13:45 (81,500 | 82,500 | 82,000 | 82,500 | 82,000), 25 expected.
- D1 stays CLEARED by event.
- D3 OPEN (2 / 4 / 3+).
- D7 OPEN: ∂Γ pair ÷100.
- N4 OPEN: SENSEX ∂ tiles on the 26 NOV leg (∂Δ/∂t −279).
- K2 KNOWN: NIFTY both-sides leader 25,300 is 125 points under live spot; SENSEX both-sides leader and netted pin agree at 82,500 for the first time today (21.0% / 17.9%).
- SENSEX net Γ on live runs: −32,085 (12:15), −51,386 (13:00), −87,727 (13:15), −22,007 (13:30), −35,956 (13:45), −81,707 Cr (14:00). Gross 3.24L Cr, top-5 share 59.0%.
- N1, N3, N5, N6, N8 KNOWN.

---
## Pass 20 — 14:17:33 IST (board cycle 14:15)
Freshness: gamma age 150 s / 153 s; live spot 34 s / 38 s; futures 14:15 age 151 s / 152 s. OK.
Board vs source: all compared values match (NIFTY flip 25,494 vs src 25,494.08, +56.98 = +0.22%; ∂Δ/∂t −10,302 vs −10,301.8; ∂Δ/∂σ +5,925 vs 5,924.5; ∂Γ/∂σ +198 vs src 19,832 ÷ 100; ∂Γ/∂t −368 vs src −3,679.. ÷ 100; call wall 26,000 and put wall 25,000 equal the source walls row). SENSEX board equals source; source row LIVE (1,719.7L = 688.7L + 240.6L + 790.4L).

| | NIFTY | SENSEX (expiry) — live OI |
|---|---|---|
| Spot live 14:17 / board 14:15 | 25,439.0 / 25,437.1 | 82,751.0 / 82,743.5 |
| Net Γ | −6,941 Cr (−0.12 of 59,015) | −66,530 Cr (−0.23 of 2,86,949) |
| Pin (netted) | 25,300 · 8.2% · c62L/p133L (put-dominated) | 82,500 · 14.5% · c19L/p80L (≡ put OI wall) |
| Runner-up · lead | 25,200 (8.0%, c41L/p127L) · 0.2 | 83,000 (13.1%, c68L/p8L) · 1.5 |
| Pin state · conviction | SHIFTING · held 1 · 0.05; "8 changes" | SHIFTING · held 1 · 0.37; "26 changes" |
| Both-sides leader | 25,300 · 11.4% (c62L/p133L; 25,400 11.0%, 25,500 10.7%) | 82,700 · 16.2% (c30L/p51L; 82,600 13.2%, 82,500 13.1%) |
| Flip · S* | 25,494 (+0.22%) · 25,287 (−150, −0.93σ) | skipped · not computed |
| Net DEX | +81,407 Cr (call +1.56L / put −74,966; flow since 08:30 −50,087 against book) | +33,095 Cr (call +1.1L / put −81,903; flow −37,058 against book), chip "sign depends on the delta used" |
| Total OI · ΔOI | 4,071.0L (1,716.9L / 2,354.1L) · C −125.9L / P +779.1L | 1,719.7L (632.6L / 1,087.1L) · board ΔOI n/a (src dC +240.6L / dP +790.4L) |
| Futures · basis | 25,469.0 · +31.2 | 82,875.0 · +131.2 |
| Max pain · corridor | 25,300 · 25,000–26,000 | 82,700 · 82,500–83,000 |
| IV front (ATM strike) CE/PE · gap | 12.14 (25,450) · 12.35 / 11.92 · +0.43 | 12.63 (82,700) · 14.40 / 10.86 · +3.54 |

Discrepancies:
- D8 UPDATE (NIFTY net DEX): +8,149 (12:45), +53,192, +27,314, +33,470, +50,553, +26,280 (14:00), +81,407 Cr (14:15), the largest reading of the day. Call DEX 1.56L Cr (1.07L at 14:00) while call OI fell 48L in 15 minutes (1,765.2L → 1,716.9L) and spot rose 43 points (25,394 → 25,437); pre-open-OI baseline +69,055 → +1.3L; flow since 08:30 only −42,775 → −50,087. S* 25,287 is 150 points (−0.93σ) under spot. A 45% rise in call DEX on a fall in call OI and a 0.17% spot move is larger than the gamma on that move would give (rough check: ATM-area gamma × 43 points is nearer +10–15%), so the stored deltas shift between runs by more than spot or IV explain. Board equals source. Consistent with the vendor-greeks finding in engine_note_pin_basis_and_vendor_greeks_2026-11-18.md; per-run read of stored call deltas not requested.
- N10 NEW (NIFTY, structure): the call OI wall moved 25,500 → 26,000 on the 14:15 run (source walls row says call_wall 26000), so the corridor widened 25,000–25,500 (1.97%) → 25,000–26,000 (3.93%). 25,500 still shows c104L (c110L at 14:00, c115L at 13:45); the OI at 26,000 is not in the checker output, so the wall change is not independently verified. The board header sentence changed from "0.4% under the call OI wall" to "1.7% above the put OI wall at 25,000". Net-long γ strike stays 25,500; pin band moved 25,500 → 25,500–25,700. Call OI total is falling fast (C −125.9L since 09:15, −48L since 14:00).
- N9 CONTINUES (NIFTY): the netted pin is now 25,300 (c62L/p133L), the both-sides leader as well, lead 0.2 over 25,200; "8 changes" (7 at 14:00). Pin card "amplifying"; pin is 0.54% under spot and outside pin band 25,500–25,700. LEADER TODAY card still lists only 25,500 | 25,200.
- K1 (SENSEX, vendor IV): front ATM (82,700) CE 14.40% vs PE 10.86%, gap +3.54 (+4.21 at 14:00); ATM IV 12.63% (11.39% at 14:00). NIFTY gap +0.43, the first positive reading of the day; gamma CE/PE near ATM 0.97 / 0.90.
- D5 formula holds: NIFTY 31.2 − 29.3 = +1.9 (tile ▲+1.9); SENSEX 131.2 − 167.3 = −36.1 (tile ▼−36.1). Stays OPEN as a labelling and definition question.
- D6 (SENSEX): live at 14:15 (1,719.7L reconciles). "26 changes" (24 at 14:00): two pin changes in the last three runs, leaders not visible, so a frozen run at 14:05 or 14:10 cannot be excluded or confirmed from the board. Observed frozen 8 of 20 passes. SENSEX total OI fell 1,832.4L → 1,719.7L (calls −94.9L, puts −17.9L) in 15 minutes, as expiry positions close. Operator-run read of stored SENSEX OI per run still owed; Health tab not examined.
- SENSEX walls: put wall moved 82,000 → 82,500 and the corridor narrowed to 82,500–83,000 (0.60% wide); pin and put wall coincide again (≡ put OI wall).
- K3 OPEN (SENSEX): pin 82,500 outside pin band 82,800–83,100 (pin distance −0.29%).
- N7 UPDATE: NIFTY "8 changes" lists 2 strikes (25,500 | 25,200), not the current 25,300. SENSEX "26 changes" lists the same 5 strikes as at 13:45 (81,500 | 82,500 | 82,000 | 82,500 | 82,000), 27 expected.
- D1 stays CLEARED by event.
- D3 OPEN (2 / 4 / 3+).
- D7 OPEN: ∂Γ pair ÷100.
- N4 OPEN: SENSEX ∂ tiles on the 26 NOV leg (∂Δ/∂t −166, was −279).
- K2 KNOWN: SENSEX both-sides leader 82,700 (c30L/p51L) is at live spot 82,751; the netted pin 82,500 is 0.29% under. NIFTY netted pin and both-sides leader agree at 25,300.
- SENSEX net Γ on live runs: −32,085 (12:15), −51,386 (13:00), −87,727 (13:15), −22,007 (13:30), −35,956 (13:45), −81,707 (14:00), −66,530 Cr (14:15). Gross 2.87L Cr.
- N1, N2, N3, N5, N6, N8 KNOWN.

## Pass 21 — 14:33 IST (chain run 14:30:07)
Freshness: NIFTY gamma run age 183s, SENSEX 187s (under 7 min); live spot age 9s / 12s; futures 14:30 (182s / 188s).
Board vs source: all headline and six-tab values match source (spot, net Γ, flip, corridor, pin, IV, basis, DEX, total OI, ΔOI, term structure).

| item | NIFTY | SENSEX |
|---|---|---|
| live spot | 25,468.5 | 82,850.0 |
| board spot (14:30 run) | 25,469.8 | 82,847.6 |
| net Γ ₹Cr/1% | −6,173 (−0.11 of gross) | −52,812 (−0.19) |
| flip | 25,522 (+0.21%), src 25,521.99 | skipped, expiry day |
| corridor / walls | 25,000–26,000 | 82,500–83,000 |
| pin (γ-conc) | 25,300, 8.1%, lead 0.6, SHIFTING held 4 | 82,700, 15.3%, lead 1.0, SHIFTING held 1 |
| runner-up | 25,200 (0.93) | 83,000 (0.94) |
| both-sides leader | 25,500 11.3% | 82,800 15.1% |
| HHI / top5 | 0.043 / 34.5% | 0.095 / 61.9% |
| max pain | 25,300 | 82,800 |
| IV / VIX | 12.4 / 16.71 | 12.6 / 16.72 |
| futures · basis | 25,506 · +36.3 (tile +7.1 = 36.3−29.3) | 83,047 · +195.1 (tile +27.7 = 195.1−167.3) |
| total OI | 4,038.8L (C 1,686.4L / P 2,352.4L) | 1,686.6L (C 615.0L / P 1,071.6L) |
| ΔOI since 09:15 | C −156.4L / P +777.3L | live: C +223.0L / P +774.9L (anchor 392.0L / 296.7L → totals tie) |
| net DEX | +85,587 | +39,689 |
| vendor IV CE / PE (ATM) | 12.64 / 12.09 (gap +0.55) | 14.15 / 11.09 (gap +3.06) |

Discrepancies:
- NEW: none.
- CLEARED: none.
- OPEN/KNOWN: D3, D5 (label/definition; arithmetic ties), D7, D8, N4, N7, N9, N10, K1 (SENSEX CE/PE gap +3.06, down from +4.21 at 14:00), K2, K3 (pin vs both-sides leader differ on both symbols). D6: SENSEX ΔOI live, totals tie to anchor + ΔOI.
- SENSEX pin held 1 cycle: the pin changed on this run, lead 1.0 pt over 83,000. SENSEX leader changes today 28.
- SENSEX net Γ −52,812 (14:15 was −66,530).

## Pass 22 — 14:48 IST (chain run 14:45:06)
Freshness: NIFTY gamma run age 182s, SENSEX 186s; live spot age 5s / 9s; futures 14:45 (183s / 185s). Nothing stale.
Board vs source: all headline and six-tab values match source.

| item | NIFTY | SENSEX |
|---|---|---|
| live spot | 25,456.9 | 82,797.8 |
| board spot (14:45 run) | 25,461.2 | 82,832.2 |
| net Γ ₹Cr/1% | −7,282 (−0.12) | −52,086 (−0.18) |
| flip | 25,523 (+0.24%), src 25,523.49 | skipped, expiry day |
| corridor | 25,000–26,000 | 82,500–83,000 |
| pin (γ-conc) | 25,300 7.7% lead 0.2, STABLE held 7 (conv 0.05) | 83,000 16.0% lead 0.5, SHIFTING held 3 (conv 0.12), "≡ call OI wall" |
| runner-up | 25,200 (0.97) | 82,700 (0.97) |
| both-sides leader | 25,500 11.9% | 82,800 17.1% |
| HHI / top5 | 0.042 / 33.8% | 0.107 / 66.1% |
| max pain | 25,300 | 82,800 |
| IV / VIX | 12.4 / 16.67 | 10.9 / 16.67 (SENSEX ATM IV was 12.6 at 14:30) |
| futures · basis | 25,491 · +28.2 (tile −1.1 = 28.2−29.3) | 82,990 · +157.6 (tile −9.7 = 157.6−167.3) |
| total OI | 4,038.5L (C 1,680.7L / P 2,357.8L) | 1,722.6L (C 671.6L / P 1,051.0L) |
| ΔOI since 09:15 | C −162.1L / P +782.8L | C +279.6L / P +754.3L (anchor 392.0L/296.7L → totals tie) |
| net DEX | +76,714 | +23,643 |
| vendor IV CE / PE (ATM) | 12.27 / 12.49 (gap −0.21) | 11.71 / 10.18 (gap +1.53) |

Discrepancies:
- NEW: none (no board-vs-source mismatch).
- OBS: SENSEX ATM IV fell 12.6 → 10.9 in 15 min (straddle ±237 → ±198) while VIX flat; vendor gap narrowed to +1.53. Board matches source.
- OBS: NIFTY pin STABLE (held 7) on a 0.2-pt lead, conviction 0.05 (near-tie reads as stable; K2/T2 class).
- OBS: SENSEX pin moved 82,700 → 83,000 (held 3; leader changes 29), now coincident with call OI wall; both-sides leader 82,800 = spot strike.
- OPEN/KNOWN: D3, D5, D7, D8, N4, N7, N9, N10, K1, K2, K3. D6: SENSEX ΔOI live, totals tie.

## Pass 23 — 15:02 IST (chain run 15:00:06)
Freshness: NIFTY gamma run age 157s, SENSEX 161s; live spot age 41s / 45s; futures 15:00 (158s / 159s). Nothing stale.
Board vs source: all headline and six-tab values match source.

| item | NIFTY | SENSEX |
|---|---|---|
| live spot | 25,451.0 | 82,806.3 |
| board spot (15:00 run) | 25,457.3 | 82,831.8 |
| net Γ ₹Cr/1% | −4,425 (−0.07) | −2,849 (−0.01) |
| flip | 25,499 (+0.16%), src 25,498.74 | skipped, expiry day |
| corridor | 25,000–26,000 | 82,600–83,000 (put wall moved 82,500 → 82,600) |
| pin (γ-conc) | 25,500 7.0% lead 0.0 (r2/r1 0.997), SHIFTING held 1, conv 0.01 | 83,000 19.5% lead 4.7, STABLE held 6, conv 0.88, "≡ call OI wall" |
| runner-up | 25,200 (1.00) | 82,700 (0.76) |
| both-sides leader | 25,500 12.4% | 82,800 19.8% |
| HHI / top5 | 0.043 / 33.7% | 0.116 / 68.9% |
| max pain | 25,300 | 82,800 |
| IV / VIX | 12.3 / 16.44 | 10.2 / 16.44 |
| futures · basis | 25,477 · +19.6 (tile −9.7 = 19.6−29.3) | 82,930 · +102.5 (tile −64.8 = 102.5−167.3) |
| total OI | 4,003.4L (C 1,678.9L / P 2,324.5L) | 1,680.8L (C 680.5L / P 1,000.2L) |
| ΔOI since 09:15 | C −163.9L / P +749.5L | C +288.5L / P +703.5L (anchor 392.0L/296.7L → totals tie) |
| net DEX | +28,784 (was +76,714 at 14:45) | +40,842 |
| DEX gap qty | 2,13,34,430 of 40,03,44,555 (5.3%; was 17,99,200 at 14:45, 0.45%) | 24,10,880 of 16,80,75,300 (1.4%) |
| strikes / legs with greeks | 130 / 180 (was 134 / 207) | 63 nonzero of 213 |
| vendor IV CE / PE (ATM) | 11.57 / 12.93 (gap −1.36) | 10.62 / 9.74 (gap +0.88) |

Discrepancies:
- NEW: none (no board-vs-source mismatch).
- NEW OBS (N11, NIFTY, data): the DEX "gap" (qty without greeks) jumped from 17.99L (0.45% of OI) at 14:45 to 213.3L (5.3%) at 15:00, with strikes 134 → 130 and legs 207 → 180 on the same run. Net DEX fell +76,714 → +28,784 Cr on flat spot and flat OI (call OI 1,680.7L → 1,678.9L; call DEX 1.51L → 1.03L Cr). Same class as D8 (stored-greek valuation, not flow); this run shows greeks missing on a larger share of OI. Not verified why.
- OBS: NIFTY pin is an exact tie: 25,500 vs 25,200 both 7.0% (lead 0.0, conviction 0.01), pin changed this run (held 1; leader changes 9). Pin state SHIFTING. Pin is the call wall strike 25,500 ("dampening" on pin card and header; Gamma tab says "amplifying · net short"): N3/N8 wording.
- OBS: SENSEX net Γ −2,849 on 3.2L gross (−0.01) keeps "short γ"/"amplifying pocket" in header while Pin card says "dampening" (N3/N8 class). SENSEX LEADER TODAY now lists a single strike (83,000) against 29 changes (N7).
- OBS: SENSEX pin 83,000 is the first STABLE pin with real conviction today (lead 4.7, conviction 0.88, held 6 cycles = since 14:35). Pin band 82,900–83,100 contains it (K3 clear on this run).
- OPEN/KNOWN: D3, D5 (arithmetic ties), D7, D8, N4, N7, N9 (NIFTY pin tie), N10, K1, K2 (SENSEX both-sides leader 82,800 vs pin 83,000; NIFTY both-sides leader = pin at 25,500). D6: SENSEX ΔOI live, totals tie.

## Pass 24 — 15:17 IST (chain run 15:15:06)
Freshness: NIFTY gamma run age 173s, SENSEX 177s. Live spot: NIFTY last 15:15:04 (age 175s), SENSEX last 15:14:03 (age 240s, over the 2-min limit; the live feed stops at the 15:15 closing session). Futures 15:15 (172s / 178s).
Board vs source: all headline and six-tab values match source. DEX rows are one run behind (see N12).

| item | NIFTY | SENSEX |
|---|---|---|
| SPOT tile | "HELD SINCE 15:15" 25,503.7 | "LIVE 15:14" 82,985.1 (board cycle 82,960.9) |
| net Γ ₹Cr/1% | −1,654 (−0.03) | +37,437 (+0.14, long; was −2,849 at 15:00) |
| flip | 25,527 (+0.09%), src 25,526.82 | skipped, expiry day |
| corridor | 25,000–26,000 | 82,500–83,000 |
| pin (γ-conc) | 26,000 7.2% lead 0.5, SHIFTING held 1, conv 0.12, "≡ call OI wall" (c150L/p14L, +1.95% above spot) | 83,100 21.0% lead 6.7, SHIFTING held 1, conv 1.18 (c55L/p6L, above call wall 83,000) |
| runner-up | 25,300 (0.93) | 83,000 (0.68) |
| both-sides leader | 25,500 12.8% (at spot) | 83,000 26.3% |
| HHI / top5 | 0.042 / 32.6% | 0.125 / 73.3% |
| max pain | 25,300 | 82,900 |
| IV / VIX | 12.2 / 16.32 | 8.1 / 16.32 (priced move ±142) |
| futures · basis | 25,525 · +21.4 (tile −7.9 = 21.4−29.3) | 83,072 · +111.1 (tile −56.2 = 111.1−167.3) |
| total OI (chain 15:15) | 3,887.4L (C 1,609.8L / P 2,277.6L) | 1,529.3L (C 607.0L / P 922.2L) |
| ΔOI since 09:15 | C −233.0L / P +702.6L | C +215.0L / P +625.5L (anchor 392.0L/296.7L → totals tie) |
| net DEX (book settled 15:10) | +36,477 | +75,981 ("0 Cr since 08:30", "a net is zero") |
| DEX gap qty | 2,32,84,625 of 39,37,55,245 (5.9%) | 40,42,160 of 6,88,72,120 (58.7%) |
| vendor IV CE / PE (ATM) | 11.82 / 12.68 (gap −0.86) | 9.10 / 7.05 (gap +2.05) |

Discrepancies:
- NEW (N12, both, data/timing): the Flows-tab DEX book is "settled 15:10" while the chain clock is 15:15 (the 15:15 pass of the book did not land at the 15:17 read). SENSEX DEX row at 15:10 carries OI 6,88,72,120 qty = 688.7L, the 09:15 anchor, with "0 Cr since 08:30" and the chip "no badge · a net is zero": the D6 frozen signature, in the DEX row only (chain OI at 15:15 is live and reconciles). Net DEX +75,981 Cr on SENSEX vs +40,842 at 15:00 is therefore an artefact of the frozen book. NIFTY DEX at 15:10 has OI 39,37,55,245 qty (3,937.6L) against chain total 3,887.4L at 15:15.
- NEW OBS (closing session): NIFTY SPOT tile reads "HELD SINCE 15:15" (a closing-session label exists) while SENSEX still reads "LIVE 15:14" on a spot 240s old, so the two tiles disagree on the same minute. The oct compare's A1 (closing-session state) is partly visible on NIFTY only. No official close print yet.
- OBS: SENSEX net Γ flipped to long (+37,437) and the hedge ladder reversed (+1% now SELL 37,437; BUY 2,849 at 15:00); ATM IV 8.08% (10.18% at 15:00), straddle ±142.
- OBS (K2): NIFTY pin 26,000 on c150L/p14L, +1.95% above spot at 15:15 (both-sides leader 25,500 at spot). SENSEX pin 83,100 (c55L/p6L) sits above the call wall (83,000) and spot (+0.17%); both-sides leader 83,000. NIFTY pin moved 25,500 → 26,000 (leader changes 9 → 12 since 15:00) on a 0.5-pt lead.
- OBS: SENSEX LEADER TODAY lists only 83,000 against "30 changes" (N7).
- OPEN/KNOWN: D3, D5 (arithmetic ties), D7, D8/N11 (NIFTY DEX gap 5.9% of OI), N4, N7, N8, N9, N10, K1 (SENSEX +2.05, NIFTY −0.86), K2. D6 recurs in the DEX row (N12); chain OI live.

## Pass 25 (last) — 15:32 IST (chain run 15:30:06)
Freshness: gamma run age NIFTY 149s, SENSEX 153s; futures 15:30 (151s / 152s). Live spot feed last printed 15:15:04 (NIFTY, age 1051s) and 15:14:03 (SENSEX, age 1116s). No stale strip on the page. No official close printed. SPOT tile now reads plain "SPOT" (no LIVE, no HELD) on both.
Board vs source: all values match source, including the stale DEX rows (settled 15:10).

| item | NIFTY | SENSEX |
|---|---|---|
| SPOT tile | "SPOT" 25,514.3 (cycle spot 15:30) | "SPOT" 83,021.8 (cycle spot 15:30) |
| net Γ ₹Cr/1% | +264 (0.00 of gross, "long γ") | −88,003 (−0.62, short) |
| flip | 25,522 (+0.03%), src 25,521.69 | skipped, expiry day |
| corridor | 25,000–26,000 | 83,000–83,000, "above call wall", 0.00% wide (call wall = put wall = 83,000, state ABOVE_CEILING) |
| pin (γ-conc) | 26,000 7.7% lead 1.2, SHIFTING held 4, conv 0.29, "≡ call OI wall" (c155L/p14L, +1.90% above spot) | 83,000 69.3% lead 52.7, SHIFTING held 2, conv 2.81, "≡ call OI wall" (c71L/p28L) |
| runner-up | 25,200 (0.84) | 83,100 (0.24) |
| both-sides leader | 25,500 13.0% | 83,000 54.1% |
| HHI / top5 | 0.042 / 32.9% | 0.513 / 95.5% |
| max pain | 25,300 | 82,900 |
| IV / VIX | 12.4 / 15.91 | "—" / 15.91 (front "EXPIRY — IV SKIPPED", ATM CE "—", PE 0.70%) |
| priced move | ±274 | "no run" |
| futures · basis | 25,525 · +10.7 (tile −18.5 ≈ 10.7−29.3) | 83,100 · +78.3 (tile −89.0 = 78.3−167.3) |
| total OI (chain 15:30) | 3,800.6L (C 1,567.2L / P 2,233.3L) | 1,310.9L (C 531.0L / P 779.9L) |
| ΔOI since 09:15 | C −275.6L / P +658.3L | C +139.0L / P +483.1L (anchor 392.0L/296.7L → totals tie) |
| net DEX (book still "settled 15:10") | +36,477 | +75,981 ("0 since 08:30", frozen-anchor OI 688.7L) |
| vendor IV CE / PE (ATM) | 11.27 / 13.50 (gap −2.24) | CE n/a / PE 0.70 (parity gap n/a) |

Discrepancies:
- N12 CONTINUES (both): the Flows-tab DEX book is still "settled 15:10" at the 15:30 chain clock (three runs behind). SENSEX DEX row remains the frozen-anchor snapshot (OI 6,88,72,120 qty = 688.7L, "0 Cr since 08:30", chip "no badge · a net is zero"), so +75,981 Cr is not a live reading.
- NEW (N13, SENSEX, 15:30 run, expiry artefacts): the 15:30 gamma run computed with t_days = −0.0000775 and an ATM IV of 0.35%/sigma 18.4; board shows corridor 83,000–83,000 "above call wall · 0.00% wide" (call wall and put wall both 83,000), IV tile "—", Overview priced move "no run", front IV "EXPIRY — IV SKIPPED" with PE 0.70% and CE "—". Net Γ −88,003 (−0.62 of gross), pin 69.3% share, HHI 0.513 all computed on 50 nonzero strikes at/after expiry. Board equals source. First time "no run" text appears since 09:30 (D4-type wording, here at expiry rather than load).
- NEW OBS (closing session): from 15:15 the live feed stops; SPOT tile goes "HELD SINCE 15:15" (NIFTY only, 15:17) then plain "SPOT"; no stale strip; no official close print at 15:32. This is the closing-session behaviour in the October report (A1, A2, defect item 1).
- OBS (K2): NIFTY pin 26,000 (c155L/p14L) held 4 cycles, 1.90% above spot; both-sides leader 25,500 at spot. SENSEX pin and both-sides leader agree at 83,000.
- OBS (N8): NIFTY net Γ +264 Cr on 56,431 gross flips the header to "long γ · 0.00 of gross".
- OBS (K1): NIFTY vendor gap −2.24 (widest negative since 11:30).
- Not retested all day: D4 (symbol-switch loading text).
- OPEN/KNOWN: D3, D5 (arithmetic ties), D7, D8/N11, N4, N7 (SENSEX "31 changes" lists 1 strike), N9, N10, K1, K2, K3. D6: chain OI live; frozen DEX row (N12).
