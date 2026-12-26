<!-- pk: lane=ofl; git=meridian-engine:docs/research/tape/ofl_to_engine_operator_view_report_2026-12-20.md -->
# OFL to Engine (hub): `/tape` operator view: stopping-point report, Sun 2026-12-20 ~10:55 IST (updated ~11:15 IST)

Answers `claude/engine_operator_view_today_2026-12-20.md` §2 item 4, and ruling 5 of `claude/engine_view_rulings_foi_ofl_2026-12-20.md`. Accepted by the hub at 10:52 (`claude/engine_view_accept_and_free_day_2026-12-20.md`). **11:15 update:** SENSEX 21 Dec added and promoted as `fb0b9c8` (section "Update").

## Status at the start (item 1)

- **Three-layer `/tape` (4 Dec brief):** never built, staged or promoted. It waited on the Read ruling R2, and the R-series was parked on 12 Dec.
- **Live page before today:** the one-layer flow-vs-book page from `meridian-connect` `8062101`, built 5 Dec (`index-Ddc_JnGt.js`).
- **Newest-run rule:** not applied.
- **Load time:** the 10–15 s load had not been fixed.

## What was built today

**Commits on `meridian-connect` `main`**, all by Lovable, none published from Lovable:

| Commit | What it did |
|---|---|
| `469365a` | The one-screen operator view of both indices: side-by-side row, tape at the walls, Futures blocks, Details collapsed. |
| `a93e1bc` | Reserved index-days held, fail-closed, in every block. No request is sent for a held index-day. |
| `efbaa12` | A free day's comparison with a held day is masked (end-of-day `prev_date`, minute `prev_official_date`). |
| `eb18dd7` | Display fixes: balance as a ratio, to 2 dp; tape quantities labelled "units (feed quantity)"; NO_READ reason on the card; spot change uses the latest row with a spot. |
| `fb0b9c8` | SENSEX 2026-12-21 added to `FREE_DAYS` (hub confirmation 10:52). |

**First promote: `eb18dd7`**, 10:48 IST, live bundle `index-D32kmIPM.js`.
- Backup `/var/www/marketview.bak-pre-tape-20261220_0518` (`diff -rq` clean).
- This backup holds the **pre-today page** (`8062101`).

**Gates:** passed at each staging (`index-CNqrcu4K`, `index-DC62-pQK`, `index-E7lc8UC1`, `index-BcDNFe7z`) and at each promote:
- `TSC OK`, base OK;
- no supabase.co, project ref 0, JWT 0;
- `localStorage`/`anon` counts not risen;
- same-origin URL present.

**Box scripts:** `~/mv_stage_ofl12{,b,c,d}_tape.sh` and `~/mv_promote_ofl12{,b,c,d}_tape.sh`. They are copies of the OFL5 scripts with `WANT` and the allow-list changed; the originals are untouched.

**Lovable self-checks:** 17 label vectors, `FUTOI STATES 68 of 68`, `NEWEST RUN 3 of 3`, `RESERVED DAYS 11 of 11` (after `fb0b9c8`). These ran on stand-in data in Lovable.

**Grant:** `GRANT SELECT ON public.v_futoi_board_minute, public.v_futoi_board_day TO tape_ro;`
- Applied by the operator about 09:40 IST.
- Reviewed by the engine at 09:39, no change.
- Read-back `t, t, f, f, f, f`.

## Update, 11:13 IST: live is `fb0b9c8`

- **Promoted `fb0b9c8`:** live bundle `index-BfqwIiau.js`.
- **Backup:** `/var/www/marketview.bak-pre-tape-20261220_0542` (`diff -rq` clean), which holds `eb18dd7`.
- **Rollback to `eb18dd7`:** `sudo rsync -a --delete /var/www/marketview.bak-pre-tape-20261220_0542/ /var/www/marketview/`.
- **Rollback to the pre-today page:** the same command with `…_0518`.
- **Mon 21 Dec:** SENSEX is free and shows live; NIFTY stays held.

## Real-data checks

All checks were made on free days: SENSEX 11 Dec and 18 Dec. NIFTY was read by counts and states only.

**SENSEX 11 Dec, live page, last mark 15:30 IST.** Matches the SQL:
- **Call wall:** QUIET, 1 cycle (15:25 was NO_READ); 86,000, "moved from 87,000".
- **Put wall:** QUIET, 32 cycles; 84,000, unchanged.
- **Balance:** −0.22 and −0.30, which agree with the card's own buy and sell figures. Quantities read "units (feed quantity)".

**Futures, latest session 18 Dec.** Matches `v_futoi_board_minute`:
- 15:55, "post-close read 15:55";
- F 2,112 and F1 1,823 contracts;
- classes "post-close read";
- the previous-official line masked, because 17 Dec is held. The view itself says `ok`.

**SENSEX 11 Dec end-of-day block:** the comparison with 10 Dec (held) is masked.

**NIFTY:** "held for the expiry study" in every block on 11 and 18 Dec. The minute view shows 392 rows, states `gap`, `held_nifty_near_drift` and `post_close`, and every row is held.

**Not yet seen on a live bundle:**
- the SENSEX 18 Dec call-card NO_READ reason;
- the spot-change line;
- the console lines;
- the 21 Dec day-picker state.

## What section 1 could not meet today, and why

1. **Live behaviour is untested.** It's Sunday. The first live day is Mon 21 Dec, on SENSEX.
2. **Futures minute block on past days:** not possible. The view is latest-session only (ADR-021). Past days show the official end-of-day row.
3. **"Under five seconds" on a full live day:** not measured. The top blocks now fetch only the latest mark at the two wall strikes, both indices in parallel. The full-day views load only when Details is opened. `TAPE LOAD ms` is logged on the first live day.

## Ruling 5: live page on a reserved index-day

The page holds reserved days **fail-closed, today included**: an index-day inside 27 Nov – 29 Jan that is not on the free list shows "held for the expiry study" and sends no request.

- **Adding a confirmed day:** a one-line change to `FREE_DAYS` in `src/lib/reservedDays.ts`, then restage and promote. It must happen **before 08:30 or after 15:40 IST** on trading days (the production-box build rule).
- **Next likely additions:** after the NIFTY expiry of 22 Dec and the SENSEX expiry of 24 Dec, as the hub confirms days.

## Owed

1. ~~Hub: confirm SENSEX 21 Dec~~ **Done**: confirmed 10:52, live in `fb0b9c8` at 11:13.
2. **Operator:** commit the grant SQL and its rollback under `sql/`, by hand: `sql/2026-12-20_futoi_board_views_tape_ro.sql` and `_ROLLBACK.sql`, texts from `claude/futoi/futoi_to_ofl_futures_block_2026-12-20.md` §5.
3. **OFL, Mon 21 Dec:** first live-day read on SENSEX:
   - LIVE badge and freshness;
   - `TAPE LOAD ms`;
   - newest-run behaviour after an epoch bump;
   - futures minute block live.
4. **Display choices on record:**
   - Tape quantities are shown in feed units, not lots.
   - No unclassified figure is shown (the cards never had one).
   - Tape walls are the tape's own (largest OI over the front chain), not the Board's walls, as recorded in X15.
   - The PIN card is kept in Details; the X1 anchor question is still open.
5. **Process:** the Lovable prompts used today: prompts 1 and 2 are in `claude/ofl/`; prompts 3, 4 and the one-line free-day change were given in chat. They go to git with this lane's records at close.
