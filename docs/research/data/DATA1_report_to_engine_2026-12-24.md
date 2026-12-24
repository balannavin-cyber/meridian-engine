<!-- pk: lane=data; git=meridian-engine:docs/research/data/DATA1_report_to_engine_2026-12-24.md -->

# Data lane to the engine: DATA1 report (Thu 24 Dec 2026)

**Status: complete except section 5, which waits for the operator's read-only checks. To be relayed once section 5 is filled.** Documents and code only so far. No database read, no build, no reserved index-day touched.

## 1. The answer

One series for every chain dimension from 1 Apr 2025 is possible with data we already hold; nothing has to be bought beyond the Fyers plan. One new solve, on last trades, gives gamma, DEX and volatility together. By the Fyers documentation, breadth can also be rebuilt from 1 Apr 2025; a probe of about ten names confirms it first. The proof needs one Fyers pull of about an hour first.

## 2. Corrections to the brief

1. **The futures hole of 30 Oct to 29 Nov is already filled** (futures lane, 8 Dec, `futoi_e5_load_record_2026-12-08.md`). A count closes it.
2. **`hist_option_greeks_1m` cannot be the base for DEX.** Front expiry only, no expiry days, time in whole days, no forward. The new solve replaces it.
3. **`fyers_chain_bars_1m` is 30 Mar to 28 Aug 2026**, front, next and month-end expiry, plus SENSEX 16 to 19 Nov. With the older table and the snapshots there is no gap in the chain.
4. **The stored 5-minute chain is usable from 26 Aug, not 24 Aug.**
5. **`gamma_metrics`:** both records were right when written; a 90-day deletion job removed the early rows.
6. **"One method" means recomputing 25 May to 26 Nov too:** V2 uses the vendor's gamma, which does not exist before March 2026.

## 3. What the engine is asked to decide

| # | Question | Recommendation |
|---|---|---|
| R1 | READ-2's hold-out (25 May to 21 Aug 2026), inputs built last | Prove on October 2026; build the hold-out stretch last, on your separate word |
| R2 | Expiry-day history needs the operator's explicit approval (R1-24, R1-28) | Approve for this lane's own tables, last 30 minutes marked and unused |
| R3 | Which flip | Repriced flip on our own volatility, as its own column; otherwise none |
| R4 | Read grant for the box role on `fyers_chain_bars_1m` | Temporary, removed after the extraction |
| R5 | Plan v0.1 with its gates and pass lines (`DATA_plan_v0.1_2026-12-24.md`, section 5) | Accept or change before any comparison is run |

## 4. For the engine's own registers

- Add the lane's row to `STREAMS.md` and the PK Protocol table; neither has it yet.
- Project knowledge is over the protocol's 90 % stop. This lane added three short files because the brief ordered them, and adds no more until the engine prunes.
- `.gitignore`: add `!docs/research/data/`.
- Data Inventory section 12: futures rows and span, the chain table's span, and the dropped post-close bars (loaded for futures on 8 Dec; still missing for the chain, outside our 15:10 grid).
- TD-DATA1-NEW-1 to 4 are in the register.
- Dependencies held by the futures lane: the Fyers loaders have no git home (TD-FOI1-NEW-2), and the loader password is recorded as not rotated (TD-FOI1-NEW-1).

## 5. Results of the checks

Waiting. S01 to S16 (Supabase), L1 to L5 (Local), B1 to B3 (box). None touches a reserved index-day, so none needed an access entry.
