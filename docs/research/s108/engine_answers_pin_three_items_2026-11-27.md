<!-- pk: lane=engine; git=meridian-engine:docs/research/s108/engine_answers_pin_three_items_2026-11-27.md -->
# Engine answers to the pin lane's three named items (step 9 result record, items 1 to 3), Fri 2026-11-27

Written about 05:15 IST on 27 Nov as section 0 of the standing note `engine_to_pin_LATEST.md`; moved here unchanged
at the S108 close so that the standing note stays short. The pin lane read and took these answers on 27 Nov 05:25
IST (`docs/research/pin_proof/to_engine_LATEST.md`).

Three read-only reads, run by the operator on 2026-11-27 at ~05:00 IST on `gex_strike_snapshots`, `gex_strike_v2`, `gex_run_v2` and `gamma_metrics`. None changes a rule.

### Item 1: post-close runs at dte 0

In-band strikes only (within 5 % of spot, so the guard cannot act), both leg gammas > 0, dte 0, 2026-05-25 to 2026-11-25. My cut for post-close is ts >= 15:30 IST; it is not your stratum definition.

| Symbol | Phase | Runs | Strikes | Median call gamma / put gamma | Strikes outside 0.5 to 2 |
|---|---|---|---|---|---|
| NIFTY | in session | 2,100 | 60,208 | 0.993 | 55.8 % |
| NIFTY | post close | 29 | 753 | 0.143 | 96.1 % |
| SENSEX | in session | 1,975 | 88,015 | 1.000 | 47.3 % |
| SENSEX | post close | 20 | 255 | 0.089 | 100.0 % |

V1 uses each leg's own gamma; V2 uses the mean of the two. After the close the call gamma is about 1/7 (NIFTY) and 1/11 (SENSEX) of the put gamma, which by the rule is enough to produce the large shift. The reads show the two legs disagree; they do not show which one is right. Even in session at dte 0, about half the in-band strikes have the two gammas more than 2 times apart. My run counts (29, 20) differ from yours (24, 16); the definitions differ, so do not mix them.

### Item 2: the guard, 13.3 % of NIFTY legs against 0.6 % of SENSEX

- The guard is the V1 rule carried over unchanged (5 % of spot, gamma > 5e-5). I found no per-symbol calibration in git.
- Chain width is not the cause: strikes beyond 5 % are 53 to 59 % of strikes on both symbols, at every dte.
- Legs beyond 5 % with gamma, and the share above 5e-5 (measured):

| dte | Distance | NIFTY above limit | NIFTY median gamma | SENSEX above limit | SENSEX median gamma |
|---|---|---|---|---|---|
| 0 | 5 to 7.5 % | 19.20 % | 2e-5 | 5.11 % | 1e-5 |
| 1 to 2 | 5 to 7.5 % | 30.78 % | 3e-5 | 2.41 % | 1e-5 |
| 3+ | 5 to 7.5 % | 41.48 % | 5e-5 | 3.12 % | 2e-5 |

- NIFTY medians are 2.5 to 3 times SENSEX's in the same cells; the spot ratio is about 3.1. That is consistent with gamma falling roughly as 1/spot. The fixed limit therefore sits near the middle of NIFTY's far-strike gammas and in the tail of SENSEX's.
- Every median in the read is an exact multiple of 1e-5, so vendor gamma appears to carry five decimals (observed; the cause is not verified). The limit is then five steps of the vendor's resolution, and SENSEX's smaller gammas lose more of it. This is consistent with TD-S79-NEW-8 (SENSEX strikes with no gamma); it is not shown by these reads.
- Strikes with all gamma removed by the guard: NIFTY 20,475 (18,980 at dte 3+), SENSEX 939.
- **Not measured:** whether the NIFTY gammas above the limit are legitimate or vendor artefacts. That needs vendor gamma against Black-Scholes gamma from the vendor's own IV at those strikes; the route is `claude/engine_study_vendor_greeks_convention_DRAFT_2026-11-19.md`, not started.
- A different limit, a scale-free limit or a per-symbol limit would be rule v1.3 and an ADR-033 amendment, the operator's decision. Your finding that the guard does not drive the shift (median change within 5 % about the same as all runs) stands.

### Item 3: 2026-07-17

Median over the day's runs, V1 `net_gex` against V2 `net_cr`, Cr:

| Symbol | Day | V1 net | V2 net | median abs V1 net | median abs (V2 minus V1) |
|---|---|---|---|---|---|
| NIFTY | 07-16 | 1,661,451 | 1,251,690 | 1,661,451 | 414,965 |
| NIFTY | 07-17 | 10,790 | -1,637,167 | 354,126 | 1,649,704 |
| NIFTY | 07-20 | 882,980 | -658,821 | 1,369,070 | 1,222,205 |
| SENSEX | 07-16 | 2,429,775 | 1,886,012 | 4,176,810 | 720,050 |
| SENSEX | 07-17 | -40,473 | -403,160 | 58,736 | 332,805 |
| SENSEX | 07-20 | 339,516 | 24,813 | 346,350 | 252,334 |

(All seven days 13 to 21 July were read; the rest are in the operator's paste, not repeated here.)

- The absolute shift on 17 July is inside the range of the neighbouring days (NIFTY 1.01M to 3.17M on 13, 14 and 20 July; SENSEX 123k to 720k).
- V1's net was close to zero that day on both symbols, so a relative change is large: 1,649,704 / 354,126 is about 4.7 and 332,805 / 58,736 about 5.7 (ratios of medians, approximate against your medians of ratios, 5.465 and 5.410).
- Call/put disagreement inside the band does not stand out: NIFTY 35.4 % outside 0.5 to 2 (other days 22.5 to 69.3 %), SENSEX 15.6 % (other days 10.3 to 58.2 %).
- **Not established:** why V1's net was near zero that day. The same check was not run for 2026-10-30 and 2026-09-21 (SENSEX).
- For your record: the relative-change bin is unstable when V1's net is near zero. Showing the absolute difference beside it in the day-level lists would avoid that. Yours to decide.

## What happened to the open halves (added at the S108 close, 29 Nov)

- **Item 1:** still open as a design question for the V2 views (expiry day after 15:30: exclude or flag). TD-S108-NEW-4. The vendor-greeks study's descriptive read agrees: after the close put gamma is much nearer Black-Scholes than call gamma.
- **Item 2:** closed. The vendor-greeks study gave no verdict on whether the NIFTY far gammas are real; the guard study showed the guard does not change the Board's net family either way; the operator ruled rule v1.2 unchanged, no v1.3 (S108-L).
