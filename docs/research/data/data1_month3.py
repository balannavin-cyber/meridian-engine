#!/usr/bin/env python3
"""MR-DATA step 5: a month of SENSEX's older year, with the third builder version. Box, read-only (merdian_ro). Writes one file on "build" and "compare", none otherwise.

  ( ulimit -v 700000; nice -n 10 python3 -B docs/research/data/data1_month3.py count 2025-06 )                        days, expiries, bars and spot minutes. No price, no open interest
  ( ulimit -v 700000; nice -n 10 python3 -B docs/research/data/data1_month3.py compare 2025-06 OUT.csv.gz )           NIFTY's month by this code against the rows loaded
  ( ulimit -v 700000; nice -n 10 python3 -B docs/research/data/data1_month3.py build 2025-06 OUT.csv.gz )
  ( ulimit -v 700000; nice -n 10 python3 -B docs/research/data/data1_month3.py check 2025-06 FIRST.csv.gz SECOND.csv.gz )
  python3 -B docs/research/data/data1_month3.py hours                                                                 may a heavy job start now? Used by data1_sensex_run.sh

It stops unless all three versions and the check script are byte for byte (LF) the accepted ones. A month enters MONTHS by a patch, on the engine's word.

CHECKS of a SENSEX month. A1, A2, A4 and C are data1_build_check.py's own. A5 is the form of the cut. B has the same lines, words and tie rules as NIFTY's B; what is blank is not in it:
  front   walls, max pain, open-interest change, gross, pin, top share, ATM IV, skew, front less next      next   ATM IV, skew
  As for NIFTY, a figure or a run that only one side has fails the check. D fell away with net gamma.

HOURS (engine, 2 Jan 2027). core/trading_calendar_gate.py says whether today is a trading day; it is asked in the production checkout, where its settings are.
  a day without trading                 any time
  a trading day                         15:55 to 05:00, as before. So also when the gate cannot tell (it then says "open", and here that counts as a trading day)
  a day in the calendar's special_sessions      never. The gate calls such a session on a weekend closed (ADR-020 Amendment A); for this job it is a trading day, and its hours are its own
HEAVY JOBS that stop a start: any process with docs/research/, rebuild_, replay_, backfill or pg_dump in its command; and any other python or psql that has run for more than 60 seconds.
  Not counted: networkd-dispatcher, unattended-upgrade, kite_callback. Only the script's name is printed, never its command.
"""
import csv
import gzip
import hashlib
import io
import json
import os
import re
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone
from statistics import median

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import data1_build as B  # noqa: E402
import data1_build_check as C  # noqa: E402
import data1_build3 as B3  # noqa: E402
import data1_month as M1  # noqa: E402

CODE3 = "0972f33558e4f20124eba66ca1477915ddab43406ea34e0695a0f19e3e8c4398"          # data1_build3.code_sha(): all three versions
# month: index, first day, last day, the days of its Fyers week, and the runs check B must be able to judge there (front, next), stated before the run.
# The rule is NIFTY's: 71 marks a day; not the week's first day, and not a contract's first pulled day. June: front 17 to 20 June; next 17, 19, 20 June (1 July was first pulled on the 18th)
MONTHS = {"2025-06": ("SENSEX", date(2025, 6, 1), date(2025, 6, 30), M1.WEEK(2025, 6, 16, 20), (284, 213))}
COUNT = ("select expiry_date::text as expiry_date, count(*) as bars, min(extract(epoch from bar_ts)::bigint % 86400 / 60) as a, max(extract(epoch from bar_ts)::bigint % 86400 / 60) as z from public.hist_option_bars_1m "
         "where instrument_id = (select id from public.instruments where symbol = '{sym}') and trade_date = date '{day}' and bar_ts >= '{day} 09:15:00+00' and bar_ts < '{day} 15:30:00+00' and expiry_date between date '{day}' and date '{last}' group by 1 order by 1")
SERIES = [("open interest", "call_oi", (1,), 560), ("open-interest change", "call_oi_chg", (1,), 600), ("max pain", "max_pain", (1,), 560), ("walls", "put_wall call_wall", (1,), 560), ("gross, pin, top share", "gross_band_cr pin_strike", (1,), 560),
          ("ATM IV", "atm_iv", (1, 2), 560), ("skew, put, from 10:00", "skew_put", (1,), 600), ("skew, put side", "skew_put", (2,), 560), ("skew, call side", "skew_call", (1, 2), 560), ("front less next", "front_less_next", (1,), 560), ("expected move", "exp_move_pts", (1, 2), 560)]
ENGINE = os.environ.get("MERIDIAN_ENGINE_DIR", os.path.expanduser("~/meridian-engine"))
HEAVY, KNOWN = ("docs/research/", "rebuild_", "replay_", "backfill", "pg_dump"), ("networkd-dispatcher", "unattended-upgrade", "kite_callback")


# ------------------------------------------------------------------ may a job start
def gate(day):
    """open, closed, special or unknown"""
    try:
        with open(os.path.join(ENGINE, "trading_calendar.json"), encoding="utf-8") as f:
            if day in {x["date"] for x in json.load(f).get("special_sessions", [])}:
                return "special"
        p = subprocess.run([sys.executable, "-B", "-c", "import sys; from core.trading_calendar_gate import is_trading_day as t; print('open' if t(sys.argv[1]) else 'closed')", day], cwd=ENGINE, capture_output=True, text=True, timeout=60)
        said = p.stdout.split()
        return said[-1] if p.returncode == 0 and said and said[-1] in ("open", "closed") and "failing open" not in p.stderr else "unknown"
    except Exception:
        return "unknown"


def heavy(ps, me):
    """ps: lines of 'pid, seconds running, command'. Names of the jobs that stand in the way."""
    out = []
    for line in ps.splitlines():
        x = line.split(None, 2)
        if len(x) < 3 or not x[0].isdigit() or int(x[0]) in me or any(k in x[2] for k in KNOWN):
            continue
        prog = os.path.basename(x[2].split()[0])
        if not prog.startswith(("python", "psql", "pg_dump", "postgres:")):
            continue
        if any(h in x[2] for h in HEAVY) or int(x[1]) > 60:
            out.append(next((os.path.basename(w) for w in x[2].split() if w.endswith(".py")), prog))
    return out


def may_start(hhmm, day, jobs):
    if jobs:
        return False, "another job is running: %s" % ", ".join(sorted(set(jobs)))
    if day == "special":
        return False, "a special session is listed for today"
    if day == "closed":
        return True, "a day without trading"
    return not 500 <= hhmm < 1555, "%s: 15:55 to 05:00 only" % ("a trading day" if day == "open" else "the calendar gave no clear answer, so a trading day")


def hours(out=print):
    now = datetime.now(timezone(timedelta(hours=5, minutes=30)))
    ps = subprocess.run(["ps", "-eo", "pid=,etimes=,args="], capture_output=True, text=True, check=True).stdout
    ok, why = may_start(now.hour * 100 + now.minute, gate(now.date().isoformat()), heavy(ps, {os.getpid(), os.getppid()}))
    out("HOURS %s  %s: %s" % (now.strftime("%a %d %b %H:%M"), "may start" if ok else "MAY NOT START", why))
    return ok


# ------------------------------------------------------------------ the month
def same_code():
    with open(C.__file__, "rb") as f:
        checks = hashlib.sha256(f.read().replace(b"\r\n", b"\n")).hexdigest()
    if B3.SECOND_SHA() != M1.CODE2 or checks != M1.CHECKS:
        raise SystemExit("STOPPED: the first two versions or the checks are not the accepted ones")
    if B3.code_sha() != CODE3:
        raise SystemExit("STOPPED: the third version is not the accepted one: %s" % B3.code_sha())
    B3.use()


def take(month):
    same_code()
    if month not in MONTHS:
        raise SystemExit("STOPPED: %s is not a SENSEX month the engine has accepted. Accepted: %s" % (month, ", ".join(MONTHS)))
    sym, first, last, week, _ = MONTHS[month]
    if sym != "SENSEX" or len(week) < 2 or not all(first <= d <= last for d in week):
        raise SystemExit("STOPPED: not SENSEX, or the Fyers week does not lie in the month")
    B.MONTHS = {month: (sym, first, last)}
    return week


def count(read, month, out=print):
    """What the vendor's table holds, before the build. A session with fewer than two expiries would stop the build."""
    take(month)
    sym, first, last = MONTHS[month][:3]
    n = thin = 0
    for k in range((last - first).days + 1):
        d = first + timedelta(k)
        got = read(COUNT.format(sym=sym, day=d, last=d + timedelta(B.NEAR)))
        spots = len(B.spot_day(read, sym, d))
        if not got:
            if d.weekday() < 5 or spots:
                out("%s %s  no option bar; marks with a spot %d" % (d, d.strftime("%a"), spots))
            continue
        n += 1
        thin += len(got) < 2
        out("%s %s  marks with a spot %2d of %d   %s%s" % (d, d.strftime("%a"), spots, len(B.MARKS), "   ".join("%s: %s bars, %02d:%02d to %02d:%02d" % (g["expiry_date"], g["bars"], *divmod(int(g["a"]), 60), *divmod(int(g["z"]), 60)) for g in got[:2]),
                                                     "" if len(got) > 1 else "   ONE EXPIRY ONLY: THE BUILD WOULD STOP HERE"))
    out("COUNT %s %s  sessions %d, at most %d rows; sessions with one expiry only %d" % (sym, month, n, n * 2 * len(B.MARKS), thin))
    return not thin


def build(read, month, path, out=print):
    take(month)
    sym, _, _, week, _ = MONTHS[month]
    got = read(M1.HELD.format(sym=sym, a=week[0], b=week[-1], legs="('-', 0, '-')"))[0]
    if int(got["days"]) != len(week):
        raise SystemExit("STOPPED: %s waits. Of its Fyers week %d of %d days are loaded" % (month, int(got["days"]), len(week)))
    sha = B.write(B.build(read, month, out), path)
    out("code sha256 %s\n%s  bytes %d  sha256 %s\nBUILD COMPLETE" % (B.code_sha(), path, os.path.getsize(path), sha))
    return sha


def compare(read, month, path, out=print, loaded=None):
    """NIFTY's month, built by this code, against the file that was loaded: equal in every column but code_sha256."""
    same_code()
    if month not in M1.LOADED:
        raise SystemExit("STOPPED: %s is not loaded from a file in git" % month)
    sym, first, last, sha = M1.LOADED[month]
    with open(loaded or os.path.join(B.HERE, "data1_series_%s.csv.gz" % month), "rb") as f:
        raw = f.read()
    if hashlib.sha256(raw).hexdigest() != sha:
        raise SystemExit("STOPPED: the file in git is not the one that was loaded")
    B.MONTHS = {month: (sym, first, last)}
    B.write(B.build(read, month, out), path)
    old = list(csv.DictReader(io.StringIO(gzip.decompress(raw).decode())))
    with gzip.open(path, "rt", newline="") as f:
        new = list(csv.DictReader(f))
    cols = [c for c in B.COLS if c != "code_sha256"]
    bad = {c: sum(x[c] != y[c] for x, y in zip(old, new)) for c in cols}
    good = len(old) == len(new) and not any(bad.values()) and {r["code_sha256"] for r in new} == {CODE3} and list(old[0]) == list(new[0]) == B.COLS
    out("COMPARE %s %s  rows loaded %d, rebuilt %d; columns compared %d, with a difference: %s; code %s against %s   %s" % (
        sym, month, len(old), len(new), len(cols), ", ".join("%s %d" % x for x in bad.items() if x[1]) or "none", CODE3[:8], old[0]["code_sha256"][:8], "EQUAL" if good else "DIFFERENT"))
    return good


# ------------------------------------------------------------------ the checks
def part_a5(rows, out):
    """The cut, read from the file itself: what must be blank is blank, what must be there is there, and each new label stands exactly where its rule says."""
    bad = Counter()
    for r in rows:
        front, last_day, skew = r["expiry_rank"] == "1", r["trade_date"] == r["expiry_date"], r["skew_put"] != "" or r["skew_call"] != ""
        early = front and not last_day and r["mark"] < 600
        for what, wrong in (("another index", r["symbol"] != "SENSEX"), ("net gamma, sign, DEX or a wall to the stop", any(r[c] != "" for c in B3.NEVER)), ("open interest in a next row", not front and any(r[c] != "" for c in B3.NOT_NEXT)),
                            ("no open interest in a front row", front and "" in (r["call_oi"], r["put_oi"], r["carried_oi_pct"], r["max_pain"])), ("put skew before 10:00", early and r["skew_put"] != ""), ("a label of a blank figure", bool(r["lab"] & B3.GONE)),
                            ("WALL_WINDOW_NOT_PROVEN", ("WALL_WINDOW_NOT_PROVEN" in r["lab"]) != (front and not last_day and (r["put_wall"] != "" or r["call_wall"] != ""))), ("SKEW_PUT_OPENING", ("SKEW_PUT_OPENING" in r["lab"]) != early),
                            ("SKEW_WEAK_CONTROL", ("SKEW_WEAK_CONTROL" in r["lab"]) != (not front and skew)), ("NEXT_PRICES_ONLY", ("NEXT_PRICES_ONLY" in r["lab"]) == front), ("SKEW_NOT_CHECKED", ("SKEW_NOT_CHECKED" in r["lab"]) != (last_day and skew)),
                            ("spot source", r["spot_source"] != ("fyers_index_candles" if r["trade_date"] == B3.NO_SPOT.isoformat() else "hist_spot_bars_1m"))):
            bad[what] += wrong
    bad = {k: n for k, n in bad.items() if n}
    out("A5  blanks and labels of SENSEX: %d rows, broken: %s   %s" % (len(rows), ", ".join("%s %d" % x for x in bad.items()) or "none", "ok" if not bad else "FAIL"))
    return not bad


def part_b(read, rows, sym, out, days):
    """data1_build_check.part_b for what SENSEX has. Lines and words are the same; tests/test_data1_month3.py holds the two against each other on NIFTY rows."""
    fy, legs = C.fyers_rows(read, sym, days)
    if sym == "SENSEX":
        fy = {k: dict(B3.cut(f), judged=f["judged"]) for k, f in fy.items()}
    ours = {(r["trade_date"], r["expiry_date"], r["mark"]): r for r in rows}
    got, miss, n = {1: defaultdict(list), 2: defaultdict(list)}, [], Counter()
    for k, f in sorted(fy.items()):
        o, rank, last_day = ours.get(k), f["expiry_rank"], k[0] == k[1]
        if not f["judged"]:
            continue
        if o is None or int(o["expiry_rank"]) != rank:
            miss.append("%s %02d:%02d %s" % (k[0], k[2] // 60, k[2] % 60, k[1]))
            continue
        g = got[rank]
        n[rank] += 1
        def both(c):
            a, b = C.num(o, c), f[c]
            if (a is None) != (b is None):
                g["lone " + c].append(k)
            return (a, float(b)) if a is not None and b is not None else None
        y = both("atm_iv")
        if y:
            g["ATM IV"].append(100 * abs(y[0] / y[1] - 1))
        for c, name in (("skew_put", "skew, put"), ("skew_call", "skew, call")):
            y = both(c) if not last_day else None
            if y:
                g[name].append(abs(y[0] - y[1]))
        if rank == 2:
            continue
        oi = {s: {a: q or 0 for (a, t), (_, q, _) in legs[k].items() if t == s} for s in ("CE", "PE")}
        w = [both("put_wall"), both("call_wall")]
        if all(w):
            g["walls"].append(all(a == b or oi[s].get(a, 0) >= B.WALL_TIE * oi[s].get(b, 0) > 0 for (a, b), s in zip(w, ("PE", "CE"))))
        a, b = both("max_pain")
        K = sorted(set(oi["CE"]) | set(oi["PE"]))
        g["max pain"].append(abs(K.index(a) - K.index(b)) if a in K else 99)
        if k[2] >= 600:
            for c, s in (("call_oi_chg", "call_oi"), ("put_oi_chg", "put_oi")):
                y = both(c)
                if y:
                    g["change"].append(abs(y[0] - y[1]) <= 0.006 * f[s])
        y = both("front_less_next")
        if y:
            g["front less next"].append(abs(y[0] - y[1]))
        y, t, p = both("gross_band_cr"), both("gross_top_share"), both("pin_strike")
        if y:
            g["gross"].append(100 * abs(y[0] / y[1] - 1))
            g["top share"].append(100 * abs(t[0] - t[1]))
            ok = p[0] == p[1]
            if not ok and "NEAR_TIE" in f["labels"]:
                s = B.S.solve_mark(f["spot"], legs[k], k[2])
                ok = B.S.pin(B.gross_rows(f["spot"], legs[k], s))[1] == p[0]
            g["pin"].append(ok)
    asked = {k[:2] for k, f in fy.items() if f["judged"]}
    lack = ["%s %02d:%02d %s" % (k[0], k[2] // 60, k[2] % 60, k[1]) for k in sorted(ours) if k[:2] in asked and k not in fy]
    share = lambda x: 100.0 * sum(x) / len(x)
    inside = lambda x, w: 100.0 * sum(v <= w for v in x) / len(x)
    lines = {"walls": lambda x: (share(x) >= 98, "same %.2f %% (98)" % share(x)), "max pain": lambda x: (share([v == 0 for v in x]) >= 95 and max(x) <= 1, "same %.2f %% (95), furthest %d strikes (1)" % (share([v == 0 for v in x]), max(x))),
             "change": lambda x: (share(x) >= 95, "within 0.6 %%: %.2f %% (95)" % share(x)), "gross": lambda x: (median(x) <= 5 and inside(x, 10) >= 90, "median %.3f %% (5), within 10 %%: %.2f %% (90)" % (median(x), inside(x, 10))),
             "pin": lambda x: (share(x) >= 95, "same %.2f %% (95)" % share(x)), "top share": lambda x: (median(x) <= 1, "median %.3f points (1)" % median(x)),
             "ATM IV": lambda x: (median(x) <= 2 and inside(x, 5) >= 95, "median %.3f %% (2), within 5 %%: %.2f %% (95)" % (median(x), inside(x, 5)))}
    lines.update({k: lambda x: (median(x) <= 0.5, "median %.3f points (0.5)" % median(x)) for k in ("skew, put", "skew, call", "front less next")})
    good = not miss and not lack
    out("\nB   THE SAME CODE ON FYERS' BARS, %s to %s. Runs judged: front %d, next %d. Runs the file lacks: %d. Runs Fyers lacks: %d" % (days[0], days[-1], n[1], n[2], len(miss), len(lack)))
    for x in (miss + lack)[:20]:
        out("      only one side has the run: %s" % x)
    for rank in (1, 2):
        for name, fn in lines.items():
            if rank == 2 and name not in ("ATM IV", "skew, put", "skew, call"):
                continue
            x = got[rank][name]
            ok, words = fn(x) if x else (False, "NOTHING TO JUDGE")
            good &= ok
            out("B   %-5s %-16s %5d  %-62s %s" % ("front" if rank == 1 else "next", name, len(x), words, "ok" if ok else "FAIL"))
        for name in sorted(got[rank]):
            if name.startswith("lone "):
                x = got[rank][name]
                good = False
                out("B   %-5s only one side has %s on %d runs, first %s %02d:%02d   FAIL" % ("front" if rank == 1 else "next", name[5:], len(x), x[0][0], x[0][2] // 60, x[0][2] % 60))
    return good, (n[1], n[2])


def part_c(rows, out):
    """data1_build_check.part_c on the series SENSEX has. It asks every row for its carried share; a next row has none, so a zero stands in and that one line is not shown."""
    real, C.SERIES = C.SERIES, SERIES
    try:
        C.part_c([r if r["expiry_rank"] == "1" else dict(r, carried_oi_pct="0") for r in rows], lambda t: None if t.startswith("C   carried open interest, next") else out(t))
    finally:
        C.SERIES = real
    out("C   EXPIRY DAYS, SENSEX: the width of the wall window is not proven (register, L15). On ordinary days every wall carries WALL_WINDOW_NOT_PROVEN")


def check(read, month, first, second, out=print):
    week, want = take(month), MONTHS[month][4]
    sym, rows = MONTHS[month][0], C.load(first)
    out("SCOPE: %s, %s, %d rows.   CHECK B SHOULD JUDGE: front %d, next %d" % (sym, month, len(rows), *want))
    a, a5 = C.part_a(rows, first, second, out), part_a5(rows, out)
    b, got = part_b(read, rows, sym, out, week)
    part_c(rows, out)
    out("")
    a4, enough = C.part_a4(read, rows, sym, out), all(g >= 0.9 * w for g, w in zip(got, want))
    out("CHECK B JUDGED: front %d of %d, next %d of %d   %s" % (got[0], want[0], got[1], want[1], "enough" if enough else "INCONCLUSIVE: THE MONTH STOPS HERE"))
    good = a and a4 and a5 and b and enough
    out("CHECKS  A1, A2 %s   A4 %s   A5 %s   B %s   %s" % ("ok" if a else "FAIL", "ok" if a4 else "FAIL", "ok" if a5 else "FAIL", "ok" if b else "FAIL", "ALL HOLD: to the engine" if good else "THE STEP STOPS: to the engine, no line is moved"))
    return good


if __name__ == "__main__":
    a, modes = sys.argv[1:], {"count": (count, 2), "build": (build, 3), "compare": (compare, 3), "check": (check, 4)}
    say = lambda t: print(t, flush=True)
    if a == ["hours"]:
        sys.exit(0 if hours(say) else 1)
    if not a or a[0] not in modes or len(a) != modes[a[0]][1]:
        sys.exit("give: count MONTH, or: compare MONTH OUT.csv.gz, or: build MONTH OUT.csv.gz, or: check MONTH FIRST.csv.gz SECOND.csv.gz, or: hours")
    from replay_situations import psql_json
    import run_chain_store as CS
    reader = CS.Gate(psql_json)
    try:
        sys.exit(0 if modes[a[0]][0](reader.read, *a[1:], out=say) else 1)
    except CS.Stop as ex:
        print("STOPPED: %s" % ex)
        sys.exit(3)
