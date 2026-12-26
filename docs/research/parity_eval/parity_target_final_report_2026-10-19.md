# Parity target evaluation — final report (S97, trial 13 → 19 Oct 2026)

Written 19 Oct 2026 after the trial ended. The product is not named in MERIDIAN artefacts ("the parity target", "the target").
Evidence lives beside this file in `claude/parity_eval/`. Day reports: `parity_target_day1_2026-10-13.md` (Day-1 **H1–H9**),
`parity_target_day2_2026-10-14.md` (**D2-n**), `parity_target_day3_2026-10-15.md` (**D3-n**), `parity_target_day4_2026-10-16.md` (**D4-n**).
Other files: the defect table `08_defect_verification_15Oct.md` (**#1–#29**), the pre-open findings `03_findings.md` (**F1–F7**) and the map `00_inventory.md`.

**Framing (operator, 15 Oct).** The target is a positioning platform, not a predictive one. Each number is judged against the target's own pane definition first.
Findings are labelled **BY DESIGN / DISCLOSED / DEFECT / OPEN**, plus **usefulness** where a read is scored against an outcome.
Every MERIDIAN change below is a **candidate**: nothing is proposed or built without the operator's yes, and anything statistical needs a pre-registration (ADR-009).

---

## 0. Scope and limits

| | planned | obtained |
|---|---|---|
| Trading days | 13, 14, 15, 16, 19 Oct | **13, 14, 15, 16 Oct.** 19 Oct (NIFTY expiry, Day 5) was not run, and the trial expired that day. |
| Expiries observed | NIFTY 13 Oct, SENSEX 15 Oct, NIFTY 19 Oct | **NIFTY 0DTE 13 Oct, SENSEX 0DTE 15 Oct.** The NIFTY 19 Oct expiry was not observed. |
| Capture | live reads, both boards | About 180 checkpoints over four days, both indices, both boards. All of them are rendered reads: screenshots and page text. |
| Target's raw data | IndexedDB export (`hwcap`) | **Never pulled.** One payload read on 13 Oct 07:46 (`01_cockpit_schema.md`). |
| MERIDIAN same-minute SQL | `07_owed_sql_14Oct.md` Q1–Q5b; Day-3 (a)–(d); Day-4 (e)–(g) | **Not run.** These queries read only our own data, so they can still be run after the trial. |
| Presentation pass | 1440 / 800 / 390 px, both boards | Ours at all three widths. **The target at 1343 px only.** |

**What Day 5 would have added, and is now missing:**
- the NIFTY settlement-% calibration (49 readings logged on 16 Oct, waiting for the 19 Oct settle);
- a second NIFTY expiry routine and a third pin scorecard;
- the 19 Oct pre-reg #4 points;
- re-checks of #13 (HHI 0.000) and #17 (null pin printed as "0");
- the #8 multi-root check.

Every score below is therefore **n = 1–2 expiries and descriptive**.

---

## 1. The answer in one paragraph

**The target is a well-built *description* of the options book, not a forecasting tool. Its few forward numbers did not show skill in our window.**
- **Its definitions are mostly coherent.** 13 of the 29 findings we logged as possible defects turned out to be the definitions working as stated.
- **Its real defects are in the record and availability, not the arithmetic.** Its session log rewrites closed rows, its final pin is decided after the close and stamped 15:30, and the SENSEX tapes fail to load several times a day.
- **Its two most visible reads are its weakest objects.**
  - The direction verdict is a premium-sign classifier. It reverses on premium drift, and pre-reg #4 scored 3 right / 2 wrong.
  - The pin follows spot. Its settlement probability was inside its own band on 2 of 49 SENSEX readings, both after the closing print.
- **Where MERIDIAN is behind is presentation and coverage, not analytics:**
  - an explicit closing / stale / closed state;
  - the official close printed;
  - γ runs to 15:40;
  - a ~30 s – 1 min refresh against our 5-min run, with the board one run behind;
  - hover-to-explain;
  - substrates we lack: RV, aggressor tape, per-strike flows, wall history, five indices.
- **Where MERIDIAN is ahead:**
  - documented named non-states;
  - a page-level stale strip (when it fires);
  - gaps never drawn as zero;
  - a responsive layout;
  - and a decision record (S96-I) that this evaluation confirmed: **keep D-4 declined.**

---

## 2. Against the seven objectives

| # | objective | status at the end | where |
|---|---|---|---|
| 1 | Access the target through Chrome | **Done.** The operator's signed-in Chrome, read-only throughout; no broker, billing or Claude-connection settings touched. One payload read on Day 1; JS then blocked. | Day 1 §1 |
| 2 | Read every tab, pane and drill-down | **Mostly done.** All 7 workspaces and the 26-pane catalogue mapped; Settings and What's-new read; Flows, Density, IV and OI read live on Day 2. **Not obtained:** the replay scrubber (crashed the page, 14 Oct 11:57), pane customisation, History. | `00_inventory`, D2-9 |
| 3 | Understand how it works | **Done for gamma, pin, delta and walls; partial for IV and flows.** GEX unit measured exact (F1); flip = root of the net-GEX curve (F2); HHI = 21 strikes nearest spot on the ΔOI book (F3, corrected in `08`); pin = Γ ΔOI × distance decay × time amplifier (F4); settlement % on the argmax-Γ ΔOI strike (#16); direction = ΔOI × Δ classed by premium sign (F5, #1); walls = γ-weighted extremes (F7). Time-amplifier fit not done (needs the export). | `03`, `08` §1 |
| 4 | Compare calculations | **Done at the level of signs, levels and states; not done at the same-minute strike level** (owed SQL). One true same-minute pair (12 Oct 15:40 flip: NIFTY −23 pts, SENSEX −156). Flip pairs every round. Regime splits counted. Pins scored on two expiries. | F7, H5, D2-2, D3-5, D4-9 |
| 5 | Compare how each treats each layer | **Done** (§4 below). | Day reports §3 |
| 6 | Find what makes MERIDIAN better | **Done as a candidate list** (§7 below). | §7 |
| 7 | Presentation and rendering | **Done for ours at 1343 / 800 / 390 px; the target at 1343 only.** States compared: loading, stale, held, closed, n/a. | Day 4 §8 |

---

## 3. What the target is

| layer | definition (from its footers / payload) | label |
|---|---|---|
| GEX unit | γ · OI(shares) · S² · 1 % / 1e7 · √(τ / 5 d), τ in calendar hours to 15:40 on expiry day. Measured exact to 5 decimals. | F1 |
| Flip / zero-γ | Root of the net-GEX-vs-spot curve nearest spot (since 15 Sep). Served on 0DTE. | F2, #7 |
| Regime sign | Sign of net Γ on the standing book, per refresh. The header strip and the Strike-profile pane can disagree at the root. | #8 OPEN, #9 |
| Walls | γ-weighted: argmax call GEX / argmin put GEX. They follow spot, 300–500 pts per refresh on a trend. | F7, #6 |
| Pin | Pressure = Γ ΔOI × distance decay × time amplifier. States LOCKED / STABLE / SHIFTING, with conviction, margin and runner-up. The held pin can sit outside its own top 5. | F4, #14 |
| Settlement % | Probability of settling within ±50 (NIFTY) / ±100 (SENSEX) **of the argmax-Γ ΔOI strike, not the pin**. Held 91/91 SENSEX and 84/84 NIFTY. Not disclosed on the pane. | #16 |
| Concentration | HHI over the 21 strikes nearest spot, on the ΔOI book. Bands 0.10 / 0.25. | F3, `08` |
| Direction | "Initiated" = ΔOI × Δ, signed by a class read from ΔOI and the **premium move**, "not from trades". Plus a State and a Flow read. | F5, #1 |
| Aggressor | Trades signed against the bid/ask midpoint, Δ-weighted. A different object from the verdict. | #2 |
| Flows | Hedging = −net Γ, on a linear ladder. Per-strike ∂Δ/∂t and ∂Δ/∂σ bars. Total gamma by horizon is computed on classified ΔOI. | #10, #11 |
| IV | ATM IV, rolling straddle, RV (stale, disclosed), smile and term per expiry. | #20 |
| OI | Chain vs previous close / since open; a tick tape about every 30 s; a wall history series. | D2-9 |
| Cadence | Panes carry "HH:MM IST" clocks; tick tape about every 30 s; cumulative net gamma at 1 min; pin log one row per 15 min. γ runs to 15:40. | `00`, H6 |
| Shell | 7 workspaces, 26 swappable panes, 5 indices, replay bar, explicit LIVE / NO FEED / Stale / CLOSED states, hover-to-explain on labels. | `00`, D4 §8 |
| Data source | Runs against the subscriber's broker connection (Dhan on this trial). It monitors that token before the open (it phones if the connection drops). No order entry in any pane; its Claude connection is read-only. | `00` Settings |

**Defect tally** (`08` §2, post-close 16 Oct): BY DESIGN 13 · DISCLOSED 2 · presentation 5 · **DEFECT 6** · OPEN 2 · withdrawn 1.

The six DEFECTs:
- **#13** HHI 0.000 on short expiries;
- **#17** null pin printed as strike "0";
- **#19** SENSEX tapes stuck on "Loading", and a stale pane shown without a clock;
- **#25** the session log rewrites closed rows (values on Day 3; 108 rank-tag rewrites on Day 4);
- **#26** back-dated and post-close pin moves stamped 15:30, on both days scored;
- **#28** "held" has three meanings.

**Practical consequence:** the target's own history cannot reproduce what it showed live. **Do not use its session log as ground truth** for any back-test.

---

## 4. Layer by layer — target vs MERIDIAN

| layer | target | MERIDIAN | finding | better |
|---|---|---|---|---|
| GEX unit | √τ-normalised, per 1 % | γ·OI·S²/1e7, raw | Magnitudes are not comparable; sign and net/gross are. Ours rose ×2.6 overnight on the dte roll, theirs +9 %. | **Theirs** for cross-DTE comparability (H9, F1) |
| Flip | curve root, served on 0DTE | ENH-131 repriced root; **skipped on expiry day** | NIFTY ours lower **104/104**. SENSEX: ours higher 21/21 on Day 1, lower 42/42 on Day 2, lower 19/19 on Day 4. Twice our root sat between two same-sign strikes. | Open. The ENH-131 root construction needs a same-minute curve pull (H5, D2-2). |
| Regime | sign per refresh | sign per 5-min run, one run behind | Same-minute splits: Day 2 SENSEX 10; Day 3 SENSEX 8 / NIFTY 9; Day 4 SENSEX 4 / NIFTY 19. Almost all with spot between the two roots. **Both boards' sign is noise within ±25–60 pts of the root.** | Neither; both need an "at the flip" state (H8) |
| Walls | γ-weighted, follow spot | written-OI edges (ENH-120) | Two different objects with one name. Ours went degenerate (both walls on one strike) on 3 of 5 NIFTY runs on Day 2 and flickered on near-equal OI. | Different jobs. Ours is the edge read; theirs is a γ ceiling/floor (E-3). |
| Pin | spot-following pressure, held state, settlement % | γ-concentration share, no hysteresis, no state on the tile | Neither forecast the settle (§5.1). Theirs describes where price sits; ours flickers on near-ties. | Theirs on state and wording; neither on forecasting |
| Pin history | session log, rewrites closed rows | none on the board (ENH-133 holds history) | Their log is the counter-example: if we show one, write-once rows with the rank at the reading. | — |
| Direction | premium-sign D-4 verdict + aggressor tape | P7 flow-vs-book badge; D-4 declined (S96-I) | The verdict reversed 3 times on a 0.24 % range (D2-1). Their own tape disagreed with it for hours (H3; SENSEX Day 3 disagree 33 / agree 6). | **Ours.** Keep D-4 declined. Their aggressor tape is the interesting object. |
| Concentration | HHI, 21 strikes, ΔOI book | `conc_hhi`, every strike, standing book | Two differences (window and book), not one. Their HHI printed 0.000 (#13). | Different objects |
| IV | ATM IV, straddle, RV, smile/term | ATM IV tile, priced move | Straddles agree within ₹1–11. IV level differed (SENSEX 16.77 vs 15.1–15.3). We have no RV. | Theirs on coverage |
| Flows / OI depth | per-strike ∂Δ/∂t and ∂Δ/∂σ, hedge ladder, tick tape, wall history, vol ÷ OI | L7/L8 totals only; no wall-history view | Substrate gaps on our side (F6, D2-9) | **Theirs** |
| Close handling | holds 15:15–15:30, **prints the close by 15:31**, CLOSED at 15:30 (Day 3) / 15:40 (Day 4) | holds; **never prints the close**; "LIVE" on a held value for ~10 min; γ stops 15:20; no stale strip | Confirmed on expiry and non-expiry days (D2-4, D3-9, D4-7). Our SPOT was 346 pts off the SENSEX settle on 15 Oct. | **Theirs** |
| Feed stale state | NO FEED + per-pane "Stale · as of" | "LIVE" label drops silently; page strip only sometimes | D2-5 | **Theirs** |
| Freshness | ~30 s – 1 min | 5-min run; board one run behind (8–10 min stale on the 14 Oct drop) | D2-8 | **Theirs** |
| Coverage | 5 indices, 8 expiries, γ to 15:40 | 2 indices, 2 legs, γ to 15:20 | — | **Theirs** |
| Reliability | SENSEX tapes "Loading" ×6 on Day 4; replay crashed the page; renderer freezes on long-lived tabs | full board in ~3 s; tab freezes in background / 0×0 viewport | #19, D4 §8 | Ours on load; both freeze on aged tabs |

---

## 5. Forward numbers, scored

### 5.1 Pins against the settle (`06`, Day 3 §7.1)

| expiry | pairs | same | ours closer | theirs closer | within band | mean \|pin − settle\| |
|---|---|---|---|---|---|---|
| NIFTY 13 Oct (close 22,722, ±50) | 31 | 12 | 14 | 5 | 4 each, all from 15:15 | ours 141 · theirs 182 |
| SENSEX 15 Oct (settle 74,316, ±100) | 47 | 13 | 25 | 9 | theirs 2/49 (after the print) · ours 0/47 | ours 404 · theirs 564 |

**Neither board forecast either settle before 15:15.** Ours came out "closer" both times because our pin sat on the call-OI wall above spot on two up-trend days. That is direction luck, not skill. Their pin stepped up behind spot all day; LOCKED describes where price is sitting.

### 5.2 Settlement % — the target's one forward number

| expiry | readings | inside the band | stated % | note |
|---|---|---|---|---|
| NIFTY 13 Oct | ~38 | only the 15:15–15:30 reads | 21 → 99 % | 96 % printed on a frozen spot |
| SENSEX 15 Oct | 49 | **2** (15:32, 15:40: after the 15:30 print) | 8 → 66 %, mean 21.3 % | the band strike chased spot all day; Brier 0.048 (descriptive) |
| NIFTY 19 Oct | 49 logged on 16 Oct (final: 23,100 at 17 %, ±50) | **unscored — Day 5 not run** | 10 → 17 % | a Friday reading against a Monday settle would be weak evidence anyway |

### 5.3 Pre-reg #4 — the 09:20–09:45 verdict against the 09:45 → 15:15 direction

| date | NIFTY | SENSEX |
|---|---|---|
| 13 Oct | right (informal) | — |
| 14 Oct | not logged | not logged |
| 15 Oct | right (Bullish, +163) | right (Bullish, +637) |
| 16 Oct | **wrong** (Bearish 100 %, +153) | **wrong** (Bearish 100 %, +482) |

**3 right / 2 wrong. No inference at this n.** On every day the verdict flipped to restate the day's direction by about 10:00.

### 5.4 The author (@AshwinBadri2), 13–16 Oct (`04`, Day 2 §7, Day 3 §7.3)

| call | result |
|---|---|
| 13 Oct: "22,500 is the level to watch" | **Right** — it held as the floor |
| 13 Oct: AI read "hover near 22,500 into the close" (the target's LOCKED pin, restated) | **Wrong** — closed 222 above |
| 13 Oct: 99 % bullish | **Right on the day** |
| 13 Oct 14:06: "massive call explosion" | **Right, but after the move started** (13:50) |
| 14 Oct: SENSEX bearish, "72,500 breaks → ugly" | **Not triggered** |
| 14 Oct: SENSEX position profit zone 71,816–73,415 | **Outside** — settled 901 above |
| 15 Oct 01:20: "It'll fall tomorrow" (NIFTY) | **Wrong** — +1.66 % |
| 15 Oct ~09:45: flipped a bearish position to a call ratio on the target's bullish shift | consistent with the day (+2.1 %) |
| 16 Oct | no market call |

His P&L comes from premium sales whose range contained the close, not from the directional reads. The levels he quotes are the target's; his direction comes from the D-4 verdict.

---

## 6. Presentation (Day 4 §8)

| | target | MERIDIAN |
|---|---|---|
| Explaining a number | one hover per label + a long footer per pane | tile sub-line + click drawer (what / how / computed / caveat) + `/manual`; no hover |
| Stale | per-pane clock; NO FEED; nothing on a hidden tab | page strip with ages when it fires; **silent 15:15–15:40** |
| Held (closing session) | no cue; "LIVE FEED" | "LIVE hh:mm" for ~10 min, then plain "SPOT" |
| Closed | "● CLOSED" + review offer; date-specific wording | none; the held value stays |
| n/a | "n/a · reason" (but #13 / #17 break it) | named non-states ("carry unmeasurable", "unit definition pending") |
| Narrow widths | not tested | 800 px: 3 tiles a row, CLOCKS card lost, qualifiers truncate · 390 px: 2 a row, no overlap or horizontal scroll |

Neither board says "closing session, value held" between 15:15 and 15:30.

---

## 7. MERIDIAN — adopt / test / don't adopt (candidates only)

### 7.1 Adopt — small, evidence on three or more days, no statistics needed

| # | change | evidence |
|---|---|---|
| A1 | **Closing-session state on SPOT** ("closing session · held since 15:14"), then the **official close** at 15:30; drop "LIVE" on a held value | D2-4, D3-9, D4-7; our SPOT 346 off the SENSEX settle on 15 Oct |
| A2 | **Stale strip when the γ run is > 10 min old**, including 15:15–15:40; per-tile "stale · as of hh:mm" on feed loss | D2-5, D4-7 (20-min-old run, no strip) |
| A3 | **Extend the γ schedule to 15:30 / 15:40 every day** (no γ read for the closing minutes of any expiry today) | H6, D2 item 8, D4-7 |
| A4 | **Basis from the spot the SPOT tile shows** | D2-4, D4-7 |
| A5 | **An explicit CLOSED state and date-specific post-close wording** | D4 §8, #22 |
| A6 | **Pocket word from net Γ** (wording; still awaiting yes) | Day 1 item 4, D2-7, D3 §4.2, D4 §4.5 |
| A7 | **Hover-to-explain on tile labels**; keep qualifiers visible at narrow widths | D4 §8 |
| A8 | If a pin history is ever shown: **write-once rows, with the rank at the reading** | #25, #26 (the counter-example) |

### 7.2 Test — needs a measurement or a pre-registration first

| # | candidate | evidence | first step |
|---|---|---|---|
| T1 | **Three-state regime** (short / at the flip / long) when \|net\| / gross is under a threshold | H8, D3-6, D4-9 (splits mostly within ±60 of a root) | measure the threshold on ENH-133 history |
| T2 | **Pin hysteresis + a tie state + the state word on the tile** | H1, D3 §4.4, D4 §4.7 (leads 0.0–0.5) | replay on ENH-133 cycles; pre-register |
| T3 | **Carry a √τ-normalised GEX** beside the raw one, units labelled | F1, H9 | pure transform; label decision |
| T4 | **ENH-131 root construction** (root not bracketed by a strike-axis sign change) | H5, D2-2 | same-minute curve pull (owed SQL) |
| T5 | **Labelled "γ ceiling / floor"** slot for γ-weighted walls next to our OI walls; never rename ours | H7, F7, E-3 | build-only, display |
| T6 | **Wall hysteresis and a degenerate-corridor state** | D2-7 | measure on runs |
| T7 | **Front-future basis jumps** (40–68 pts in 3–20 min, also on non-expiring contracts) | D3-10, D4-8 | futures tick SQL (e) |
| T8 | **Faster cadence / no one-run board lag** | D2-8 | capacity — part of the retail build |
| T9 | **New substrates:** RV beside IV; an aggressor tape (trade side vs mid) as an *independent* direction object; per-strike ∂Δ/∂t and ∂Δ/∂σ bars; a wall-history view; vol ÷ OI | F6, D2-9, H3 | each is an ENH; the aggressor tape is the most interesting given H3 |
| T10 | **A settlement-probability number** | §5.2 | only with a pre-registered calibration; theirs scored 2/49, both after the print |

### 7.3 Don't adopt

| # | item | why |
|---|---|---|
| N1 | **The premium-sign D-4 direction verdict** | Reverses on premium drift (D2-1); disagrees with its own tape (H3, D3-7); pre-reg #4 3/2. **Keep S96-I.** |
| N2 | **Their pin as a forecast** | Spot-following by construction; neither expiry forecast (§5.1) |
| N3 | **Their session log / history as ground truth** | #25, #26 |
| N4 | **Their HHI as a replacement for ours** | Different window and different book (F3) |

---

## 8. MERIDIAN defects found during the evaluation (candidates, none actioned)

1. **No close print; "LIVE" on a held value; γ stops at 15:20; no stale strip 15:15–15:40** — every day (D4-7).
2. Front-future basis jumps (D3-10, D4-8).
3. The board runs one γ run behind (D2-8).
4. Pocket word versus net Γ (Days 1–4).
5. Pin flicker on near-ties; read text anchored on a different wall than the PIN tile (D3 §4, D4 §4).
6. Degenerate corridor and wall flicker on near-equal OI (D2-7).
7. "SPOT ≡ FLIP" printed with spot and flip up to 55 pts apart (D2-7).
8. Net long with spot below our own strike-axis zero (D3 §4.8).
9. CLOCKS card intermittently absent, and absent at 800 px (D4 §4).
10. Phantom overnight change on SPOT (D3 §4.7).
11. Opening spot 40 pts off the target at 09:16–09:17 (D4, open).
12. `/help` → nginx 403 (D4).
13. Client-side slowdown and 0×0 viewport on aged tabs (Day 1, D3, D4).

---

## 9. Still owed, and what survives the trial

**Still possible** — these use only our data or public sources:
- the `07` Q1–Q5b SQL, Day-3 (a)–(d) and Day-4 (e)–(g), including the NIFTY OI gap from F7 (ratios 0.67–0.84 on 12 Oct);
- the official closes for 16 Oct and 19 Oct;
- **the IndexedDB `hwcap` store may still be in the operator's Chrome** for the target's origin, even after the subscription ends. It holds the 13 Oct pre-open payloads only (the hook stopped at the first reload). Worth one JS call if the origin still loads.

**Lost with the trial:**
- the NIFTY 19 Oct expiry routine and its settlement-% calibration;
- a target narrow-width test;
- replay;
- re-checks of #13, #17 and #8;
- the time-amplifier fit.

**Business-model note** (discussed 17 Oct; context for the retail decision, not an objective of this evaluation):
- The target sells analytics on top of each subscriber's own broker session, rather than redistributing licensed exchange data.
- The operator chose this route ("A") for a MERIDIAN retail product.
- Two open items before any build:
  - whether a shared computation served to every subscriber counts as each user's own view under broker API terms (Kite Connect sanctions multi-user apps; Dhan's terms are not yet read);
  - SEBI Research Analyst rules, which would keep MERIDIAN's signals out of any retail product (the board only).
