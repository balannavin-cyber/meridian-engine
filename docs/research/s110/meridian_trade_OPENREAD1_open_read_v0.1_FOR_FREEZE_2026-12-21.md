<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_OPENREAD1_open_read_v0.1_FOR_FREEZE_2026-12-21.md -->

# OPEN-READ-1: the Open Read. Positioning read together, over a window. v0.1 FOR FREEZE

Engine lane, Mon 21 Dec 2026, 11:27 IST (read from the clock). The operator approved the four families at 11:25 IST ("Yes."), after ruling at 11:23: no probe of the untouched months, no tape, work on what we hold. **Not frozen until the operator writes "freeze". No code written, nothing read.**

Exploratory. It adds no rule and authorises no trade. ENTRY-1, the 2 x stop and Q1-R are untouched.

## 1. What this is

MERIDIAN's first situation read: a fixed recipe that turns several readings, each **watched over a window** and not taken at one instant, into one statement. Every test before this one read one parameter at a time, and almost always as a single snapshot (register addendum 97, and the operator's questions of 11:15 and 11:18).

The question: **at 10:00, does positioning say the move of the first 45 minutes carries, or fades?**

## 2. Entries, results and window

- Entries and results: the thirteen weeks, `OPEN1-entries.json` (sha256 `3aa041fe…7a23a020`), unchanged. 46 entries an index. Both indices' windows end before their first Q1-R reserved day; the read refuses a reserved day.
- The candle and its side are OPEN-1's (green sells the put spread, red the call spread).
- **The window is 09:15 to 09:55.** A row is used only if it was **stored by 10:00** (its stored-at time). "First" and "last" below mean the first and last such row in the window.
- This period has already been seen for the candle rule. This test is the building of the read. It is not proof; proof is days going forward.

## 3. One size rule for every change

A change over the window counts only if its size is **larger than the window's own typical step**: the median of the absolute changes between consecutive rows of that same series in that same window. Smaller is "no change". Fewer than four rows: "no read". The size comes from the series itself on that day, before any result; no level is chosen by hand.

## 4. The four families

"With the candle" means up on a green candle and down on a red one.

| Family | Source | CARRIES | FADES |
|---|---|---|---|
| **Gamma** | V2 net gamma sign of each run (the stored near-zero rule gives no sign) | negative at every run with a sign; or positive first and negative last | positive at every run with a sign |
| **Structure: pin** | pin strike, and price, at the first and last run | the pin strike is the same, and price ended further from it by more than the size rule | the same pin strike, and price ended nearer to it by more than the size rule |
| **Structure: wall ahead** (call wall on green, put wall on red) | wall strike; open interest of that leg at that strike | the wall strike moved away from price; or the same strike and its open interest fell | the wall strike moved toward price; or the same strike and its open interest rose |
| **Futures** | the four classes from the last two completed sessions, same contract (as ENTRY-1); basis of that contract over the window | positions were built with the candle, and basis did not move against it; or positions were closed with the candle (covering on green, unwinding on red) and basis moved with it | the mirror: built against and basis not with; or closed against and basis against |
| **Breadth** | advances less declines, first row at or after 09:20 to the last row | moved with the candle | moved against it |

The Structure family says CARRIES when at least one of its two parts says so and neither says FADES; FADES the same way round; otherwise nothing. Any family with a missing source says nothing; it is never counted as FADES.

## 5. The score and the claim

Score = families saying CARRIES less families saying FADES (from -4 to +4). Three groups: **CARRY** (score +1 or more), **FADE** (score -1 or less), **NO READ** (score 0).

Measure, as in OPEN-1G: the gap an entry = (rupees of the candle's side less rupees of the other side) / entries.

**The claim, direction fixed now: the gap an entry is larger in the CARRY group than in the FADE group.** D = gap an entry in CARRY less gap an entry in FADE; the claim says D is above zero.

## 6. The judgement (fixed now)

Chance reference: both indices pooled, D against the same D with the scores shuffled among the entries of the same index, 2,000 shuffles, seed 20261221.

| Verdict | When |
|---|---|
| **READS** | D above zero on both indices, and the pooled D above the 95th percentile of its shuffles |
| **DOES NOT READ** | D at or below zero on both indices |
| **MIXED** | anything else, said plainly |

An index with fewer than 8 entries in CARRY or in FADE is "too few" (8 is the smallest group PM-1 stage 2 allowed): it counts as not above zero for READS and is not counted against.

Shown for description only, and never used to change the read: the gap an entry at each score; each family alone (its own CARRIES less FADES); how many entries each family spoke on.

## 7. Database access

The thirteen weeks' entry days only, 09:15 to 10:00: `gex_cycle_history` (pin, walls), `gex_strike_v2` and `gex_run_v2` (gamma sign, price), `option_chain_snapshots` (open interest at the wall strike only), `index_futures_snapshots` (basis), `futures_oi_eod` (the two sessions before), `market_breadth_intraday`. All are tables and columns earlier S110 scripts already read. Printed: counts, states and rupees of the stored results. Light reads; they may run in market hours under the box rule as it stands. No Q1-R day is in the period.

## 8. Expectations, written before any read

1. Gamma will say FADES at most entries (positive gamma was 38 of 41 on NIFTY and 20 of 29 on SENSEX at the entry sheet), so scores lean negative.
2. Structure will speak on fewer than half the entries (pin and walls start in early October).
3. Futures will say nothing on more than half the entries (official open interest starts 1 Sep, and the class needs two sessions).
4. On at least one index the CARRY group will be "too few".
5. So the verdict is MIXED. The engine puts READS at about one chance in six.

## 9. Limits

46 entries an index, seen before for this rule. Four families give few distinct scores. The size rule is one choice among several fair ones. Breadth's reliability over the period was never verified (V-BRD). The futures class is one session old at the entry. Tape is left out by ruling. A favourable result here licenses only a forward test.
