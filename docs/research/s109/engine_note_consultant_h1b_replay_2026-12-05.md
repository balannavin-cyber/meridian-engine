<!-- pk: lane=engine; git=meridian-engine:docs/research/s109/engine_note_consultant_h1b_replay_2026-12-05.md -->
# Note to the consultant: H1-B replay results, and one amendment for your ruling

**From:** engine lane, session S109. **Date:** Sat 5 Dec 2026, 07:06 IST (clock read).
**Follows:** your two rulings of this morning. **Full record:** `claude/engine_h1b_replay_record_2026-12-05.md`.

## 1. What we are asking you

1. **Adopt one guard as a dated amendment to the frozen rules?** A figure larger than the full-day sigma returns no window. It is proposed after the replay results were seen (section 4).
2. **Does anything else change before Thursday,** given that the replay cannot show the last 30 minutes under the timings that start on Monday (section 5)?
3. **Is it worth one recorded access to a reserved day?** Tuesday's NIFTY shadow run is the only way to see those minutes under the new timings before the SENSEX switch (section 5).
4. **Does section 3.1 change your provisional answer on the 1.5 band?**

## 2. Where the build stands

Your conditions were built as you set them: chain quotes; no stamp gate; fail closed with null walls, the existing `UNDEFINED` state and a separate reason; the stability rule with the forward and anchor held at their mid-based values, plus the separate anchor test; the tie-break on the new path only; everything switched off.

- The acceptance rules were frozen at 06:32 IST by the operator's word, before any replay statement existed.
- The figure, its statuses, and the added columns on the wall and ranking views are live on production with the switch off. No parameter exists, so no corridor has changed.
- The evaluation returns a status, `EVAL_ERROR`, instead of raising, so a failure cannot take the corridor or the history writer down.
- Board access was confirmed with the operator: only he can open it.
- The accesses to 1 and 4 Dec are recorded for the expiry lane (`claude/engine_q1r_access_record_2026-12-05.md`). 4 Dec turned out to be a sample day too (a NIFTY control day).

## 3. Replay results (28 expiry days, 24 Aug to 30 Nov; nothing from 1 Dec)

**Gates.**

| Gate | Result |
|---|---|
| The figure equals an independent calculation | Pass: 2,315 runs compared, 0 mismatches |
| Existing columns unchanged with the switch off | Pass: 2,342 expiry runs and 1,905 ordinary runs, 0 rows differ |
| Post-stop runs return no window | Pass: 27 runs, 0 violations |
| Each status from a purpose-built run; rollback | Pass on the scratch database only |
| Downstream readers with null walls | Open until the Board and writer steps |

**Statuses, 09:20 to 15:24.** NIFTY 940 of 941 runs `OK` on its 13 usable days (the fourteenth, 25 Aug, has no chain rows stored: a gap at the start of the table). SENSEX 1,014 of 1,020. The two stability rules withheld 7 runs in all; the anchor rule withheld none. No exact open-interest tie occurred on any run, so the tie-break never decided a wall.

**Walls that differ from today's, `OK` runs.**

| Band | NIFTY | SENSEX |
|---|---|---|
| 1.5 (as live) | 11.5 % | 32.6 % |
| 1.0 | 32.0 % | 68.3 % |
| 2.0 | 6.5 % | 11.4 % |

The expiry lane measured 7.6 % and 31.8 % on last-traded prices.

### 3.1 The figure is close to a rescaled sigma

Figure divided by the full-day sigma, `OK` runs, both indices alike:

| Time | Min / median / max |
|---|---|
| 09:20–11:59 | 0.50 / 0.55 / 0.60 |
| 12:00–13:59 | 0.43 / 0.49 / 0.53 |
| 14:00–14:59 | 0.38 / 0.44 / 0.47 |
| 15:00–15:24 | 0.25 / 0.42 / 0.45 |

The spread across 13 or 14 days is narrow. The straddle and the stored ATM volatility are two readings of the same option prices, so the new window is roughly the present window at 55 % of its width in the morning and 42 % by 15:00. It is not independent evidence about the day, and it explains why the band multiplier moves the walls so much.

### 3.2 The figure breaks down at the 15:30 slot

| Slot | NIFTY: `OK` runs, ratio median / max, runs above 1 | SENSEX |
|---|---|---|
| 15:00–15:25 | sound on every run; max 0.45 | sound on every run; max 0.46 |
| 15:30 | 4 of 5; 0.46 / 1.79; 1 | 5 of 5; 1.33 / 1.81; 4 |
| 15:35 | 2 of 5; 0.37 / 0.52; 0 | 2 of 5; 1.52 / 1.65; 2 |

These slots exist on 5 days per index. Under the old timings 15:30 was the start of the closing session. A figure above a full day's sigma cannot be a move over the minutes that remain, yet the function reported these runs `OK`. On SENSEX the quotes were tight and the forward rested on five strikes, so the stability rules had nothing to object to: the walls were stable around a figure that was wrong. This is the risk you named, observed.

## 4. The proposed amendment

**Rule:** when the figure exceeds the wall view's full-day sigma, return no window, with a status of its own.

**Derivation, independent of the results:** a move over part of a day cannot exceed a one-sigma move over the whole day at the same volatility.

**Effect on the replay days:** it withholds 7 of the 13 `OK` runs in the 15:30 and 15:35 slots and no run before 15:30, where the highest ratio is 0.60.

**Its limits:** it does not catch a wrong figure that stays below the sigma (6 of those 13 runs). And it was proposed after the results were seen, so it can enter only as a dated amendment by the operator's word, described as such.

**Considered and dropped:** a minimum of three strikes behind the forward. The SENSEX breakdown runs had five.

## 5. What the replay cannot tell us

Every replay day is from the period when the expiring contract stopped at 15:40 and the closing session ran 15:30 to 15:40. From Monday the stop is 15:30.

- If the breakdown belongs to the **closing session**, it now falls at or after the stop, where your inclusive `POST_STOP` rule already returns no window.
- If it belongs to the **last minutes before the stop**, it moves to about 15:20 to 15:29, inside the window the Board will show on Thursday.

The replay cannot separate these. Three ways forward:

| Option | What it gives | What it costs |
|---|---|---|
| A. Switch SENSEX on Thursday with the guard of section 4 | Protection against the gross case only | A wrong figure under the sigma would show in the last minutes |
| B. As A, and also return no window in the 30 minutes before the stop, matching the pin's late-expiry treatment | No exposure in the untested minutes | A second rule set after results; the corridor is blank from 15:00 on expiry days until evidence allows otherwise |
| C. Read Tuesday's NIFTY shadow for the 15:00 to 15:25 slots only (status and ratio, no walls) | Direct evidence under the new timings two days before the switch | One recorded access to a Q1-R expiry day; the expiry lane records its treatment first |

The engine's view: A is the minimum. B is the cautious default if C is not taken. C is the only one that replaces a guess with a measurement.

## 6. Limits to carry

- All replay days are development data. Nothing here is a prospective confirmation.
- Agreement between the function and the independent calculation shows the arithmetic, not that the corridor bounds price.
- Two reported figures are not yet run: the ratio to the expiry lane's own solve, and the tape cross-check of the at-the-money mid.
