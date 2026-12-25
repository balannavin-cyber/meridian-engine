<!-- pk: lane=futoi; git=meridian-engine:docs/research/futoi/futoi_to_ofl_futures_block_2026-12-20.md -->
# FOI → OFL: the Futures block of `/tape` — columns, units, named states, access (Sun 2026-12-20)

**Asked by:** `claude/engine_operator_view_today_2026-12-20.md` §3 item 2. **Source of truth for the SQL:** `claude/futoi/futoi_board_view_FINAL_2026-12-09.md` §4 (applied 10 Dec ~06:45 IST, R1–R8 pass; record `claude/futoi/futoi_h2_apply_and_e4_first_auto_record_2026-12-10.md` §3).

## 0. Names, scope, access (read first)

- **The views are `public.v_futoi_board_minute` and `public.v_futoi_board_day`.** There is no `v_futoi_board_intraday`; the hub's note means `v_futoi_board_minute`.
- **`v_futoi_board_minute` is latest-session only** (ADR-021): it always shows `max(trading_day)` in `futures_oi_1m`, and only minutes whose :30 read is due (`ts <= now() − 35 s`). On a weekend or before 09:15 it shows the previous session. **It cannot replay a past day.** A page check on a past day can use `v_futoi_board_day` (25 sessions), but the minute block can only be checked against the latest session.
- **`v_futoi_board_day`** = official NSE/BSE end-of-day OI (`futures_oi_eod`), last 25 sessions per symbol.
- **Access today:** only `postgres` and `service_role` (the Supabase default) can read either view. `tape_ro`, `marketview_ro`, `anon` and `authenticated` cannot (R1, 10 Dec). The `/tape` page reads as `tape_ro`, so **it cannot read them until the grant in §5 is applied.**
- **Definer rights** (`security_invoker = false`): `tape_ro` needs SELECT on the two views only, never on the base tables.
- **Fyers-filled minutes are operator-only** (R3-K). `/tape` is an operator-gated path, so this is satisfied; the page must still label them.

## 1. `v_futoi_board_minute` — one row per symbol per grid minute of the latest session

Grid: every minute 09:15–15:45 IST, then one post-close point 15:55 (392 points per symbol on a full day; fewer earlier in the day).

| Column | Type / unit | Meaning |
|---|---|---|
| `trading_day` | date (IST) | the session shown |
| `symbol` | text: `NIFTY` / `SENSEX` | |
| `ts` | timestamptz (true UTC) | the grid minute; order by this |
| `t_ist` | text `HH:MM` (IST) | display time |
| `post_close` | boolean | true only for the 15:55 point |
| `n_contracts` | integer, contracts listed | near + next + far = 3 normally |
| `n_present` | integer | contracts with a value this minute |
| `src` | text, named state | see §3 |
| `includes_closed_contract` | boolean | an expiring contract is carried at its 15:30 value |
| `f_contracts` | numeric, **contracts** (OI ÷ lot size, summed) | F = total positions; NULL if any contract is missing |
| `f1_contracts` | numeric, **contracts** | F1 = near month |
| `near_expiry` | date | the near contract's expiry |
| `near_px` | numeric, **index points** | near-month futures last traded price |
| `near_closed` | boolean | near contract closed (its own expiry day, after 15:30) |
| `d_f_open` | numeric, **contracts** | F now − F at the first grid minute |
| `d_f_open_pct` | numeric, **%** (3 dp) | the same in % of F at the open |
| `d_f_15`, `d_f_30`, `d_f_60` | numeric, **contracts** | F change over 15 / 30 / 60 minutes; NULL at 15:55 |
| `d_p_open` | numeric, **index points** | near price now − at the open |
| `d_p_15`, `d_p_30`, `d_p_60` | numeric, **index points** | near price change over 15 / 30 / 60 minutes; NULL at 15:55 |
| `class_15`, `class_30`, `class_60` | text, named state | the four-way reading; see §3 |
| `class_state` | text, named state | why a class is or is not shown; see §3 |
| `direction_held` | boolean | true for every NIFTY row |
| `held_reason` | text | the sentence to show when held (NIFTY) |
| `prev_official_date` | date | previous official session |
| `f_prev_official` | numeric, **contracts** | official F at the previous close |
| `d_f_prev_official` | numeric, **contracts** | F now − official previous F; NULL unless `prev_official_state = ok` |
| `prev_official_state` | text, named state | see §3 |
| `in_roll_week` | boolean | near contract expires within 7 days |
| `roll_share` | numeric, **fraction 0–1** (4 dp) | next ÷ (near + next); show as %, only when `in_roll_week` |
| `spot` | numeric, **index points** | latest spot captured within 5 minutes before the read; NULL if none |
| `basis` | numeric, **index points** | near price − spot; NULL unless `basis_state` is `ok` or `cash_auction` |
| `basis_state` | text, named state | see §3 |

**Derived on the page (no column exists; NULL in → NULL out):**
- ΔF since previous official close in %: `100 × d_f_prev_official ÷ f_prev_official`.
- Spot change since the open (for the side-by-side row): `spot` of the row shown − `spot` of the session's first row with a non-NULL `spot`, in index points. If either is NULL, show "no spot".

**Which row is "now":** per symbol, the row with the greatest `ts`. After 15:45 that is the 15:55 `post_close` row: label it **"post-close read 15:55"**, never "close"; its 15/30/60 changes and classes are NULL by design.

## 2. `v_futoi_board_day` — one row per symbol per official session, last 25

| Column | Type / unit | Meaning |
|---|---|---|
| `trade_date` | date | official session |
| `symbol` | text | |
| `n_contracts` | integer | |
| `near_expiry` | date | |
| `f_contracts`, `f1_contracts` | numeric, **contracts** | official F and F1 |
| `near_close`, `near_prev_close` | numeric, **index points** | the near contract's official close, and the same contract's previous close |
| `prev_date` | date | previous session in the view |
| `day_state` | text, named state | `ok` / `no_previous` / `expiry_settled` |
| `d_f` | numeric, **contracts** | F change from the previous session; NULL unless `day_state = ok` |
| `d_f_pct` | numeric, **%** | the same in % |
| `d_p` | numeric, **index points** | near close − same contract's previous close |
| `day_class` | text, named state | same values as `class_*`; NULL when `day_state` is not `ok` |
| `in_roll_week` | boolean | |
| `roll_share` | numeric, fraction 0–1 | |

Use: "since previous official close" context and the day-class history strip. **No NIFTY hold applies here** (official figures are reconciled).

## 3. Named states (every value the views can emit; render each by name, never blank)

| Column | Values | Show as |
|---|---|---|
| `src` | `live` | normal |
| | `mixed_fyers` | value + tag "Fyers fill (operator only)" |
| | `gap` | "gap"; F and every ΔF are NULL — draw a gap, never 0 |
| `class_15/30/60`, `day_class` | `long_buildup` | "Long build-up" (price ↑, OI ↑) |
| | `short_covering` | "Short covering" (price ↑, OI ↓) |
| | `short_buildup` | "Short build-up" (price ↓, OI ↑) |
| | `long_unwinding` | "Long unwinding" (price ↓, OI ↓) |
| | `flat` | "Flat" (an exact zero only; thresholds not measured) |
| | NULL | show `class_state` instead |
| `class_state` | `ok` | the class |
| | `held_nifty_near_drift` | **"held"** + `held_reason` (all NIFTY rows) |
| | `gap` | "gap" |
| | `near_closed` | "near contract closed (expiry day)" |
| | `post_close` | "post-close read" |
| `prev_official_state` | `ok` | `d_f_prev_official` |
| | `held_nifty_near_drift` | **"held"** (NIFTY) |
| | `expiry_settled` | "previous day was an expiry; not comparable" |
| | `official_missing` | "no official figure" |
| `basis_state` | `ok` | `basis` |
| | `cash_auction` | `basis` with flag "cash closing auction (15:31–15:45)" |
| | `no_spot` | "no spot" |
| | `near_closed` | "near contract closed" |
| | `post_close` | "post-close" |
| `day_state` | `ok` / `no_previous` / `expiry_settled` | `d_f`, "no previous day", "after expiry; not comparable" |

`strong` is never emitted (thresholds not measured). The page must not invent it.

## 4. Display rules that bind (designer brief v3 §7; engine order §1)

1. **NIFTY near-month intraday direction is held** (close-check record v2): for NIFTY, the classes and ΔF against the previous official close are "held". The raw `d_f_*` columns are present for NIFTY; if shown at all, mark them "held — provisional", never as a class.
2. **Gaps are gaps:** NULL F or ΔF is drawn as a break or "gap", never as 0.
3. **Colour carries sign only:** cool (blue) = OI added, warm (orange) = OI removed. Not green/red, not good/bad. Signs written out (+/−). Size by length, not colour strength.
4. **Units on every figure:** contracts, %, index points; times IST.
5. **Fixed label beside the block:** "Positioning, not a forecast."
6. **Roll share** only when `in_roll_week` is true; otherwise "not roll week". (NIFTY DEC expires 29 Dec: roll week from 22 Dec. SENSEX DEC expires 31 Dec: roll week from 24 Dec.)
7. **Side-by-side row** (per index, current mark): wall label (tape) · `class_30` or its named state · spot change since the open (§1, derived), in index points.

## 5. Access: the one statement (FOI authors, engine reviews, operator applies)

**Assumption to confirm (OFL):** the `/tape` page reads through `/tape/rest/v1/` with the `tape_ro` token. If it reads as another role, the role name below changes and nothing else.

**Statement** (Supabase SQL editor, as `postgres`, one execution):

```sql
GRANT SELECT ON public.v_futoi_board_minute, public.v_futoi_board_day TO tape_ro;
```

**Read-back** (one execution; expect `t, t, f, f, f, f`):

```sql
SELECT has_table_privilege('tape_ro', 'public.v_futoi_board_minute', 'SELECT') AS tape_ro_minute,
       has_table_privilege('tape_ro', 'public.v_futoi_board_day', 'SELECT')    AS tape_ro_day,
       has_table_privilege('marketview_ro', 'public.v_futoi_board_minute', 'SELECT') AS mv_minute,
       has_table_privilege('anon', 'public.v_futoi_board_minute', 'SELECT')          AS anon_minute,
       has_table_privilege('authenticated', 'public.v_futoi_board_minute', 'SELECT') AS auth_minute,
       has_table_privilege('tape_ro', 'public.futures_oi_1m', 'SELECT')              AS tape_ro_base_table;
```

The proof that the page can read is the page itself returning rows through `/tape/rest/v1/v_futoi_board_minute` (OFL, on staging).

**Rollback:**

```sql
REVOKE SELECT ON public.v_futoi_board_minute, public.v_futoi_board_day FROM tape_ro;
```

**Why this is within the rules:** CLAUDE.md rule 26 and ruling G-1.r (1): a SELECT-only grant to `tape_ro`, a role that reaches only the operator-gated `/tape` path, with the SQL and its rollback committed under `sql/`. `marketview_ro`, `anon` and `authenticated` are not touched (R3-L). It supersedes R3-L's "no grant until the Board tile is built" only because the engine has now ordered the reader. The views have no `data_contracts` rows (engine ruling, 9 Dec §5.5). Files to commit after apply: `sql/2026-12-20_futoi_board_views_tape_ro.sql` and `_ROLLBACK.sql` (operator by hand; Claude Code never edits `sql/`).

## 6. Q1-R (for OFL and the engine)

- The minute view shows only the latest session. Today (Sun 20 Dec) that is **Fri 18 Dec**. By the ordinary pattern Friday is **reserved for NIFTY** (control for the Tue 22 Dec expiry) and **free for SENSEX**. The engine confirms the week before any day is treated as free.
- So: build and check the Futures block on **SENSEX only** today and Mon 21 Dec; read NIFTY rows by **count and state only** (e.g. rows per symbol, `class_state` values), no figure, no screenshot of NIFTY values pasted anywhere.
- **The day view holds 25 sessions, which include reserved index-days for both indices** (official futures closes and OI). Futures OI is not Q1-R's study source, but under the engine's reading (11 Dec §4) any sight of a reserved day's prices is to be disclosed. Whether the history strip may render reserved days, or must hide them, is **the engine's ruling**; until then OFL checks the strip on free SENSEX days only.

## 7. Performance

R8 on 10 Dec: 44.8 ms with `futures_oi_1m` at 17,072 rows. The live join hashes the whole table, which grows by ~2,352 rows a trading day (about 35,000 rows now), so expect roughly double — still far under the 8 s PostgREST ceiling. Poll no faster than once a minute (the data changes once a minute).
