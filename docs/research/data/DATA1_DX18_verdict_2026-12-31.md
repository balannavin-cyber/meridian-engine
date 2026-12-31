# DX-18: why our net sign and the old gamma table's part in September and October 2025: the result

Data lane (MR-DATA), session DATA1. Run on Thu 31 Dec 2026, 17:26 to 19:16 IST, once, production box, read-only, `~/data1-code` at `fddea12`, script `data1_dx18.py` (`260f0597...`), under the page `DATA1_DX18_test_2026-12-31.md`. The whole output: `DATA1_DX18_output_2026-12-31.txt`, 167 lines, sha256 `218fa0dce30a8ef2a34cb8f0eecb2fbdb46fa896d113688a5dce626422667dcd`. The contamination register was read just before: one entry in the period, breadth only.

## 1. The verdict

**THE ROADS DISAGREE, row 5 in both months. L4 stays. Accepted by the engine as it fell, 31 Dec 2026, 19:49 IST; DX-18 is closed**, without condition since 20:38 IST, when the engine had read the whole output. No line was moved.

| Same sign, % | R0, as stored | F, our forward in the old method | B, the 6.5 % forward in our method | L, the last bars in the old method | FL | D, the control |
|---|---|---|---|---|---|---|
| September 2025, 1,043 readings | 76.2 | 100.0 | 81.7 | 76.4 | 100.0 | 51.0 |
| October 2025, 989 readings | 80.2 | 100.0 | 84.7 | 80.5 | 100.0 | 51.2 |
| Share cured, September and October | | 100, 100 | 23, 23 | 1, 2 | 100, 100 | misses by 25 and 29 points; 2 needed |

What had to hold, held: the page's sessions, readings and same signs came out again exactly; our method on our own forward gave our stored net on all 14,509 readings.

## 2. On record, as measured

1. **The writer of the old table is known.** `backfill_gamma_metrics_PRE_TD-NEW-3.py`, on the stored bars, gives the stored figure within 0.1 % on every ordinary reading of all twelve months. It takes the spot at a flat 6.5 % a year in place of a forward from prices.
2. **It is not the contracts.** Taking each contract's last bar in place of the last minute's cures 1 and 2 %.
3. **The flat forward is needed for the gap and is not enough by itself.** With our forward in both methods, the signs agree on every reading of the two months. With the flat forward in both, they still part on 18.3 and 15.3 %. So the old method also reacts to that forward much more than ours does.

## 3. Not a finding

- **Likely, not tested:** the old method solves each option's volatility by itself on the wrong forward, which pushes calls and puts at one strike apart in opposite directions; ours averages the two, so much of the error cancels. **No test of this** (*engine*): it would explain a table that is being replaced, on months that have all been seen.
- **Shown without a line, and it decides nothing:** with the traded future in the old method, on days on which it expires with the option, the signs agree on 99.6 % of 256 readings in September and on all 191 in October. It is the only look that does not rest on our forward.
- **None of this says that our sign is right.** It says where the two methods part.

## 4. What follows (*engine*)

- **No new study takes net gamma or its sign from `hist_gamma_metrics`.** Where an older one did, its result carries the note "DX-18: flat 6.5 % forward"; the engine puts it there. The note goes on results from all twelve months: the disagreement goes with the distance between the two forwards (*engine, 20:38 IST, a caution and not a finding*).
- **For the rebuilt series L1 stays as it is:** net sign is not usable by itself.
