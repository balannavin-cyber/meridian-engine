"""Daily-report gate (tape T0.2; operator ruling (c), 2026-12-10). Reads one daily_report_<day>.json.

  python -m services.tape_runner.gate <daily_report.json>      exit 0 PASS, 10 WARN, 1 FAIL

Per symbol (NIFTY, SENSEX), thresholds as named constants below:
  minutes  need = ceil(MIN_PCT * minutes_expected / 100), in integers: 387 of 390, 372 of 375.
           minutes_live < need -> FAIL.
  gaps     every entry of feed_gaps_gt60s with seconds > GAP_S whose START is before STRICT_UNTIL -> FAIL. This is
           strict: a gap that starts at 15:29:30 and ends at 15:31 counts as before.
           A gap whose start is at or after STRICT_UNTIL (the trailing gap to the symbol's end included) -> WARN,
           printed as `GATE WARN sym=<s> gap_start=<hh:mm:ss> gap_end=<hh:mm:ss> secs=<n>`. Operator ruling: WARN for
           the first five extended sessions; a FAIL threshold is proposed later from the observed gaps, so the boundary
           is one constant.
  missing  a field the gate needs (symbols, a symbol, minutes_expected, minutes_live, feed_gaps_gt60s, a gap's from /
           to / seconds) -> FAIL, naming it. Never PASS.
  bad      minutes_expected not a positive int, or minutes_live not an int >= 0 (bool, float, string, zero) -> FAIL.
The day's restart count is len(report["restarts"]) (the top-level list the recorder writes, one entry per process
restart); it is printed on every symbol line and does not decide the verdict.
Pure: evaluate() does no I/O; main() reads the file and prints. Standard library only.
"""
import json
import sys
from datetime import datetime

MIN_PCT = 99            # percent of the symbol's expected minutes that must carry a liveness packet
GAP_S = 60              # seconds: a listed gap longer than this is judged
STRICT_UNTIL = "15:30"  # IST HH:MM: a judged gap starting before this FAILs, at or after it WARNs
SYMBOLS = ("NIFTY", "SENSEX")
REQUIRED = ("minutes_expected", "minutes_live", "feed_gaps_gt60s")
RANK = {"PASS": 0, "WARN": 1, "FAIL": 2}
EXIT = {"PASS": 0, "WARN": 10, "FAIL": 1}


def need(minutes_expected):
    """ceil(MIN_PCT * m / 100) in integer arithmetic."""
    return (MIN_PCT * minutes_expected + 100 - 1) // 100


def _worse(a, b):
    return a if RANK[a] >= RANK[b] else b


def _clock(iso):
    return datetime.fromisoformat(iso).strftime("%H:%M:%S")


def evaluate(rep):
    """-> {"verdict": PASS|WARN|FAIL, "lines": [...], "symbols": {sym: verdict}}."""
    lines, per = [], {}
    day = rep.get("day") if isinstance(rep, dict) else None
    if not isinstance(rep, dict) or not isinstance(rep.get("symbols"), dict):
        lines.append("GATE FAIL missing=symbols (not a daily report)")
        lines.append("GATE VERDICT FAIL day=%s" % day)
        return {"verdict": "FAIL", "lines": lines, "symbols": per}
    restarts = rep.get("restarts")
    r_txt = str(len(restarts)) if isinstance(restarts, list) else "absent(top-level restarts list)"
    worst = "PASS"
    for sym in SYMBOLS:
        s = rep["symbols"].get(sym)
        if not isinstance(s, dict):
            lines.append("GATE FAIL sym=%s missing=symbol" % sym)
            per[sym] = "FAIL"
            worst = _worse(worst, "FAIL")
            continue
        miss = [k for k in REQUIRED if s.get(k) is None]
        bad = [g for g in (s.get("feed_gaps_gt60s") or [])
               if not (isinstance(g, dict) and all(g.get(k) is not None for k in ("from", "to", "seconds")))]
        if miss or bad:
            lines.append("GATE FAIL sym=%s missing=%s" % (sym, ",".join(miss + (["gap.from/to/seconds"] if bad else []))))
            per[sym] = "FAIL"
            worst = _worse(worst, "FAIL")
            continue
        me, ml = s["minutes_expected"], s["minutes_live"]
        badn = [k for k, x, lo in (("minutes_expected", me, 1), ("minutes_live", ml, 0))
                if isinstance(x, bool) or not isinstance(x, int) or x < lo]
        if badn:
            lines.append("GATE FAIL sym=%s bad=%s (minutes_expected must be a positive int, minutes_live an int >= 0)"
                         % (sym, ",".join(badn)))
            per[sym] = "FAIL"
            worst = _worse(worst, "FAIL")
            continue
        n = need(me)
        v = "PASS" if ml >= n else "FAIL"
        strict, warn = [], []
        for g in s["feed_gaps_gt60s"]:
            if g["seconds"] <= GAP_S:
                continue
            if _clock(g["from"]) < STRICT_UNTIL + ":00":
                strict.append(g)
            else:
                warn.append(g)
        if strict:
            v = "FAIL"
        elif warn and v == "PASS":
            v = "WARN"
        lines.append("GATE %s sym=%s minutes=%d/%d need=%d gaps_gt%ds_before_%s=%d gaps_gt%ds_from_%s=%d restarts=%s"
                     % (v, sym, s["minutes_live"], s["minutes_expected"], n, GAP_S, STRICT_UNTIL, len(strict),
                        GAP_S, STRICT_UNTIL, len(warn), r_txt))
        for kind, gs in (("FAIL", strict), ("WARN", warn)):
            for g in gs:
                lines.append("GATE %s sym=%s gap_start=%s gap_end=%s secs=%d"
                             % (kind, sym, _clock(g["from"]), _clock(g["to"]), int(round(g["seconds"]))))
        per[sym] = v
        worst = _worse(worst, v)
    lines.append("GATE VERDICT %s day=%s" % (worst, day))
    return {"verdict": worst, "lines": lines, "symbols": per}


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print("usage: python -m services.tape_runner.gate <daily_report.json>", file=sys.stderr)
        return EXIT["FAIL"]
    try:
        with open(argv[0], encoding="utf-8") as fh:
            rep = json.load(fh)
    except (OSError, ValueError) as exc:
        print("GATE FAIL unreadable %s: %s" % (argv[0], type(exc).__name__))
        print("GATE VERDICT FAIL day=None")
        return EXIT["FAIL"]
    res = evaluate(rep)
    for line in res["lines"]:
        print(line)
    return EXIT[res["verdict"]]


if __name__ == "__main__":
    sys.exit(main())
