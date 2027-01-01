#!/usr/bin/env python3
"""MR-DATA gate S6 (page DATA1_SENSEX_step4_2026-12-31.md): VOLATILITY, SENSEX, front and next expiry, October 2026. Box, read-only (merdian_ro).

  ( ulimit -v 700000; nice -n 10 python3 -B docs/research/data/data1_s6.py )

THE DEFINITIONS, written 1 Jan 2027, before S3 was run and before any SENSEX volatility was read or compared. The form is NIFTY's gate G5 (PASS, 26 Dec) with the engine's additions a and
b, and so is the code: data1_g5.py, unchanged, sha256 in FILES with the three files it stands on. Two things are set in memory: the symbol and the scope line. This file adds the
expected runs and the summary.

QUESTION   volatility solved from the last trades of the Fyers bars: does it equal the SAME solve on the mids of our own stored quotes of the same run?
           No vendor figure and no open interest is read, so neither the vendor's forward nor the next expiry's failed open interest (G1a) can touch this gate
RUN        a stored chain within 60 seconds after a 5-minute mark, 09:20 to 15:10 (to 15:00 for the expiring contract)
SESSIONS   5 to 30 October 2026, without 20 October (not in our chain) and 21 October (no capture): 18 sessions, 4 of them expiry days (8, 15, 22, 29). 5 October is judged: nothing is carried
OURS       plan section 9: prices from trades of the last 15 minutes, for the forward 5 minutes; the THIN rules
REFERENCE  mid of a usable quote: bid above 0, ask not below it, spread at most 5 % of the mid or 4 ticks; strikes within 6 % of spot. The same THIN rules apply to it
LINES      ATM IV: gap at most 2 % (median), and at most 5 % on 95 % of runs. Skew, 2 % below and 2 % above the forward: 0.5 volatility points (median), each side. Front less next: 0.5 points
           (median). Expected move: 2 % (median)
GROUPS     front on ordinary days, front on expiry days, next on all days; each before 10:00 and from 10:00. One verdict for each quantity in each group. Front less next is judged with the
           front's groups
EXCEPTION  skew of the expiring contract on its own expiry day is shown and NOT JUDGED (label SKEW_NOT_CHECKED), as for NIFTY. The next contract's skew on that day is judged
BLANKS     a reading ours lacks while the reference has it: never a match, in no median. Over 10 %: INCONCLUSIVE. Runs without a reference over 10 %: INCONCLUSIVE too
EXPECTED   front, ordinary 112 and 882; front, expiry days 32 and 244; next 144 and 1,134; 2,548 in all. A group with under 90 % of them is INCONCLUSIVE in every quantity that would pass
CONTROL    ours of the next session in our chain, same contract; on the expiry day, of the session before. It must miss the ATM line, else nothing in the group has a verdict. Since a day
           without quotes is no session here, 19 and 22 October stand as control for each other. A quantity whose own control does not miss carries WEAK CONTROL
VERDICT    the quantities are separate series: a FAIL stops that quantity in that group and no other. GATE S6 is PASS only if every judged quantity passes in every group. No line moves on a
           miss; one run
SHOWN      the forward from trades less the forward from quote mids, in points
PASS MEANS the quantity is a proven method for SENSEX on Fyers bars in October 2026. It does not say that it can be built on most days of the older year: there the next expiry is thin
           (TD-DATA1-NEW-6), and the THIN rules and the coverage line decide
SAID BEFOREHAND: the front is LIKELY to pass, as NIFTY did (ATM IV 0.14 to 0.38 %). The NEXT expiry is the weak place. Trades within 5 minutes at two strikes near spot, or quotes narrow
           enough to be a reference, may be missing on more than 10 % of runs. That gives INCONCLUSIVE, which is not a pass, and the rule is not loosened for it. WEAK CONTROL on the next
           expiry's skew is likely too; NIFTY had it
"""
import hashlib
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
FILES = {"data1_g5.py": "99dffbef7f7cf5fa646c37b932771d8d3bf0a4e9e3d4c6f111a124691eb56e34", "data1_g3_own.py": "a9749d93454933ffea73da6ec0e7a9566898ffeb6dfdd2809b1cb10cca8c460b",
         "data1_solve.py": "e09f066109d04fb56a741d1372259b4ad0ca1e276c9659b73c4a90b774420337", "data1_g3_formula.py": "980dd04b6470798bc6a724cf589475add5399825ad9a7c4948db6fe615eb0065"}
SYMBOL = "SENSEX"
SCOPE = "SCOPE: SENSEX, front and next expiry, October 2026, Fyers bars, stored spot and quotes. Nothing else is tested here."
EXPECT = {("front, ordinary days", "before 10:00"): 112, ("front, expiry days", "before 10:00"): 32, ("next", "before 10:00"): 144,
          ("front, ordinary days", "from 10:00"): 882, ("front, expiry days", "from 10:00"): 244, ("next", "from 10:00"): 1134}
GROUP = re.compile(r"^(front, ordinary days|front, expiry days|next), (before 10:00|from 10:00)   runs (\d+) ")


def form():
    for name, sha in FILES.items():
        with open(os.path.join(HERE, name), "rb") as f:
            if hashlib.sha256(f.read().replace(b"\r\n", b"\n")).hexdigest() != sha:
                raise SystemExit("STOPPED: %s is not the file that NIFTY passed with" % name)
    import data1_g3_formula as G
    G.SYMBOL = SYMBOL                                            # before the next imports: both files take the name over once, at their import
    for name in ("data1_g3_own", "data1_g5"):
        sys.modules.pop(name, None)
    import data1_g5 as V
    V.SCOPE = SCOPE
    return V


def main(read, days=None, out=print, expect=None):
    V, expect, lines, runs = form(), EXPECT if expect is None else expect, [], {}
    out("GATE S6, SENSEX, volatility. %s" % ("5 to 30 October 2026" if days is None else "%d days" % len(days)))
    res = V.main(read, days, lines.append)
    for text in "\n".join(lines).split("\n"):
        g = GROUP.match(text)
        if g:
            runs[g.group(1, 2)] = int(g.group(3))
        if not text.startswith(("G5 ", "SUMMARY")):
            out(text.replace("VERDICT, gate G5", "THE SIX GROUPS"))
    out("GATE S6\n%-36s %8s  %5s   %s" % ("", "expected", "runs", "  ".join("%-12s" % n for n in V.NAMES)))
    words = []
    for key, want in expect.items():
        n, row = runs.get(key, 0), []
        for name in V.NAMES:
            word = "-" if key[0] == "next" and name == "front-next" else res.get(key + (name,), "NO VERDICT")
            if word == "PASS" and n < 0.9 * want:
                word = "INCONCLUSIVE"
            row.append(word)
        words += [w for w in row if w not in ("-", "NOT JUDGED")]
        out("%-21s  %-12s  %8d  %5d   %s" % (key + (want, n, "  ".join("%-12s" % w for w in row))))
    verdict = "FAIL" if "FAIL" in words else "PASS" if set(words) == {"PASS"} else "NO VERDICT"
    out("judged quantities: %s" % ", ".join("%s %d" % (w, words.count(w)) for w in ("PASS", "FAIL", "INCONCLUSIVE", "NO VERDICT")))
    out("GATE S6 %s" % verdict)
    return verdict


if __name__ == "__main__":
    from datetime import datetime, timedelta, timezone
    now = lambda: datetime.now(timezone(timedelta(hours=5, minutes=30)))
    if 830 <= now().hour * 100 + now().minute < 1555:
        sys.exit("STOPPED: %s IST. This gate runs before 08:30 or after 15:55" % now().strftime("%H:%M"))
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
