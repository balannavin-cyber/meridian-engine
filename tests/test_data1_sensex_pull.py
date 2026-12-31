"""Tests for docs/research/data/data1_sensex_pull.py: plan, pull and cut. No network, no database. Run: python tests/test_data1_sensex_pull.py
The REAL puller (tools/fyers_pull/fyers_pull_chain_1m.py), data1_pull.py, data1_cut.py and data1_g2c.py run against a stand-in for Fyers. Each cell also runs against a broken
copy and must fail there. The load is rehearsed on a scratch PostgreSQL: tests/sql_rehearsal/data1_sensex_window_rehearsal.py."""
import contextlib, csv, gzip, importlib, io, os, pathlib, shutil, sys, tempfile, types
from datetime import date, datetime, timedelta, timezone

ROOT = pathlib.Path(__file__).resolve().parents[1]; HERE = ROOT / "docs/research/data"; sys.dont_write_bytecode = True
MODS = ("fyers_pull_chain_1m", "data1_pull", "data1_cut", "data1_load", "data1_g2c", "data1_sensex_pull")
EXPS = ["2025-04-22", "2025-04-29", "2025-05-06", "2025-05-13", "2025-05-20", "2025-05-27", "2025-06-03", "2025-06-24", "2025-07-15", "2025-07-22", "2025-07-29", "2025-08-05", "2025-08-19", "2025-08-26", "2025-09-04", "2025-09-25",
        "2025-10-16", "2025-10-23", "2025-10-30", "2025-11-06", "2025-11-13", "2025-11-20", "2025-11-27", "2025-12-04", "2026-01-22", "2026-01-29", "2026-02-05", "2026-02-12", "2026-02-19", "2026-02-26", "2026-03-05",
        "2026-10-08", "2026-10-15", "2026-10-22", "2026-10-29", "2026-11-05", "2026-11-12", "2026-11-19", "2026-11-26", "2026-12-03", "2026-12-10"]
SHUT = {"2026-11-10"}


class Fyers:
    """Bars at 09:15, 09:16 and 15:29 a day for each contract, from August 2026 on also at 15:39. refuse(symbol + first day, times asked) gives an answer instead."""
    def __init__(self, exps=EXPS, refuse=lambda s, n: None, strikes=(80000, 80100), extra=(), last=22440 + 600, shut=SHUT): self.exps, self.refuse, self.strikes, self.extra, self.last, self.shut, self.asked, self.to = exps, refuse, strikes, extra, last, shut, {}, []
    def expiry_dates(self, q): self.to.append(q["range_to"]); return {"s": "ok", "data": {"expiry_dates": {"options": [e for e in self.exps if q["range_from"] <= e <= q["range_to"]], "futures": []}}}
    def history_underlying_symbols(self, q): e = q["expiry_date"]; assert q["symbol"] == "BSE:SENSEX-INDEX"; return {"s": "ok", "data": {"contracts": {"options": ["BSE:SENSEX%s%s%s%d%s" % (e[2:4], "M", e[8:], k, o) for k in self.strikes for o in ("CE", "PE")]}}}
    def fno_historical_data(self, q):
        s = q["symbol"] + q["range_from"]; self.asked[s] = self.asked.get(s, 0) + 1; r = self.refuse(s, self.asked[s])
        if r: return r
        d, out = date.fromisoformat(q["range_from"]), []
        while d <= date.fromisoformat(q["range_to"]):
            if (d.weekday() < 5 or d.isoformat() in self.extra) and d.isoformat() not in self.shut:
                t = int(datetime(d.year, d.month, d.day, 3, 45, tzinfo=timezone.utc).timestamp())
                out += [[t + x, 1, 1, 1, 100, v, 7500 + x] for x, v in ((0, 5), (60, 0), (22440, 3)) + (((self.last, 2),) if d.year == 2026 and d.month > 7 else ())]
            d += timedelta(1)
        return {"s": "ok", "candles": out, "columns": ["ts", "o", "h", "l", "c", "v", "open_interest"]}


def run(what, fy=None, now=datetime(2026, 12, 31, 16, 30)):
    for n in MODS: sys.modules.pop(n, None)
    w = importlib.import_module("data1_sensex_pull"); p = importlib.import_module("data1_pull"); real = w.g.patched_puller; p.now_ist = lambda: now.replace(tzinfo=p.IST); p.INTERVAL, p.MAX_PER_MIN = 0, 10 ** 6
    def puller(): m = real(); m.login = lambda: fy; m.time = types.SimpleNamespace(time=lambda: 0.0, sleep=lambda s: None); return m
    w.g.patched_puller = puller; p.time = types.SimpleNamespace(monotonic=lambda: 0.0, sleep=lambda s: None)
    if what == "pull" and not hasattr(p, "x"): p._sent.clear()
    o = io.StringIO()
    with contextlib.redirect_stdout(o):
        try: rc = w.pull(what == "plan") if what in ("plan", "pull") else w.cut()
        except SystemExit as e: rc = str(e)
    return rc, o.getvalue()


def loaded(lack=(), change=None):       # the file of 26 Dec, for the four closes: to 15:30 only
    import data1_cut as d; import data1_sensex_pull as w
    rows = w.Rows(); d.moments = lambda tag: sorted(set(d.MARKS) | set(d.TESTS))
    for day in w.CLOSES: w.cut_folder("A", w.closes_folder(day), rows)
    rows = [r for r in rows if (r[2], r[3], r[4]) not in lack]
    if change: change(rows)
    os.makedirs("data1_cut2_out", exist_ok=True)
    with gzip.open("data1_cut2_out/A_SENSEX.csv.gz", "wt", newline="") as g: c = csv.writer(g, lineterminator="\n"); c.writerow(d.COLS); c.writerows(rows)
    open("data1_cut2_out/MANIFEST.txt", "w").write("%s  A_SENSEX.csv.gz  rows %d\n" % (d.sha("data1_cut2_out/A_SENSEX.csv.gz"), len(rows)))
def out(name): return list(csv.reader(gzip.open("data1_sensex_cut/" + name, "rt")))[1:]
def pulled(**k): rc, o = run("pull", Fyers(**k)); assert rc == 0, o


def complete():
    f = Fyers(); rc, o = run("pull", f); assert rc == 0 and "SENSEX PULL COMPLETE" in o and "contracts in all 128," in o and o.count("  COMPLETE") == 10, o           # 4 x (4 + 4 + 8 x 3)
    assert sum(f.asked.values()) == 128 and o.index("contracts in all") < o.index("SENSEX  2026-11-05") < o.index("SENSEX  2026-10-15") < o.index("SENSEX  2025-04-22"), o
def plan(): f = Fyers(); rc, o = run("plan", f); assert rc == 0 and "PLAN LISTED" in o and not f.asked and "CLOSES  2026-10-08  contract 2026-10-15: 4" in o, o
def capped(): f = Fyers(); run("plan", f, datetime(2026, 12, 27, 16, 30)); assert max(f.to) == "2026-12-26", f.to   # 13 Nov + 45 days = 28 Dec
def other_week(): rc, o = run("pull", Fyers([e for e in EXPS if e != "2025-10-23"])); assert rc == 1 and "OCT25  LEFT OUT" in o and o.count("  COMPLETE") == 9 and "NOT COMPLETE" in o.splitlines()[-1], o
def other_close():     # another contract is next on 15 October: that close alone is left out
    rc, o = run("pull", Fyers(EXPS + ["2026-10-20"])); assert rc == 1 and "CLOSES  2026-10-15  LEFT OUT" in o and "CLOSES  NOT COMPLETE: closes finished 3 of 4" in o, o
def failed():
    bad = lambda s, n: {"s": "error", "code": -99, "message": "x"} if "26M1580000CE" in s and s.endswith("2026-10-08") and n <= 3 else None
    f = Fyers(refuse=bad); rc, o = run("pull", f); assert rc == 1 and "closes finished 3 of 4" in o and "26M1580000CE" in open("data1_refused.csv").read(), o
    n = sum(f.asked.values()); rc, o = run("pull", f); assert rc == 0 and sum(f.asked.values()) == n + 4, o                                             # only that expiry again
def limit(): rc, o = run("pull", Fyers(refuse=lambda s, n: {"s": "error", "code": 429, "message": "limit"} if s.endswith("2026-10-22") else None)); assert rc == 1 and "rate-limit" in o and "NOV26  COMPLETE" in o and "APR25  NOT COMPLETE: expiries finished 0" in o, o
def too_many(): f = Fyers(strikes=range(80000, 80300)); rc, o = run("pull", f); assert rc == 1 and "Nothing is pulled" in o and not f.asked, o
def hours(): rc, o = run("pull", Fyers(), datetime(2026, 12, 31, 11, 0)); assert "market hours" in str(rc) and not os.path.isdir("data1_sensex_out"), (rc, o)

def cut_ok():
    pulled(); loaded(); rc, o = run("cut"); assert rc == 0 and "SENSEX CUT COMPLETE" in o and o.count("all there and equal") == 4 and o.count("lacks: none") == 4, (rc, o)
    r = out("gates_SENSEX.csv.gz"); assert {x[0] for x in r} == {"SENSEX"} and all(x[5] < x[1] for x in r)
    octo = [x for x in r if x[1] < "2026-10-31"]; assert {x[1][10:] for x in octo} == {" 10:10:00+00"} and all(x[7] == str(7500 + 23040) for x in octo)
    assert {(x[1][:10], x[2]) for x in octo if x[1] < "2026-10-30"} == {("2026-10-08", "2026-10-15"), ("2026-10-15", "2026-10-22"), ("2026-10-22", "2026-10-29"), ("2026-10-29", "2026-11-05")}
    nov = [x for x in r if x[1] > "2026-10-31"]; assert len({x[1][:10] for x in nov}) == 9 and len({x[1] for x in nov}) == 9 * 73 and {x[7] for x in nov if x[1].endswith("10:00:00+00")} == {"29940"}
    w = out("weeks_SENSEX.csv.gz"); assert len({x[1][:10] for x in w}) == 40 and max(x[1][11:] for x in w) == "10:00:00+00" and w[0][1][:10] == "2025-04-21" and w[-1][1][:10] == "2026-02-13"
def muhurat(): pulled(extra=("2026-11-08",)); loaded(); rc, o = run("cut"); assert rc == 0 and "days left out ['2026-11-08']" in o and not [x for x in out("gates_SENSEX.csv.gz") if x[1][:10] == "2026-11-08"], (rc, o)
def no_day(): pulled(shut=SHUT | {"2026-11-11"}); loaded(); rc, o = run("cut"); assert "NOV26 holds the days" in str(rc), (rc, o)
def no_week_day(): pulled(shut=SHUT | {"2025-08-20"}); loaded(); rc, o = run("cut"); assert "AUG25 holds the days" in str(rc), (rc, o)
def early(): pulled(last=22440 + 240); loaded(); rc, o = run("cut"); assert "no bar of the last five minutes" in str(rc), (rc, o)              # the last bar begins at 15:33
def cut_open(): pulled(); loaded(); os.remove("data1_sensex_out/CLOSES/2026-10-22/SENSEX/2026-10-29.json"); rc, o = run("cut"); assert "closes finished 3 of 4" in str(rc), (rc, o)
def cut_wrong(): pulled(); loaded(); open("data1_cut2_out/MANIFEST.txt", "w").write("0  A_SENSEX.csv.gz  rows 1\n"); rc, o = run("cut"); assert "not the file that was loaded" in str(rc), (rc, o)
def cut_other():
    def ch(rows): rows[5][7] = "1"
    pulled(); loaded(change=ch); rc, o = run("cut"); assert "not equal 1" in str(rc) and not os.path.exists("data1_sensex_cut/MANIFEST.txt"), (rc, o)
def cut_gone():
    def ch(rows): rows.append(rows[0][:3] + ["99999", "CE"] + rows[0][5:])
    pulled(); loaded(change=ch); rc, o = run("cut"); assert "not there now 1" in str(rc), (rc, o)
def cut_found():        # a contract that the pull of 26 Dec lost: named, and its closing reading is kept
    pulled(); loaded(lack={("2026-10-22", "80100", "PE")}); rc, o = run("cut"); assert rc == 0 and "lacks: 80100 PE" in o and [x for x in out("gates_SENSEX.csv.gz") if x[1][:10] == "2026-10-15" and x[3:5] == ["80100", "PE"]], (rc, o)
def cut_none(): pulled(); loaded(lack={("2026-10-22", k, o) for k in ("80000", "80100") for o in ("CE", "PE")}); rc, o = run("cut"); assert "loaded rows 0" in str(rc), (rc, o)


CELLS = [(complete, 'for tag in ("NOV26", "CLOSES") + WEEKS:\n            if tag == "CLOSES"', 'for tag in WEEKS:\n            if tag == "CLOSES"'), (plan, "        if plan_only:", "        if False:"), (capped, "p.guarded_call(fn, g.capped(params, p.now_ist().date()))", "p.guarded_call(fn, params)"),
         (other_week, "            if tuple(need) != exps:", "            if False:"), (other_close, "if listed != [day, e]:", "if False:"), (failed, "bad += m.pull_expiry(fy, IDX, idx, CLOSES[day], raw, day, day, {\"B\"}) or 0", "m.pull_expiry(fy, IDX, idx, CLOSES[day], raw, day, day, {\"B\"}); os.path.exists(p.REFUSED) and os.remove(p.REFUSED)"),
         (limit, "m.call = lambda fn, params: p.guarded_call(fn, g.capped(params, p.now_ist().date()))", "pass"), (too_many, "if total > MOST:", "if False:"), (hours, "    m = g.patched_puller()\n    import data1_pull as p\n    p.check_hours()", "    m = g.patched_puller()\n    import data1_pull as p\n    p.check_hours = lambda t=None: None"),
         (cut_ok, "[r for r in rows if g.local(r[1])[1] == STOP]", "rows"), (muhurat, "k = g.Keep(nov)", "k = g.Keep(nov); k.writerow = nov.writerow"), (no_day, "if days != [g.ANCHOR] + g.SESSIONS:", "if False:"), (no_week_day, "if days != five:", "if False:"), (early, "    if bad:\n        raise SystemExit(\"STOPPED: %s: no bar", "    if False:\n        raise SystemExit(\"STOPPED: %s: no bar"),
         (cut_open, "        if not ok:\n            raise", "        if False:\n            raise"), (cut_wrong, "if len(want) != 1 or d.sha(LOADED) != want[0][0]:", "if False:"), (cut_other, "if not old or gone or other:", "if not old or gone:"), (cut_gone, "if not old or gone or other:", "if not old or other:"), (cut_none, "if not old or gone or other:", "if gone or other:"),
         (cut_found, "found = sorted({(float(r[3]), r[4]) for r in rows if (r[3], r[4]) not in held})", "found, late = [], [r for r in late if (r[3], r[4]) in held]")]


def main():
    here, bad = os.getcwd(), 0
    for cell, old, new in CELLS:
        res = []
        for broken in (False, True):
            with tempfile.TemporaryDirectory(prefix="sxp") as t:
                for n in MODS:
                    s = ((ROOT / "tools/fyers_pull" if n.startswith("fyers") else HERE) / (n + ".py")).read_text(encoding="utf-8")
                    if n == "data1_sensex_pull": assert s.count(old) == 1, (cell.__name__, "mutation target", s.count(old)); s = s.replace(old, new) if broken else s
                    (pathlib.Path(t) / (n + ".py")).write_text(s, encoding="utf-8")
                os.chdir(t); keep = list(sys.path); sys.path.insert(0, t)
                try: cell(); res.append(True)
                except (AssertionError, SystemExit, KeyError, IndexError, FileNotFoundError, TypeError, ValueError) as e:
                    res.append(False)
                    if not broken: print(cell.__name__, type(e).__name__, str(e)[-1800:])
                finally: os.chdir(here); sys.path[:] = keep
        good = res == [True, False]; bad += not good
        print("%-12s good copy %s, broken copy %s" % (cell.__name__, "passes" if res[0] else "FAILS", "caught" if not res[1] else "NOT CAUGHT"), flush=True)
    print("DATA1-SENSEX-PULL", "PASS (%d/%d)" % (len(CELLS), len(CELLS)) if not bad else "FAIL")
    return bad


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
