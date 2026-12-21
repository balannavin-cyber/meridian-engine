<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_OPENREAD2F_seller_forward_v0.1_FOR_FREEZE_2026-12-21.md -->

# OPEN-READ-2F: the Open Read, asked as a seller, on new mornings only. v0.1 FOR FREEZE

Engine lane, Mon 21 Dec 2026, 14:27 IST (read from the clock). Asked for by the operator at 14:26 IST ("yes"). **Not frozen until the operator writes "freeze". No code written, nothing read.**

Exploratory. It adds no rule and authorises no trade. ENTRY-1, ENTRY-1F, the 2 x stop and Q1-R are untouched. Nothing on the thirteen weeks of OPEN-READ-1 is dropped, turned round or reweighted.

## 1. The question, in plain words

We sell on the side the first 45 minutes favoured (a green candle sells puts, a red one sells calls). A seller does not need the morning move to keep going. He needs it **not to be reversed** before expiry.

**At 10:00, does the read say the opening move will hold to expiry, or be reversed?** Each morning's read is written down before anyone knows the answer, and scored weeks later.

## 2. The read: OPEN-READ-1 unchanged, renamed

The read is OPEN-READ-1's (text sha256 `b0c72c44eaa290c877ff3545c65ba195d1ca387dd7678eb87dfcd9b2b4014dfd`), sections 2 to 5, with nothing changed but the names:

- the candle and its side: as OPEN-1 section 2;
- the window 09:15 to 09:55, rows stored by 10:00 only;
- the one size rule (larger than the window's own median step; fewer than four rows is no read);
- the four families (gamma, structure, futures, breadth) and **their directions exactly as frozen**. CARRIES is renamed **HOLDS**, FADES is renamed **REVERSES**;
- the score (HOLDS less REVERSES, -4 to +4) and the three groups: **HOLD-READ** (+1 or more), **REVERSE-READ** (-1 or less), **NO READ** (0).

The descriptions in register addendum 100 (structure pointed the opposite way; futures the claimed way) are **not used**. No direction is turned round because of them.

## 3. Which mornings

An **entry** is a trading morning, per index, that meets all of these:

1. the index-day is **confirmed free** by the hub in the Q1-R record before the writer runs that morning (not "expected"; confirmed);
2. the index has 1 to 4 sessions left to its nearest weekly expiry (as OPEN-1's entries);
3. the candle is GREEN or RED (NONE is counted, not an entry);
4. the morning is after this text is frozen.

**No input is read from a reserved index-day.** The futures family takes its class from the two previous sessions: if either of those is reserved for that index, the family says nothing for that entry. No other family reaches outside the entry morning.

## 4. The writer (what runs each morning)

A small script on the box at **10:05 IST** on every trading day. For each index whose day is confirmed free it reads 09:15 to 10:00 only and writes one line: date, index, sessions left, candle colour, each family's word, the score, the group, and the count of rows left out as stored after 10:00. **It reads nothing after 10:00 and writes no result.**

Each line carries the sha256 of the line before it, so no line can be changed later without breaking the chain. The day's last hash is printed in the job log. It runs at lowest priority under the memory cap, like OPEN-1X. **Running at 10:05 in market hours needs the operator's ruling** under the box rule, given separately from "freeze".

## 5. The outcome (fixed now)

For each entry, from the one-minute index snapshots:

- **HELD**: at the planned close (13:30 IST on the expiry day) the index is on the candle's side of the morning's open (above the 09:15 open after a green candle, below it after a red one).
- **REVERSED**: otherwise.

The outcome is read once, at scoring, and only for entries whose whole holding period (the entry morning to the planned close) is on index-days that may then be read. An entry that still touches a reserved day at scoring is counted and left out.

## 6. The claim and the judgement (fixed now)

D = the share HELD in HOLD-READ less the share HELD in REVERSE-READ. **The claim: D is above zero.**

Chance reference: both indices pooled, D against the same D with the groups shuffled among the entries of the same index, 2,000 shuffles, seed 20261221.

| Verdict | When |
|---|---|
| **READS** | D above zero on both indices, and the pooled D above the 95th percentile of its shuffles |
| **DOES NOT READ** | D at or below zero on both indices |
| **MIXED** | anything else, said plainly |

An index with fewer than 8 entries in HOLD-READ or REVERSE-READ is "too few": it counts as not above zero for READS and is not counted against.

Shown for description only, never used to change the read: the share HELD at each score; each family alone (its own HOLDS less REVERSES); the share HELD over all entries.

## 7. When it is scored (fixed now)

Group sizes come from the written reads alone, so they may be counted at any time without looking at an outcome. Scoring runs **once**, at the first of:

1. both indices have at least 8 scorable entries in HOLD-READ and in REVERSE-READ, and the Q1-R look (early February 2027) has been made;
2. **Fri 30 Apr 2027**: scored on whatever exists, "too few" stated where it applies.

No outcome is read before then, and there is no interim look.

## 8. Expectations, written before any morning

1. Gamma will say REVERSES at most entries, so scores lean negative.
2. While Q1-R holds, NIFTY will have few entries (NIFTY 22 Dec is reserved, and 24, 28 and 29 Dec are expected to be).
3. Over all entries the share HELD will be between 45 and 65 per cent.
4. Scoring will come by the 30 April date, not by the count.
5. The verdict will be MIXED. The engine puts READS at about one chance in six.

## 9. Limits

- Entries in the same expiry week share an ending, so they are not independent; the shuffle does not allow for this.
- The four families and their equal weights were chosen before the thirteen weeks were seen and are kept for that reason; the engine noted afterwards that adding disagreeing families cancels (hand-over addendum 2, section 5). This test checks the read as frozen. It does not search for a better one.
- HELD looks only at where the index ends, not at a stop on the way. A seller can be stopped out and still see the move "held" at the close.
- Which days are free is set by the expiry lane, not by this test, so the sample is whatever the reservations leave.
- A favourable result licenses a longer forward run, not a rule.
