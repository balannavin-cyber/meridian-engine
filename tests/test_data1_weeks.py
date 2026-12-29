"""Tests for docs/research/data/data1_weeks.py, pull and cut. No network, no database. Run: python tests/test_data1_weeks.py
The REAL puller (tools/fyers_pull/fyers_pull_chain_1m.py), data1_pull.py and data1_cut.py run against a stand-in for Fyers. Each cell also runs against a broken copy and must fail there."""
import contextlib, csv, gzip, importlib, io, os, pathlib, sys, tempfile, types
from datetime import date, datetime, timedelta, timezone

ROOT = pathlib.Path(__file__).resolve().parents[1]; HERE = ROOT / "docs/research/data"; sys.dont_write_bytecode = True
MODS = ("fyers_pull_chain_1m", "data1_pull", "data1_cut", "data1_load", "data1_weeks")
EXPS = ["2025-04-24", "2025-04-30", "2025-05-08", "2025-05-15", "2025-05-29", "2025-07-17", "2025-07-24", "2025-07-31", "2025-08-07", "2025-08-28", "2025-10-14", "2025-10-20", "2025-10-28", "2025-11-04", "2025-11-25",
        "2025-12-16", "2025-12-23", "2025-12-30", "2026-01-06", "2026-01-27", "2026-02-10", "2026-02-17", "2026-02-24", "2026-03-02", "2026-03-30"]
STRIKES = (24000, 24050, 24100)

class Fyers:
    """Two bars at 09:15 and 09:16 and one at 15:29 a day for each contract. refuse(symbol, how often asked) gives an answer instead."""
    def __init__(self, exps=EXPS, refuse=lambda s, n: None, strikes=STRIKES, price=100): self.exps, self.refuse, self.strikes, self.price, self.asked = exps, refuse, strikes, price, {}
    def expiry_dates(self, q): return {"s": "ok", "data": {"expiry_dates": {"options": [e for e in self.exps if q["range_from"] <= e <= q["range_to"]], "futures": []}}}
    def history_underlying_symbols(self, q): e = q["expiry_date"]; return {"s": "ok", "data": {"contracts": {"options": ["NSE:NIFTY%s%s%s%d%s" % (e[2:4], "M", e[8:], k, o) for k in self.strikes for o in ("CE", "PE")]}}}
    def fno_historical_data(self, q):
        s = q["symbol"] + q["range_from"]; self.asked[s] = self.asked.get(s, 0) + 1; r = self.refuse(s, self.asked[s])
        if r: return r
        d, out = date.fromisoformat(q["range_from"]), []
        while d <= date.fromisoformat(q["range_to"]):
            t = int(datetime(d.year, d.month, d.day, 3, 45, tzinfo=timezone.utc).timestamp())
            out += [[t + x, 1, 1, 1, self.price, v, 7500 + x] for x, v in ((0, 5), (60, 0), (22440, 3))]; d += timedelta(1)
        return {"s": "ok", "candles": out, "columns": ["ts", "o", "h", "l", "c", "v", "open_interest"]}

def run(what, fy=None):
    for n in MODS: sys.modules.pop(n, None)
    w = importlib.import_module("data1_weeks"); p = importlib.import_module("data1_pull"); p.check_hours = lambda t=None: None; p.INTERVAL = 0; p.m.login = lambda: fy
    p.time = types.SimpleNamespace(monotonic=__import__("time").monotonic, sleep=lambda s: None); p.MAX_PER_MIN = 10 ** 6; p.m.time = types.SimpleNamespace(time=__import__("time").time, sleep=lambda s: None)
    o = io.StringIO()
    with contextlib.redirect_stdout(o):
        try: rc = getattr(w, what)()
        except SystemExit as e: rc = str(e)
    return rc, o.getvalue()

def loaded(lack=(), change=None):       # the file of 26 Dec: December's cut without the contracts it lost
    import data1_cut as d; import data1_weeks as w; import glob
    k, files = w.Keep(d, *w.WEEKS["DEC"][:2]), sorted(glob.glob("data1_weeks_out/DEC/NIFTY/*.csv.gz"))
    for p in files: d.cut_file(p, "DEC", k, d.ranks(files)(os.path.basename(p)[:10]), {})
    rows = [r for r in k.rows if (r[2], r[3], r[4]) not in lack]
    if change: change(rows)
    os.makedirs("data1_cut2_out", exist_ok=True)
    with gzip.open("data1_cut2_out/B3_NIFTY.csv.gz", "wt", newline="") as g: c = csv.writer(g, lineterminator="\n"); c.writerow(d.COLS); c.writerows(rows)
    open("data1_cut2_out/MANIFEST.txt", "w").write("%s  B3_NIFTY.csv.gz  rows %d\n" % (d.sha("data1_cut2_out/B3_NIFTY.csv.gz"), len(rows)))
    return len(k.rows), len(rows)
def out(name): return list(csv.reader(gzip.open("data1_weeks_cut/" + name, "rt")))[1:]
LOST = {("2025-12-16", "24050", "CE"), ("2025-12-30", "24000", "PE")}

def complete():
    rc, o = run("pull", Fyers()); assert rc == 0 and "WEEKS PULL COMPLETE" in o and "contracts in all 90," in o and o.count("  COMPLETE") == 5 and o.index("contracts in all") < o.index("fyers_pull_chain_1m  "), o
def other_week():       # one week lists another expiry: that week alone is left out
    rc, o = run("pull", Fyers([e for e in EXPS if e != "2025-10-20"])); assert rc == 1 and "OCT  LEFT OUT" in o and "OCT  NOT COMPLETE: expiries finished 0 of 3" in o and o.count("  COMPLETE") == 4, o
def failed():           # refused three times: named, unfinished; the second run asks for that expiry only
    bad = lambda s, n: {"s": "error", "code": -99, "message": "x"} if "M2424050CE" in s and s.endswith("2025-04-21") and n <= 3 else None
    f = Fyers(refuse=bad); rc, o = run("pull", f); assert rc == 1 and "APR  NOT COMPLETE: expiries finished 2 of 3" in o and "FAILED contract NSE:NIFTY25M2424050CE" in o and "NIFTY25M2424050CE" in open("data1_refused.csv").read(), o
    n = sum(f.asked.values()); rc, o = run("pull", f); assert rc == 0 and sum(f.asked.values()) == n + 6, o
def limit(): rc, o = run("pull", Fyers(refuse=lambda s, n: {"s": "error", "code": 429, "message": "limit"} if s.endswith("2025-07-14") else None)); assert rc == 1 and "rate-limit" in o and "OCT  NOT COMPLETE: expiries finished 0" in o, o
def too_many(): f = Fyers(strikes=range(20000, 20600)); rc, o = run("pull", f); assert rc == 1 and "Nothing is pulled" in o and not f.asked, o
def cut_ok():
    run("pull", Fyers()); whole, had = loaded(LOST); rc, o = run("cut"); assert rc == 0 and "WEEKS CUT COMPLETE" in o and o.count("lost and found") == 2 and "2025-12-16 24050 CE" in o, (rc, o)
    d = out("december_NIFTY.csv.gz"); assert {(r[2], r[3], r[4]) for r in d} == LOST and len(d) == whole - had
    f = out("four_weeks_NIFTY.csv.gz"); days = sorted({r[1][:10] for r in f}); assert len(days) == 20 and days[0] == "2025-04-21" and days[-1] == "2026-02-13" and all(r[5] < r[1] for r in f)
def cut_none(): run("pull", Fyers()); loaded(); rc, o = run("cut"); assert rc == 0 and "rows of lost contracts 0" in o and out("december_NIFTY.csv.gz") == [], (rc, o)
def cut_other():        # Fyers now shows another figure on a loaded row
    def ch(rows): rows[5][7] = "1"
    run("pull", Fyers()); loaded(LOST, ch); rc, o = run("cut"); assert "not equal 1" in str(rc) and not os.path.exists("data1_weeks_cut/MANIFEST.txt"), (rc, o)
def cut_gone():
    def ch(rows): rows.append(["NIFTY", "2025-12-15 04:00:00+00", "2025-12-16", "99999", "CE"] + rows[0][5:])
    run("pull", Fyers()); loaded(LOST, ch); rc, o = run("cut"); assert "loaded rows not there 1" in str(rc), (rc, o)
def cut_late():         # new rows of a contract that was loaded: not a lost contract
    def ch(rows): del rows[3]
    run("pull", Fyers()); loaded(LOST, ch); rc, o = run("cut"); assert "already loaded 1" in str(rc), (rc, o)
def cut_wrong(): run("pull", Fyers()); loaded(LOST); open("data1_cut2_out/MANIFEST.txt", "w").write("0  B3_NIFTY.csv.gz  rows 1\n"); rc, o = run("cut"); assert "not the file that was loaded" in str(rc), (rc, o)
def cut_open(): run("pull", Fyers()); loaded(LOST); os.remove("data1_weeks_out/JUL/NIFTY/2025-07-24.json"); rc, o = run("cut"); assert "JUL  NOT COMPLETE" in str(rc), (rc, o)

CELLS = [(complete, '"2025-07-31"))', '"2025-08-07"))'), (other_week, "                bad += 1\n                continue", "                bad += 1"), (failed, "bad += m.run(fy, only=\"NIFTY\") or 0", "m.run(fy, only=\"NIFTY\"); os.path.exists('data1_refused.csv') and os.remove('data1_refused.csv')"),
         (limit, "m.call = p.guarded_call", "pass"), (too_many, "if total > MOST:", "if False:"), (cut_ok, "for t in NEW for r in got[t]", "for t in NEW[:3] for r in got[t]"), (cut_none, "(r[2], r[3], r[4]) not in held]", "True]"),
         (cut_other, "if gone or other or late:", "if gone or late:"), (cut_gone, "if gone or other or late:", "if other or late:"), (cut_late, "if gone or other or late:", "if gone or other:"),
         (cut_wrong, "if len(want) != 1 or d.sha(LOADED) != want[0][0]:", "if False:"), (cut_open, "len(have) == len(exps) and not thin and not extra", "True")]

def main():
    here, bad = os.getcwd(), 0
    for cell, old, new in CELLS:
        res = []
        for broken in (False, True):
            with tempfile.TemporaryDirectory(prefix="wk") as t:
                for n in MODS:
                    s = ((ROOT / "tools/fyers_pull" if n.startswith("fyers") else HERE) / (n + ".py")).read_text(encoding="utf-8")
                    if n == "data1_weeks": assert s.count(old) == 1, (cell.__name__, "mutation target", s.count(old)); s = s.replace(old, new) if broken else s
                    (pathlib.Path(t) / (n + ".py")).write_text(s, encoding="utf-8")
                os.chdir(t); keep = list(sys.path); sys.path.insert(0, t)
                try: cell(); res.append(True)
                except (AssertionError, SystemExit, KeyError, IndexError, FileNotFoundError, TypeError) as e:
                    res.append(False)
                    if not broken: print(cell.__name__, type(e).__name__, str(e)[-1800:])
                finally: os.chdir(here); sys.path[:] = keep
        good = res == [True, False]; bad += not good
        print("%-11s good copy %s, broken copy %s" % (cell.__name__, "passes" if res[0] else "FAILS", "caught" if not res[1] else "NOT CAUGHT"), flush=True)
    print("DATA1-WEEKS", "PASS (%d/%d)" % (len(CELLS), len(CELLS)) if not bad else "FAIL")
    return bad

if __name__ == "__main__":
    sys.exit(1 if main() else 0)
