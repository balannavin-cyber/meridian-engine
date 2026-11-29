**ENH-150, update at the S108 close (2026-11-29).** The block above is left as written on 2026-11-26.

| Part | State on 2026-11-29 | Record |
|---|---|---|
| ADR-033 | **ACCEPTED** by the operator (S108-G), scope in ADR §10 | `docs/research/s108/rulings_s108.md` |
| The gate's eight checks | 2, 5, 6 closed on production (27 Nov: identity read; D1 planted faults 7 of 7; kill at 45 s, recovery to 174 runs and 32,934 strike rows exactly, second `--apply` writes nothing). 1, 7, 8 shown offline and on the box (Python 3.10.12): 486 of 486 golden runs identical with the hook on; fault cases; patch round trip. **3 and 4 close after a live V2 day** | `docs/research/s108/step11/` |
| Live writer hook | **Stage one DEPLOYED 2026-11-28, flag off.** `write_v2_bounded` (10 s) in `gamma_v2_writer.py`; three insertions in `compute_gamma_metrics_local.py`; two tests added (`cee6654`, `b9ecffa`, PR #8 `b24ff39`). Stage two (`MERDIAN_GAMMA_V2=1` in the engine `.env`) approved for Mon 2026-11-30 evening; first V2 rows Tue 2026-12-01, stamp `v2-1.2` | S108-D |
| Backfill | 26 Nov added and kept: **19,224 runs** | S108-B |
| Source rule | Leg averaging accepted within 5 % of spot, in session, as a stopgap; **guard unchanged, question closed**; no v1.3 | S108-G, S108-L; two result records in `docs/research/s108/` |
| `p3b2` job; `v_gex2_*` views; Board tiles | **Not approved.** Views not authored. Two design points wait: expiry day after 15:30 (TD-S108-NEW-4) and the near-zero flag (S108-M) | — |

**Status.** **BUILT, BACKFILLED, hook deployed with its flag off; views and Board tiles NOT APPROVED.**

