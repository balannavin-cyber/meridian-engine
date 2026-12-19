<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_experiment_register_2026-12-19_addendum49.md -->

# MERIDIAN TRADE experiment register, addendum 49: RAND-1 frozen

Engine lane, Sat 19 Dec 2026, written 12:12 IST.

| Item | Record |
|---|---|
| Text | `docs/research/s110/meridian_trade_RAND1_random_comparator_v1.0_FOR_FREEZE_2026-12-19.md` |
| sha256 | `7fa78e17da809052dc43b2ce72c61e44070ac07140c6f2e4ca9bd166a52133fc` |
| Operator | 12:12 IST, quoting that file and its hash: "freeze". **Recorded as the operator's freeze of RAND-1 v1.0.** |
| State at the freeze | Not run. Code and test delivered in `s110_entry_rand.patch` (sha256 `DD31B69A…4109699`), not yet merged. Sandbox test: 5 of 5 cells, 7 of 7 planted defects |
| Code | `run_entry_rand.py`: seed 20261219, 20,000 draws per index for A and B, every deal for C; reading lines at 95 and 80 |

The five expectations in section 6 of the frozen text stand as written. The result is recorded whatever it shows, and changes nothing in ENTRY-1.
