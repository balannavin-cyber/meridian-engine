<!-- pk: lane=data; git=meridian-engine:docs/research/data/DATA1_W1_verdict_2026-12-28.md -->
# DATA1: gate W1, the walls on our own window. PASS, three groups of three. 28 Dec 2026

**Scope:** NIFTY, 2 to 13 November 2026, Fyers bars, stored spot; the window from our own ATM IV, against the stored walls. Run once, 28 Dec, 20:13:23 to 20:17:36 IST, exit 0, `data1_wallvol.py` sha256 `73f66848...`, `data1_build.py` `64f589d3...`, checkout `b971071`. Output: `DATA1_W1_output_2026-12-28.txt`.

| Group | Verdict | Judged of expected | Both walls the same (98 %) | From 10:00 | Control | Misses |
|---|---|---|---|---|---|---|
| Front, ordinary days | **PASS** | 497 of 497 | 99.40 % | 99.77 % | 11.92 % | 3 |
| Front, expiry days | **PASS** | 138 of 138 | 100.00 % | 100.00 % | 1.45 % | 0 |
| Next | **PASS** | 639 of 639 | 98.44 % | 98.59 % | 51.49 % | 10 |

The engine's reading rule, set before the run: a group with under 90 % of its expected runs judged is INCONCLUSIVE. All three are at 100 %; no run lacked a stored window.

**What follows:** limit 3 of the step 5 proposal is answered. The rebuilt walls need no new label.

**What the PASS does not say**

1. **Next passes narrowly:** 10 misses; the line allows 12 of 639.
2. **All 13 misses have one cause, the window:** with the stored window our open interest gives the stored wall each time. Ours reached further out and took in a larger strike (for the next expiry 26,000 or 25,700 for 25,000). The bars are not at fault.
3. **On expiry days the two windows are far apart:** median 60.57 %, largest 203.97 %. The walls agree all the same, on both days, because the largest strikes lay inside both windows. So the walls are proven there on two days, the width of the window is not. The script shows the size of the gap, not its direction. The window's formula, spot and days to expiry are the same on both sides, so the gap lies in the ATM IV. LIKELY, not shown: ours runs on the seconds to the contract's stop, the stored one on the vendor's figure. Open item DX-17.

**Engine, 28 Dec 2026: PASS ACCEPTED, all three groups.** Points 1 and 3 are binding limits (plan, section 19.1).
