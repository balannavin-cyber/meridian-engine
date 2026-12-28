#!/usr/bin/env python3
"""DIM-1R: P9 on the four lines, on made-up sales and tables. No network, no database.

Rule 0 -- what each cell would catch:
  W  the week deal: days dealt singly and not by the week; a day given a day of another class; a day with no partner
     counted as stopped or not; a faulty deal that the runner's own check lets through; the thirds cut wrongly;
     a D formed on too few days taken as a figure
  J  the four lines, on figures written by hand: a line that passes a missing figure, the wrong sign, a size under 5
     points, or more deals than allowed
  B  the whole build on five made-up worlds, each made to fail one line for the reason that line names:
       true      P9 truly separates the stops, every day alike            -> all four hold
       none      outcomes owe nothing to anything                         -> L1 fails
       side      puts are simply stopped less than calls, all window long -> L2 fails (P9 only sorts the sides)
       turn      the relation turns round in the last third               -> L3 fails
       one week  one calendar week carries all of it                      -> L4 fails
  R  the run from files: a changed definition, runner or input accepted; a check that cannot fail
"""
from __future__ import annotations

import contextlib
import csv
import hashlib
import io
import json
import os
import random
import sys
import tempfile
import types
from datetime import date, timedelta
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
import run_dim1 as DIM  # noqa: E402
import run_dim1r as REAL  # noqa: E402

SRC = (REPO / "run_dim1r.py").read_text(encoding="utf-8")
SYMS = ("NIFTY", "SENSEX")
HMS = ["%02d:%02d" % divmod(m, 60) for m in range(560, 900, 30)]
FIRST = date(2026, 8, 31)                                         # a Monday
WEEKS = 13


def days_of() -> list:
    return [FIRST + timedelta(7 * w + k) for w in range(WEEKS) for k in range(5)]


def world(kind: str, seed: int = 7) -> dict:
    """Sales and tables for both indices. NIFTY has no sale on Tuesdays, SENSEX none on Thursdays (their expiry days)."""
    rng = random.Random(seed)
    days = days_of()
    place = {d: rng.random() for d in days}
    if kind == "side":
        place = {d: 0.8 + 0.1 * (rng.random() - 0.5) for d in days}
    data = {}
    for sym, exp in (("NIFTY", 1), ("SENSEX", 3)):
        sales, table = [], {}
        for n, d in enumerate(days):
            left = (exp - d.weekday()) % 5
            if left == 0:
                continue
            wk = (d - FIRST).days // 7
            for hm in HMS:
                table[(d.isoformat(), hm)] = {"day": d.isoformat(), "hm": hm, "range_pos_10d": place[d], "defect": [], "oi_defect": False}
                for side in ("PUT", "CALL"):
                    own = place[d] if side == "PUT" else 1 - place[d]
                    if kind == "true":
                        p = 0.60 - 0.50 * own
                    elif kind == "none":
                        p = 0.35
                    elif kind == "side":
                        p = 0.15 if side == "PUT" else 0.55
                    elif kind == "turn":
                        p = 0.60 - 0.50 * own if n < 2 * len(days) // 3 else 0.10 + 0.50 * own
                    else:                                         # one week
                        p = (0.95 if own < 0.5 else 0.02) if wk == 5 else 0.35
                    stopped = rng.random() < p
                    sales.append({"symbol": sym, "week": "W%02d" % wk, "day": d.isoformat(), "hm": hm, "side": side, "left": left,
                                  "short": 100.0, "long": 50.0, "credit": 10.0, "moved": 0.1, "back_day": 0.1, "back_week": 0.1,
                                  "c45": None if hm < "10:00" else rng.choice(("WITH", "AGAINST")), "pc": "WITH",
                                  "stopped": stopped, "rupees": -3000.0 if stopped else 2400.0})
        data[sym] = {"sales": sales, "table": table}
    return data


def lines_of(M, kind: str) -> dict:
    return M.judge(M.build(world(kind), deals=200, seed=3))


# ------------------------------------------------------------------ W
def cell_w(M) -> list:
    bad = []
    if M.week_of("2026-09-01") != M.week_of("2026-09-04") or M.week_of("2026-09-04") == M.week_of("2026-09-07"):
        bad.append("week_of does not hold Tuesday and Friday of one week together, or joins two weeks")
    classes = DIM.classes_of(world("none"))
    rng = random.Random(5)
    moved_whole = 0
    for _ in range(50):
        p = M.week_deal(classes, rng)
        if set(p) != set(classes):
            bad.append("a deal leaves a day out")
            break
        for d, v in p.items():
            if v is not None and classes[v] != classes[d]:
                bad.append("a day is given a day of another class")
                break
        by = {}
        for d, v in p.items():
            if v is not None:
                by.setdefault(M.week_of(d), set()).add(M.week_of(v))
        if any(len(t) != 1 for t in by.values()) or len({next(iter(t)) for t in by.values()}) != len(by):
            bad.append("a deal does not move whole weeks to distinct weeks")
            break
        moved_whole += any(v is not None and M.week_of(v) != M.week_of(d) for d, v in p.items())
        if M.bad_deal(p, classes):
            bad.append("the runner's own check faults a good deal")
            break
    if moved_whole < 45:
        bad.append("the deals do not move the weeks (%d of 50 moved)" % moved_whole)
    good = M.week_deal(classes, random.Random(1))
    ds = sorted(classes)
    a, b = ds[0], next(d for d in ds if classes[d] != classes[ds[0]])
    for name, fault in (("another class", {**good, a: b}), ("a day left out", {k: v for k, v in good.items() if k != a}),
                        ("one day given twice", {**good, a: good[ds[5]] if classes[ds[5]] == classes[a] else good[a], ds[5]: good[ds[5]]}),
                        ("a week split in two", {**good, a: next(d for d in ds if classes[d] == classes[a] and M.week_of(d) not in (M.week_of(good[a] or a),) and d != good[a])})):
        if fault != good and not M.bad_deal(fault, classes):
            bad.append("the runner's own check lets through: %s" % name)
    # a day whose class is absent from the week dealt to it has no partner, and its sales are left out
    odd = dict(classes)
    lone = ds[2]
    odd[lone] = (9, 9)
    p = M.week_deal(odd, random.Random(2))
    if p[lone] not in (None,) and M.week_of(p[lone]) != M.week_of(lone):
        bad.append("a day with a class of its own is given a partner")
    cells = M.cells_for([(0, "g", "H"), (1, "g", "L"), (2, "g", "H")], [{"hm": "09:20", "side": "PUT"}, {"hm": "09:20", "side": "CALL"}, {"hm": "09:50", "side": "PUT"}],
                        {("09:20", "PUT"): 1, ("09:20", "CALL"): 0})
    if cells != {"g": [1, 1, 1, 0]}:
        bad.append("cells_for: a sale without a partner is counted, or the halves are crossed: %r" % cells)
    for n in (46, 40, 3, 7):
        t = M.thirds_of(["d%02d" % k for k in range(n)])
        if sorted(len(x) for x in t) != sorted([n // 3 + (k < n % 3) for k in range(3)]) or set().union(*t) != {"d%02d" % k for k in range(n)} or max(t[0]) > min(t[1]) or max(t[1]) > min(t[2]):
            bad.append("thirds_of(%d) is not three parts in date order" % n)
    fr = {"by_day": {"d1": [(0, "g", "H"), (1, "g", "L")], "d2": [(2, "g", "H")], "d3": [(3, "g", "L")]}}
    if M.side_days(fr) != (2, 2) or M.side_days(fr, {"d1"}) != (1, 1):
        bad.append("side_days miscounts")
    if M.formed(-9.0, fr) is not None or M.formed(None, fr) is not None:
        bad.append("a D on two days a side is taken as a figure")
    many = {"by_day": {"d%d" % k: [(k, "g", "H" if k % 2 else "L")] for k in range(8)}}
    if M.formed(-9.0, many) != -9.0:
        bad.append("a D on four days a side is not taken")
    # D with no day moved is D worked straight from the sales
    data = world("true")
    rd = next(r for r in DIM.READINGS if r[0] == "P9")
    for sym in SYMS:
        sales = data[sym]["sales"]
        rows = [data[sym]["table"].get((s["day"], s["hm"])) for s in sales]
        fr = DIM.frame(rd, sales, DIM.seen(sales), rows, False)
        stop_at = {}
        for s in sales:
            stop_at.setdefault(s["day"], {})[(s["hm"], s["side"])] = int(s["stopped"])
        same = {d: d for d in fr["by_day"]}
        if M.d_under(fr, sales, stop_at, same, {}) != DIM.direct_d(fr, sales):
            bad.append("D with no day moved is not D from the sales (%s)" % sym)
        some = set(sorted(fr["by_day"])[:10])
        part = [s for s in sales if s["day"] in some]
        if M.d_under(fr, sales, stop_at, same, {}, some) is None or abs(M.d_under(fr, sales, stop_at, same, {}, some)) > 100:
            bad.append("D on a subset of days is not formed")
        del part
    return bad


# ------------------------------------------------------------------ J
def res_of(l1=(20.0, 3), sides=(-10, -10, -10, -10), thirds=(-9, -9, -9, -9, -9, -9), out=((-12, -12), (-11, -13))) -> dict:
    weeks = [(2026, 36 + k) for k in range(len(out))]
    part = {sym: {"side": {s: {"d": sides[2 * i + j]} for j, s in enumerate(("PUT", "CALL"))}, "thirds": list(thirds[3 * i:3 * i + 3]),
                  "out": {w: out[k][i] for k, w in enumerate(weeks)}} for i, sym in enumerate(SYMS)}
    return {"ALONE": {"strength": l1[0], "matched": l1[1]}, "deals": 1000, "part": part, "weeks_list": weeks}


def cell_j(M) -> list:
    bad = []
    want = [("all good", res_of(), (True, True, True, True)),
            ("ten deals", res_of(l1=(20.0, 10)), (True, True, True, True)),
            ("eleven deals", res_of(l1=(20.0, 11)), (False, True, True, True)),
            ("no strength", res_of(l1=(0.0, 0)), (False, True, True, True)),
            ("a side above zero", res_of(sides=(-10, 6, -10, -10)), (True, False, True, True)),
            ("a side under five points", res_of(sides=(-10, -10, -4.9, -10)), (True, False, True, True)),
            ("a side at five points", res_of(sides=(-10, -10, -5.0, -10)), (True, True, True, True)),
            ("a side not formed", res_of(sides=(-10, None, -10, -10)), (True, False, True, True)),
            ("a third above zero", res_of(thirds=(-9, -9, 0.4, -9, -9, -9)), (True, True, False, True)),
            ("a third not formed", res_of(thirds=(-9, -9, -9, -9, None, -9)), (True, True, False, True)),
            ("a small third below zero", res_of(thirds=(-9, -0.2, -9, -9, -9, -9)), (True, True, True, True)),
            ("a week out: above zero on both", res_of(out=((-12, -12), (11, 13))), (True, True, True, False)),
            ("a week out: under five points", res_of(out=((-12, -12), (-11, -4))), (True, True, True, False)),
            ("a week out: not formed", res_of(out=((-12, None), (-11, -13))), (True, True, True, False)),
            ("a week out: the indices disagree", res_of(out=((-12, 12), (-11, -13))), (True, True, True, False))]
    for name, res, exp in want:
        got = M.judge(res)
        if tuple(got[k] for k in ("L1", "L2", "L3", "L4")) != exp:
            bad.append("judge, %s: %r" % (name, got))
    return bad


# ------------------------------------------------------------------ B
def cell_b(M) -> list:
    bad = []
    for kind, exp in (("true", {"L1": True, "L2": True, "L3": True, "L4": True}), ("none", {"L1": False}), ("side", {"L2": False}),
                      ("turn", {"L3": False}), ("one week", {"L4": False})):
        got = lines_of(M, kind)
        for k, v in exp.items():
            if got[k] != v:
                bad.append("world '%s': %s is %s, should be %s" % (kind, k, got[k], v))
    res = M.build(world("true"), deals=50, seed=3)
    if res["unequal"] or res["moved"] or res["bad_deal"]:
        bad.append("the build's own checks fault a good world: %r" % {k: res[k] for k in ("unequal", "moved", "bad_deal")})
    d = world("true")
    d["NIFTY"]["sales"] = [s for s in d["NIFTY"]["sales"] if not (s["side"] == "CALL" and s["hm"] > "12:00")]
    res = M.build(d, deals=20, seed=3)
    n = {side: sum(s["side"] == side for s in d["NIFTY"]["sales"]) for side in ("PUT", "CALL")}
    if res["part"]["NIFTY"]["side"]["PUT"]["n"] != n["PUT"] or res["part"]["NIFTY"]["side"]["CALL"]["n"] != n["CALL"]:
        bad.append("each side alone does not hold that side's sales")
    side = M.build(world("side"), deals=20, seed=3)
    if not side["part"]["NIFTY"]["puts_in_upper"] > 95:
        bad.append("the share of put sales in the upper half is not shown rightly")
    return bad


# ------------------------------------------------------------------ R
def cell_r(M) -> list:
    bad = []
    data = world("true")
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "docs" / "research" / "s110").mkdir(parents=True)
        (root / "runtime" / "s1").mkdir(parents=True)
        (root / "runtime" / "read2").mkdir(parents=True)
        text = root / "docs" / "research" / "s110" / M.DEFINITION
        text.write_text("the definition\n", encoding="utf-8")
        (root / "run_dim1.py").write_text("the runner\n", encoding="utf-8")
        shas = {}
        for sym in SYMS:
            sp, tp = root / "runtime" / "s1" / f"ET1-{sym}-sales.csv", root / "runtime" / "read2" / f"READ2-S1-{sym}.jsonl"
            with open(sp, "w", newline="", encoding="utf-8") as fh:
                cols = ["symbol", "week", "day", "hm", "side", "left", "short", "long", "credit", "moved", "back_day", "back_week", "c45", "pc", "exit_reason", "rupees"]
                w = csv.DictWriter(fh, cols)
                w.writeheader()
                for s in data[sym]["sales"]:
                    w.writerow({**{c: ("" if s.get(c) is None else s.get(c)) for c in cols if c not in ("exit_reason",)}, "exit_reason": "RISK_EXIT" if s["stopped"] else "HARVEST"})
            with open(tp, "w", encoding="utf-8") as fh:
                fh.write(json.dumps({"head": 1}) + "\n")
                for r in data[sym]["table"].values():
                    fh.write(json.dumps(r) + "\n")
            shas[sym] = {"sales": hashlib.sha256(sp.read_bytes()).hexdigest(), "table": hashlib.sha256(tp.read_bytes()).hexdigest()}
        keep = (M.ENGINE, M.DEFINITION_SHA256, M.DIM1_SHA256, dict(M.DIM1_D), DIM.SALES_DIR, DIM.TABLE_DIR, DIM.INPUTS, M.DEALS)

        def run(**change):
            M.ENGINE, M.DEALS = str(root), 60
            M.DEFINITION_SHA256 = hashlib.sha256(text.read_bytes()).hexdigest()
            M.DIM1_SHA256 = hashlib.sha256((root / "run_dim1.py").read_bytes()).hexdigest()
            DIM.SALES_DIR, DIM.TABLE_DIR, DIM.INPUTS = str(root / "runtime" / "s1"), str(root / "runtime" / "read2"), shas
            res = M.build({sym: {"sales": DIM.load_sales(str(root / "runtime" / "s1" / f"ET1-{sym}-sales.csv")),
                                 "table": DIM.load_table(str(root / "runtime" / "read2" / f"READ2-S1-{sym}.jsonl"))} for sym in SYMS}, deals=5)
            M.DIM1_D = {sym: round(res["part"][sym]["pass"]["ALONE"]["obs"], 1) for sym in SYMS}
            for k, v in change.items():
                setattr(M, k, v)
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                rc = M.main()
            return rc, out.getvalue()

        try:
            rc, out = run()
            if rc != 0 or "all checks pass" not in out or "P9 STANDS on the four lines" not in out:
                bad.append("a good run from files does not pass: rc %s\n%s" % (rc, out[-600:]))
            for part in ("L1  WEEKS DEALT", "L2  EACH SIDE ALONE", "L3  THIRDS", "L4  ONE CALENDAR WEEK LEFT OUT", "VERDICT"):
                if part not in out:
                    bad.append("the report has no part '%s'" % part)
            rc, out = run(DEFINITION_SHA256="0" * 64)
            if rc != 1 or "DOES NOT MATCH" not in out or "L1" in out:
                bad.append("a changed definition is accepted")
            rc, out = run(DIM1_SHA256="0" * 64)
            if rc != 1 or "L1" in out:
                bad.append("a changed run_dim1.py is accepted")
            rc, out = run(DIM1_D={"NIFTY": 1.0, "SENSEX": 1.0})
            if rc != 1 or "A CHECK FAILED" not in out:
                bad.append("P9 not reading as DIM-1 printed it is not a failed check")
            sp = root / "runtime" / "s1" / "ET1-SENSEX-sales.csv"
            sp.write_bytes(sp.read_bytes() + b"\n")
            rc, out = run()
            if rc != 1 or "nothing was joined" not in out or "L1" in out:
                bad.append("a changed input file is accepted")
        finally:
            M.ENGINE, M.DEFINITION_SHA256, M.DIM1_SHA256, M.DIM1_D, DIM.SALES_DIR, DIM.TABLE_DIR, DIM.INPUTS, M.DEALS = keep
    return bad


CELLS = (("W", cell_w), ("J", cell_j), ("B", cell_b), ("R", cell_r))

MUTANTS = (
    ("days dealt singly, not by the week", "isocalendar()[:2]", "isocalendar()[:3]"),
    ("the weeks are not dealt at all", "    rng.shuffle(to)\n", ""),
    ("a day takes any day of the week dealt to it", "got = src.get(classes[d], [])", "got = weeks[w2]"),
    ("a sale without a partner counts as not stopped", "        if st is None:\n            continue\n        c = cells.setdefault", "        if st is None:\n            st = 0\n        c = cells.setdefault"),
    ("the halves are crossed", "        k = 0 if hl == \"H\" else 2\n        c[k] += 1\n        c[k + 1] += st", "        k = 2 if hl == \"H\" else 0\n        c[k] += 1\n        c[k + 1] += st"),
    ("L1 allows any number of deals", "res[\"ALONE\"][\"matched\"] <= MATCH", "res[\"ALONE\"][\"matched\"] <= res[\"deals\"]"),
    ("L1 passes with no strength", "\"L1\": res[\"ALONE\"][\"strength\"] > 0 and ", "\"L1\": "),
    ("L2 has no size", "v < 0 and abs(v) >= MIN_POINTS for v in sides", "v < 0 for v in sides"),
    ("L2 has no sign", "v is not None and v < 0 and abs(v) >= MIN_POINTS for v in sides", "v is not None and abs(v) >= MIN_POINTS for v in sides"),
    ("L3 has no sign", "v is not None and v < 0 for v in thirds", "v is not None for v in thirds"),
    ("L3 passes a third that is not formed", "v is not None and v < 0 for v in thirds", "v is None or v < 0 for v in thirds"),
    ("L4 has no sign", "dn < 0 and ds < 0 and D.strength", "D.strength"),
    ("L4 has no size", "D.strength(dn, ds) >= MIN_POINTS", "D.strength(dn, ds) >= 0"),
    ("L4 judges the last week only", "        out_ok = out_ok and dn is not None", "        out_ok = dn is not None"),
    ("a D on too few days is a figure", "min(side_days(fr, days)) >= MIN_SIDE_DAYS", "min(side_days(fr, days)) >= 0"),
    ("the thirds are cut wrongly", "a, b = (n + 2) // 3, (n + 2) // 3 + (n + 1) // 3", "a, b = (n + 2) // 3, (n + 2) // 3"),
    ("each side alone holds the other side", "if s[\"side\"] == side]", "if s[\"side\"] != side]"),
    ("the week left out is the week kept", "keep = {d for d in days if week_of(d) != w}", "keep = {d for d in days if week_of(d) == w}"),
    ("thirds are the whole window", "d_under(fr, sales, stop_at, same, {}, t), fr, t) for t in thirds_of(days)", "d_under(fr, sales, stop_at, same, {}), fr) for t in thirds_of(days)"),
    ("an input file is not checked", "same = os.path.exists(path) and D.sha_of(path) == D.INPUTS[sym][kind]", "same = True"),
    ("run_dim1.py is not checked", "same = D.sha_of(os.path.join(ENGINE, \"run_dim1.py\")) == DIM1_SHA256", "same = True"),
    ("the definition is not checked", "ok = os.path.exists(text) and D.sha_of(text) == DEFINITION_SHA256", "ok = True"),
    ("a failed check does not reach the exit code", "good = again and res[\"unequal\"] == 0", "good = True or res[\"unequal\"] == 0"),
    ("the runner's check of a deal sees no fault", "    return bad + (len(firsts) != len(set(firsts))) + (len(given) != len(set(given)))", "    return 0"),
)


def load(src: str):
    m = types.ModuleType("run_dim1r_mutant")
    m.__file__ = str(REPO / "run_dim1r.py")
    exec(compile(src, "run_dim1r_mutant", "exec"), m.__dict__)
    return m


def run(M) -> list:
    out = []
    for name, cell in CELLS:
        try:
            out += ["%s: %s" % (name, b) for b in cell(M)]
        except Exception as e:                                    # noqa: BLE001  a mutant that breaks a cell is caught by it
            out.append("%s: %s: %s" % (name, type(e).__name__, e))
    return out


def main() -> int:
    bad = run(REAL)
    for b in bad:
        print("   FAIL " + b)
    caught = 0
    for name, old, new in MUTANTS:
        if SRC.count(old) != 1:
            print("   MUTANT NOT PLANTED (anchor found %d times): %s" % (SRC.count(old), name))
            continue
        if run(load(SRC.replace(old, new))):
            caught += 1
        else:
            print("   MUTANT MISSED: %s" % name)
    ok = not bad and caught == len(MUTANTS)
    print("DIM1R %s (%d/%d cells; mutants caught %d/%d)" % ("PASS" if ok else "FAIL", len(CELLS) - len({b.split(":")[0] for b in bad}), len(CELLS), caught, len(MUTANTS)))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
