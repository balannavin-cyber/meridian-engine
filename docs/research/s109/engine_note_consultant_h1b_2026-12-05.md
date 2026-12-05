<!-- pk: lane=engine; git=meridian-engine:docs/research/s109/engine_note_consultant_h1b_2026-12-05.md -->
# Note to the consultant: expiry-day Board work, what shipped and what is proposed next

**From:** engine lane, session S109. **Date:** Sat 5 Dec 2026, 05:20 IST. **For:** review before the next build.
**Status of what follows:** section 2 is live. Section 3 is a plan only; nothing in it is built or approved.

## 1. What we are asking you

Seven questions, in the order we would like them answered. The background for each is in sections 3 and 4.

1. **Quote source for the expiry-day window.** Build it on the engine's 5-minute chain snapshot, or on the tape recorder's one-second quotes? Our recommendation is the chain first, with the tape as the independent cross-check (section 4.1).
2. **The "legs with different stamps" rule.** It cannot be tested on the chain, because every leg of a run carries one stamp. Drop it for a chain-based build, or treat it as a reason to use the tape?
3. **Is it right to keep the band multiplier at 1.5** when the sigma inside the wall filter is replaced by the straddle-derived move? The 1.5 was set against the volatility-based sigma.
4. **First live day.** SENSEX goes first by an earlier ruling; its next expiry is Thu 10 Dec. Switch on that day if replay acceptance passes, or run one full shadow day first, which moves the first live day to 17 Dec?
5. **Order of work.** We propose the three view changes first and the one writer change last, in a weekend window. Any objection?
6. **How strict the post-stop status should be.** As built, a run stamped at or after the stop is `POST_STOP`. On a 15:30 stop that hides the pin on the 15:30, 15:35 and 15:40 cycles (three, not the two the hand-off named).
7. **A tie-break difference** between the live wall view and the statement the expiry lane measured with (section 4.3). Leave the live view as it is, or add the tie-break on the new path only?

## 2. What shipped (stage H1-A), 4 and 5 Dec

The aim was Board integrity on an expiry day: stop showing a pin strike as authoritative in the last 30 minutes before the expiring contract stops, and after it stops.

| Piece | What it is | Evidence |
|---|---|---|
| Stop-time table | The time the expiring index contract stops trading, per exchange and date range (15:30 to 31 Jul; 15:40 from 3 Aug to 4 Dec; 15:30 from 7 Dec) | 16 of 16 check values on production |
| Status function | Returns `LATE_EXPIRY` (stop minus 30 minutes up to the stop), `POST_STOP` (from the stop), `STOP_UNKNOWN` (no table row), or nothing | 20 hand-written cases, 0 wrong, on production |
| Status column on the four pin reads | One added last column on each view; nothing else changed | Row hash over the existing columns identical before and after on all four; of 84 views, 80 have an unchanged fingerprint against 27 Nov and the 4 changed are these four |
| Board | While a status is set, every pin item shows the status and no strike; on an expiry day the corridor carries the line "window sized for a full day; walls may sit wider than the priced move" | Checked on staging with a test override for each status, then promoted; live ignores the override |

**Not yet seen:** a real status on real data. The first is NIFTY on Tue 8 Dec from 15:00 IST.

**Known cosmetic defects on the Board, not yet fixed:** the Pin tab's chart goes fully blank while a status is set, with two stray outlines; the wording doubles ("pin not shown (contract stopped: not shown)"); the corridor line sits in a sentence as a lowercase fragment. None shows a strike.

## 3. What is proposed next (stage H1-B)

**The problem.** The corridor's two walls are the strikes with the largest put and call open interest inside a window around spot: `abs(strike - spot) <= band x sigma`. Sigma is `spot x ATM IV x sqrt(max(dte, 1) / 252)`. On an expiry day dte is 0, the formula floors it at 1, and the window is sized for a full trading day however little time is left.

**The proposal.** On an expiry day only, replace sigma in that filter with a price-derived move to the stop:

> (call mid + put mid at the strike nearest the forward) / 0.798, in index points

0.798 is the square root of 2/pi. The forward is the expiry lane's rule: the median of strike + call - put over strikes near spot with both legs priced. The band stays as it is (question 3).

**What the expiry lane measured, as it stated it.** Using this replacement on stored days, a wall differs from today's on 7.6 % of NIFTY runs and 31.8 % of SENSEX runs. That measurement used last-traded prices, not quote mids, and the repo's wall formula.

**Build steps.**

| Step | Change | Touches a writer |
|---|---|---|
| 1 | Read the live wall view and confirm it is the formula the lane measured against | Done; one difference, section 4.3 |
| 2 | A new view giving the move figure per run, with a status for each reason it is withheld | No |
| 3 | The wall view gains three last columns (window kind, the figure, its status) and uses the figure on dte 0 where a per-symbol parameter is on and the status is good | No |
| 4 | The strike-ranking view gains one last column, distance in units of the move, beside the existing distance in sigma | No |
| 5 | The per-cycle history table gains two nullable columns, with a writer change | Yes |
| 6 | Board: the corridor label says which window is in use | No |

Two things are fixed in the design. The existing `sigma` column is never overwritten, because another view divides by it. And everything ships switched off: the per-symbol parameter defaults to 0, so steps 2 to 4 change no wall until the operator turns SENSEX on.

**Acceptance, each of which can fail.**
1. Gate: the figure equals the formula on the stored quotes, to rounding, against values worked by hand before the view runs.
2. Reported, not a gate: its ratio to the lane's independent solve, and the share of runs where walls match the reference window.
3. Poor inputs withhold the window: a leg without a usable quote (bid above 0, ask at or above bid, spread at most 5 % of the mid or 4 ticks), or a nearest strike more than one step from the forward.
4. A `POST_STOP` run returns no window.
5. Ordinary days are unchanged: compared row for row, both ways, against a snapshot taken before the change, on 10 ordinary days. One differing row fails it.

**Rollback.** The parameter, per symbol. The view bodies are restored from their files, identified by hash.

## 4. Facts read this session that bear on the questions

### 4.1 Two possible quote sources

| | Chain snapshot | Tape recorder |
|---|---|---|
| Resolution | One snapshot per 5-minute run | About one a second |
| Stamp per leg | No. All legs of a run share one stamp | Yes, the exchange's |
| Same instant as the wall's run | Yes, by construction | Needs aligning to the run |
| Quote prices in the database today | Yes, bid and ask per leg | No. The tables hold quantities and balances; quote prices are in the raw files |
| Owner | Engine lane | Order-flow lane |
| History | From 24 Aug 2026 | From 2 Nov 2026 |

### 4.2 How usable the chain quotes are

- Latest NIFTY run: 516 leg rows, 268 with a usable two-sided quote. Far strikes account for the rest; this figure is across the whole chain, not at the money.
- One expiry day, NIFTY, Tue 1 Dec (the stop was 15:40 that day): 78 runs from 09:15 to 15:40. Both at-the-money legs carried a usable quote on 76. From 15:00 onward, 7 of 9.
- That count used the strike nearest spot, not nearest the forward, and assumed a 0.05 tick. It is a count of availability, not a test of the figure.
- The chain's history spans up to 15 weekly expiries per index by the calendar. The number actually stored has not been counted; a first attempt timed out and was narrowed to the one day above.

### 4.3 The tie-break difference

The live wall view picks each wall by largest open interest with no tie-break. The lane's measuring statement adds strike as a tie-break. They differ only when two eligible strikes have exactly equal top open interest. We expect that to be rare and have not counted it. On 4 Dec the engine described the two as "identical in computation"; that was too strong and is corrected here.

### 4.4 What reads the views we would change

In the database, one view reads the wall view, and it uses only `sigma`, which stays. No view reads the strike-ranking view; its readers are the Board, the order-flow lane and the pin lane, which is why the new distance is an added column and not a change of meaning.

## 5. Limits to carry

- The straddle figure approximates the move the market is pricing. It is not a forecast, not a sigma and not an annualised volatility.
- Nothing in H1-A or H1-B has been observed on a live expiry day yet.
- The lane's 7.6 % and 31.8 % are on last trades and seen days. They are not a prospective confirmation.
- The corridor is context for the operator. It is not a trade-entry signal, and no figure carrying a status drives an automated action.
- The stages after this one (the 105 skipped historical sessions, and a live independent solve) are not scheduled and are not part of this note.
