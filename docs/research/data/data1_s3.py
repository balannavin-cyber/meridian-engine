#!/usr/bin/env python3
"""MR-DATA gate S3 (page DATA1_SENSEX_step4_2026-12-31.md): GAMMA, OUR OWN SOLVE, SENSEX, front expiry, October 2026. Box, read-only (merdian_ro).

  ( ulimit -v 700000; nice -n 10 python3 -B docs/research/data/data1_s3.py )

THE DEFINITIONS, written 31 Dec 2026, before S2 was run and before any SENSEX gamma figure was read or compared. The form is NIFTY's own-solve half of G3 (26 Dec), with the
engine's additions A and B and its amendment of the pin line, and so is the code: data1_g3_own.py and data1_solve.py, unchanged, sha256 in FILES. Three things are set in memory: the
symbol, the scope line, and the net sign, which loses its line. This file adds the expected runs and one word for the whole gate.

QUESTION   gamma solved by us from the last trades of the Fyers bars, on our own forward: does it give the gross, the pin and the top share of the stored V2 rows, which use the
           VENDOR's gamma?
RUN        a stored V2 row within 60 seconds after a 5-minute mark, 09:20 to 15:10 (to 15:00 for the expiring contract)
SESSIONS   6 to 30 October 2026, without 20 October (not in our chain) and 21 October (no capture). 5 October is shown and not judged: it is the first pulled day, so a contract not yet
           traded has no earlier open interest. EXPECTED: 13 ordinary days and 4 expiry days (8, 15, 22, 29)
OURS       data1_solve.py on the bars finished by the mark. Prices from trades of the last 15 minutes (forward: 5). Open interest as in G1a: the last finished bar, else the contract's last
           reading of an earlier session, else 0. On the first session of a new front (9, 16, 23, 30 October) that earlier reading was taken while the contract was the next expiry; G1a's front
           passed with the same reading. Spot is the stored run's: it sets the 5 % band, the forward's strikes and the scale only
LINES      gross in the 5 % band: difference at most 5 % (median), and at most 10 % on 90 % of runs
           pin: the same strike on 95 % of ALL runs; where the stored runner-up holds 95 % or more of the stored leader, either of the two counts
           top share of gross: difference at most 1 point (median)
           in each of four groups: ordinary and expiry days, each before 10:00 and from 10:00
NET SIGN   SHOWN, NO LINE. The stored net rests on the vendor's forward (TD-DATA1-NEW-14); S4 and S5 judge net. This gate accepts nothing about net, whatever it shows
BLANKS     THIN_FWD, THIN, THIN_ATM: never a match, in no median. Over 10 % of a group's runs: INCONCLUSIVE
EXPECTED   ordinary 104 before 10:00 and 819 from 10:00; expiry days 32 and 244; 1,199 in all. A group with under 90 % of them read (solved or blank) is INCONCLUSIVE. The numbers do not
           change after the event, also not if S2 shows that a day is missing: then the days go to the engine, before this gate is run
CONTROL    ours of the NEXT session, same expiry; on the expiry day, of the session before. It must miss the gross line, else the group has no verdict. 19, 22 and 30 October have no
           control: their neighbour is a day that is not here or another contract
VERDICT    a line missed in a group is FAIL. PASS only if all four groups pass. No line moves on a miss; one run
SHOWN      the lines without FILLED_HIGH rows, the pin without the tie rule, the share of near-ties, blanks by kind and day
STOPS      if one mark has stored rows of two expiries: the code keeps one run a mark
PASS MEANS gross, pin (with NEAR_TIE) and top share are proven methods for SENSEX's front on Fyers bars. Nothing about net, DEX, the next expiry or the older vendor
SAID BEFOREHAND, from scales and not from data (made-up open interest, 4,000 draws a case; the page has the table): the vendor's five decimals weigh about three times as much on SENSEX's
           smaller gamma, but alone they move gross by about 0.2 % (median) and turn the pin on under 0.1 % of runs. SENSEX's strikes also stand closer together in %, so near-ties
           should be a little more frequent. Neither can explain a miss. LIKELY to pass, as NIFTY did on these lines (gross 0.7 to 1.6 %, pin 99 to 100 %, top share 0.1 to 0.2 points)
"""
import hashlib
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
FILES = {"data1_g3_own.py": "a9749d93454933ffea73da6ec0e7a9566898ffeb6dfdd2809b1cb10cca8c460b", "data1_solve.py": "e09f066109d04fb56a741d1372259b4ad0ca1e276c9659b73c4a90b774420337",
         "data1_g3_formula.py": "980dd04b6470798bc6a724cf589475add5399825ad9a7c4948db6fe615eb0065"}
SYMBOL = "SENSEX"
SCOPE = "SCOPE: SENSEX, front expiry, October 2026, Fyers bars, stored spot. Net is shown without a line. Nothing else is tested here."
EXPECT = {("ordinary days", "before 10:00"): 104, ("ordinary days", "from 10:00"): 819, ("expiry days", "before 10:00"): 32, ("expiry days", "from 10:00"): 244}
LINES = {"gross median", "gross within 10 %", "top share", "pin"}
GROUP = re.compile(r"^(ordinary days|expiry days), (before 10:00|from 10:00)\s")
BLANK = re.compile(r"^   blanks: .* of (\d+) runs")


def form():
    for name, sha in FILES.items():
        with open(os.path.join(HERE, name), "rb") as f:
            if hashlib.sha256(f.read().replace(b"\r\n", b"\n")).hexdigest() != sha:
                raise SystemExit("STOPPED: %s is not the file that NIFTY was tested with" % name)
    import data1_g3_formula as G
    G.SYMBOL = SYMBOL                                            # before the next import: that file takes the name over once, at its import
    sys.modules.pop("data1_g3_own", None)
    import data1_g3_own as O
    O.SCOPE, judged = SCOPE, O.score

    def score(pairs, blanks):                                    # the same measures; the net sign has no line here
        _, v, why = judged(pairs, blanks)
        why = [w for w in why if w not in ("net sign", "net sign not tested")]
        return "FAIL" if LINES & set(why) else "INCONCLUSIVE" if why else "PASS", v, why
    O.score = score
    return G, O


def one_expiry(read, G):
    """The reader, with one refusal: stored rows of two expiries at the same mark."""
    def reader(sql):
        rows, seen = read(sql), {}
        if "public.gex_run_v2" in sql:
            for r in rows:
                m = G.minute(r["at_s"])
                if m is not None and seen.setdefault(m, r["expiry_date"]) != r["expiry_date"]:
                    raise SystemExit("STOPPED: stored rows of two expiries at one mark, %s and %s" % (seen[m], r["expiry_date"]))
        return rows
    return reader


def main(read, days=None, out=print, expect=None, first=None):
    (G, O), expect, lines, runs, key = form(), EXPECT if expect is None else expect, [], {}, None
    out("GATE S3, SENSEX, gamma, our own solve. %s" % ("5 to 30 October 2026" if days is None else "%d days" % len(days)))
    res = O.main(one_expiry(read, G), days, lines.append, O.FIRST if first is None else first)
    for text in "\n".join(lines).split("\n"):
        g, b = GROUP.match(text), BLANK.match(text)
        key = g.group(1, 2) if g else key
        if b:
            runs[key] = int(b.group(1))
        if not text.startswith("G3 OWN SOLVE"):
            out(text.replace("VERDICT, own solve of G3", "THE FOUR GROUPS").replace("net sign 95.", "net sign shown, no line."))
    out("\nGATE S3")
    words = []
    for key, want in expect.items():
        n, word = runs.get(key, 0), res.get(key, "NO VERDICT")
        if word == "PASS" and n < 0.9 * want:
            word = "INCONCLUSIVE"
        words.append(word)
        out("%-13s  %-12s  expected %4d  read %4d  %s" % (key + (want, n, word)))
    verdict = "FAIL" if "FAIL" in words else "PASS" if set(words) == {"PASS"} else "NO VERDICT"
    out("GATE S3 %s" % verdict)
    return verdict


if __name__ == "__main__":
    from datetime import datetime, timedelta, timezone
    now = datetime.now(timezone(timedelta(hours=5, minutes=30)))
    if 830 <= now.hour * 100 + now.minute < 1555:
        sys.exit("STOPPED: %s IST. This gate runs before 08:30 or after 15:55" % now.strftime("%H:%M"))
    form()                                                       # it also puts the engine's folder on the path
    from replay_situations import psql_json
    import run_chain_store as CS
    gate = CS.Gate(psql_json)
    try:
        main(gate.read, out=lambda s: print(s, flush=True))
        print("RUN COMPLETE")
    except CS.Stop as ex:
        print("STOPPED: %s" % ex)
        sys.exit(3)
