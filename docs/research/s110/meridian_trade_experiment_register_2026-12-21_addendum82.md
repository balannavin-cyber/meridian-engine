# MERIDIAN TRADE experiment register — addendum 82 (Mon 21 Dec 2026, 07:25 IST, read from the clock)

**PM-1 stage 2: result. EXPLORATORY, used weeks. A lead is a reason to test forward; it is not a finding or a rule.**

Run: `run_pm1_stage2.py` v1, box on `86198ad` (PR #95), 07:22 IST, files only. The six stage 1 files were the
registered ones. Full table: `runtime/s1/PM1-S2-table.txt`, sha256 `8ddd69897bafc6172d170b03b75cfd12455db52b7c6db43b4a85a08e00fbe73d`.

## 1. One check failed, and what it means

"Every point type is one of the nine": NO on both indices; exit 1. The frozen text lists EOS-3, EOS-2 and EOS-1. A
position entered with four sessions left has a close with four sessions ahead, so an EOS-4 exists: 13 NIFTY and 16
SENSEX observations. The engine's text missed it. Those 29 observations are in no comparison. The nine listed types
were run exactly as frozen. Nothing is rerun and no type is added after the result; EOS-4 is recorded as not examined.

## 2. The chance reference

| | Real | Shuffled median | 95th percentile | Largest of 200 |
|---|---|---|---|---|
| Both-index leads, of 279 cells | **6** | 1 | 3 | 5 |
| One-index leads (information only) | 58 | 36 | 47 | |

Frozen verdict: **more both-index leads than the shuffles' 95th percentile.**

A caution the shuffle does not cover: it shuffles each point type on its own, so it does not allow for one position
appearing at P25, P50 and GB. Three of the six leads are one reading (C1) at those three point types. Counted by
reading, four readings earn a both-index lead.

## 3. The six both-index leads (share MUCH WORSE, favourable state / adverse state)

| Point | Reading | NIFTY | SENSEX | Had the adverse state been closed there, net rupees (NIFTY / SENSEX) |
|---|---|---|---|---|
| P25 | C1 first 45 minutes of the day: SUPPORTS / AGAINST the position | 9 % / 39 % (33, 23) | 29 % / 67 % (31, 21) | +14,763 / +55,693 |
| P50 | C1, the same | 0 % / 36 % (22, 14) | 24 % / 60 % (21, 10) | +11,341 / +28,601 |
| GB | C1, the same | 15 % / 38 % (13, 16) | 24 % / 59 % (17, 17) | +7,921 / +29,069 |
| GB | R9 volatility at the position-side wall since entry: UP / DOWN | 6 % / 50 % (17, 12) | 35 % / 67 % (17, 12) | +14,762 / +23,314 |
| GB | R14 price against the previous close: with / against | 17 % / 21 % (18, 28); IHV 52 / 11 | 28 % / 56 % (18, 25) | −7,733 / +41,391 |
| EOS-2 | R15 five-session return: with / against | 0 % / 50 % (32, 18) | 19 % / 47 % (21, 19) | +14,603 / +21,460 |

Figures in brackets are positions in each state. The rupee figures of one reading at different point types overlap
and are not to be added. NIFTY's 0 of 32 and 0 of 22 are cleaner than a base rate of 16 % makes likely (about 0.4 %
and 2 %); among 558 states looked at some such cells are expected, and they are flagged, not trusted.

## 4. The other questions

- **Economics alone:** no both-index lead; 16 one-index. SENSEX at the close before expiry (EOS-1): index near the
  sold strike 46 % MUCH WORSE against 7 % far (28, 27); closing the near ones there, net +34,844.
- **Board structure** (gamma sign, net over gross, concentration, wall cover, wall move, corridor, flip): no both-index
  lead. Wall cover runs against the engine's expectation on NIFTY (COVERED is the worse state at P25 and GB).
- **Question 3** (inside both halves of the distance split): 14 cells. The five-session return on both indices at P25
  and on SENSEX at EOS-2; skew at the sold strike high is the worse state in four cells across the two indices.
- **Question 4:** pair (i) "adds" in two NIFTY cells with very small counts and in no SENSEX cell; pairs (ii) and
  (iii) add nothing.

## 5. Expectations (frozen text, section 8)

| # | Expectation | Result |
|---|---|---|
| 1 | Five or fewer both-index leads; unknown whether above chance | **Wrong by one** (6), and above the 95th percentile |
| 2 | E4 earns a lead at EOS-1 in at least one index | **Held** (SENSEX) |
| 3 | UNCOVERED has the higher MW share at P50 in both indices | **Wrong.** NIFTY 0 % against COVERED 15 %; SENSEX 25 % against 24 % |
| 4 | Rules SAME SIDE has the lower MW share at P25 and P50 in both | **Not held.** NIFTY yes on 5 positions; SENSEX no |
| 5 | No candle reading earns a both-index lead | **Wrong.** C1 earns three |

## 6. What it says, and does not say

Every both-index lead but one is a reading of **direction against the position**: the day's first 45 minutes, the
price against the previous close, the five-session return. The Board's structure readings did not separate. The
first-45-minutes reading was the operator's proposal of 20 Dec (05:57 IST) and the engine expected nothing from it.

It does not say a rule would have made money: the cells were found among 279 on the thirteen used weeks, and the six
are partly the same positions. The next step is one fixed rule tested on weeks not used here.
