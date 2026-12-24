<!-- pk: lane=data; git=meridian-engine:docs/research/data/DATA1_report_to_engine_2026-12-24.md -->

# Data lane to the engine: DATA1 report (Thu 24 Dec 2026)

**Status: final for DATA1.** Documents, code and read-only checks. Nothing built; no reserved index-day touched. Three small checks remain (section 5); no ruling below waits for them.

## 1. The answer

One series for every front-expiry chain dimension from 1 Apr 2025 is possible with data we already hold; nothing has to be bought beyond the Fyers plan. One new solve, on last trades, gives gamma, DEX and volatility together. By the Fyers documentation, breadth can also be rebuilt from 1 Apr 2025; a probe of about ten names confirms it first. The proof needs one Fyers pull of about two hours first.

## 2. Corrections to the brief

1. **The futures hole of 30 Oct to 29 Nov is already filled** (futures lane, 8 Dec, `futoi_e5_load_record_2026-12-08.md`). A count closes it.
2. **`hist_option_greeks_1m` cannot be the base for DEX.** Front expiry only, no expiry days, time in whole days, no forward. The new solve replaces it.
3. **`fyers_chain_bars_1m` is 30 Mar to 28 Aug 2026**, front, next and month-end expiry, plus SENSEX 16 to 19 Nov. With the older table and the snapshots there is no gap in the front expiry; the next expiry has one (section 5).
4. **The stored 5-minute chain is usable from 26 Aug, not 24 Aug.**
5. **`gamma_metrics`:** both records were right when written; a 90-day deletion job removed the early rows.
6. **"One method" means recomputing 25 May to 26 Nov too:** V2 uses the vendor's gamma, which does not exist before March 2026.

## 3. What the engine is asked to decide

| # | Question | Recommendation |
|---|---|---|
| R1 | READ-2's hold-out (25 May to 21 Aug 2026), inputs built last | Prove on October 2026; build the hold-out stretch last, on your separate word |
| R2 | **No action.** Expiry-day history in the older year: approved by the operator, 24 Dec 18:07 IST ("Yes go ahead") | For the record: this lane's own tables, last 30 minutes marked and unused |
| R3 | Which flip | Repriced flip on our own volatility, as its own column; otherwise none |
| R4 | Read grant for the box role on `fyers_chain_bars_1m` | Temporary, removed after the extraction |
| R5 | Plan v0.2 with its gates and pass lines (`DATA_plan_v0.1_2026-12-24.md`, section 5) | Accept or change before any comparison is run |
| R6 | A new table for the pulled bars, about 1.1 GB, so the box can read them (plan, section 4) | Yes; the lane sends the DDL. Dropped after the gates, except the 31 Aug to 22 Sep part |

## 4. For the engine's own registers

- Add the lane's row to `STREAMS.md` and the PK Protocol table; neither has it yet.
- Project knowledge is over the protocol's 90 % stop. This lane added three short files because the brief ordered them, and adds no more until the engine prunes.
- `.gitignore`: add `!docs/research/data/`.
- Data Inventory section 12: futures rows and span, the chain table's span, and the dropped post-close bars (loaded for futures on 8 Dec; still missing for the chain, outside our 15:10 grid).
- TD-DATA1-NEW-1 to 6 are in the register.
- Dependencies held by the futures lane: the Fyers loaders have no git home (TD-FOI1-NEW-2), and the loader password is recorded as not rotated (TD-FOI1-NEW-1).

## 5. Results of the checks (operator's runs, 24 Dec, by 18:07 IST)

| Check | Result |
|---|---|
| Chain, older year (S06) | 247 NIFTY and 246 SENSEX days; OI on every leg counted. No front chain at 11:00 only on SENSEX 5 Jun 2025, and on 21 Oct 2025 (Muhurat, bars begin 13:45) |
| Fyers chain table (S15, S16) | 17,293,259 and 16,799,913 bars, equal to the load record; no empty OI |
| Own snapshots (S08) | From 26 Aug, 86 runs a day, **one expiry**; two from 23 Sep |
| Futures (S09) | 19, 19 and 17 sessions, no empty OI: count passed |
| `gamma_metrics` (S04) | First rows 10 and 12 Jun 2026, as the deletion job predicts |
| Expiry days without gamma (S05, S06) | 53 NIFTY, 52 SENSEX |
| Repriced flip as stored (S10) | Empty on 36 % (Oct) and 39 % (Nov) of rows. The cause was not looked for |
| Breadth (S11 to S13) | Daily closes full from 1 Aug 2025; stored averages complete only in Oct and Nov 2026 |
| Room (S03, L5) | Database 51 GB; PC 3.7 GB free |

**Two findings change the plan.** The next expiry has a hole, 31 Aug to 22 Sep 2026, which one more part of the same pull fills. SENSEX's next expiry is thin in the older year, so its front-less-next volatility may be missing on many days there.

**Still open:** S17 (depth of the next expiry), L6 (the pull's exact list; it also shows whether Prime is active, which the operator thinks it is), B1 to B3 (box room).

**For CTX-1 and the untested dimensions of addendum 122.** The older year will carry OI change at any strike, DEX flow and volatility on both indices. It has no pre-open chain: the previous session's last OI stands in, and gate G2b tests that. Quotes and tape cannot be rebuilt.

PR #117 was merged by the operator (`70d11f6`) before the engine's review. It holds documents only.
