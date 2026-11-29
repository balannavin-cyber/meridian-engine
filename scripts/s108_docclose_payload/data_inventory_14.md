
## 14. Hand-added at the S108 doc-close (2026-11-29) — NOT produced by the generator

**Read this first.** As sections 12 and 13: written by hand; a regeneration will drop it unless the generator's
candidate set is extended. Each count names its source.

| Relation | Rows / range | Source of the figure |
|---|---|---|
| `gex_run_v2` | **19,224** runs, 2026-05-25 → 2026-11-26, all `v2-1.2-gss` | operator's count before and after D1, 2026-11-27 18:28 IST; the guard study read the same 19,224 on 2026-11-29 (439 + 2,003 + … + 2,940 over seven monthly statements) |
| `gex_strike_v2` | 2,679,771 + 32,934 = **2,712,705** strike rows (the second figure is the 26 Nov write, from the backfill's log; the sum is arithmetic, not a count) | `docs/research/s108/step11/engine_step11_gate_v3_2026-11-27.md` |
| `futures_oi_1m` | **0** at this close; created 2026-11-29. One row per contract per minute, 377 grid points a day, up to 3 contracts per symbol. `oi` and `volume` are in index units, not contracts; `lot_size` is per row | the futures-OI lane's DDL record; `sql/2026-11-30_futoi_futures_oi_1m.sql` on `foi/live-ingest` |
| `data_contracts` | + 2 rows (`futures_oi_1m:NIFTY`, `:SENSEX`) | post-apply check, 2026-11-29 |

**Measured about stored inputs in S108 (read-only studies; `docs/research/s108/`).**

- Stored `gex_strike_snapshots.gamma_call` / `gamma_put` are the vendor's values before any guard (AR §D.63.11).
- Vendor gamma was an exact multiple of 1e-5 on every leg examined (15,682 far legs, Sep–Nov 2026).
- Vendor IV outside 1 to 100: 3,249 of 14,709 NIFTY far legs; 0 of 973 SENSEX (TD-S108-NEW-3).
- Vendor vega is per volatility point (median ratio to the closed form 1.018 NIFTY, 1.019 SENSEX).
