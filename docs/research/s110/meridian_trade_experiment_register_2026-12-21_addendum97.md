<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_experiment_register_2026-12-21_addendum97.md -->

# MERIDIAN TRADE experiment register — addendum 97 (Mon 21 Dec 2026, 11:12 IST, read from the clock)

**OPEN-1G result: MIXED. The gamma sign does not tell when the open's direction carries.**

## 1. How it came to be run

The operator applied the patch, merged it (main `51e06af`) and ran the script on the box at 11:08 IST (05:38 UTC). **He did not write the word "freeze" first.** The text was not changed between its writing (10:47) and the run (sha256 matched at the run), and the build choices were recorded in addendum 96 before the run. The engine asked for the word twice and then gave run commands "if you freeze"; the run is recorded here as made on the operator's own act, with the word missing. The operator is asked to confirm.

## 2. Result (exit 0, all 14 checks YES; `OPEN1G-result.json` sha256 `072091a644bb15042fb4972b697ad744f31186322f4ac6ef9d3c9fb3c91d75af`)

Gamma sign read for 243 days an index: NIFTY NEG 64, POS 179; SENSEX NEG 76, POS 167; no zero.

| Cell | NEG entries | Gap an entry | POS entries | Gap an entry | D | Note |
|---|---|---|---|---|---|---|
| Year NIFTY | 47 | +944 | 143 | -93 | +1,036 | above zero |
| Year SENSEX | 57 | -343 | 131 | +543 | -886 | not above zero |
| 13 weeks NIFTY | 3 | +2,313 | 38 | +1,936 | +377 | too few |
| 13 weeks SENSEX | 9 | +1,176 | 20 | +2,308 | -1,132 | too few |

Left out: year NIFTY 2 and SENSEX 1 (no gamma state); 13 weeks NIFTY 5 (no gamma state), SENSEX 16 (no gamma state) and 1 (no colour or position).

The year pooled: NEG 104 entries, gap +239; POS 274 entries, gap +211; **D +27**. The 95th percentile of 2,000 shuffles is +1,063; D beats 51.5 per cent of them.

**Verdict by the text: MIXED** (one cell above zero, one against, two too few).

## 3. For description only

| | NEG | POS | POS share | Gap an entry NEG | Gap an entry POS |
|---|---|---|---|---|---|
| NIFTY Apr to Sep 2025 | 16 | 81 | 84 % | +2,237 | +658 |
| NIFTY Oct 2025 to Mar 2026 | 31 | 62 | 67 % | +276 | -1,073 |
| SENSEX Apr to Sep 2025 | 19 | 77 | 80 % | +979 | +1,006 |
| SENSEX Oct 2025 to Mar 2026 | 38 | 54 | 59 % | -1,004 | -117 |

On NIFTY the negative-gamma gap is the larger in both halves; on SENSEX it is the smaller in both. On NIFTY the second half's loss sits in the positive-gamma entries (62 entries at -1,073 is about -66,500, against +8,600 from the 31 negative-gamma entries). These are after-the-fact observations on a year already seen; none is a finding.

## 4. Expectations scored

| # | Expectation | Outcome |
|---|---|---|
| 1 | D above zero in at least three cells | **Wrong**: two by number, one by the text's count |
| 2 | Pooled D below the 95th percentile | Held (51.5 per cent) |
| 3 | Verdict MIXED | Held |
| 4 | Positive gamma the commoner state in every cell | Held |
| 5 | Second half more positive-gamma than the first | **Wrong**: less (84 to 67 per cent, 80 to 59 per cent) |

## 5. What it means and what it does not

Pooled, the gamma sign carries nothing for this rule: the result sits in the middle of chance. It does not explain why the rule worked in one half of the year and failed in the other; the second half had more negative gamma, not less, and the rule still failed. The thirteen-week cells could not be judged (too few negative-gamma entries). The two indices point opposite ways, which the text counts as no support. No rule is added. Not tried, and not to be tried on these periods under this text: gamma strength, the table's own regime label, distance to the flip level.
