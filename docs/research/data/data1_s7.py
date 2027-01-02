#!/usr/bin/env python3
"""MR-DATA gate S7 (page DATA1_SENSEX_step4_2026-12-31.md): THE WALLS ON OUR OWN WINDOW, SENSEX, front expiry, 2 to 13 November 2026. Box, read-only (merdian_ro).

  ( ulimit -v 700000; nice -n 10 python3 -B docs/research/data/data1_s7.py )

THE DEFINITIONS, written 2 Jan 2027, before S5's result was seen and before any SENSEX wall on a window of ours was seen. The form is NIFTY's gate W1 (PASS, 28 Dec), and so is the code:
data1_wallvol.py with the builder's own data1_build.py, unchanged, sha256 in FILES with the files they stand on. Set in memory: the index, and the question to the stored chain, which
asks for the front expiry only. This file adds the expected runs and the words INCONCLUSIVE and NO VERDICT for the gate.

QUESTION   S1 proved the walls with the STORED volatility in the window, on both sides alike. The older year has none, so the rebuild uses our own ATM IV (accepted by S6). Does that move a
           wall?
SESSIONS   2, 3, 4, 5, 6, 9, 11, 12 and 13 November 2026; expiry days 5 and 12. 30 October gives the open interest that a contract without a bar yet carries. Marks 09:20 to 15:10, on an
           expiry day to 15:00
STORED     the stored chain's open interest, in the window of the Board's own spot, ATM IV and dte for that run (gex_cycle_history), 1.5 daily moves, as in S1
OURS       the builder itself, data1_build.day_rows, on the Fyers bars of those days: the bars' open interest, our own ATM IV, the stored spot. The builder also solves the next expiry,
           because it needs two; nothing of that row is read, compared or shown
LINE       both walls the same strike on 98 % of runs; where the stored runner-up holds 98 % or more of the leader, either of the two counts. A run where ours has no wall is a miss
GROUPS     ordinary days and expiry days, all marks. Two verdicts. From 10:00: shown
EXPECTED   497 and 138. Under 90 % of them judged: INCONCLUSIVE. A run without a stored window is not judged and counted; over 10 % of a group: INCONCLUSIVE
CONTROL    our walls of the next session, same contract; else of the session before. It must fall under 98 %, else no verdict. 13 November has none: its contract is the front on no other day
VERDICT    GATE S7 is PASS only if both groups pass. No line moves on a miss; one run
SHOWN      how far our window's width is from the stored one, and how many misses the stored window would cure
PASS MEANS the walls of SENSEX's front may be built on our own window, with S1's limits. It does NOT prove the width of the window on an expiry day: for NIFTY the widths lay a median 60 %
           apart there and the walls still agreed (DX-17, L5). A MISS means that rebuilt SENSEX walls carry a label that their window is unchecked, or are not built: the engine rules
SAID BEFOREHAND: LIKELY to pass. NIFTY's front did (99.40 and 100 %), S1 found both SENSEX walls right on every run, and S6 our ATM IV within 0.4 % of the quotes'. What can go wrong: the
           stored ATM IV is the vendor's, and a slightly other window takes in or leaves out a large strike at its edge. SENSEX's strikes stand closer together in %, so an edge meets one
           more often. Two expiry days are few
"""
import hashlib
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
FILES = {"data1_wallvol.py": "73f66848fd14bb652c959afc9f38b39656ea9be88503c066cef526024343bae7", "data1_build.py": "64f589d3b3aac634d023a8aef2f40e8e09c947b78492c32e78e2077ad5757580", "data1_net.py": "e40c0297ce9c6b6761582cd1121a121d1f51e7a91c5e7d46b66cbc7a84811ac9", "data1_g1b.py": "4aeca17ff1f03f7beaa35e64c7a7f0afd8c897d6c84aa7d3c5e1f5c01a12e47e", "data1_g5.py": "99dffbef7f7cf5fa646c37b932771d8d3bf0a4e9e3d4c6f111a124691eb56e34", "data1_g3_own.py": "a9749d93454933ffea73da6ec0e7a9566898ffeb6dfdd2809b1cb10cca8c460b",
         "data1_solve.py": "e09f066109d04fb56a741d1372259b4ad0ca1e276c9659b73c4a90b774420337", "data1_g3_formula.py": "980dd04b6470798bc6a724cf589475add5399825ad9a7c4948db6fe615eb0065"}
SYMBOL = "SENSEX"
ORD, EXP = "front, ordinary days", "front, expiry days"
EXPECT = {ORD: 497, EXP: 138}
ROW = re.compile(r"^W1 (front, ordinary days|front, expiry days) .* runs +(\d+) .* no stored window (\d+) ")
ASKED = re.compile(r"expiry_date in \((date '\d{4}-\d\d-\d\d')(?:, [^)]*)?\)")


def form():
    for name, sha in FILES.items():
        with open(os.path.join(HERE, name), "rb") as f:
            if hashlib.sha256(f.read().replace(b"\r\n", b"\n")).hexdigest() != sha:
                raise SystemExit("STOPPED: %s is not the file that NIFTY passed with" % name)
    import data1_g3_formula as G
    G.SYMBOL = SYMBOL                                            # before the next imports: these files take the name over once, at their import
    for name in ("data1_g3_own", "data1_g1b", "data1_g5", "data1_net", "data1_build", "data1_wallvol"):
        sys.modules.pop(name, None)
    import data1_wallvol as W
    if W.BOARD.count("symbol = 'NIFTY'") != 1:
        raise SystemExit("STOPPED: the question to the Board has another form")
    W.BOARD = W.BOARD.replace("symbol = 'NIFTY'", "symbol = 'SENSEX'")
    return W


def front_only(read):
    """The stored chain is asked for the front expiry alone; the list is sorted."""
    def reader(sql):
        if "string_agg" in sql and "from public.option_chain_snapshots" in sql:
            sql, n = ASKED.subn(r"expiry_date in (\1)", sql)
            if n != 1:
                raise SystemExit("STOPPED: the question to the stored chain has another form")
        return read(sql)
    return reader


def main(read, days=None, out=print, anchor=None, expect=None):
    W, expect, lines, runs = form(), EXPECT if expect is None else expect, [], {}
    out("GATE S7, SENSEX, the walls on our own window. %s" % ("2 to 13 November 2026" if days is None else "%d days" % len(days)))
    res = W.main(front_only(read), days, lines.append, W.ANCHOR if anchor is None else anchor)
    for text in "\n".join(lines).split("\n"):
        g = ROW.match(text)
        if g:
            runs[g.group(1)] = (int(g.group(2)), int(g.group(3)))
        if not text.startswith("W1 next"):
            out(text.replace("SCOPE: NIFTY,", "SCOPE: SENSEX, front expiry,").replace("W1 front", "S7 front"))
    out("\nGATE S7, line 98 % of runs")
    words = []
    for g, want in expect.items():
        (n, none), word = runs.get(g, (0, 0)), res.get(g, "NO VERDICT")
        if word == "PASS" and (n < 0.9 * want or none > 0.1 * (n + none)):
            word = "INCONCLUSIVE"
        words.append(word)
        out("%-21s  expected %4d  judged %4d  without a stored window %3d  %s" % (g, want, n, none, word))
    verdict = "FAIL" if "FAIL" in words else "PASS" if set(words) == {"PASS"} else "NO VERDICT"
    out("GATE S7 %s" % verdict)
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
