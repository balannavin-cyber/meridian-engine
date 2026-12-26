# MERIDIAN TRADE — M2 structure-level coverage result

Written 2026-12-12 06:53 IST (read from the clock). Lane: engine (hub), S110.
Rule: `meridian_trade_m2_fixture_rule_2026-12-11.md` (frozen 11 Dec 12:37 IST, no amendments).
Q1-R: unreserved history only (NIFTY 24 Aug–26 Nov, SENSEX 24 Aug–30 Nov). Counts only. No price, spread or strike was read out. No new access-register entry needed.

## How it was run
Six pieces (the first single-pass file failed with "Unable to reach the server" in the SQL editor; cause not confirmed, a long single pass is the likely reason). NIFTY: 24 Aug–30 Sep, 1–31 Oct, 1–26 Nov. SENSEX: same three windows, last ends 30 Nov. Each piece rehearsed on synthetic data first (planted defects found: chain missing, leg missing, unusable quote). Stop time read from `expiry_contract_stop` (15:40 in this whole period). Pieces were added up by script (counts add; longest run is the max; "days all complete" adds).
NOT checked: the piece-1 NIFTY figures were typed from the operator's paste, not read from a file. Fixture-day and mark counts of the E1 "8+" row (6 marks, 3 fixture-days) are two days whose anchor fell in the last minutes of the session (2 marks each). I did not identify those dates.

## Population
- NIFTY: 64 trading days in the calendar, 1 with no chain run at all (an October day; the same October day shows for SENSEX), 63 with a valid anchor.
- SENSEX: 66 trading days, 1 no-chain day (same October day), 65 with a valid anchor.
- Strike step: NIFTY 50, SENSEX 100, on every day.
- **E2 (the second expiry) was not captured on most days before late September**: Aug–Sep, E2 formable on 6 of 27 days (both indices). From October on E2 is present every day.
- No leg-missing mark in the whole period (0 of every count). Every shortfall is chain-missing or unusable-quote.

## Coverage, complete share of marks (formed structures; all three fixtures summed)
E1 (front expiry):
- NIFTY: 0 days to expiry 97.7 % (44 unusable, 24 chain-missing); 1 day 100 %; 2–3 days 100 %; 4–7 days 99.9 %; 8+ days no formed days (6 marks).
- SENSEX: 0 days 99.1 %; 1 day 99.9 %; 2–3 days 99.3 % (longest gap 8 marks); 4–7 days 99.9 %.
By time left (E1): over 3 h 99.6 % (NIFTY) and 99.5 % (SENSEX); 1–3 h 100 %; 30–60 min 100 %; **last 30 min 96.0 % (NIFTY) and 96.9 % (SENSEX)**, all shortfall unusable quotes.

E2 (second expiry), share of formed marks:
- NIFTY: 99.9 % (7 unusable in 7,623 marks). The all-eligible share is 68.6–69 % only because E2 did not exist before late September.
- **SENSEX: 90.7 % for 8+ days to expiry (732 unusable of 7,854), 99.0 % for 4–7 days.** Longest non-complete run 77 marks (a whole day). Where it sits: Aug–Sep 5 formed days; October 14 formed days, 66 and 80 unusable (F2, F3), longest run 21; **November 15 formed days, 189 / 201 / 101 unusable (F1 / F2 / F3), longest runs 53 / 77 / 47**. It is getting worse, not better.
- SENSEX E2 by time left: over 3 h 92.1 %, 1–3 h 94.0 %, 30–60 min 90.8 %, last 30 min 91.7 %.

By fixture, E1 complete share: NIFTY F1 99.5, F2 99.5, F3 99.4; SENSEX F1 99.6, F2 99.4, F3 99.5. E2 SENSEX: F1 93.2, F2 90.1, F3 94.3.
Days with every mark complete (E1): NIFTY 49 of 63 (F1), SENSEX 52 of 65 (F1). SENSEX E2: only 5–11 of 65.

## What this means for the premium contract (inputs only; the contract is revised separately)
1. E1 fixtures are formed and priced well enough to support Premium Evolution: about 99.4 % of marks usable, no leg-missing, the weak spot is the last 30 minutes (about 96 %) and expiry-day (0 days) NIFTY 97.7 %.
2. NIFTY E2 is usable from October on. SENSEX E2 is not reliable for 8+ days and the unusable quotes are rising; the contract must either treat SENSEX E2 as a flagged lane or rest on E1 only.
3. History before about 22 Sep has no E2 for either index. Any pre-registered test that needs E2 starts in October.
4. The cause of the SENSEX E2 unusable quotes is NOT known. The usable-quote rule (bid > 0, ask >= bid, spread at most 0.20 or 5 % of mid) counts a wide or zero quote as unusable; far-month SENSEX options may simply trade wider. That is a guess, not a finding. A counts-only split (zero bid vs wide spread) would tell, and needs no price output.

Open: the operator has not yet confirmed the premium contract may rest on these numbers. Nothing here is a ruling.
