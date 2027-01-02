#!/usr/bin/env python3
"""MR-DATA gate S4 (page DATA1_SENSEX_step4_2026-12-31.md): NET GAMMA AND DEX ON THE VENDOR'S FORWARD, SENSEX, front expiry, 2 to 13 November 2026. Box, read-only (merdian_ro).

  ( ulimit -v 700000; nice -n 10 python3 -B docs/research/data/data1_s4.py )

THE DEFINITIONS, written 2 Jan 2027, before any net gamma or delta of SENSEX in November was read or compared. (October's net sign was shown by S3, without a line; no size of net was.) The
form is NIFTY's pair N1 and G4 (PASS, 27 Dec), and so is the code: data1_net.py, part `repro`, unchanged, sha256 in FILES with the files it stands on. Set in memory: the symbol, and the
question to the stored chain, which asks for the front expiry only. This file adds the expected runs and one word for each series.

QUESTION   the stored net and the vendor's deltas rest on the vendor's forward, spot plus about 10 % a year (TD-DATA1-NEW-14). On THAT forward, do our bars, open interest and solver give the
           stored figures? This proves everything but the forward. S5 tests the forward. Neither alone is enough
SESSIONS   2, 3, 4, 5, 6, 9, 11, 12 and 13 November 2026, nine; expiry days 5 and 12. Anchor for open interest: 30 October. Marks 09:20 to 15:10, on an expiry day to 15:00
N1         NET GAMMA, front. Gap = |ours - stored net| in % of the stored gross in the 5 % band.
           Ordinary days: at most 1.0 (median), and at most 2.5 on 95 % of runs. Expiry days: 2.0 and 5.0.
           Sign: the same on 95 % of the runs whose stored net is at or over 2.5 % of gross (expiry days 5.0 %). Below that the rebuilt series gives none: NET_SMALL
G4         DEX, front, without the expiring contract on its expiry day (the vendor's delta runs on another clock there). Net difference at most 3 % of the stored gross on 95 % of runs; the
           same sign on 95 % of runs whose stored net is 5 % of gross or more. How a missing call delta is treated: the head of data1_net.py
FRONT ONLY the next expiry failed G1a on open interest, so it is neither read from the chain nor shown. On 6 and 13 November, the first sessions of a new front, a contract without a bar yet
           carries its reading of the day before, when it was the next expiry, as in G1a and S3
RATE       10 % a year, as for NIFTY. It is not fitted, and no other rate is tried on these days
GROUPS     N1: ordinary and expiry days; G4: one; each before 10:00 and from 10:00. Six verdicts
EXPECTED   N1 ordinary 56 and 441, expiry days 16 and 122; G4 56 and 441; 1,132 in all. A group with under 90 % of them read (solved or blank) is INCONCLUSIVE. Blanks over 10 %: INCONCLUSIVE
CONTROL    ours of the next session, same contract; else of the session before. It must miss a line, else the group has no verdict. 13 November has none: its contract is the front on no
           other day here
VERDICT    net gamma and DEX are separate series: a FAIL in N1 does not touch DEX, nor the other way. GATE S4 is PASS only if all six pass. No line moves on a miss; one run
SHOWN      ours on our own forward, beside each group, without a line
PASS MEANS with S5 passed too: net gamma (with NET_SMALL) and DEX on our own forward are proven methods for SENSEX's front. Alone it allows nothing
SAID BEFOREHAND, from scales (accepted with the page, 31 Dec): this is the tightest gate. The vendor's gamma has five decimals, and SENSEX's gamma is about 3.3 times smaller than NIFTY's, so
           rounding weighs about 0.5 % of gross against 0.2 %. Expected in N1 on ordinary days: a median of about 0.75 and a 95th percentile of about 2.2, against 1.0 and 2.5. It should
           pass, not by much. If it misses, the miss stands and rounding is no excuse. DEX should pass more easily: it does not use the vendor's gamma.
           Where the control has every sign right as well, the sign line proved nothing (NIFTY's DEX, 27 Dec); the output shows it. Two expiry days are few
"""
import hashlib
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
FILES = {"data1_net.py": "e40c0297ce9c6b6761582cd1121a121d1f51e7a91c5e7d46b66cbc7a84811ac9", "data1_g1b.py": "4aeca17ff1f03f7beaa35e64c7a7f0afd8c897d6c84aa7d3c5e1f5c01a12e47e", "data1_g5.py": "99dffbef7f7cf5fa646c37b932771d8d3bf0a4e9e3d4c6f111a124691eb56e34", "data1_g3_own.py": "a9749d93454933ffea73da6ec0e7a9566898ffeb6dfdd2809b1cb10cca8c460b", "data1_solve.py": "e09f066109d04fb56a741d1372259b4ad0ca1e276c9659b73c4a90b774420337", "data1_g3_formula.py": "980dd04b6470798bc6a724cf589475add5399825ad9a7c4948db6fe615eb0065"}
SYMBOL = "SENSEX"
ORD, EXP, FRONT, EARLY, LATE = "ordinary days", "expiry days", "front", "before 10:00", "from 10:00"
EXPECT = {("N1", ORD, EARLY): 56, ("N1", EXP, EARLY): 16, ("N1", ORD, LATE): 441, ("N1", EXP, LATE): 122, ("G4", FRONT, EARLY): 56, ("G4", FRONT, LATE): 441}
SERIES = {"N1": "NET GAMMA", "G4": "DEX"}
ROW = re.compile(r"^(ordinary days|expiry days|front), (before 10:00|from 10:00) .* runs +(\d+)  blank +(\d+) ")
ASKED = re.compile(r"expiry_date in \((date '\d{4}-\d\d-\d\d')(?:, [^)]*)?\)")


def form():
    for name, sha in FILES.items():
        with open(os.path.join(HERE, name), "rb") as f:
            if hashlib.sha256(f.read().replace(b"\r\n", b"\n")).hexdigest() != sha:
                raise SystemExit("STOPPED: %s is not the file that NIFTY passed with" % name)
    import data1_g3_formula as G
    G.SYMBOL = SYMBOL                                            # before the next imports: these files take the name over once, at their import
    for name in ("data1_g3_own", "data1_g1b", "data1_g5", "data1_net"):
        sys.modules.pop(name, None)
    import data1_net as N
    return G, N


def front_only(read, G):
    """The reader: the stored chain is asked for the front expiry alone (the list is sorted), and stored rows of two expiries at one mark are refused."""
    def reader(sql):
        if "public.option_chain_snapshots" in sql:
            sql, n = ASKED.subn(r"expiry_date in (\1)", sql)
            if n != 1:
                raise SystemExit("STOPPED: the question to the stored chain has another form")
        rows, seen = read(sql), {}
        if "public.gex_run_v2" in sql:
            for r in rows:
                m = G.minute(r["at_s"])
                if m is not None and seen.setdefault(m, r["expiry_date"]) != r["expiry_date"]:
                    raise SystemExit("STOPPED: stored rows of two expiries at one mark, %s and %s" % (seen[m], r["expiry_date"]))
        return rows
    return reader


def main(read, days=None, out=print, anchor=None, expect=None):
    (G, N), expect, lines, runs, part = form(), EXPECT if expect is None else expect, [], {}, None
    out("GATE S4, SENSEX, net gamma and DEX on the vendor's forward. %s" % ("2 to 13 November 2026" if days is None else "%d days" % len(days)))
    res = N.repro(front_only(read, G), days, lines.append, N.ANCHOR if anchor is None else anchor)
    for text in "\n".join(lines).split("\n"):
        part = text[:2] if text.startswith(("N1,", "G4,")) else part
        g = ROW.match(text)
        if g:
            runs[(part,) + g.group(1, 2)] = int(g.group(3)) + int(g.group(4))
        if not text.startswith(("N1 ", "G4 ")):
            out(text.replace("SCOPE: NIFTY,", "SCOPE: SENSEX, front expiry,").replace(" and next", "").replace("   next: first loaded day, not judged", "").replace("front / next  blank   judged from the first loaded day on", "front / next (not asked)  blank"))
    out("GATE S4")
    words = {p: [] for p in SERIES}
    for (p, a, b), want in expect.items():
        n, word = runs.get((p, a, b), 0), res[p].get("%s, %s" % (a, b), "NO VERDICT")
        if word == "PASS" and n < 0.9 * want:
            word = "INCONCLUSIVE"
        words[p].append(word)
        out("%s  %-9s  %-13s  %-12s  expected %4d  read %4d  %s" % (p, SERIES[p], a, b, want, n, word))
    one = lambda w: "FAIL" if "FAIL" in w else "PASS" if set(w) == {"PASS"} else "NO VERDICT"
    for p in SERIES:
        out("%s, %s: %s" % (p, SERIES[p], one(words[p])))
    verdict = one(words["N1"] + words["G4"])
    out("GATE S4 %s" % verdict)
    return verdict


if __name__ == "__main__":
    from datetime import datetime, timedelta, timezone
    now = lambda: datetime.now(timezone(timedelta(hours=5, minutes=30)))
    if now().weekday() < 5 and 830 <= now().hour * 100 + now().minute < 1555:
        sys.exit("STOPPED: %s IST. On a weekday this gate runs before 08:30 or after 15:55" % now().strftime("%H:%M"))
    form()                                                       # it also puts the engine's folder on the path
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
