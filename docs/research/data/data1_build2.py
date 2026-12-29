#!/usr/bin/env python3
"""MR-DATA step 5: THE SECOND BUILDER VERSION (engine, 29 Dec 2026, point 7), for October 2025, February 2026 and April 2025. Run through data1_month.py only.

It is data1_build.py, unchanged and imported, with three differences and no other:
  a  sessions are the days on which the option table has bars, weekends too: Sunday 1 February 2026 was a full session. Check A4 likewise
  b  SHORT_CARRY on every row of a session with fewer than ten sessions before it in the table: 1 to 16 April 2025, the start of the history
  c  SPECIAL_SESSION on every row of 21 October 2025 (Muhurat, bars from 13:45). The rows are used by nobody
No figure is made differently: June and September 2025 built with it equal the loaded rows in every column but code_sha256 ("compare" in data1_month.py).
build_id stays data1-v1; code_sha256 covers this file too and says which version made a row.
"""
import hashlib
import os
from collections import Counter
from datetime import date, timedelta

import data1_build as B
import data1_build_check as C

SPECIAL = (date(2025, 10, 21),)
LABELS = B.LABELS + ("SHORT_CARRY", "SPECIAL_SESSION")
FIRST_SHA = B.code_sha


def code_sha():
    with open(os.path.abspath(__file__), "rb") as f:
        return hashlib.sha256((FIRST_SHA() + "\n").encode() + f.read().replace(b"\r\n", b"\n")).hexdigest()


def build(read, month, out=print):
    if month not in B.MONTHS:
        raise SystemExit("STOPPED: %s is not a month the engine has accepted. Accepted: %s" % (month, ", ".join(B.MONTHS)))
    sym, first, end = B.MONTHS[month]
    if end >= date(2026, 3, 30):
        raise SystemExit("STOPPED: outside the older year")
    sha, back, d = code_sha(), [], first - timedelta(1)
    while len(back) < B.SESSIONS_BACK and first - d < timedelta(30):
        x = B.vendor_day(read, sym, d)
        if x:
            back.append((d, x[1]))
        d -= timedelta(1)
    carry, rows, gaps, n = B.Carry(), [], [], 0
    for day, last in reversed(back):
        carry.close(day, last)
    out("sessions before the month, for carried open interest: %d, from %s to %s" % (len(back), back[-1][0] if back else "-", back[0][0] if back else "-"))
    for k in range((end - first).days + 1):
        day = first + timedelta(k)
        x = B.vendor_day(read, sym, day)
        if not x:
            continue
        n += 1
        old, seen = carry.now()
        r, g = B.day_rows(day, x[0], old, seen, B.spot_day(read, sym, day), "hist_option_bars_1m", "hist_spot_bars_1m", sha, sym)
        more = ({"SHORT_CARRY"} if len(carry.sessions) < B.SESSIONS_BACK else set()) | ({"SPECIAL_SESSION"} if day in SPECIAL else set())
        for y in r:
            y["labels"] = y["labels"] | more
        rows += r
        gaps += g
        carry.close(day, x[1])
        c = Counter(l for y in r for l in y["labels"])
        out("%s%s  rows %3d of %d   %s" % (day, day.strftime(" %a") if day.weekday() > 4 else "", len(r), 2 * len(B.MARKS), "  ".join("%s %d" % (l, c[l]) for l in LABELS if c[l])))
    out("sessions %d   rows %d of %d   marks without a row %d" % (n, len(rows), n * 2 * len(B.MARKS), len(gaps)))
    for g in gaps:
        out("   NO ROW: %s" % g)
    return rows


def part_a4(read, rows, sym, out):
    """data1_build_check.part_a4 over every calendar day: the only change is that weekends are asked for too."""
    want = {(r["trade_date"], r["expiry_date"], r["mark"]): (int(r["call_oi"]), int(r["put_oi"])) for r in rows if r["mark"] in (600, 900)}
    days = sorted({r["trade_date"] for r in rows})
    d, seen, held, bad, n = date.fromisoformat(days[0]) - timedelta(30), [], {}, [], 0
    while d <= date.fromisoformat(days[-1]):
        got = read(C.ROAD.format(sym=sym, day=d))
        if got:
            x = d.isoformat()
            for (dd, e, m), (c, p) in want.items():
                if dd == x:
                    q, tot = {(g["option_type"], float(g["strike"])): g["q10" if m == 600 else "q15"] for g in got if g["expiry_date"] == e}, {"CE": 0, "PE": 0}
                    for k in {k[1:] for k in held if k[0] == e} | set(q):
                        o = q.get(k) if q.get(k) is not None else held[(e,) + k][0] if (e,) + k in held and held[(e,) + k][1] in seen[-10:] else 0
                        tot[k[0]] += int(float(o))
                    n += 1
                    if (tot["CE"], tot["PE"]) != (c, p):
                        bad.append("%s %02d:00 %s: file %d / %d, database %d / %d" % (x, m // 60, e, c, p, tot["CE"], tot["PE"]))
            held.update({(g["expiry_date"], g["option_type"], float(g["strike"])): (g["qend"], x) for g in got})
            seen.append(x)
        d += timedelta(1)
    out("A4  open interest by another road: %d of %d readings equal to the unit   %s" % (n - len(bad), len(want), "ok" if not bad and n == len(want) else "FAIL"))
    for x in bad[:20]:
        out("      %s" % x)
    return not bad and n == len(want)


def use():
    """Puts this version in the place of the first, for one process."""
    B.build, B.code_sha, B.LABELS, C.part_a4 = build, code_sha, LABELS, part_a4
