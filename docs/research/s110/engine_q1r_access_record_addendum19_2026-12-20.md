# Q1-R access register — addendum 19 (20 Dec 2026)

**Written:** Sun 20 Dec 2026, 07:49 IST, read from the clock (engine lane, S110), **before** the read below is run.

| Field | Entry |
|---|---|
| Purpose | PM-1 stage 1, part 1 (experiment register addendum 69) |
| Tables | `public.gex_cycle_history` (24 Aug onward; rows exist from 5 Oct) and `public.market_spot_snapshots` (from 8 Aug, for the candles' look-back), read-only through `bin/roq.sh` on the production box, run by the operator |
| Days | to **26 Nov 2026 (NIFTY)** and **30 Nov 2026 (SENSEX)** |
| Reserved index-days inside that range | **none**. The query's upper bound is the window end; later rows are discarded; `refuse_reserved` is called on every moment's day |
| What is printed | counts, states, and distances in per cent of the index. **No strike, wall, flip level or index level is printed.** The evidence file, which holds them for free days only, stays on the box |
| Operator's word | 07:43 IST: "Freeze. Go ahead" |
