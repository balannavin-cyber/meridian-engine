<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/engine_q1r_access_record_addendum3_2026-12-09.md -->
# Engine lane: accesses to Q1-R sample days, third addendum (S110, Wed 9 Dec)

**Written** Wed 2026-12-09 07:14 IST (clock read), **before** any read below was run; section 9 added 09:10 IST. It
continues `engine_q1r_access_record_2026-12-05.md`, its first addendum and
`engine_q1r_access_record_addendum2_2026-12-07.md`. Those are unchanged.

**Sample days in scope today** (section 3 of the frozen text):
- SENSEX 8 and 9 Dec are the controls for the SENSEX expiry of Thu 10 Dec.
- NIFTY 8 Dec was the NIFTY expiry.
- NIFTY 9 Dec is not a sample day.

**Rule applied:** on a sample day a read returns counts, times, statuses and classifications only. It returns no
price, gamma, pin, wall strike or quote. For NIFTY 8 Dec, H1-B statuses are not read either (frozen spec §7).

## 8. Reads planned for Wed 9 Dec (H1-B acceptance package)

| # | Read | Days and symbols | What it returns |
|---|---|---|---|
| 8.1 | md5 and column count of the definitions of `v_gex_strike_walls`, `v_gex_strike_rank` and `v_expiry_move_to_stop` | none (catalogue) | hashes, counts |
| 8.2 | `merdian_parameters` rows with key `wall.%` | none (configuration) | keys, values |
| 8.3 | `gex_cycle_history`, SENSEX, 7 to 9 Dec, grouped by day, expiry and `wall_window_kind` | SENSEX 7 Dec (not in the sample); SENSEX 8 and 9 Dec (controls) | row counts; counts of non-null `wall_move_status`; counts of rows with both walls present; counts of zero walls. **No strike values** |
| 8.4 | Board bundle on the box: count of the status labels in the built JS | none (code) | label counts |
| 8.5 | `cycle_health` 9 Dec 15:25–15:55, counts by time and status (the E1 live check) | NIFTY and SENSEX 9 Dec (SENSEX a control) | statuses, counts |

Nothing from 10 Dec is read before the operator's switch decision.

## 9. Done as planned, and one addition (by 09:10 IST)

- **8.1 to 8.4:** run as planned. 8.1 was repeated with the pretty form of the definition. Results are in the H1-B
  acceptance package; none returned a price or a strike.
- **9.1 (added, about 08:40 IST): the staging Board and Home pages, opened by the engine in the operator's Chrome.**
  - **Data:** NIFTY 9 Dec only (not a sample day). The page showed NIFTY figures; this is within the rule.
  - **Not opened:** the SENSEX tab.
  - **Kept from the page:** the corridor labels and whether a wall or a zero appeared.
