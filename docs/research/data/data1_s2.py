#!/usr/bin/env python3
"""MR-DATA gate S2 (page DATA1_SENSEX_step4_2026-12-31.md): GAMMA, FORMULA HALF, SENSEX, front expiry, October 2026. Box, read-only (merdian_ro).

  ( ulimit -v 700000; nice -n 10 python3 -B docs/research/data/data1_s2.py )

THE DEFINITIONS, written 31 Dec 2026, before any SENSEX gamma figure was read or compared. The gate is NIFTY's first half of G3 (PASS, 26 Dec), and so is its code:
data1_g3_formula.py, unchanged, sha256 in FORM_SHA, with one word changed in memory, the symbol. This file adds the expected runs and the words INCONCLUSIVE and NO CONTROL.

QUESTION   our own stored chain, with the VENDOR's gamma, through the engine's rule v1.2 (merdian_compute/gamma_v2.py, imported unchanged): does it give the stored V2 rows?
RUN        a stored chain within 60 seconds after a 5-minute mark, 09:20 to 15:10 (to 15:00 for the expiring contract)
SESSIONS   5 to 30 October 2026. 21 October is left out (no capture). Our chain has no 20 October (count 2). EXPECTED: 18 sessions, 14 ordinary and 4 expiry days (8, 15, 22, 29)
EQUAL      a run is equal only if ALL of this holds. net_cr, net_top_share, gross_band_cr, gross_top_share, gross_hhi: |ours - stored| <= 1e-6 of the larger. n_map, n_zero: the
           same. The same strikes, and gamma_strike, net_cr, gross_cr of each within 1e-6. The same pin: the band strike with the largest gross
LINE       100 % of the judged runs, in each of four groups: ordinary and expiry days, each before 10:00 and from 10:00. A stored run whose chain cannot be computed is a miss
NOT JUDGED a run of a stored expiry that has no stored row itself: counted
EXPECTED   ordinary 112 before 10:00 and 882 from 10:00; expiry days 32 and 244; 1,270 in all. A group with under 90 % of its expected runs judged is INCONCLUSIVE
CONTROL    the same marks with the NEXT session's chain of the same expiry: gross in the band must differ by more than 1e-6 on EVERY run. If not: NO CONTROL, and no verdict
VERDICT    PASS only if all four groups pass and the control misses. A FAIL in one group fails the gate. No line moves on a miss; one run
SHOWN      the days, what differed, and the stored rows' rule version
PASS MEANS our reading of the chain and the rule give SENSEX's stored gamma figures. It says nothing about our own gamma (S3), net on another forward (S4, S5) or the next expiry.
           It is LIKELY beforehand: the code is index-blind and passed on 1,270 of 1,270 NIFTY runs. What it can find is something in SENSEX's rows that NIFTY's do not have
"""
import hashlib
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
FORM, FORM_SHA = "data1_g3_formula.py", "980dd04b6470798bc6a724cf589475add5399825ad9a7c4948db6fe615eb0065"
SYMBOL = "SENSEX"
EXPECT = {("ordinary", "before 10:00"): 112, ("ordinary", "from 10:00"): 882, ("expiry day", "before 10:00"): 32, ("expiry day", "from 10:00"): 244}
GROUP = re.compile(r"^(ordinary|expiry day)\s+(before 10:00|from 10:00)\s+judged\s+(\d+)\s+equal\s+(\d+)\s+[\d.]+ %\s+stored but not computable (\d+)\s+(PASS|FAIL)$")
CONTROL = re.compile(r"^control: gross differs on (\d+) of (\d+) runs$")


def form():
    with open(os.path.join(HERE, FORM), "rb") as f:
        if hashlib.sha256(f.read().replace(b"\r\n", b"\n")).hexdigest() != FORM_SHA:
            raise SystemExit("STOPPED: %s is not the file that NIFTY passed with" % FORM)
    import data1_g3_formula as G
    G.SYMBOL = SYMBOL
    return G


def main(read, days=None, out=print, expect=None):
    G, expect, groups, control = form(), EXPECT if expect is None else expect, {}, (0, 0)
    lines = []
    out("GATE S2, SENSEX, gamma, formula half. %s" % ("5 to 30 October 2026" if days is None else "%d days" % len(days)))
    G.main(read, days, lines.append)
    for text in "\n".join(lines).split("\n"):
        m, c = GROUP.match(text), CONTROL.match(text)
        if m:
            groups[m.group(1, 2)] = tuple(int(x) for x in m.group(3, 4, 5))
        if c:
            control = tuple(int(x) for x in c.groups())
        if not text.startswith("G3 FORMULA") and not text.startswith("VERDICT") and not m:
            out(text)
    out("\nGATE S2, line 100 % of judged runs")
    words = []
    for key, want in expect.items():
        judged, equal, error = groups.get(key, (0, 0, 0))
        word = "FAIL" if equal < judged or error else "INCONCLUSIVE" if judged < 0.9 * want else "PASS"
        words.append(word)
        out("%-10s  %-12s  expected %4d  judged %4d  equal %4d  not computable %d  %s" % (key + (want, judged, equal, error, word)))
    missed = control[1] > 0 and control[0] == control[1]
    out("control differs on %d of %d runs: %s" % (control + ("ok" if missed else "NO CONTROL",)))
    verdict = "FAIL" if "FAIL" in words else "PASS" if missed and set(words) == {"PASS"} else "NO VERDICT"
    out("GATE S2 %s" % verdict)
    return verdict


if __name__ == "__main__":
    from datetime import datetime, timedelta, timezone
    now = datetime.now(timezone(timedelta(hours=5, minutes=30)))
    if 830 <= now.hour * 100 + now.minute < 1555:
        sys.exit("STOPPED: %s IST. This gate runs before 08:30 or after 15:55" % now.strftime("%H:%M"))
    G = form()                                                   # it also puts the engine's folder on the path
    from replay_situations import psql_json
    import run_chain_store as CS
    gate = CS.Gate(psql_json)
    try:
        main(gate.read, out=lambda s: print(s, flush=True))
        print("RUN COMPLETE")
    except CS.Stop as ex:
        print("STOPPED: %s" % ex)
        sys.exit(3)
