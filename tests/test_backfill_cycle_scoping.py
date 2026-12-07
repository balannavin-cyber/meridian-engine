#!/usr/bin/env python3
"""backfill_cycle.py stage 3 scoping, offline (S110). Fixture: the seven live view texts read 2026-12-07 19:36 IST,
each matching its live length and md5 (tests/fixtures/views_live_20261207.json).

Rule 0 -- what each cell would catch:
  C1 a view whose newest-run block is not replaced (the scoped SQL would still read the newest run)
  C2 the replacement touching anything outside that block
  C3 max pain still reading now() (age and freshness would be measured at backfill time)
  C4 v_gex_pin_maxpain still reading one of its three views unscoped
  C5 a changed view (anchor missing) accepted instead of refused
  C6 a run id that is not a plain id reaching the SQL
The behavioural proof (scoped run A == live views while A was newest, with a newer run present) ran on a scratch
database that reproduces all seven live md5s; it is recorded in docs/runbooks/runbook_backfill_cycle.md.
"""
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
import backfill_cycle as bc  # noqa: E402

V = json.loads((REPO / "tests" / "fixtures" / "views_live_20261207.json").read_text())
D = {k: v["def"] for k, v in V.items()}
RUN = "063fbcba-e27f-4262-808d-6642cf33356a"
NOW = "2026-12-07T09:36:10+00:00"


def main() -> int:
    r = {}
    gex = ("v_gex_strike_rank", "v_gex_concentration", "v_gex_max_pain", "v_gex_strike_walls", "v_gex_strike_pin_zone")
    sc = {v: bc.scope_gex_view(v, D[v], "SENSEX", RUN, NOW) for v in gex}
    r["C1"] = all(f"g.run_id::text = '{RUN}'" in s and "ORDER BY g.ts DESC" not in s.split("), scoped AS (")[0]
                  for s in sc.values())
    ok2 = True
    for v in gex:
        tail_live = bc._body(D[v]).split("        ), scoped AS (", 1)[1]
        tail_sc = sc[v].split("        ), scoped AS (", 1)[1]
        if v == "v_gex_max_pain":
            tail_live = tail_live.replace("now()", f"'{NOW}'::timestamptz")
        ok2 &= tail_live == tail_sc
    r["C2"] = ok2
    r["C3"] = "now()" not in sc["v_gex_max_pain"] and sc["v_gex_max_pain"].count(f"'{NOW}'::timestamptz") == 2
    pm = bc.scope_pin_maxpain(bc.scope_gex_view("v_gex_pin_maxpain", D["v_gex_pin_maxpain"], "SENSEX", RUN, NOW),
                              sc["v_gex_max_pain"], sc["v_gex_strike_pin_zone"], sc["v_gex_strike_walls"])
    r["C4"] = all(x not in pm for x in ("FROM v_gex_max_pain mp", "JOIN v_gex_strike_pin_zone pz",
                                        "JOIN v_gex_strike_walls w")) and pm.count(f"g.run_id::text = '{RUN}'") == 4
    try:
        bc.scope_gex_view("v_gex_strike_walls", D["v_gex_strike_walls"].replace("latest_run AS (", "newest AS ("),
                          "SENSEX", RUN, NOW)
        r["C5"] = False
    except RuntimeError:
        r["C5"] = True
    try:
        bc.scope_gex_view("v_gex_strike_walls", D["v_gex_strike_walls"], "SENSEX", "x'; drop table t; --", NOW)
        r["C6"] = False
    except RuntimeError:
        r["C6"] = True
    fl = bc.scope_repriced_flip(D["v_gex_repriced_flip"], "SENSEX", "2026-12-07T09:35:06+00:00")
    r["C1"] &= "ORDER BY o.ts DESC" not in fl.split("), front AS (")[0]
    print(" ".join(f"{k}={'ok' if v else 'FAIL'}" for k, v in r.items()))
    if all(r.values()):
        print("BACKFILL SCOPING PASS (6/6)")
        return 0
    print("BACKFILL SCOPING FAIL")
    return 1


if __name__ == "__main__":
    sys.exit(main())
