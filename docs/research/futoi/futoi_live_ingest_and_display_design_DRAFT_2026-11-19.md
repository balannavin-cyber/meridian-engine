# Live futures OI: ingest, compute and display — design (DRAFT v2)

**Status:** DRAFT. Not a build authorisation. Operator-only-first rule applies: nothing reaches subscribers until the operator has used it and ruled.
**Operator rulings 2026-11-19:** SENSEX shown as well as NIFTY; one-minute cadence; a separate tile built on the board's three-layer pattern (Read, Changes, Deep dive — the middle layer's name to be confirmed against the board spec). Question 4 (futures forward for the engine's greeks fix) open.

**Why now:** C1 not confirmed (`claude/futoi/futoi_C1_result_summary_2026-11-19.md`), so the research case for a futures-OI *edge* is weak. The case rests on three other uses:
1. **Positioning read** for operator and subscribers: is a move backed by new positions or by closing ones. The chain cannot show this; the reference product headlines it.
2. **Market forward for the greeks fix.** The engine note (`claude/engine_note_pin_basis_and_vendor_greeks_2026-11-18.md`) traces the call-side gamma tilt to the vendor's assumed forward. A live front-future price is a direct market forward, usable to anchor or check the G1 own-solve (with a small adjustment where the weekly option expiry differs from the monthly future's).
3. **Basis context and archive.** `compute_basis_context_local.py` skipped until 09:26 on 2026-11-18 for lack of futures snapshots; `historical_index_futures_1m.open_interest` is null on every row because the capture never stores OI (`docs/research/futoi/futoi_oi_source_reads_2026-11-18.md` §5).

## 1. Ingest

| Item | Design |
|---|---|
| Instruments | NIFTY near, next, far monthly futures; SENSEX near, next, far. Both recorded and shown |
| Source | Dhan market quote, same session/token as the existing futures snapshot writer. **To verify first (Stage 0):** that the quote mode returns `oi` and `volume` for index futures, and how often exchange OI changes within a minute |
| Cadence | **Every minute**, 09:15 to 15:30 IST, plus one post-close read at 15:40 for the settled close |
| Contract resolution | Extend the existing dynamic resolution (`capture_index_futures_snapshot_local.py`) from the near contract to all three; resolve by expiry rank each session, roll on the day after expiry |
| Store | New operator-only table, e.g. `futures_oi_1m` (ts, symbol, rank, expiry_date, security_id, ltp, oi, volume, source, captured_at); one row per contract per minute, unique on (symbol, expiry_date, ts). Separate from `index_futures_snapshots` so the existing basis consumers are untouched |
| Clock | Stored in real UTC with the IST minute it represents; the convention written in the table comment (the vendor/Fyers difference cost time in this lane) |
| Archiver | Fix `archive_market_tape_history.py:153` to read OI from the new table, or retire that column, so `historical_index_futures_1m` stops carrying a null |
| Deploy | Capture-path change: weekday 16:30–07:45 IST or weekend window, replay or dry-run check, written rollback (ruling S90-J) |

## 2. Validation before anything is displayed

- **Five sessions side by side** with a Fyers pull for the same days: close OI per contract equal (the Fyers–vendor check gave 246/246; same standard here), intraday OI equal at sampled minutes, minute alignment at offset 0.
- **Completeness:** rows per contract per session (expect 376), gaps listed.
- **Roll days:** the first session after each expiry checked by hand.
- **Unit:** OI a whole multiple of the contract's lot on every row. SENSEX lot to be measured, not assumed.

## 3. Compute (per minute, written to a small derived table or a view)

| Quantity | Definition |
|---|---|
| F | OI series 1+2+3 (roll-invariant); F1 shown beside it |
| ΔF | since prior close; since open; over the last 15, 30, 60 minutes |
| Class | from sign(ΔP) and sign(ΔF) over each window: long build-up, short covering, short build-up, long unwinding, flat; "strong" when both moves exceed the time-slot median |
| Day class | close to close, for the pre-open context line |
| Roll share | next-contract OI ÷ (near + next), in the roll week |
| Basis | futures LTP minus spot, same request (as now); the forward for the greeks solve |

No prediction is computed. The atlas and C1 found no confirmed forward effect, so nothing is labelled as a signal.

## 4. Display — a separate Futures tile, three layers

Follows the board's pattern: a one-sentence **Read**, a **Changes** layer of numbered rows, and a **Deep dive**. Reads are descriptive and past tense and pass the wording lint (allowlist unchanged without the operator). Gaps are drawn as gaps, never as zero.

**Layer 1 — Read (one sentence per index):**
"NIFTY futures: rally on short covering since 11:30; positions down 1.2 % since the open." Built from the current 30-minute class, its start time, and ΔF since open. Label beside it: **"Positioning, not a forecast."**

**Layer 2 — Changes (rows):**
1. Futures OI, all contracts: now, change since prior close, change since open (contracts and %).
2. Class now: 15 / 30 / 60-minute, with "strong" where it applies.
3. Price change since open, for the same window.
4. Roll share (roll week only; a named state otherwise).
5. Basis: futures minus spot, points.

**Layer 3 — Deep dive:**
- Class strip: the session's 15-minute classes as a coloured row, NIFTY and SENSEX.
- F and price through the session, one chart, with class shading.
- Near / next / far OI through the session.
- Futures-implied forward beside the option-implied forward (connects to the engine note's §10).
- Operator only, labelled exploratory: OI change at the nearest put wall's strike when spot is within 0.15 % of it (atlas D2; about 24 cases, not confirmed).
- History: day classes over the last 20 sessions.

**Subscriber version (later, by operator ruling):** Layer 1 and Layer 2 only, same label, no exploratory item.

## 5. Stages

| Stage | Work | Exit |
|---|---|---|
| 0 | Read-only probe of the Dhan quote for one NIFTY and one SENSEX future: fields, OI update frequency | Fields confirmed, sample saved |
| 1 | Writer + table, operator-only, after-hours deploy | Five sessions captured, no gaps |
| 2 | Validation against Fyers (§2) | All checks pass, recorded |
| 3 | Compute view/table | Hand-checked on two sessions |
| 4 | Operator tile, three layers (Lovable round) | Operator uses it for two weeks |
| 5 | Subscriber version, by operator ruling | Ruling recorded |

## 6. Open

- Name of the board's middle layer, to be confirmed against the board spec (retail docs refer to "Changes").
- Whether to hand the futures forward to the engine stream's greeks fix (G1) now or later.
