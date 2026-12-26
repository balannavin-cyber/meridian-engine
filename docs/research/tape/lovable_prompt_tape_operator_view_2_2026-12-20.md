<!-- pk: lane=ofl; git=meridian-engine:docs/research/tape/lovable_prompt_tape_operator_view_2_2026-12-20.md -->
# Lovable prompt 2: `/tape` operator view: reserved index-days (fail-closed) and end-of-day futures wording, Sun 2026-12-20

Follows `lovable_prompt_tape_operator_view_2026-12-20.md` (Lovable commit `469365a`, staged as `index-CNqrcu4K.js`). Sources:
- reserved-days constant: engine hub relay 10:05 IST, the same list as `replay_situations.FREE_SINCE` plus SENSEX 18 Dec;
- ruling: `claude/engine_view_rulings_foi_ofl_2026-12-20.md` item 4;
- day-view columns: `claude/futoi/futoi_to_ofl_futures_block_2026-12-20.md` §2.

**Never click Publish.**

---

## PROMPT (paste everything below this line)

Two changes to the `/tape` operator view. Keep every constraint from the previous prompt:
- `tapeLabels.ts`, its vectors and `tapePin.ts` stay byte-identical;
- the data client stays `tapeClient.ts`, GET only;
- no `anon`, `supabase.co`, `localStorage` or `sessionStorage`;
- the notices "Display only, not evidence." and "Positioning, not a forecast." stay.

### 1. Reserved index-days: fail-closed (binding rule)

Add `src/lib/reservedDays.ts` with **one** exported constant and one pure function. The constant exists so that adding a confirmed free day is a one-line change:

```ts
export const RESERVED_WINDOW = { from: "2026-11-27", to: "2027-01-29" }; // inclusive, IST trading_day
export const FREE_DAYS: Record<"NIFTY" | "SENSEX", string[]> = {
  NIFTY:  ["2026-12-02", "2026-12-03", "2026-12-09", "2026-12-10", "2026-12-16"],
  SENSEX: ["2026-11-27", "2026-11-30", "2026-12-04", "2026-12-07", "2026-12-11", "2026-12-14", "2026-12-18"],
};
export function isHeld(symbol: "NIFTY" | "SENSEX", day: string): boolean
// true when RESERVED_WINDOW.from <= day <= RESERVED_WINDOW.to AND day is not in FREE_DAYS[symbol]; otherwise false.
```

**Apply it to every block, per index and per day:**
- tape wall cards;
- the label strips;
- the side-by-side row;
- the futures minute block;
- the end-of-day futures block;
- any futures history or day-class strip;
- everything inside Details: the PIN card, the flow-by-strike and full-day views, and replay.

**How to apply it:**
- **Check `isHeld(symbol, day)` before fetching.** If it is true, do **not** request any data for that index and day.
- In place of each block, render the named gap **"held for the expiry study"**, neutral and hatched like NO_READ, with no figure, strike, label or time other than the date.
- For the futures minute block, the day is the minute view's `trading_day`. Read it from the view's newest row before requesting any other column. Better: request only `trading_day` first, then the full row only if it is not held.
- For the end-of-day futures block and any futures history strip, the day is each row's `trade_date`. Draw each held session as the named gap. Never show its F, ΔF, price or class.
- This applies to **today** too. If today is not on the free list inside the window, the index shows "held for the expiry study" live.
- Outside the window (before 27 Nov 2026, after 29 Jan 2027) every day shows normally.

Add `src/lib/reservedDays.vectors.json` and log `RESERVED DAYS <passed> of <total>`. Vectors:
1. NIFTY 2026-12-02 → false (free);
2. NIFTY 2026-12-11 → true;
3. SENSEX 2026-12-11 → false;
4. SENSEX 2026-12-18 → false;
5. NIFTY 2026-12-18 → true;
6. SENSEX 2026-12-21 → true (not yet confirmed);
7. NIFTY 2026-11-26 → false (before the window);
8. SENSEX 2027-01-29 → true (last day of the window, not free);
9. NIFTY 2027-02-01 → false (after the window);
10. SENSEX 2026-11-27 → false.

### 2. End-of-day futures block (`v_futoi_board_day`): name the columns

Replace the generic column list with these fields, by name and with units:

| Column | Show as |
|---|---|
| `trade_date` | "official session DD Mon" |
| `f_contracts` | F (total positions), contracts |
| `f1_contracts` | F1 (near month), contracts |
| `near_expiry` | near contract expiry, date |
| `near_close`, `near_prev_close` | near-month official close and the same contract's previous close, index points |
| `prev_date` | previous session, date |
| `day_state` | `ok` → show `d_f`; `no_previous` → "no previous day"; `expiry_settled` → "after expiry; not comparable" |
| `d_f`, `d_f_pct` | ΔF from the previous session, contracts and % (only when `day_state = ok`; NULL → "–") |
| `d_p` | near price change, index points |
| `day_class` | same wording as the minute classes (`long_buildup` "Long build-up (price ↑, OI ↑)", `short_covering` "Short covering (price ↑, OI ↓)", `short_buildup` "Short build-up (price ↓, OI ↑)", `long_unwinding` "Long unwinding (price ↓, OI ↓)", `flat` "Flat"); NULL → the `day_state` text |
| `in_roll_week`, `roll_share` | roll share as % only when `in_roll_week`; otherwise "not roll week" |
| `n_contracts` | contracts listed |

- No NIFTY hold applies to this block. These are official, reconciled figures. The reserved-day rule above still applies.
- Colour carries sign only: blue = OI added, orange = OI removed.
- Extend `futoiStates.vectors.json` with the three `day_state` values and keep the log line `FUTOI STATES <passed> of <total>`.

### Acceptance (preview console)

- the existing 17 label vectors pass;
- `FUTOI STATES` all pass;
- `NEWEST RUN 3 of 3`;
- `RESERVED DAYS 10 of 10`;
- with day = 2026-12-11: NIFTY shows "held for the expiry study" in every block and sends **no** request for NIFTY for that day (check the network log), while SENSEX loads.
