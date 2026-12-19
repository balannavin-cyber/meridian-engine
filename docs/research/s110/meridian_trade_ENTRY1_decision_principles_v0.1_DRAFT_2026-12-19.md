<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_ENTRY1_decision_principles_v0.1_DRAFT_2026-12-19.md -->

# ENTRY-1 decision principles, v0.1 DRAFT for review

Engine lane, Sat 19 Dec 2026, 09:22 IST. **Draft. Not frozen. Not applied.** Written before any row of the entry sheet was seen by the engine; only the sheet's column list was known. For the operator and the consultant to change. The operator freezes the final text; only then is it applied to the sheet, and only after that are results joined.

**Stated limit.** The engine knows how these 13 weeks ended (the indices fell in September and rose from mid-October). These principles are written from what each reading means, but that knowledge cannot be unlearned. The clean test is forward weeks.

## 1. Order of the decision

1. Can the market be read at all? If not: **flat**.
2. Which way is it leaning, and is that lean still live?
3. Are conditions suitable for selling premium?
4. Does the premium on the candidate side pay for the distance?
5. Only then: put spread, call spread, two-sided, or flat. **Flat is the default.** An unclear read never adds a side.

## 2. Can it be read

Core readings: five-session return, level against the previous close, net gamma sign, implied against realised, VIX change. If two or more of these are LATE, LEFT OUT, MISSING or UNKNOWN at the entry, the entry is **flat (cannot read)**.

## 3. The lean (each reading gives UP, DOWN or nothing)

| Reading | UP | DOWN | Why |
|---|---|---|---|
| Five-session return | up | down | The trend the position must live in |
| Place in the 10-session range | top third | bottom third | Where price sits in its recent travel |
| Futures build, prior day | price up with OI up | price down with OI up | Fresh longs or fresh shorts in futures |
| Basis change | rising | falling | Futures bid above or offered below spot |
| Breadth regime | bullish | bearish | Whether the move is broad |
| Put OI with IV | put OI up, IV down | put OI up, IV up | Puts being written (support) or bought (protection) |

- **DOWN lean:** at least three DOWN and at least two more DOWN than UP. **UP lean:** the mirror. Otherwise **no lean**.
- **Is it live?** A DOWN lean is live if today opened at or below the previous close, or VIX is higher. A DOWN lean with a gap up and VIX lower is **contested**. The mirror for UP. A contested lean is treated as no lean.

## 4. Conditions for selling premium

- **Net gamma positive:** moves tend to be dampened. Suitable.
- **Net gamma negative:** moves tend to be amplified. One side at most, never two.
- **Implied above realised:** the seller is paid more than the market has been moving. Suitable. **Implied below realised:** not paid; flat unless section 5 is passed with room to spare.
- Exposure readings are modelled from open interest. They describe positioning, not observed buying or selling.

## 5. Does the premium pay for the distance

For the candidate side's 0.30-delta spread at the entry quotes: the credit as a share of width, and the sold strike's distance in expected moves. A side passes if **both** are at or above the median of that column over all entries of that index.

The medians are taken from the sheet's own columns. They are evidence columns, not results, and they are computed once, before results are joined.

## 6. The decision

| Lean | Conditions | Decision |
|---|---|---|
| DOWN, live | Call side passes section 5 | **Call spread only** |
| DOWN, live | Call side fails section 5 | Flat |
| UP, live | Put side passes section 5 | **Put spread only** |
| UP, live | Put side fails section 5 | Flat |
| None or contested | Net gamma positive, implied above realised, and both sides pass section 5 | **Two-sided** |
| None or contested | Anything else | Flat |
| Any | Cannot read (section 2) | Flat |

A put spread is never sold on a live DOWN lean, and a call spread never on a live UP lean.

## 7. Not in these principles, and why

- **Tape:** none exists for these weeks. It joins the forward sheet.
- **Walls and corridor:** exist only from 5 Oct. Using them would give two rule sets for one sample. Noted on the sheet, not used in the decision.
- **Strike choice, width, size, hedges:** unchanged from the baseline (0.30 delta, 1 % of spot wide, one lot). Structure is a later question.
- **Exits:** the 2 x stop and the 13:30 expiry-day close, as measured.

## 8. What is reported when it is applied

Per index: how many entries were call-only, put-only, two-sided and flat, by month; the result of the positions taken against the direction-blind baseline; the result of the positions **not** taken; and every flat entry's reason. Each principle is also shown alone, so it is visible which one decides.
