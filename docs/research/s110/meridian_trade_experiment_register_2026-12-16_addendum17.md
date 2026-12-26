# MERIDIAN TRADE — Experiment register, addendum 17 (16 Dec 2026)

**Written:** 16 Dec 2026, 07:28 IST (engine lane, S110). READ-1 stage 0, NIFTY: the record. **No outcome was read.** This table replaces section 2 of addendum 15, which was made before the VIX fault was fixed.

## 1. The VIX backfill (ruling S110-16-1, part 2)

| Step | Result |
|---|---|
| Pull | Fyers daily history of the India VIX index, one call, 16 Dec 2026: 182 closes, 2 Mar to 26 Nov 2026 (one on a weekend date). No reserved day asked for |
| Source check, stated beforehand | about 8 days in common with the rows already held; largest difference under 0.05 |
| Source check, result | 7 days. Six agree to the rounding (largest 0.005). 11 Mar 2026: stored 21.205, Fyers 21.06, difference 0.145. **The bar failed as written and is not loosened.** 11 Mar is the last row the table ever received; a capture before the final close is the probable cause, not shown |
| Decision | Loaded: the six clean days show the same official close, and the insert touches no date already held. The 11 Mar row is unchanged and flagged |
| Insert | 175 rows added to `public.india_vix_history`. Read back: 1,957 rows, last date 26 Nov 2026, 175 after 11 Mar, 128 inside the READ-1 windows |

Tech debt to file at the close: `india_vix_daily` is empty; `india_vix_history` had no writer after 11 Mar 2026 and nothing flagged it; the 11 Mar value; no standing writer exists now either.

## 2. Stored VIX against the official close (the condition in S110-16-1)

Bar set before the read (addendum 16): under 3 % of the official close.

| Window | Days both | Median | 90th centile | Largest |
|---|---|---|---|---|
| Explore | 73 | 0.16 % | 0.52 % | 1.24 % |
| Held-back | 50 | 0.00 % | 0.07 % | 0.94 % |

**Met.** Between the two sources one pullback observation and one H11 reading changed state in the explore window. The official closes are the record from here; the stand-in is retired. The condition for stage 1 is satisfied.

## 3. Run record (official closes)

| | Explore | Held-back |
|---|---|---|
| Code | `57b047e` (PR #58), `READ1-S0-v2`, `--vix official` | same |
| Window | 24 Aug to 26 Nov 2026 | 25 May to 21 Aug 2026 |
| Sessions | 63, all used | 58, all used |
| Observations counted (expiry days apart) | 196 (56 apart) | 184 (48 apart) |
| Index-weeks | 15 | 14 |
| Decision time after the grid, seconds | median 312; 90th 348; longest 377 | median 312; 90th 314; longest 613 |
| Pullback observations | 52 | 28 (19 could not be told: no base run) |
| Cuts (retrospective) | R 0.2364; realised volatility 0.1094 | R 0.2307; realised volatility 0.0937 |
| File | `READ1-S0-NIFTY-explore-vixofficial.jsonl` | `READ1-S0-NIFTY-heldback-vixofficial.jsonl` |

## 4. One row per hypothesis

Counts: first state / second state / UNKNOWN / MISSING. Weeks: with first / with second / with both.

| # | Reading | Explore counts | Explore weeks | Explore comparison | Held-back counts | Held-back weeks | Held-back comparison |
|---|---|---|---|---|---|---|---|
| H1 | gamma sign (pos/neg) | 132 / 25 / 39 / 0 | 15 / 9 / 9 | **paired** | 104 / 36 / 25 / 19 | 12 / 10 / 10 | **paired** |
| H2 | gamma strength (upper/lower) | 66 / 66 / 64 / 0 | 13 / 14 / 12 | **paired** | 52 / 52 / 61 / 19 | 12 / 12 / 12 | **paired** |
| H3 | gamma at a pullback | 44 / 3 / 5 / 0 | 10 / 2 / 1 | not testable: one state | 26 / 2 / 0 / 0 | 7 / 2 / 1 | not testable |
| H4 | put OI with put IV (for/against) | 41 / 95 / 56 / 4 | 11 / 14 / 11 | **paired** | — | — | not available |
| H5 | futures price with OI | 8 / 44 / 144 / 0 | 2 / 7 / 0 | across weeks; "for" in 2 weeks | — | — | not available |
| H6 | basis (rising/falling) | 88 / 80 / 16 / 12 | 13 / 12 / 11 | **paired** | 60 / 74 / 12 / 38 | 9 / 10 / 9 | **paired** (from 18 Jun) |
| H7 | put wall stable below spot | 73 / 8 / 27 / 88 | 8 / 4 / 4 | across weeks | — | — | no walls stored |
| H8 | OI at the put wall | 70 / 1 / 37 / 88 | 8 / 1 / 1 | not testable: one state | — | — | not available |
| H9 | inside the corridor | 88 / 12 / 8 / 88 | 8 / 5 / 5 | across weeks | — | — | no walls stored |
| H10 | IV against realised (above/below) | 160 / 32 / 0 / 4 | 14 / 7 / 7 | **paired** (at the minimum) | — | — | not available |
| H11 | VIX against previous close (lower/higher) | 71 / 123 / 0 / 2 | 12 / 15 / 12 | **paired** | 76 / 75 / 1 / 32 | 11 / 10 / 10 | **paired** (from 12 Jun) |
| H12 | gamma at 14:30 | 31 / 9 / 9 / 0 | 14 / 7 / 2 | across weeks | 23 / 13 / 4 / 6 | 11 / 9 / 3 | across weeks |
| — | 5-session return | 88 / 108 / 0 / 0 | 10 / 11 / 6 | across weeks | 85 / 80 / 0 / 19 | 9 / 10 / 7 | paired |
| — | against previous close | 113 / 83 / 0 / 0 | 15 / 12 / 12 | paired | 104 / 61 / 0 / 19 | 12 / 10 / 10 | paired |
| — | realised volatility | 96 / 100 / 0 / 0 | 9 / 9 / 3 | across weeks | 79 / 86 / 0 / 19 | 7 / 8 / 3 | across weeks |

## 5. What stage 1 will run

- **Paired, explore window:** H1, H2, H4, H6, H10, H11.
- **Across weeks only, explore window, descriptive, cannot nominate:** H5, H7, H9, H12.
- **Set aside as untestable (one state), not as failed, and not redefined:** H3, H8.
- **Held-back confirmation is possible for:** H1, H2, H6, H11 (paired), H12 (across weeks). Their held-back standing is "independent as far as the records read so far" (guard study: arithmetic only; flip study: flip against gamma sign, not against movement); the register check of section 6.4 of the frozen text is completed in the stage-1 registration before any held-back outcome is read.
- **No held-back confirmation exists for:** H4, H5, H10 (inputs start 24 Aug or 1 Sep) and H7, H9 (walls stored from 5 Oct; the rebuild is not done).

## 6. Limits carried into stage 1

1. Negative gamma is thin inside weeks: 25 observations in the explore window, 36 in the held-back window, mostly from 11:30 on. Every figure shows its count.
2. H10 pairs in exactly 7 weeks, the minimum.
3. Two of three benchmarks vary mostly between weeks in the explore window (5-session return 6 paired weeks; realised volatility 3).
4. Inputs arrive about five minutes after the grid time. Outcomes start after the decision time.
5. 19 held-back observations have no base run within 10 minutes and are MISSING.
6. H12 has one observation a day and cannot meet the four-valid rule; it stays an across-week comparison.
7. The three economic tests of the frozen text (section 8) do not depend on this list.

## 7. Seen in the counts, not findings

Implied volatility above 5-session realised at 160 of 192 explore observations. Pullbacks under negative gamma: 3 of 47 (explore), 2 of 28 (held-back).
