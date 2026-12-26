<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/MR_DATA1_brief_and_session_prompt_2026-12-24.md -->

# Data lane (MR-DATA): brief, and the prompt for session DATA1

Engine lane (project manager), Thu 24 Dec 2026, 17:12 IST. Asked for by the operator at 17:10 IST: "Why dont you spawn a Data Fix lane and let them fix it with your gudance and management". Opened on the operator starting its first chat with the prompt in section 6.

## 1. What the lane is for

To lengthen and firm up MERIDIAN's **history**, so that every dimension the engine tests can be read over one long period by one method. Today the chain reads, gamma, DEX and volatility can be tested together on thirteen weeks (24 Aug to 26 Nov 2026). The target is about twenty months, from 1 Apr 2025.

It is not the fix lane. The fix lane repairs live defects (`claude/fix/`). This lane rebuilds past data and proves each rebuilt series before anyone uses it. It does no strategy research and changes no frozen rule.

## 2. The target, dimension by dimension

"Computed" means worked out from trade prices and open interest, not taken from the vendor.

| Dimension | Held today | Target |
|---|---|---|
| Chain price, OI, volume per strike | 24 Aug 2026 on (5 min); older year in `hist_option_bars_1m` (1 min, OI 99.9 % filled); Fyers chain bars (`fyers_chain_bars_1m`, about 34 million rows, span not read; `fyers_chain_bars_3m` 1 Jun to 28 Aug 2026); a 5-minute archive `historical_option_chain_snapshots` | One readable series from 1 Apr 2025, with its source named on every row |
| Bid and ask quotes | 24 Aug 2026 on | No change. Not recoverable before that; never invented |
| OI change since the open, walls, corridor, max pain | 24 Aug 2026 (walls 5 Oct) | From 1 Apr 2025, computed |
| DEX book and flow | 24 Aug 2026, Board shows today only | From 1 Apr 2025, computed, with our own delta from the solved IV (`hist_option_greeks_1m`) |
| Gamma per strike; net, gross, sign, flip; pin, lead, concentration | New method 25 May to 26 Nov 2026 and live from 1 Dec; older method Apr 2025 to Mar 2026 (net only); nothing per strike before 25 May 2026 | One method from 1 Apr 2025. The new method's quantities recomputed for the older periods |
| ATM IV, skew, front against next expiry, expected move | 24 Aug 2026 | From 1 Apr 2025, computed |
| Futures price, basis, intraday OI | Fyers 1-minute bars 31 Jan 2025 to 27/29 Oct 2026; live from 30 Nov 2026 | The hole of 30 Oct to 29 Nov 2026 filled if Fyers can still supply it; else registered as lost |
| Breadth | From Feb 2026 with two bad stretches (27 Mar to 23 Apr 2026, registered; 4 Jun to about 10 Jul 2026, frozen averages, not registered); daily table last seen not updated since 4 Dec | Rebuilt clean from stock candles as far back as a vendor gives them, or the engine is told it cannot be done and breadth is dropped as a dimension |
| Tape | From about 23 Nov 2026 | No change. Not recoverable |

## 3. Order of work

1. **Read what is held** (counts and spans only): `fyers_chain_bars_1m` by month and index; `historical_option_chain_snapshots` by month; `hist_option_greeks_1m`; `gex_strike_snapshots`; `gamma_metrics` (the inventory and the assumption register disagree on its first row); what the Fyers stock-history service allows on the operator's plan.
2. **Chain-derived series for the older periods**, one at a time, in this order: OI change and walls; gamma per strike and its totals; DEX; volatility. Each is built for one index and one month first.
3. **The gate on every series, before any more is built:** on days where both the rebuilt figure and the live or stored figure exist, they must agree within a tolerance written down before the comparison. A failed gate is recorded and not loosened; the build stops and the engine is told.
4. **Breadth**, after step 1 says how far back stock candles go.
5. **Futures hole**, 30 Oct to 29 Nov 2026.

Nothing rebuilt is used by research until the engine has accepted its gate.

## 4. How it works with the engine

- The engine sets the order and accepts each series. The lane executes and reports: one overall report per stopping point, not a stream.
- The lane proposes; the engine reviews; the operator applies. The operator runs all SQL and all git. New tables, grants and merges to `main` go through the engine.
- Rebuilt data goes in **new tables or files with their own names and a source stamp**. No stored vendor row is changed. No existing table is overwritten.
- Code goes as `git format-patch` files with a sha256, applied on Local in `C:\GammaEnginePython`, merged by a pull request with "Create a merge commit". Every patch has a test that can fail for the reason it names.
- IDs: items are `DX-nn`. New findings are `TD-DATA<n>-NEW-k`. The engine mints any ADR or ENH.
- An item that is a live defect goes to the fix lane through the engine; it is not fixed here. Two are known now: the daily breadth table that stopped on 4 Dec, and the missing writer for official VIX closes (FX-10).

## 5. Rules that bind the lane

- **Q1-R (frozen until the look in early February 2027).** Reserved index-days are each expiry day from 1 Dec 2026 to 29 Jan 2027 and the two sessions before it with the same front expiry; NIFTY 27 and 30 Nov are also reserved. On a reserved index-day a read may return counts, times, statuses and flags only. Every such read is sent to the engine first, to be entered in the access register before it runs. **The simple course: build nothing for any day after 26 Nov 2026 (NIFTY) or 30 Nov 2026 (SENSEX) until February.**
- **Frozen research is not touched:** ENTRY-1, RAND-1, Q1-R, the tape pre-registration, and every frozen experiment text.
- **Secrets:** none in chat or git. Never `cat`, `grep` or trace an env file. Never print a `psql` command line or a column that can hold a secret.
- **Box:** jobs under `ulimit -v 700000`, at low priority; no heavy database read 08:30 to 15:40 IST on trading days unless the operator allows it after a resource check; a long read waits for the quiet part of each 5-minute cycle, as `run_chain_store.py` does; one job at a time.
- **Known traps in the old tables** (read `MERDIAN_Data_Inventory.md` sections 12 to 15 first): `hist_*` times before April 2026 are IST labelled as UTC; `hist_gamma_metrics.net_gex` is unscaled by 1e7; `hist_future_bars_1m` is unusable for SENSEX; the Fyers load drops bars from 15:30 to 15:39 from late July 2026; expiry days in the older gamma series are weak.
- **Commands** are given complete, with the machine and shell named; box steps start with `whoami; hostname; date`. Each SQL statement in its own block; the operator runs Supabase SQL himself. No placeholder that looks runnable. A "stop if" line stands alone before any push.
- **Figures and dates** are read or computed, never recalled. A gap is brought with a route to close it; "it cannot be done" is said only when nothing recovers it.
- Never name the reference product. No sub-agents unless asked.
- Speak simple English to the operator. Lead with the answer. Session close is when the operator says; never suggest ending or pausing; never mention rest.

## 6. Session DATA1: the prompt to paste into a new chat in this Project

```
You are the data lane (MR-DATA), session DATA1. The engine lane is your project manager.

Read first, in this order: claude/MERDIAN_PK_Protocol_v1.md; claude/MR_DATA1_brief_and_session_prompt_2026-12-24.md (your brief; it binds you); MERDIAN_Data_Inventory.md sections 12 to 15; claude/meridian_trade_experiment_register_2026-12-24_addendum119.md and addendum120.

Goal of DATA1 (one concern): the reading pass and the plan. No build.
1. For each row of the brief's section 2, state from the documents and code what is held, in which table, from when to when, and what is not known.
2. Give me the read-only checks that settle what is not known, in batches by machine, each statement in its own block. Counts and spans only. Mark any that touches a reserved index-day and send those to the engine first.
3. Check what the Fyers stock-history and expired-contract services allow on my plan, from their documentation, and say what that means for breadth and for the futures hole of 30 Oct to 29 Nov 2026.
4. Write the plan: for each series, the source, the method, the gate that proves it (with its tolerance written before any comparison), the size of the job, and the order.

Output, in claude/data/ and in git under docs/research/data/: a register DX-01 onward with a dated state for each item, and the plan. Then one report for the engine.

Do not start the documentation close until I say so.
```

## 7. Records

PK (binding, `claude/MERDIAN_PK_Protocol_v1.md`): lane=data; PK folder `claude/data/`; git mirror `meridian-engine:docs/research/data/` on `main`. Write only in your folder; new files carry the header; each record goes to git; no reference-product name. Project knowledge is near its limit: keep records short and few.

## 8. For the engine

Add the lane to `STREAMS.md` at the next update. Pass to the fix lane: the daily breadth table that stopped on 4 Dec, and the June to July 2026 breadth stretch to be registered as contamination.
