# Parity target — live terminal inventory (map pass, 2026-10-13 07:40–08:00 IST, pre-open)

The product is not named in MERIDIAN artefacts. Everything here was observed in the operator's signed-in session
(7-day trial, broker = Dhan). Values shown pre-open are the **last session (12 Oct, as of 15:40 IST)**, stamped on
every panel: "Last session · 12 Oct · as of 15:40 IST · the next session starts at 09:15 IST".

## Shell
- Top bar: logo · WORKSPACE picker (named workspaces) · pop-out · View · undo/redo · History · ⌘K command palette ·
  "Saved to your account" · Theme · Fit to screen · index picker · Settings · Sign out.
- **Header strip** (always on): per-index spot + % vs previous close (NIFTY, BANKNIFTY, …), **NET Γ front expiry ·
  Cr** for NIFTY / BANKNIFTY / SENSEX with each one's front expiry date, market state chip (**CLOSED** / LIVE).
- **Replay bar** (bottom): "Replay 12 Oct — Scrub or play the session; every pane moves with it."
- **Workspace tabs** (bottom, Alt+1…7, renamable, ctrl-click = new, "+" adds, "Manage workspaces"):
  Terminal · Flows · Density · Pin · Delta · IV · OI. Each tab = rows of panes; each row has a layout
  ("Single", "Two columns", "All seven"), "Even sizes", row add/remove. **Every pane is user-swappable** from a
  26-item catalogue and carries its own index picker (NIFTY, BANKNIFTY, SENSEX, FINNIFTY, MIDCPNIFTY).
- Indices: NIFTY, BANKNIFTY, SENSEX, FINNIFTY, MIDCPNIFTY. Expiries: NIFTY shows 8 (13 Oct … 30 Mar);
  **GEX is served for the front expiry only** ("GEX is not served for 19 Oct, 27 Oct … yet").

## Pane catalogue (26)
| group | panes |
|---|---|
| Gamma & delta | Strike profile · Net delta · session · Price × gamma · Unusual volume · Price × delta · Cumulative net gamma · Day-wise net gamma |
| OI | Option chain · Tick tape · Walls, series |
| Density | Share by strike · HHI · session · HHI · 30 sessions · HHI · by expiry |
| Delta | Positioning · By strike · Aggressor |
| Flows | By strike · Net by greek · Hedge ladder |
| Volatility | IV · ATM IV, straddle & RV · IV · smile, term & ledger |
| Strike × expiry | Strike × expiry grid |
| Pin | Pressure · Session log |

## Default workspaces (what each shows, pre-open read of 12 Oct)
- **Terminal** (7 panes): A Price × gamma (Profile/Session; Peak, Trough, 0-cross, Fill; "Net GEX, Cr per 1% move,
  if spot stood at each price · front expiry · now"; strike-node bars below) · B Strike profile (Chart/Table; GEX;
  Net / Call/Put; All 8 expiries; NET GEX +10.4K Cr, FLIP 22,297, C WALL 22,500, P WALL 22,300; ±2/5/10 %/All) ·
  C Net delta · session (Call Δ / Put Δ; Off open / Absolute; NET Δ −44.93K Cr; Δ change per 15 min) ·
  D Price × delta (Walls, Zero Δ; Rail/Heat; 1h/2h/Day; ZERO Δ 20,600 "off scale") · E Unusual volume (Vol ÷ OI
  rank; per-strike Positioning word e.g. "Short cover") · F Cumulative net gamma (since first tick, 1-min) ·
  G Day-wise net gamma (at each session's close, front expiry; 12 Oct +10.92K Cr).
- **Flows**: by strike (Positioning / Charm / Vanna / Hedging; NET CHARM −58.21K Cr "Cr of delta per calendar
  day", GAMMA DECAY −13.05K Cr "Cr of gamma per 1% move per day", 45 strikes around spot) · net by greek
  (all 5 indices × Positioning (shares vs prev close) / Charm / Vanna (Cr Δ per +1 IV pt) / Hedging (Cr per 1%);
  "total gamma by horizon": now / +6h / +12h / +24h / expiry) · hedge ladder (±0.5/1/2 % → index level, contracts,
  notional Cr; CALL ΔOI / PUT ΔOI shares vs prev close). Stated: "under a day to expiry … charm is the change to
  the expiry payoff over the time left, not a day"; "n/a is no reading, never zero".
- **Density**: share of |γ| by strike (% and cum %) · HHI session (1-min, DISPERSED/COMPRESSED bands at 0.10/0.25)
  · HHI 30 sessions (bars at each close; expiry sessions in a second colour) · HHI by expiry (HHI, share of |γ|,
  strikes = 72 per expiry — the **fixed strike window**).
- **Pin**: Pressure (Pin path/Spot; top-5 coloured; PIN 22,350 −13 pts, STATE STABLE held 6m, CONVICTION 72/100
  band 60–80, RUNNER-UP 22,400 margin 41 %, **SETTLEMENT 21 % within ±50 pts at expiry**; per-strike pressure % of
  #1, # · P, Γ ΔOI, Net Γ OI, **Held** duration; session path with LOCKED/STABLE/SHIFTING segments; footer
  Γ at pin +3.41K Cr ΔOI·day, **By tomorrow +363 %** change in Γ at the pin, Distance 0.07σ, σ to expiry ±190 pts,
  **Time boost 3.7× (1D to expiry)**. Pressure = "Γ × distance decay around spot × time amplifier") · Session log.
- **Delta**: Positioning (Since open / vs prev close; "Bearish · 99 % of initiated delta since the open leans
  bearish · Biggest move: put short cover −51,952 Cr"; "A read of OI and premium changes, not advice") · By strike
  (state as bought / flow C|P / initiated C|P) · **Aggressor** (balance = (buy − sell)/(buy + sell) per interval and
  since first tick, from the resting order book).
- **IV**: ATM IV, straddle & RV (ATM IV 16.27 %, −1.82 vol pts since 09:15; RV 10/20/30/60D close-to-close;
  IV − RV +5.43 vol pts; rolling ATM straddle ₹151.3 with ATM rolls marked, "90 rolls") · smile, term & ledger
  (Smile / All smiles / Term / By expiry / Ledger; Chart/Table; OTM leg by strike).
- **OI**: option chain (13-column ladder, calls left, puts right; ±5/10/20/40/All; Essential / Positioning / Value /
  Greeks / Quote / Customise; **vs prev close / since open**; OI and ΔOI in **shares**; IV per strike; FLIP marked in
  the ladder) · tick tape (one row per ~30 s: spot, call ΔOI, put ΔOI since 09:15, net put−call, PCR OI, PCR ΔOI;
  header PCR OI 0.58, PCR ΔOI −0.45, MAX PAIN 22,400, FLIP 22,297 +66 pts, WALLS 22,500 / 22,300) · walls series
  (lower on page).

## Settings (read only; nothing changed)
Profile · Broker · Claude connection (MCP at the vendor's API, read-only, "cannot place an order, change a setting")
· Your subscription · What's new · Sign out. The phone number field is described as "the number we would call if
your broker connection drops before the open" — they monitor the subscriber's broker token pre-open.

## What's new (17 entries, 25 Aug → 23 Sep) — the ones that bear on MERIDIAN
- **15 Sep — the flip is now "the spot at which the book's net gamma is zero"** (same calculation as the regime
  sign). "The previous flip, a running total across strikes, is retired." Regime word reworded to "leans against
  moves / leans with moves". Older sessions are **left out** of the session/daily charts rather than mixed.
  → Their L3 now matches **ENH-131's repriced construction**; the S84 D3 deviation on L3 no longer stands as written.
- **29 Aug — regime and flip read the standing book**, not the day's ΔOI; old rows marked * and not comparable.
- **23 Sep — concentration covers a fixed number of strikes** (R2.4's HHI 2.09× gap: window denominator, confirmed).
- 23 Sep — per-strike ΔOI under 5,000 shown at a usable scale; volume kept after 15:40; Gamma tab LIVE/CLOSED/STALE.
- 21 Sep — a missing baseline shows as missing, not zero.
- 25 Aug — IV tab live; "the expiry clock behind every IV reading was corrected".

## Data calls (one per pane family; the app polls them)
me · me/workspace · settings/status · live/vix · live/<SYM> · cockpit/<SYM> (?peek=1 for indices not in focus) ·
gex_daily_history · gex_by_expiry · gex_by_strike_expiry · density_intraday (+ /dates?days=30) · gamma_density ·
density_term_structure · pin_history · iv_surface. Schema of `cockpit`: `01_cockpit_schema.md`.
