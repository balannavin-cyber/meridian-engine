#!/usr/bin/env python3
"""MR-DATA gate S5 (page DATA1_SENSEX_step4_2026-12-31.md): OUR FORWARD AGAINST THE FUTURE THAT EXPIRES WITH THE OPTION, SENSEX. Box, read-only (merdian_ro).

  ( ulimit -v 700000; nice -n 10 python3 -B docs/research/data/data1_s5.py )

THE DEFINITIONS, written 2 Jan 2027 while S4 was running, before its result was seen and before any SENSEX future was compared with our forward. The form is NIFTY's gate N2 (27 Dec: PASS on V, FAIL in three of four
groups on Q), and so is the code: data1_net.py, part `forward`, unchanged, sha256 in FILES with the files it stands on. Set in memory: the index in its three questions, `volume > 0` for
the future, and the named days. This file adds the counts that the engine set, the fill of 28 April 2025, and the summary.

QUESTION   is the forward that our solve takes from put-call parity the market's? The future says so on days when it expires with the option. S4 proves everything but this
DAYS       named in V_DAYS and Q_DAYS, as count 3 found them (31 Dec 2026): every day on which the front option and a SENSEX future expire together. None is added or dropped afterwards
           V: the older vendor's bars, April 2025 to March 2026: 45 ordinary days, 12 expiry days, 12 months. Q: our own quotes, 26 August to 26 November 2026: 12 and 4, 4 months
SEPARATE   V and Q have separate verdicts, and neither stands in for the other. V is what the older year needs; Q is for September to November 2026
OURS       data1_solve's forward: strikes within 0.4 % of spot, call and put traded in the last 5 minutes (Q: usable quote mids); at least 2 such strikes and no THIN blank
SPOT       only picks the strikes. V: hist_spot_bars_1m, the last bar finished by the mark. 28 April 2025 has none: Fyers' index closes, spot_fyers.csv.gz (sha256 in SPOT_SHA), on that
           day only. Q: the stored run's
FUTURE     the close of its last finished 1-minute bar WITH VOLUME that began at most 5 minutes before the mark. Fyers' copies of quiet minutes do not count
GAP        (our forward - the future) / the future, in % of the index
LINES      day median at most 0.035 % on ordinary days and 0.020 % on expiry days, on 90 % of the days; single runs at most 0.085 % on 95 % of runs; and on the days on which our forward
           and the vendor's (spot plus 10 % a year) lie 0.07 % or more apart, ours is nearer the future on 90 % of them (fewer than 5 such days: NOT TESTED, and said so)
GROUPS     for V and for Q: ordinary and expiry days, each before 10:00 and from 10:00. Eight verdicts
JUDGED     a day counts with 30 marks or more that have such a future. V needs at least 20 ordinary days and 5 expiry days from at least 6 different months; otherwise V is NOT PROVEN, which
           is not a pass (engine, 31 Dec). A group with under 90 % of its expected days is INCONCLUSIVE; so are blanks of ours over 10 %
EXPECTED   days, in each half: V 45 and 12, Q 12 and 4. Runs, at most: V 360 and 2,835, expiry 96 and 732; Q 96 and 756, expiry 32 and 244. A mark without a fresh future is no run; count 3
           found 59 to 71 fresh ones of 71 on a V day
CONTROL    the same marks with our forward of the next day in the list of that source (on the last day, the day before). Under 95 % of its runs may be within 0.085 %, else no verdict
VERDICT    each group has its own. V PASS, Q PASS: all four groups of that source. No line moves on a miss; one run. The future is the only referee here; another would be a new gate
SHOWN      how old the future's last trade is at the marks, for V and Q
PASS MEANS with S4: net gamma (with NET_SMALL) and DEX on our own forward are proven for SENSEX's front in the groups that passed. Without V they are not built for the older year.
           Q's groups that miss are built with FWD_NOT_PROVEN, as for NIFTY, or not at all: the engine rules
SAID BEFOREHAND
  V        the run line (0.085 %) is the tight place. The index moves about 0.037 % in a minute (one standard deviation), so a future that last traded 3 minutes ago is about 0.064 % off by
           itself. If SENSEX's future mostly trades every minute, that does not matter; if not, a group can miss, most likely before 10:00. The day medians should pass
  Q        NIFTY missed here on expiry days and before 10:00, because since September 2026 the future stood 5 to 9 points above the options' forward on some days (TD-DATA1-NEW-16; cause
           not known). The same is LIKELY for SENSEX. That a miss was expected does not soften it
  few      the days of one month are not independent: 45 days are 12 months. Four expiry days in Q allow no miss at all (90 % of 4)
"""
import csv
import gzip
import hashlib
import os
import re
import sys
from datetime import date
from statistics import median

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
FILES = {"data1_net.py": "e40c0297ce9c6b6761582cd1121a121d1f51e7a91c5e7d46b66cbc7a84811ac9", "data1_g1b.py": "4aeca17ff1f03f7beaa35e64c7a7f0afd8c897d6c84aa7d3c5e1f5c01a12e47e", "data1_g5.py": "99dffbef7f7cf5fa646c37b932771d8d3bf0a4e9e3d4c6f111a124691eb56e34", "data1_g3_own.py": "a9749d93454933ffea73da6ec0e7a9566898ffeb6dfdd2809b1cb10cca8c460b", "data1_solve.py": "e09f066109d04fb56a741d1372259b4ad0ca1e276c9659b73c4a90b774420337", "data1_g3_formula.py": "980dd04b6470798bc6a724cf589475add5399825ad9a7c4948db6fe615eb0065"}
SPOT_FILE, SPOT_SHA, NO_SPOT = "spot_fyers.csv.gz", "fca5a689cc358c24577b51cdaa2a869b8f910aed72520a482a5765dfd18df1b1", "2025-04-28"
SYMBOL, INDEX = "SENSEX", "(select id from public.instruments where symbol = 'SENSEX')"
V_DAYS = ("2025-04-23 24 25 28 29X  2025-05-21 22 23 26 27X  2025-06-18 19 20 23 24X  2025-07-23 24 25 28 29X  2025-08-20 21 22 25 26X  2025-09-19 22 23 24 25X  2025-10-24 27 28 29 30X  "
          "2025-11-21 24 25 26 27X  2025-12-19 22 23 24X  2026-01-23 27 28 29X  2026-02-20 23 24 25 26X  2026-03-20 23 24 25X")
Q_DAYS = "2026-08-26 27X  2026-09-18 21 22 23 24X  2026-10-23 26 27 28 29X  2026-11-20 23 25 26X"
SWAPS = {"FUTS": ("underlying = 'NIFTY'", "underlying = 'SENSEX' and volume > 0"), "SPOT": ("'9992f600-51b3-4009-b487-f878692a0bc5'", INDEX), "OPTS": ("symbol = 'NIFTY'", "symbol = 'SENSEX'")}
MIN_MARKS, MIN_V = 30, {"ordinary days": 20, "expiry days": 5, "months": 6}
GROUPS = [(k, h) for k in ("ordinary days", "expiry days") for h in ("before 10:00", "from 10:00")]


def named(text):
    """[(day, expiry day?)] of the short form above."""
    out = []
    for block in text.split("  "):
        first, *rest = block.split(" ")
        for x in [first[8:]] + rest:
            out.append((date.fromisoformat(first[:8] + x.rstrip("X")), x.endswith("X")))
    return out


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def form():
    for name, want in FILES.items():
        with open(os.path.join(HERE, name), "rb") as f:
            if hashlib.sha256(f.read().replace(b"\r\n", b"\n")).hexdigest() != want:
                raise SystemExit("STOPPED: %s is not the file that NIFTY was tested with" % name)
    import data1_g3_formula as G
    G.SYMBOL = SYMBOL                                            # before the next imports: these files take the name over once, at their import
    for name in ("data1_g3_own", "data1_g1b", "data1_g5", "data1_net"):
        sys.modules.pop(name, None)
    import data1_net as N
    for name, (old, new) in SWAPS.items():
        q = getattr(N, name)
        if q.count(old) != 1:
            raise SystemExit("STOPPED: the question %s has another form" % name)
        setattr(N, name, q.replace(old, new))
    return N


def fyers_spot(path=None):
    """The closes of 28 April 2025 in the form that the question for spot gives."""
    path = path or os.path.join(HERE, SPOT_FILE)
    if sha(path) != SPOT_SHA:
        raise SystemExit("STOPPED: %s is not the file of gate SP1" % SPOT_FILE)
    with gzip.open(path, "rt", newline="") as f:
        return " ".join("%s|%s" % (r["minute"], r["close"]) for r in csv.DictReader(f) if r["underlying"] == SYMBOL and r["day"] == NO_SPOT)


def reader(read, N, ages):
    """The reader, with the fill of 28 April 2025, and a look at how old the future's last trade is."""
    def get(sql):
        if "public.hist_spot_bars_1m" in sql and "'%s 09:15" % NO_SPOT in sql:
            return [{"px": fyers_spot()}]
        rows = read(sql)
        if "public.fyers_futures_bars_1m" in sql and rows:
            day = re.search(r"ts >= '(\d{4}-\d\d-\d\d) 09:15", sql).group(1)
            minutes = [m for m, _ in N.pairs(min(rows, key=lambda r: r["expiry_date"])["px"])]
            ages[day] = [k - max(m for m in minutes if m < k) for k in N.MARKS if any(k - 5 <= m < k for m in minutes)]
        return rows
    return get


def main(read, days=None, out=print, need=None):
    N, lines, ages = form(), [], {}
    days = [(s, d, x) for s, t in (("V", V_DAYS), ("Q", Q_DAYS)) for d, x in named(t)] if days is None else days
    need, used, plain = need or MIN_V, {}, N.forward_day

    def forward_day(read, day, source):                          # the engine's rule: a day is judged with 30 marks or more
        x = plain(read, day, source)
        if not isinstance(x, str) and len(x[1]) < MIN_MARKS:
            x = "under %d marks with a fresh future" % MIN_MARKS
        if not isinstance(x, str):
            used[(source, day)] = (x[0], {h: sum((m < 600) == (h == "before 10:00") for m, v in x[1].items() if v[0] is not None) for _, h in GROUPS[:2]})
        return x
    N.forward_day = forward_day
    out("GATE S5, SENSEX, our forward against the future that expires with the option. Days named: V %d, Q %d" % (sum(s == "V" for s, _, _ in days), sum(s == "Q" for s, _, _ in days)))
    res = N.forward(reader(read, N, ages), [(s, d) for s, d, _ in days], lines.append)
    for text in "\n".join(lines).split("\n"):
        out(text.replace("SCOPE: NIFTY,", "SCOPE: SENSEX,").replace("VERDICT, N2, the forward.", "THE EIGHT GROUPS.").replace("for Q: the stored run's.", "on 28 April 2025 Fyers' index closes; for Q: the stored run's."))
    for s in ("V", "Q"):
        x = sorted(a for (q, d) in used if q == s for a in ages.get(d.isoformat(), []))
        if x:
            out("%s: the future's last trade began, minutes before the mark: median %d; 1 minute on %.1f %% of %d marks, 3 or more on %.1f %%" % (s, median(x), 100.0 * sum(a == 1 for a in x) / len(x), len(x), 100.0 * sum(a >= 3 for a in x) / len(x)))
    for s, d, x in days:
        if (s, d) not in used:
            out("NAMED AND NOT USED: %s %s" % (s, d))
        elif used[(s, d)][0] != x:
            out("NAMED OTHERWISE: %s %s" % (s, d))
    out("\nGATE S5")
    final = {}
    for s in ("V", "Q"):
        words = []
        for k, h in GROUPS:
            want = sum(q == s and x == (k == "expiry days") for q, _, x in days)
            n = sum(q == s and v[0] == (k == "expiry days") and v[1][h] > 0 for (q, _), v in used.items())
            word = res.get("%s %s, %s" % (s, k, h), "INCONCLUSIVE")
            if word == "PASS" and n < 0.9 * want:
                word = "INCONCLUSIVE"
            words.append(word)
            out("%s  %-13s  %-12s  days expected %2d  judged %2d  %s" % (s, k, h, want, n, word))
        final[s] = "FAIL" if "FAIL" in words else "PASS" if set(words) == {"PASS"} else "NO VERDICT"
    v = [(d, x[0]) for (s, d), x in used.items() if s == "V"]
    have = {"ordinary days": sum(not x for _, x in v), "expiry days": sum(x for _, x in v), "months": len({d.isoformat()[:7] for d, _ in v})}
    out("V, days judged: %s" % ", ".join("%s %d (needed %d)" % (k, have[k], need[k]) for k in need))
    if any(have[k] < need[k] for k in need):
        final["V"] = "NOT PROVEN"
    out("GATE S5, V, the older vendor's bars: %s" % final["V"])
    out("GATE S5, Q, our own quotes: %s" % final["Q"])
    return final


if __name__ == "__main__":
    from datetime import datetime, timedelta, timezone
    now = lambda: datetime.now(timezone(timedelta(hours=5, minutes=30)))
    if now().weekday() < 5 and 830 <= now().hour * 100 + now().minute < 1555:
        sys.exit("STOPPED: %s IST. On a weekday this gate runs before 08:30 or after 15:55" % now().strftime("%H:%M"))
    form()                                                       # it also puts the engine's folder on the path
    fyers_spot()                                                 # refuse a wrong file before the first question
    from replay_situations import psql_json
    import run_chain_store as CS
    gate = CS.Gate(psql_json)
    print("STARTED %s IST" % now().strftime("%d %b %Y %H:%M:%S"), flush=True)
    try:
        main(gate.read, out=lambda s: print(s, flush=True))
        print("RUN COMPLETE %s IST" % now().strftime("%H:%M:%S"))
    except CS.Stop as ex:
        print("STOPPED: %s" % ex)
        sys.exit(3)
