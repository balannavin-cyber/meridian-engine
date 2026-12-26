<!-- pk: lane=ofl; git=meridian-engine:docs/research/tape/lovable_prompt_tape_operator_view_2026-12-20.md -->
# Lovable prompt: `/tape` operator view (tape at the walls + futures OI + side-by-side), Sun 2026-12-20

For the operator to paste into Lovable (project `meridian-connect`). **Never click Publish.** The page goes Lovable → GitHub `main` → box staging build → guard → promote. Scope: `claude/engine_operator_view_today_2026-12-20.md` §1. Futures columns and states: `claude/futoi/futoi_to_ofl_futures_block_2026-12-20.md`. Current page: `meridian-connect` `8062101` (`src/pages/Tape.tsx`, `src/pages/TapeFlowBook.tsx`, `src/lib/tapeLabels.ts`, `src/lib/tapePin.ts`, `src/lib/tapeClient.ts`).

---

## PROMPT (paste everything below this line)

Rework the existing `/tape` page into a one-screen operator view of both indices. It must be readable in under five seconds. Keep the route, the data client and the rules exactly as they are, except where this prompt says otherwise.

### Hard constraints (do not break)

1. **Data access:** use only the existing client in `src/lib/tapeClient.ts` (`createClient(window.location.origin + "/tape", "proxy")`). GET only. No new key, no new client, no `supabase.co` URL, no `anon` key, no `localStorage`/`sessionStorage`, no third-party scripts, no analytics.
2. **Do not change** `src/lib/tapeLabels.ts`, its vectors file `tapeLabels.vectors.json`, or `src/lib/tapePin.ts`. They must stay byte-identical. The existing console line for the label vectors must still report all vectors passing.
3. **Read-only.** The page writes nothing anywhere.
4. Fixed notices, always visible: **"Display only, not evidence."** at the top of the page, and **"Positioning, not a forecast."** beside every Futures block.
5. **No score-keeping:** never count, tally or show percentages of how often a label, wall or futures class turned out right, anywhere, including hover text.
6. **Gaps are gaps:** NULL, missing or NO_READ is drawn as a break or a named absence, never as 0 and never as QUIET.
7. **Colour:** tape labels use neutral, distinct tones (never red/green), NO_READ hatched. Futures use colour for sign only: cool blue = open interest added, warm orange = open interest removed; signs written out (+/−); never green/red.
8. **Units on every figure** (contracts, %, index points, lots/contracts as the existing cards show). **Time is IST, 24-hour.**
9. Keep the existing replay of a past day and the existing PIN card, but move both into a collapsed "Details" section (below).

### Layout (top to bottom)

**A. Header:** day selector (default today, IST), a freshness badge per index, the notice "Display only, not evidence."

**B. Side-by-side row: one row per index (NIFTY, SENSEX), for the current mark.** Columns:
- mark time (IST, HH:MM);
- call-wall label and put-wall label (chips, with cycles held, e.g. "THINNING · 4 cycles");
- futures 30-minute class from `v_futoi_board_minute.class_30`, or its named state (see E);
- spot change since the open, in index points (see E, derived).

**C. Tape at the walls: two columns, NIFTY and SENSEX, each with a CALL wall card and a PUT wall card.** Per card:
- label now (chip) and **cycles held** = the number of consecutive 5-minute marks, ending at the current mark, with the same label for that wall;
- wall strike, and **"moved from K"** when the wall strike at the current mark differs from the previous mark's (otherwise "unchanged");
- aggressive buy, aggressive sell, balance, open interest and its build: the same figures and units the existing wall cards show today;
- under each index: the **day's label strip** per wall (the existing strip), NO_READ hatched with its reason on hover.

**D. Futures: two columns, NIFTY and SENSEX**, each with the fixed label "Positioning, not a forecast." (detail in E).

**E. Details (collapsed by default):** the existing PIN card, the existing flow-by-strike or full-day views, and replay. These may load the day's full rows, but **only when opened**.

### Data, per index (symbol = NIFTY, SENSEX)

**Tape source for a selected day:** read the live tables `tape_live_wall`, `tape_live_label`, `tape_live_cycle`, `tape_live_events` filtered by `symbol` and `trading_day`. If `tape_live_wall` has rows for that day, use the live tables. Only if it has none, fall back to the existing final-table replay path (`tape_chain_runs` etc.). Today and every day since 30 Nov have live rows. The final tables are loaded only for some November days.

**Newest-run rule (binding; applies to `tape_live_cycle`, `tape_live_events`, `tape_live_wall`; NOT to `tape_live_label`):** per (trading_day, symbol), find the row with the greatest `as_of`. Keep only rows whose `live_run_id` equals that row's `live_run_id`, and drop the others. Labels are exempt (insert-only, first label wins).

**Load quickly (the old page took 10–15 s on a full day):**
- Fire the requests for both indices in parallel (`Promise.all`), not one after another.
- For blocks B, C, D, do **not** fetch the day's full `tape_live_cycle`:
  1. `tape_live_wall` for the day, columns needed only, ordered by `ts_ist`. It is small, about 75 rows per symbol.
  2. `tape_live_label` for the day. It is small, about 150 rows per symbol.
  3. From (1), take the current mark (greatest `ts_ist`, after the newest-run rule) and its call and put wall strikes.
  4. Fetch `tape_live_cycle` **only for that `ts_ist` and those two strikes** (`eq ts_ist`, `in strike`). Take the cycle row whose `live_run_id` is the newest run's, per the rule above. Use it for the wall-card figures, computed exactly as the existing cards compute them. If the existing cards need the previous mark for "build", also fetch that one mark.
- Full-day `tape_live_cycle` / `tape_live_events` only inside Details, when opened.
- Log one console line after the first full render: `TAPE LOAD ms=<n> rows=<n>`.

**Freshness, per index:** show **LIVE** only when the selected day is today and the newest wall mark (`ts_ist`) is no more than 7 minutes old. Otherwise show "No new cycle since HH:MM". Do not use `as_of` for freshness: it is the grid time, not a clock.

**Polling:** only when the selected day is today. Refresh the tape every 30 s and futures every 60 s. Never poll a past day.

### Futures (views `v_futoi_board_minute`, `v_futoi_board_day`, read through the same client)

- `v_futoi_board_minute` returns **only the latest session** (one row per symbol per minute). Use it only when the selected day equals its `trading_day`. For the "now" row, take per symbol the row with the greatest `ts`.
  - If that row has `post_close = true`, label it **"post-close read 15:55"**, never "close". Its 15/30/60 values are NULL by design.
- For any other selected day, show the `v_futoi_board_day` row for that `trade_date` with the caption "official end-of-day figures; the minute view is available for the latest session only". If there is no row, show "no official figure".
- If a request returns a permission or "not found" error, show **"futures not readable yet (access pending)"** in place of the block. Do not hide it and do not retry in a loop.

**Futures block (minute view), per symbol:**
- **F (total positions)** `f_contracts` and **F1 (near month)** `f1_contracts`, in contracts.
- **ΔF since the open:** `d_f_open` in contracts and `d_f_open_pct` in %.
- **ΔF since the previous official close:** `d_f_prev_official` in contracts, and in % as `100 × d_f_prev_official ÷ f_prev_official` (NULL in → "–"), with `prev_official_date`. Show by `prev_official_state`:
  - `ok` → the figures;
  - `held_nifty_near_drift` → **"held"**;
  - `expiry_settled` → "previous day was an expiry; not comparable";
  - `official_missing` → "no official figure".
- **Classes 15 / 30 / 60 min:** `class_15`, `class_30`, `class_60` shown as text:
  - `long_buildup` "Long build-up (price ↑, OI ↑)";
  - `short_covering` "Short covering (price ↑, OI ↓)";
  - `short_buildup` "Short build-up (price ↓, OI ↑)";
  - `long_unwinding` "Long unwinding (price ↓, OI ↓)";
  - `flat` "Flat".
  - When a class is NULL show `class_state`: `held_nifty_near_drift` → **"held"** plus `held_reason`; `gap` → "gap"; `near_closed` → "near contract closed (expiry day)"; `post_close` → "post-close read". Never invent "strong".
- **Price change:** `d_p_open`, `d_p_15`, `d_p_30`, `d_p_60`, in index points.
- **Basis:** `basis` in index points by `basis_state`:
  - `ok` → value;
  - `cash_auction` → value with flag "cash closing auction (15:31–15:45)";
  - `no_spot` → "no spot";
  - `near_closed` → "near contract closed";
  - `post_close` → "post-close".
- **Roll share:** only when `in_roll_week` is true, `roll_share` shown as % (×100, 1 dp); otherwise "not roll week".
- **Source tag:** `src`:
  - `live` → nothing extra;
  - `mixed_fyers` → tag "Fyers fill (operator only)";
  - `gap` → "gap" and draw F and every ΔF as a gap.
  - If `includes_closed_contract` is true, note "an expiring contract is carried at its 15:30 value".
- **NIFTY rule (binding):** every NIFTY row has `direction_held = true`. For NIFTY, show the classes and the previous-close change as **"held"** with `held_reason`. If you show NIFTY's raw `d_f_15/30/60`, mark them **"held — provisional"**, never as a class.

**Spot change since the open (side-by-side row):** `spot` of the "now" row minus `spot` of that session's first minute row with a non-NULL `spot`, in index points. If either is NULL, or the day is not the minute view's session, show "no spot".

### Acceptance (visible in the preview console)

- The existing label-vector line still passes all vectors.
- Add `src/lib/futoiStates.ts` (pure functions mapping each named state to its display text) and `futoiStates.vectors.json`, with at least one vector per value listed above, including `held_nifty_near_drift` for NIFTY, `gap`, `post_close`, `mixed_fyers`, `not roll week`, and NULL → "–". Log `FUTOI STATES <passed> of <total>`.
- Add `src/lib/newestRun.ts` (pure function implementing the newest-run rule) and three vectors:
  1. a single run;
  2. a bump where an old-run event must be dropped;
  3. labels untouched.
  Log `NEWEST RUN <passed> of <total>`.
- `grep` over the new and changed files finds no `anon`, `supabase.co`, `localStorage`, `sessionStorage`.
