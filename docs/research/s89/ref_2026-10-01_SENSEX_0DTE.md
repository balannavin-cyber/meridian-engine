# Reference — 2026-10-01 SENSEX 0DTE: readings and findings

**Status: REFERENCE, EXPLORATORY.** One day, one symbol, nothing pre-registered. Descriptive only; not evidence for a rule. Consolidated 2026-10-05 so the day can be returned to without re-deriving it. The product is not named here, per the standing rule.

**Supersedes nothing.** It gathers, in one place:
- `claude/s89_1001_ladder_replay_findings.md` (the replay findings);
- `claude/target_read_implications_S88.md` and `claude/S89_dev_starter.md` §7 (what S88 established about this day);
- `claude/agentic_layer_roadmap_S90.md` §9.2 (what a commentary box would have said);
- the full cycle-by-cycle readings from the replay CSV, which are not reproduced elsewhere.

---

## 1. Why this day matters

- **The parity target read this day live.** His 11:51 IST screen (spot 72,393.90) showed the ladder: leader strike, next four strikes, % of leader, net-gamma sign. S88 used it as the first cross-engine comparison.
- **He selected a structure, not a direction.** He did **not** call the fall; he sold 0DTE straddles at the top-5 pin strikes (S88). His runner-up margin of 82 % meant the pin was not locked.
- **On MERDIAN's built layers, 10-01 was not distinguishable from the other five SENSEX expiry days before 12:15** (S88 negative result). Do not re-run that grid expecting a different answer without new data or a pre-registered hypothesis.
- **What happened after 12:00:** a fall of about 1,075 points from 72,377 to the 71,302 low at 14:05, a reversal from 14:10, and a pin into 72,000 at the close. It is the best stored example of trend → stop → false floor → reversal → pin in one session.
- **The operator's question:** if selling calls and following the fall, at what point does the ladder say the selling is slowing, stopping or reversing?

---

## 2. Method and artefacts

**Artefacts (box, `scratch/s89_1001/`, nothing committed):**
- `ladder_replay_1001.sql` — sha256 `c7c1d4b764c4e663d88e9d5bf5b8917486b9a74c3a1908c1990b735f7da64600`, 136 lines.
- `ladder_replay_1001.csv` — 76 rows, one per FULL capture cycle 09:15–15:30 IST.
- Run via `bin/roq.sh`, exit 0. Source `option_chain_snapshots`, front expiry 2026-10-01, 76 FULL cycles × 394 rows. No ATM_ONLY rows were in the window, so that guard was not exercised.

**Definitions (the script's own, named as ours):**

| Quantity | Definition |
|---|---|
| Gamma load per strike | Σ over CE and PE of γ · OI · lot (20) · spot² · 0.01 / 1e7. MERDIAN units; absolute scale unverified, ratios scale-free |
| % of leader | Gamma load / leader's gamma load. Matches the target's 11:51 "pressure" column on all 12 visible rows within display rounding |
| Net Γ per strike | CE leg − PE leg (calls dealer-long, puts dealer-short — the target's convention). L = LONG, S = SHORT |
| Window | Strikes within ±1,500 points of that cycle's spot |
| HHI | Σ share² across the window |
| Flip | Zero-crossing of strike-ordered cumulative net Γ nearest spot. **This script's definition, not MERDIAN's `compute_flip_level`** |
| Flow Δ ("today's flow") | Σ (OI − OI at the day's first cycle) · δ · lot · spot / 1e7 |
| Book Δ | Σ OI · δ · lot · spot / 1e7 |
| Flow vs book | SAME if the signs agree, OPPOSITE if not |
| Per-cycle classes (vs previous 5-minute cycle, in vendor OI units) | CE write = call OI up, price down. CE cover = call OI down, price up. PE write = put OI up, price down. PE long build = put OI up, price up. PE unwind = put OI down, price down |

---

## 3. Cross-engine check against the target's 11:51 screen

| | Result |
|---|---|
| Leader strike | **MATCH** — 72,400 at our 11:45, 11:50 and 11:55 |
| Top-5 set | **MATCH** — {72400, 72300, 72500, 72200, 72000}; ranks 2 and 3 swapped |
| % of leader | 72,300 and 72,200 within 2 points; 72,000 +4 to +12; **72,500 +21 to +29** (also +27 at 11:40, spot 72,400.2, so not a timing artefact) |
| Leader net sign | His SHORT at −0.1K (≈ 0); ours LONG. Near zero; the sign is not meaningful |
| Non-leader sides | 4 of 4 match |

- His "pressure %" on that screen equals his own Γ-at-strike / Γ-at-leader on all 12 rows (±1, display rounding). At dte 0 his pressure ranking did **not** invert gamma. Consistent with D-5a (pressure leg DECLINED-ON-EVIDENCE); it does not reopen that decline.
- **Open:** the 72,500 weight gap is unexplained. One candidate, untested: his per-minute IV re-solve against the vendor Greeks we use.

---

## 4. The day in phases

OI-change figures in vendor OI units, this day only.

| Phase | Spot | What the ladder showed |
|---|---|---|
| **A · 09:15–12:05 range** | 72,240–72,514 | Leader pinned at 72,500 then 72,400; no trend |
| **B · 12:05–13:00 fall** | 72,377 → **71,591** | Call writing every cycle (2.4 / 2.8 / 1.9 / 1.3 / 3.8M; **5.2M at 12:50**). Leader stepped 72,400 → 72,300 (12:20) → 72,000, net SHORT (12:25). HHI fell 0.088 → **0.058** at 13:00, the day's low (pin dissolved). Runner-up 59 % at 12:50 |
| B · false stop 12:35–12:40 | +64 | Flow turned positive for two cycles, but it was **put long-unwind of 3.7M** (put buyers booking) against 0.41M put writing. The fall resumed at 12:45 |
| **First low · 12:50–13:10** | low 71,591 at 13:00; +152 at 13:05 | Today's flow turned **positive at 12:50 and stayed positive for the rest of the day**. Call covering 0.9M (12:50), **1.2M (13:00)**. Put writing only **after** the low: 1.7M (13:05), **3.7M (13:10)**. Short gamma in the 500 points below spot thinned −662k → −422k |
| **C · 13:15–14:05 grind lower** | → **71,302** (lower low) | Call writing on most cycles (up to 2.5M; light at 13:35–13:40 and 13:55). One small put-writing burst at 13:35 (1.0M, +121) faded; no put writing at scale. Leader stepped 72,000 → 71,700 (13:25) → 71,500 (13:45). Flow stayed positive but decayed 1,268k → 116k |
| **D · 14:10–14:35 reversal** | 71,302 → 71,737 | **Call writing ~0** at 14:10 and 14:15. **Covering and put writing together:** 14:10 (1.1M + 2.4M), 14:15 (1.7M + 4.2M), 14:35 (**5.0M**, the day's largest, + 3.4M). Leader jumped 71,500 → 72,000 at 14:35 |
| **E · 14:40–15:15 pin into close** | → 72,010 | Leader 72,000. HHI 0.080 → 0.121 (15:10) → 0.153 (15:15) → 0.198 (15:20). Runner-up 62 % (15:10) → 46 % (15:15) → 40 % (15:20): pin locking |
| Auction and close | 72,010.1 | Spot frozen at 72,010.1 for 15:15, 15:20 and 15:25 (auction). The 15:30 row is a close artefact (HHI 0.511) |

---

## 5. Findings — what separated stop from reversal on this day

| Signal | Definition on this day | When it fired | What followed |
|---|---|---|---|
| **Stop (not reversal)** | Today's flow flips positive and stays ≥ 3 cycles, plus call covering ≥ ~1M while price is still falling | 12:50–13:00, at the first low | A lower low followed; call sellers who held kept gaining slowly. Right action: stop adding, book part |
| **Reversal** | Call writing ~0 **and** covering ≥ ~1M **and** put writing ≥ ~1.5M **in the same cycle**, for 2+ cycles | 14:10, confirmed 14:15 — one cycle after the day's low | +435 points to 14:35; pin at 72,000 into the close. Right action: exit or hedge short calls |
| **False floor** | Put long-unwind (buyers booking) without put writing | 12:35–12:40 | Fall resumed at 12:45 |
| **First defence** | Put-writing burst after a large fall | 13:05–13:10 | Failed; lower low at 14:05 |

**Weak or lagging on this day:**
- **Leader steps followed spot rather than leading it.** The jump back up at 14:35 coincided with the reversal; it was not early.
- **The script's flip was not useful.** NULL on 37 of 76 rows. Where defined, spot was **below** the flip all day; spot was above it only at 15:20, 15:25 and the 15:30 artefact.
- **Leader net sign was noisy.** The leader was net SHORT on 16 cycles, scattered across the day (09:40–09:45, 11:15–11:20, 12:25–12:45, 13:25, 13:45–14:00, 14:30, 15:30).
- **Binary flags were noise.** `CE cover > 0` changed state 36 times and `PE write > 0` 32 times. Only **magnitude and persistence** separated anything.

---

## 6. What a commentary box would have said

From roadmap §9.2. Base rates would show "pending" because the history is not built.

- **12:25** — Accelerating. Spot 72,118, −260 in 25 min. Pin broken: leader 72,400 → 72,300 → 72,000; new leader net SHORT. Calls written every cycle since 12:10, no put writing. *Continuation; no stop signal.*
- **12:40** — Pause, not a floor. Flow positive since 12:35, but mostly put holders booking (3.7M unwind against 0.41M put writing). *Support needs put writing.*
- **13:00** — Selling slowing. Spot 71,591, −786 since 12:00. Flow positive three cycles while price fell; covering 1.2M; HHI 0.058. *Stop adding calls; not a reversal.*
- **13:10** — First defence: put writing 1.7M then 3.7M after a +152 bounce. *Not yet a turn.*
- **13:45** — Grinding lower. Defence failed; calls written on most cycles (2.0–2.4M at 13:25–13:30 and 13:45); leader 71,700 → 71,500 (SHORT). *Risk for call sellers is a squeeze.*
- **14:10** — Reversal conditions. After the 71,302 low: call writing ~0, covering 1.1M and put writing 2.4M in one cycle; confirmed 14:15 (1.7M + 4.2M). *Exit or hedge short calls.*
- **14:35** — Leader back to 72,000; covering 5.0M, the day's largest.
- **15:10** — Pin locking at 72,000: runner-up 62 %, 46 % at 15:15, 40 % at 15:20; HHI 0.121 rising to 0.198 by 15:20. Auction from 15:15. *Readings after 15:15 are unreliable.*

---

## 7. Cycle-by-cycle readings (all 76 cycles)

**Columns:**
- **Δ** is the spot change from the previous cycle.
- **Net** is the leader's net-gamma sign (L/S).
- **Run-up %** is the runner-up's gamma as a % of the leader's.
- **Flip** is the script's flip (— where undefined).
- **Flow Δ** is today's flow in thousands of script units.
- **CE/PE columns** are millions of vendor OI units versus the previous cycle (— = zero; <0.01 = non-zero but under 10k).

The 09:15–09:30 class figures compare against the opening cycles and include opening-auction OI changes; read them with care. The 15:15–15:30 rows are auction and close artefacts.

| IST | Spot | Δ | Leader | Net | Run-up % | HHI | Flip | Flow Δ (k) | Flow vs book | CE write | CE cover | PE write | PE long build | PE unwind |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 09:15 | 72,239.6 |  | 72,500 | L | 60 | 0.064 | — | 0 | n/a | — | — | — | — | — |
| 09:20 | 72,356.8 | +117 | 72,500 | L | 80 | 0.066 | — | -136 | SAME | <0.01 | — | 13.25 | — | 0.02 |
| 09:25 | 72,237.7 | -119 | 72,500 | L | 95 | 0.073 | — | -133 | SAME | 8.40 | — | 0.62 | 4.32 | — |
| 09:30 | 72,324.0 | +86 | 72,500 | L | 98 | 0.073 | — | 150 | OPPOSITE | — | 0.03 | 2.83 | — | 0.16 |
| 09:35 | 72,308.8 | -15 | 72,500 | L | 99 | 0.073 | — | -123 | SAME | 0.31 | <0.01 | 0.13 | 1.49 | 0.20 |
| 09:40 | 72,382.3 | +74 | 72,300 | S | 100 | 0.074 | — | 66 | OPPOSITE | <0.01 | 0.05 | 2.67 | — | 0.10 |
| 09:45 | 72,357.6 | -25 | 72,300 | S | 99 | 0.075 | — | -43 | SAME | 1.98 | <0.01 | — | 2.22 | — |
| 09:50 | 72,402.3 | +45 | 72,400 | L | 95 | 0.076 | 73,737 | 170 | OPPOSITE | — | <0.01 | 2.01 | — | 0.06 |
| 09:55 | 72,334.9 | -67 | 72,400 | L | 93 | 0.077 | — | -195 | SAME | 1.29 | — | — | 1.51 | — |
| 10:00 | 72,438.2 | +103 | 72,400 | L | 92 | 0.078 | 73,056 | 271 | SAME | — | 0.13 | 1.04 | — | 0.02 |
| 10:05 | 72,514.4 | +76 | 72,500 | L | 92 | 0.074 | — | 119 | SAME | — | 4.05 | 3.00 | — | 0.25 |
| 10:10 | 72,461.0 | -53 | 72,500 | L | 89 | 0.076 | — | -282 | SAME | 0.41 | — | 0.06 | 1.64 | <0.01 |
| 10:15 | 72,449.5 | -12 | 72,500 | L | 84 | 0.076 | — | -331 | SAME | 0.05 | 0.80 | 1.55 | — | 0.28 |
| 10:20 | 72,431.4 | -18 | 72,500 | L | 81 | 0.077 | — | -319 | SAME | 2.18 | 0.02 | <0.01 | 0.78 | <0.01 |
| 10:25 | 72,402.0 | -30 | 72,500 | L | 82 | 0.078 | — | -386 | SAME | 0.83 | — | 0.18 | 0.56 | 0.05 |
| 10:30 | 72,397.7 | -4 | 72,500 | L | 91 | 0.078 | — | -225 | SAME | 1.01 | <0.01 | 0.21 | 0.06 | 0.26 |
| 10:35 | 72,472.9 | +75 | 72,500 | L | 90 | 0.077 | — | 31 | OPPOSITE | — | 1.04 | 1.08 | — | 0.33 |
| 10:40 | 72,479.0 | +6 | 72,500 | L | 83 | 0.077 | — | -8 | SAME | 0.15 | 0.06 | 1.37 | 0.20 | 0.05 |
| 10:45 | 72,462.6 | -16 | 72,500 | L | 81 | 0.078 | — | -93 | SAME | 1.02 | — | — | 0.25 | — |
| 10:50 | 72,416.4 | -46 | 72,500 | L | 82 | 0.079 | — | -236 | SAME | 1.00 | — | 0.04 | 0.41 | 0.04 |
| 10:55 | 72,438.3 | +22 | 72,500 | L | 84 | 0.079 | — | -52 | SAME | 0.01 | 0.06 | 0.07 | <0.01 | 1.06 |
| 11:00 | 72,428.4 | -10 | 72,500 | L | 86 | 0.080 | — | -24 | SAME | 1.27 | 0.04 | 0.62 | 0.09 | 0.01 |
| 11:05 | 72,374.2 | -54 | 72,500 | L | 90 | 0.079 | — | -203 | SAME | 1.16 | — | — | 0.34 | — |
| 11:10 | 72,336.7 | -38 | 72,500 | L | 99 | 0.080 | — | -335 | SAME | 1.10 | <0.01 | — | 0.46 | — |
| 11:15 | 72,370.4 | +34 | 72,400 | S | 97 | 0.081 | — | -61 | SAME | <0.01 | 0.01 | 0.52 | 0.02 | 0.35 |
| 11:20 | 72,395.2 | +25 | 72,400 | S | 97 | 0.082 | 73,611 | 106 | OPPOSITE | 0.09 | 0.05 | 0.20 | <0.01 | 0.55 |
| 11:25 | 72,323.4 | -72 | 72,400 | L | 90 | 0.081 | — | -292 | SAME | 0.79 | — | — | 0.51 | — |
| 11:30 | 72,358.2 | +35 | 72,400 | L | 89 | 0.083 | 73,629 | 40 | OPPOSITE | 0.05 | 0.19 | 0.96 | — | 0.82 |
| 11:35 | 72,354.4 | -4 | 72,400 | L | 88 | 0.085 | — | 18 | OPPOSITE | 1.25 | — | 0.88 | 0.01 | 0.05 |
| 11:40 | 72,400.2 | +46 | 72,400 | L | 90 | 0.084 | 73,121 | 232 | OPPOSITE | — | 0.70 | 0.69 | — | 0.22 |
| 11:45 | 72,425.9 | +26 | 72,400 | L | 92 | 0.084 | 73,047 | 368 | SAME | — | 0.10 | 1.10 | 0.01 | 0.24 |
| 11:50 | 72,344.9 | -81 | 72,400 | L | 85 | 0.087 | — | -242 | SAME | 0.09 | — | — | 0.96 | 0.01 |
| 11:55 | 72,339.9 | -5 | 72,400 | L | 84 | 0.087 | — | -140 | SAME | 0.90 | 0.22 | — | 0.23 | — |
| 12:00 | 72,377.0 | +37 | 72,400 | L | 87 | 0.088 | 73,276 | 280 | OPPOSITE | — | 0.08 | 0.28 | — | 1.17 |
| 12:05 | 72,321.3 | -56 | 72,400 | L | 85 | 0.089 | — | -234 | SAME | 0.25 | — | — | 1.45 | <0.01 |
| 12:10 | 72,260.4 | -61 | 72,400 | L | 89 | 0.087 | 72,993 | -266 | SAME | 2.36 | — | — | 0.38 | — |
| 12:15 | 72,226.7 | -34 | 72,400 | L | 97 | 0.086 | 72,965 | -4 | SAME | 2.78 | — | 0.59 | 0.09 | 2.23 |
| 12:20 | 72,176.1 | -51 | 72,300 | L | 94 | 0.085 | — | -125 | SAME | 1.89 | — | — | 0.51 | — |
| 12:25 | 72,117.5 | -59 | 72,000 | S | 95 | 0.085 | — | -362 | SAME | 1.27 | — | — | 0.96 | — |
| 12:30 | 72,034.4 | -83 | 72,000 | S | 89 | 0.079 | — | -99 | SAME | 3.78 | 0.14 | 0.03 | 0.07 | 0.08 |
| 12:35 | 72,080.4 | +46 | 72,000 | S | 90 | 0.080 | 72,491 | 626 | OPPOSITE | 0.01 | 0.08 | 0.41 | — | 3.71 |
| 12:40 | 72,098.3 | +18 | 72,000 | S | 91 | 0.082 | 72,447 | 679 | OPPOSITE | 1.82 | — | 1.95 | — | 0.14 |
| 12:45 | 71,947.8 | -150 | 72,000 | S | 74 | 0.077 | 73,194 | -39 | SAME | 0.64 | — | — | 0.63 | — |
| 12:50 | 71,776.7 | -171 | 72,000 | L | 59 | 0.068 | 72,634 | 283 | OPPOSITE | 5.23 | 0.92 | — | 0.38 | — |
| 12:55 | 71,687.9 | -89 | 72,000 | L | 67 | 0.062 | 72,515 | 491 | OPPOSITE | 3.89 | 0.34 | — | 2.21 | — |
| 13:00 | 71,590.9 | -97 | 72,000 | L | 80 | 0.058 | 72,638 | 433 | OPPOSITE | 1.94 | 1.22 | — | 0.65 | — |
| 13:05 | 71,743.0 | +152 | 72,000 | L | 64 | 0.062 | 72,159 | 1,268 | SAME | 0.10 | 0.46 | 1.72 | — | 2.51 |
| 13:10 | 71,769.9 | +27 | 72,000 | L | 69 | 0.064 | 72,226 | 1,130 | OPPOSITE | 0.62 | 0.68 | 3.68 | — | 0.19 |
| 13:15 | 71,721.7 | -48 | 72,000 | L | 76 | 0.065 | 72,355 | 840 | OPPOSITE | 1.09 | — | — | 2.97 | — |
| 13:20 | 71,642.2 | -80 | 72,000 | L | 98 | 0.066 | 72,679 | 490 | OPPOSITE | 1.37 | — | — | 1.08 | — |
| 13:25 | 71,622.1 | -20 | 71,700 | S | 98 | 0.067 | 72,593 | 567 | OPPOSITE | 2.42 | 0.17 | — | 1.62 | — |
| 13:30 | 71,601.6 | -20 | 71,700 | L | 96 | 0.067 | 72,488 | 701 | OPPOSITE | 2.05 | — | 0.20 | 0.62 | <0.01 |
| 13:35 | 71,722.2 | +121 | 72,000 | L | 90 | 0.069 | 72,152 | 1,139 | SAME | 0.02 | 0.44 | 1.03 | — | 0.27 |
| 13:40 | 71,659.8 | -62 | 71,700 | L | 93 | 0.071 | 72,426 | 747 | OPPOSITE | 0.88 | — | — | 2.46 | — |
| 13:45 | 71,534.4 | -125 | 71,500 | S | 93 | 0.072 | — | 364 | OPPOSITE | 1.99 | — | <0.01 | 0.14 | — |
| 13:50 | 71,505.4 | -29 | 71,500 | S | 84 | 0.074 | — | 335 | OPPOSITE | 2.46 | — | — | 1.84 | — |
| 13:55 | 71,491.1 | -14 | 71,500 | S | 80 | 0.076 | — | 260 | OPPOSITE | 0.60 | 0.43 | 0.40 | 0.10 | 0.76 |
| 14:00 | 71,392.6 | -98 | 71,500 | S | 70 | 0.078 | — | 190 | OPPOSITE | 1.92 | — | 0.15 | 0.22 | 0.51 |
| 14:05 | 71,301.8 | -91 | 71,500 | L | 76 | 0.075 | — | 116 | OPPOSITE | 1.44 | — | — | 0.15 | — |
| 14:10 | 71,471.5 | +170 | 71,500 | L | 76 | 0.075 | 71,973 | 978 | SAME | 0.02 | 1.11 | 2.44 | — | 1.59 |
| 14:15 | 71,543.5 | +72 | 71,500 | L | 72 | 0.074 | 72,013 | 1,204 | SAME | — | 1.70 | 4.18 | — | 0.33 |
| 14:20 | 71,468.5 | -75 | 71,500 | L | 71 | 0.076 | — | 756 | OPPOSITE | 0.26 | — | — | 1.03 | — |
| 14:25 | 71,482.7 | +14 | 71,500 | L | 72 | 0.078 | 72,774 | 849 | OPPOSITE | 1.70 | 0.01 | 2.09 | 0.01 | 0.03 |
| 14:30 | 71,584.8 | +102 | 71,500 | S | 81 | 0.080 | 72,135 | 1,076 | SAME | — | 1.84 | 1.23 | — | 1.35 |
| 14:35 | 71,736.6 | +152 | 72,000 | L | 83 | 0.080 | 71,973 | 1,461 | SAME | — | 4.98 | 3.41 | — | 3.29 |
| 14:40 | 71,720.5 | -16 | 72,000 | L | 93 | 0.082 | 72,070 | 1,139 | OPPOSITE | 1.15 | <0.01 | — | 2.24 | 0.07 |
| 14:45 | 71,752.7 | +32 | 72,000 | L | 93 | 0.086 | 72,086 | 1,217 | OPPOSITE | 0.60 | 0.66 | 3.26 | — | 0.22 |
| 14:50 | 71,744.1 | -9 | 72,000 | L | 99 | 0.092 | 72,175 | 1,082 | OPPOSITE | 1.35 | 0.10 | 1.38 | <0.01 | 0.45 |
| 14:55 | 71,881.3 | +137 | 72,000 | L | 76 | 0.097 | 71,972 | 1,512 | SAME | — | 2.23 | 2.03 | — | 2.61 |
| 15:00 | 71,865.6 | -16 | 72,000 | L | 70 | 0.097 | 72,085 | 948 | OPPOSITE | 0.92 | — | 0.02 | 2.79 | 0.08 |
| 15:05 | 71,852.8 | -13 | 72,000 | L | 87 | 0.102 | 72,110 | 1,250 | OPPOSITE | 0.65 | 0.70 | 1.48 | — | 1.08 |
| 15:10 | 71,945.7 | +93 | 72,000 | L | 62 | 0.121 | 71,990 | 1,069 | OPPOSITE | — | 2.23 | 1.56 | — | 2.11 |
| 15:15 | 72,010.1 | +64 | 72,000 | L | 46 | 0.153 | 72,023 | 763 | OPPOSITE | 0.02 | 1.64 | 1.22 | — | 0.86 |
| 15:20 | 72,010.1 | +0 | 72,000 | L | 40 | 0.198 | 71,986 | 610 | OPPOSITE | 0.54 | — | 1.86 | 0.01 | 1.49 |
| 15:25 | 72,010.1 | +0 | 72,000 | L | 46 | 0.289 | 71,969 | 830 | OPPOSITE | 3.24 | 0.65 | 3.76 | — | 4.98 |
| 15:30 | 71,909.7 | -100 | 71,900 | S | 34 | 0.511 | 70,700 | 313 | OPPOSITE | 4.16 | — | — | <0.01 | 7.21 |

Top-5 ladders at the key cycles (strike : % of leader, L/S):

| IST | Top 5 |
|---|---|
| 12:00 | 72400:100 L · 72500:87 L · 72300:81 S · 72000:54 S · 72200:50 S |
| 12:25 | 72000:100 S · 72300:95 L · 72200:89 S · 72400:84 L · 72500:79 L |
| 12:40 | 72000:100 S · 72200:91 L · 72300:87 L · 72500:84 L · 72100:80 L |
| 13:00 | 72000:100 L · 71500:80 S · 71700:75 S · 71800:69 L · 71600:62 S |
| 13:10 | 72000:100 L · 71700:69 S · 71800:65 L · 71500:64 S · 72200:59 L |
| 13:45 | 71500:100 S · 71700:93 L · 71600:89 S · 72000:71 L · 71800:65 L |
| 14:10 | 71500:100 L · 71600:76 L · 71400:75 S · 71300:67 S · 71700:63 L |
| 14:15 | 71500:100 L · 71400:72 S · 71600:72 L · 72000:65 L · 71700:61 L |
| 14:35 | 72000:100 L · 71700:83 L · 71500:82 S · 71600:80 S · 71800:77 L |
| 15:10 | 72000:100 L · 71900:62 L · 71800:47 S · 72100:46 L · 72200:32 L |

The full top-5 for every cycle is in the CSV's `top5` column.

---

## 8. Where this day is used in the roadmap

| Roadmap item | Use |
|---|---|
| R2.1 golden days | 10-01 SENSEX is the first golden day: frozen inputs, frozen expected outputs (this doc's §7 is the expected-output reference for the ladder) |
| R2.3 independent recompute | `ladder_replay_1001.sql` is a second implementation of the ladder to compare against the engine |
| R2.4 parity fixtures | The 11:51 screen is fixture #1 (§3) |
| R4.5 event grammar | Candidate events from this day: the reversal signature (covering + put writing + call writing ≈ 0 in one cycle), the false floor (put unwind without put writing), flow sign flip persisting ≥ 3 cycles, leader step to a SHORT leader, HHI band crossing, auction window entered |
| R5.5 eval sets | §6 is a reference commentary for the commentator's eval set (with base rates still pending) |
| Q1 post-parity replay tests | R5 (leader-break conditional), R7 (flow vs book) and R6 (expiry HHI at 15:00) all have this day as an example |

---

## 9. Limits and what must happen before any of this becomes a rule

- **n = 1:** one day, one symbol, dte 0. The thresholds (1M, 1.5M) are in this day's vendor OI units and are not portable. They were chosen after looking.
- **S88's negative result stands:** before 12:15 this day looked like the other five expiry days.
- **Before any rule:**
  1. pre-register the stop, reversal and false-floor definitions with **scale-free thresholds** (for example as a share of standing OI);
  2. test them across all captured expiry days in the post-parity replay (`claude/parity_dovetail_and_post_parity_plan_S89.md`).
- Classification feeds D-4 (flow vs book, in ENH-98 scope).

**Open questions:**
1. Why is 72,500 weighted +21–29 points higher in our ladder than on the target's screen at 11:51?
2. Do the stop and reversal signatures separate outcomes on other expiry days, and on NIFTY?
3. Does a scale-free version of "covering ≥ x % of book" hold its meaning across days?
4. What does MERDIAN's own `compute_flip_level` show for this day, compared with the script's weak flip?

---

## 10. Corrections recorded

| Where | What was said | Correct reading (from the CSV) |
|---|---|---|
| `agentic_layer_roadmap_S90.md` v1, 15:10 commentary | HHI 0.121 "the day's high"; runner-up "62 % → 46 %" | HHI 0.121 at 15:10, rising to 0.153 (15:15) and 0.198 (15:20). Runner-up 62 % (15:10), 46 % (15:15), 40 % (15:20). Corrected in v2 |
| `s89_1001_ladder_replay_findings.md` §3 | "This script's flip was below spot all day (positive only 15:20–15:30)" | Inverted. **Spot was below the flip** all day where defined; `spot − flip` was positive only at 15:20, 15:25 and 15:30 |
| `agentic_layer_roadmap_S90.md` v1–v2.2, 13:45 commentary; `s89_1001_ladder_replay_findings.md` phase C | "calls written every cycle (2.0–2.5M)" / "call writing resumed every cycle (1.1–2.5M)" | Most cycles, not every: 0.02M at 13:35, 0.88M at 13:40, 0.60M at 13:55. A small put-writing burst (1.0M) at 13:35 faded |
| `agentic_layer_roadmap_S90.md` v1, 12:40 commentary | "it is put holders booking (3.7M unwind), not put writers" | Mostly put holders booking: 3.7M unwind against 0.41M put writing at 12:35. Corrected in v2 |
