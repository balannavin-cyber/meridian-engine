#!/usr/bin/env python3
"""TD-S71-NEW-3 (raised S3 -> S2 by the engine, 30 Dec 2026): load_vix_history_rows must not depend on row order.

compute_volatility_metrics_local.load_vix_history_rows asked for limit=5000 with no order. PostgREST returns at most
1,000 rows, so with 1,957 rows in india_vix_history the percentile and the 1/3/5-day changes were computed on
whichever 1,000 rows the server returned first: right only by accident of physical row order, which any rewrite
(the FX-10 DDL's UPDATE of 175 rows is one) can move.

What the calculation needs, read from the code: compute_vix_percentile takes the last 252 rows dated on or before the
cycle's date; nearest_prior_history_value(date - 1, 3, 5 days) takes the newest row on or before each of those, and
all three lie inside those 252 rows. So the read is: rows dated on or before the cycle's date, newest first, limit
VIX_HISTORY_NEED (252), returned ascending.

The fake server below answers like PostgREST: at most 1,000 rows; WITHOUT an order clause it returns rows in a
shuffled physical order (as after a rewrite); with one it honours it, and it honours the filters.

What each cell would catch (CLAUDE.md rule 0):
  H1 with 1,957 rows in a shuffled physical order, the rows read are exactly the newest 252 on or before the cycle
     date, ascending                                                                              -- red on main
  H2 the eight stored columns' inputs agree with an oracle over the whole table: vix_percentile (and from it
     vix_percentile_regime and vix_context_regime) and prev 1/3/5-day values (from them vix_change_1d/3d/5d,
     vix_pct_change_1d and vix_interday_velocity)                                                 -- red on main
  H3 a row dated after the cycle's date is never read (a re-run of an older run_id)              -- red on main
  H4 the request carries order=trade_date.desc, trade_date=lte.<cycle date> and limit=252        -- red on main
Run: python3 tests/test_vix_history_read.py   (exit 0 PASS, 1 FAIL)
"""
import inspect
import io
import contextlib
import random
import sys
from datetime import date, timedelta
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.argv = [sys.argv[0]]
import compute_volatility_metrics_local as c  # noqa: E402

CAP = 1000
rnd = random.Random(11)


def history():
    rows, d = {}, date(2019, 1, 1)
    while d <= date(2026, 11, 26):
        if d.weekday() < 5:
            rows[d] = round(rnd.uniform(9.0, 40.0), 4)
        d += timedelta(days=1)
    return rows


HIST = history()
# the table read on 29 Dec held 1,957 rows; trim to that size so the cap bites exactly as it does live
HIST = dict(sorted(HIST.items())[-1957:])
AS_OF = date(2026, 11, 27)


class FakeSB:
    def __init__(self, rows):
        self.rows = dict(rows)
        self.calls = []

    def select(self, table, columns="*", filters=None, limit=None, offset=None, order=None, ascending=True):
        self.calls.append({"table": table, "filters": dict(filters or {}), "limit": limit, "order": order,
                           "ascending": ascending})
        if table != "india_vix_history":
            return []
        items = list(self.rows.items())
        for k, v in (filters or {}).items():
            if k == "trade_date" and str(v).startswith("lte."):
                bound = date.fromisoformat(str(v)[4:])
                items = [(d, x) for d, x in items if d <= bound]
        if order:
            desc = str(order).endswith(".desc") or (not str(order).endswith(".asc") and not ascending)
            items.sort(key=lambda t: t[0], reverse=desc)
        else:
            random.Random(7).shuffle(items)          # physical order after a rewrite
        n = min(limit or CAP, CAP)
        return [{"id": i, "trade_date": str(d), "vix_value": x, "created_at": None} for i, (d, x) in enumerate(items[:n])]


def load(sb, as_of):
    fn = c.load_vix_history_rows
    with contextlib.redirect_stdout(io.StringIO()):
        if "as_of" in inspect.signature(fn).parameters:
            return fn(sb, as_of=as_of)
        return fn(sb)


fails = []
truth = sorted((d, v) for d, v in HIST.items() if d <= AS_OF)
need = truth[-252:]

# H1
sb = FakeSB(HIST); got = load(sb, AS_OF)
if got != need:
    fails.append("H1 rows read: %d, newest %s, want the newest 252 ending %s"
                 % (len(got), got[-1][0] if got else None, need[-1][0]))

# H2
cur = 17.25
want_p = c.compute_vix_percentile(truth, AS_OF, cur)
got_p = c.compute_vix_percentile(got, AS_OF, cur)
want_prev = [c.nearest_prior_history_value(truth, AS_OF - timedelta(days=k)) for k in (1, 3, 5)]
got_prev = [c.nearest_prior_history_value(got, AS_OF - timedelta(days=k)) for k in (1, 3, 5)]
if not (got_p == want_p and got_prev == want_prev):
    fails.append("H2 percentile %s want %s; prev 1/3/5 equal: %s" % (got_p, want_p, got_prev == want_prev))

# H3
later = dict(HIST); later[AS_OF + timedelta(days=5)] = 99.0
sb3 = FakeSB(later); got3 = load(sb3, AS_OF)
if not got3 or max(d for d, _ in got3) > AS_OF:
    fails.append("H3 a row after the cycle date was read")

# H4
call = next((x for x in sb.calls if x["table"] == "india_vix_history"), {})
order_ok = str(call.get("order", "")).startswith("trade_date") and (
    str(call.get("order")).endswith(".desc") or call.get("ascending") is False)
if not (order_ok and call.get("filters", {}).get("trade_date") == f"lte.{AS_OF}" and call.get("limit") == 252):
    fails.append("H4 request: %s" % call)

for x in fails:
    print("FAIL", x)
print("VIX HISTORY READ PASS (4/4)" if not fails else "VIX HISTORY READ FAIL (%d)" % len(fails))
sys.exit(1 if fails else 0)
