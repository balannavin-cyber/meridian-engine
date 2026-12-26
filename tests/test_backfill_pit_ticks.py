#!/usr/bin/env python3
"""FIX1 (26 Dec; engine ruling on the SENSEX 23 Dec rebuild): the rebuild's session_gate_ticks is point-in-time.
Incident: SENSEX 23 Dec row 15:40:05 (written 15:41:04) stored 374 ticks; the rebuild counted 375, because the
08:50 IST CAS-close reconciler inserted a spot row stamped 15:29:00 on 24 Dec. After backfill_cycle.install(), the
writer's spot reads count only rows with created_at <= the row's read time (sc.ctx["now"]).
Offline: the writer's Supabase client is replaced by an in-memory fake; nothing is called on the network.
What each cell would catch (Rule 0):
  Q1 the late row counted (375 instead of 374)                       -- red on the tool before this change
  Q2 a row created exactly at the read time not counted (< instead of <=)
  Q3 the same ts read at two read times answered from the writer's cache (it is keyed by (symbol, ts) only)
  Q4 the created_at filter leaking onto another table (gex_cycle_history read unfiltered)
  Q5 the writer's gate rule altered (0 ticks PRE_TICK; one distinct spot FROZEN; more OPEN)
  Q6 a spot read with no read time set refuses instead of reading everything
Run: python3 tests/test_backfill_pit_ticks.py   (exit 0 PASS, 1 FAIL)
"""
from __future__ import annotations

import os
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault("SUPABASE_URL", "https://offline.invalid")
os.environ.setdefault("SUPABASE_SERVICE_ROLE_KEY", "offline-dummy-not-a-credential")
import write_gex_cycle_history_local as W  # noqa: E402
import backfill_cycle as bc  # noqa: E402


class Res:
    def __init__(self, data):
        self.data = data


class Q:
    def __init__(self, log, name, rows):
        self.log, self.name, self.rows, self.f = log, name, rows, []

    def select(self, *a, **k):
        return self

    def _add(self, op, col, val):
        self.f.append((op, col, val))
        self.log.append((self.name, op, col))
        return self

    def eq(self, c, v): return self._add("eq", c, v)
    def gte(self, c, v): return self._add("gte", c, v)
    def lte(self, c, v): return self._add("lte", c, v)
    def lt(self, c, v): return self._add("lt", c, v)
    def order(self, *a, **k): return self

    def range(self, a, b):
        self._range = (a, b)
        return self

    def execute(self):
        def ok(r):
            for op, c, v in self.f:
                x, y = r[c], v
                if c in ("ts", "created_at"):
                    x, y = datetime.fromisoformat(x), datetime.fromisoformat(y)
                if (op == "eq" and x != y) or (op == "gte" and x < y) or (op == "lte" and x > y) or (op == "lt" and x >= y):
                    return False
            return True
        out = [r for r in self.rows if ok(r)]
        a, b = getattr(self, "_range", (0, len(out)))
        return Res(out[a:b + 1])


class Fake:
    def __init__(self, tables):
        self.tables, self.log = tables, []

    def table(self, name):
        return Q(self.log, name, self.tables.get(name, []))


IST = timezone(timedelta(hours=5, minutes=30))
day = date(2026, 12, 23)
row_ts = datetime(2026, 12, 23, 15, 40, 5, tzinfo=IST)
written = datetime(2026, 12, 23, 15, 41, 4, tzinfo=IST)
spot = []
t = datetime(2026, 12, 23, 9, 11, 0, tzinfo=IST)
for i in range(374):  # 374 rows, each stored about 3 s after its stamp, all before the 15:41:04 write
    st = t + timedelta(seconds=55 * i)
    spot.append({"symbol": "SENSEX", "ts": st.isoformat(), "created_at": (st + timedelta(seconds=3)).isoformat(),
                 "spot": 1000.0 + i})
assert datetime.fromisoformat(spot[-1]["created_at"]) <= written and datetime.fromisoformat(spot[-1]["ts"]) <= row_ts
late = {"symbol": "SENSEX", "ts": datetime(2026, 12, 23, 15, 29, 0, tzinfo=IST).isoformat(),
        "created_at": datetime(2026, 12, 24, 8, 50, 7, tzinfo=IST).isoformat(), "spot": 999.0}
fake = Fake({"market_spot_snapshots": spot + [late], "gex_cycle_history": [{"symbol": "SENSEX", "ts": row_ts.isoformat(), "created_at": written.isoformat()}]})
W.SUPABASE = fake
W._GATE_CACHE.clear()


class SC:
    """Stands in for backfill_cycle.Scoped: install() reads its ctx and binds its view readers (unused here)."""
    ctx = {"now": written.isoformat()}

    def rows(self, *a, **k):
        return []

    def repriced_flip(self, *a, **k):
        return None


sc = SC()
bc.install(W, sc)
fails = []
ts_iso = row_ts.astimezone(timezone.utc).isoformat()
st, n = W.session_gate("SENSEX", day, ts_iso)
if n != 374:
    fails.append(f"Q1 ticks {n}, want 374 (the 24 Dec 08:50 row must not count)")
# Q2: a row created exactly at the read time counts
edge = {"symbol": "SENSEX", "ts": datetime(2026, 12, 23, 15, 40, 0, tzinfo=IST).isoformat(),
        "created_at": written.isoformat(), "spot": 1.5}
fake.tables["market_spot_snapshots"] = spot + [late, edge]
if W.session_gate("SENSEX", day, ts_iso)[1] != 375:
    fails.append("Q2 a row created exactly at the read time was not counted")
# Q3: a later read time on the same ts sees the late row (no stale cache)
sc.ctx["now"] = datetime(2026, 12, 24, 9, 0, 0, tzinfo=IST).isoformat()
if W.session_gate("SENSEX", day, ts_iso)[1] != 376:
    fails.append("Q3 the same ts at a later read time was answered from the cache")
# Q4: another table gets no created_at filter
fake.log.clear()
W.SUPABASE.table("gex_cycle_history").select("*").eq("symbol", "SENSEX").execute()
if any(name == "gex_cycle_history" and col == "created_at" for name, _, col in fake.log):
    fails.append("Q4 the created_at filter reached gex_cycle_history")
# Q5: the gate rule
sc.ctx["now"] = written.isoformat()
fake.tables["market_spot_snapshots"] = []
if W.session_gate("SENSEX", day, ts_iso) != ("PRE_TICK", 0):
    fails.append("Q5 zero ticks is not PRE_TICK")
fake.tables["market_spot_snapshots"] = [dict(spot[0]), dict(spot[1], spot=spot[0]["spot"])]
if W.session_gate("SENSEX", day, ts_iso) != ("FROZEN", 2):
    fails.append("Q5 one distinct spot is not FROZEN")
fake.tables["market_spot_snapshots"] = spot[:2]
if W.session_gate("SENSEX", day, ts_iso) != ("OPEN", 2):
    fails.append("Q5 two distinct spots are not OPEN")
# Q6: no read time -> refuse
sc.ctx["now"] = None
try:
    W.session_gate("SENSEX", day, ts_iso)
    fails.append("Q6 a spot read with no read time ran")
except RuntimeError:
    pass
for f in fails:
    print("FAIL", f)
print("BACKFILL POINT-IN-TIME TICKS PASS" if not fails else f"BACKFILL POINT-IN-TIME TICKS FAIL ({len(fails)})")
sys.exit(1 if fails else 0)
