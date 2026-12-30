#!/usr/bin/env python3
"""TD-S110-NEW-10 part 1 (fix lane FIX1; engine GO 30 Dec 2026): preopen_probe.py warns before the Dhan data-API
subscription's paid-until date, held in merdian_parameters as 'dhan.data_api.paid_until' (text, ISO date).

Rulings (engine, 30 Dec ~09:37 IST): (a) "not set" warns every trading day; (b) past the date but this run's Dhan
access works -> WARN "end date is out of date, enter the new one", not CRITICAL; CRITICAL only when the date is past
and Dhan access is refused or could not be checked; (c) a renewal is a new row with the old one closed (SQL, not here).

Offline: the probe is loaded from source with stub brokers, sender, calendar and ledger (tests/test_preopen_probe.py's
harness); the date reader is injected. No network, no database, no credential.

Rule 0 -- what each cell would catch:
  N1  more than 7 days left: anything sent; or the date missing from the ledger notes
  N2  exactly 7 days left: no WARN (the boundary), or a CRITICAL, or the exit changed
  N3  8 days left: a WARN one day early
  N4  the last paid day (0 days left): no WARN
  N5  past the date, Dhan access OK: CRITICAL instead of the "out of date" WARN (ruling b), or the exit changed
  N6  past the date, Dhan refused (806): the probe's one CRITICAL does not say the date lapsed, or a second message
  N7  past the date, Dhan could not be checked (client failed): the CRITICAL does not say the date lapsed
  N8  date not set (reader raises / returns None / not a date): no WARN, or the probe's verdict changed (ruling a)
  N9  main() does not pass the reader and the WARN sender to run(): the notice never runs on the box
  N10 a WARN that is not delivered says so in the output (as the probe's own CRITICAL does)
Mutants at the end: each removes one behaviour; a surviving mutant means its cells assert nothing.
Run: python3 tests/test_preopen_paid_until.py   (exit 0 PASS, 1 FAIL)
"""
from __future__ import annotations

import ast
import contextlib
import io
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_preopen_probe import NOW, PREV, PROBE, Dhan, Kite, Ledger, load  # noqa: E402

KEY = "dhan.data_api.paid_until"
TODAY = "2026-10-26"                       # NOW is Mon 2026-10-26 09:09:05 IST


def case(P, *, paid_until=None, raises=False, dhan=None, dhan_factory=None, warn_ok=True):
    dhan = dhan or Dhan(ltp=22850.0)
    sent, warned, led = [], [], Ledger()

    def read():
        if raises:
            raise RuntimeError(f"parameter {KEY!r} not found")
        return paid_until

    with contextlib.redirect_stdout(io.StringIO()) as out:
        rc = P.run(NOW, dhan_factory=dhan_factory or (lambda: dhan), kite_factory=lambda: Kite(),
                   send=lambda m, c: sent.append((m, c)) or True, is_trading_day=lambda: True,
                   prev_trading_day=lambda d: PREV, log=led, sleep=lambda s: None,
                   read_paid_until=read, warn=lambda m, c: warned.append((m, c)) or warn_ok)
    return rc, sent, warned, led.final, out.getvalue()


def cells(P) -> list[tuple[str, bool, str]]:
    out = []
    chk = lambda n, ok, f: out.append((n, bool(ok), f))
    try:
        rc, sent, warned, fin, _ = case(P, paid_until="2026-11-30")
        chk("N1 >7 days left: nothing sent; the date is in the ledger notes",
            rc == 0 and sent == [] and warned == [] and fin[0] == "SUCCESS" and "2026-11-30" in (fin[2] or ""),
            "a page with time to spare, or no record of the date")

        rc, sent, warned, fin, _ = case(P, paid_until="2026-11-02")
        chk("N2 exactly 7 days left: one WARN naming the date and 7 days; SUCCESS exit 0",
            rc == 0 and sent == [] and len(warned) == 1 and "2026-11-02" in warned[0][0]
            and "7 days left" in warned[0][0] and fin[0] == "SUCCESS", "no warning a week ahead")

        rc, sent, warned, fin, _ = case(P, paid_until="2026-11-03")
        chk("N3 8 days left: no WARN", rc == 0 and sent == [] and warned == [], "warns a day early")

        rc, sent, warned, fin, _ = case(P, paid_until=TODAY)
        chk("N4 the last paid day: one WARN, 0 days left",
            rc == 0 and len(warned) == 1 and "0 days left" in warned[0][0], "no warning on the last day")

        rc, sent, warned, fin, _ = case(P, paid_until="2026-10-20")
        chk("N5 past the date, Dhan access OK: one WARN 'out of date, enter the new one'; no CRITICAL; SUCCESS exit 0",
            rc == 0 and sent == [] and len(warned) == 1 and "out of date" in warned[0][0]
            and "enter the new one" in warned[0][0] and KEY in warned[0][0] and fin[0] == "SUCCESS",
            "a CRITICAL after the operator has renewed (ruling b)")

        refused = Dhan(fail={"expiry": [RuntimeError("Dhan HTTP error | status=400 | 806 DH-902 not subscribed")]})
        rc, sent, warned, fin, _ = case(P, paid_until="2026-10-20", dhan=refused)
        chk("N6 past the date, Dhan refused: the probe's one CRITICAL says 'lapsed 6 days ago'; no WARN; exit 1",
            rc == 1 and len(sent) == 1 and "lapsed 6 days ago" in sent[0][0] and warned == []
            and fin[0] == "SUBSCRIPTION_LAPSED", "the lapse is not tied to the stored date, or two messages")

        def broken():
            raise RuntimeError("DhanClient init failed")
        rc, sent, warned, fin, _ = case(P, paid_until="2026-10-20", dhan_factory=broken)
        chk("N7 past the date, Dhan could not be checked: the CRITICAL says 'lapsed'; exit 1",
            rc == 1 and len(sent) == 1 and "lapsed" in sent[0][0] and warned == [], "an unchecked access passes as fine")

        r1 = case(P, raises=True)
        r2 = case(P, paid_until=None)
        r3 = case(P, paid_until="soon")
        chk("N8 not set (missing row / None / not a date): one WARN naming the key each time; SUCCESS exit 0",
            all(r[0] == 0 and r[1] == [] and len(r[2]) == 1 and "not set" in r[2][0][0] and KEY in r[2][0][0]
                and r[3][0] == "SUCCESS" for r in (r1, r2, r3)), "a lost row reads as fine (ruling a)")

        rc, sent, warned, fin, so = case(P, paid_until="2026-11-02", warn_ok=False)
        chk("N10 an undelivered WARN is printed with delivered=False", rc == 0 and "delivered=False" in so,
            "an undelivered warning reads as sent")
    except TypeError as e:
        for n in ("N1", "N2", "N3", "N4", "N5", "N6", "N7", "N8", "N10"):
            chk(f"{n} (run() has no read_paid_until / warn)", False, f"TypeError: {e}")
    return out


def wiring(src: str) -> tuple[str, bool, str]:
    """N9: main() passes read_paid_until and warn to every run() call."""
    tree = ast.parse(src)
    mains = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "main"]
    calls = [c for m in mains for c in ast.walk(m)
             if isinstance(c, ast.Call) and isinstance(c.func, ast.Name) and c.func.id == "run"]
    ok = bool(calls) and all({"read_paid_until", "warn"} <= {k.arg for k in c.keywords} for c in calls)
    reads_key = "get_parameter_text" in src and "PAID_UNTIL_KEY" in src
    return ("N9 main() passes read_paid_until (get_parameter_text on PAID_UNTIL_KEY) and warn to every run()",
            ok and reads_key, "the notice is built but never runs on the box")


MUTANTS = {
    "Q1 boundary 7 -> 6": ("    if left > NOTICE_DAYS:\n", "    if left >= NOTICE_DAYS:\n",
                           {"N2 exactly 7 days left: one WARN naming the date and 7 days; SUCCESS exit 0"}),
    "Q2 past ignores access": ("    if dhan_ok:\n", "    if False:\n",
                               {"N5 past the date, Dhan access OK: one WARN 'out of date, enter the new one'; no CRITICAL; SUCCESS exit 0"}),
    "Q3 missing date is silent": ('        return "WARN", f"Dhan data API end date not set', '        return None, f"Dhan data API end date not set',
                                  {"N8 not set (missing row / None / not a date): one WARN naming the key each time; SUCCESS exit 0"}),
    "Q4 notice not in the CRITICAL": ("        head += f\" {notice_text}\"\n", "        pass\n",
                                      {"N6 past the date, Dhan refused: the probe's one CRITICAL says 'lapsed 6 days ago'; no WARN; exit 1",
                                       "N7 past the date, Dhan could not be checked: the CRITICAL says 'lapsed'; exit 1"}),
    "Q5 dhan_ok reads the wrong broker": ('if k.startswith("Dhan"))', 'if k.startswith("Kite"))',
                                          {"N6 past the date, Dhan refused: the probe's one CRITICAL says 'lapsed 6 days ago'; no WARN; exit 1"}),
    "Q6 WARN not sent": ("        delivered_w = warn(notice_text,", "        delivered_w = (lambda *a: True)(notice_text,",
                         {"N2 exactly 7 days left: one WARN naming the date and 7 days; SUCCESS exit 0",
                          "N4 the last paid day: one WARN, 0 days left"}),
}


def main() -> int:
    src = PROBE.read_text(encoding="utf-8-sig")
    try:
        res = cells(load(src, "probe_paid_until"))
    except Exception as e:  # noqa: BLE001
        res = [("N* probe does not load", False, f"{type(e).__name__}: {e}")]
    res.append(wiring(src))
    fails = [n for n, ok, _ in res if not ok]
    names = {n for n, _, _ in res}
    survivors, not_applied, unknown = [], [], []
    if not fails:
        for i, (mname, (old, new, must_fail)) in enumerate(MUTANTS.items()):
            unknown += [f"{mname}: {n}" for n in must_fail if n not in names]
            if src.count(old) != 1:
                not_applied.append(mname); continue
            try:
                mres = {n: ok for n, ok, _ in cells(load(src.replace(old, new, 1), f"probe_paid_until_m{i}"))}
            except Exception as e:  # noqa: BLE001
                mres = {n: False for n in must_fail}; print(f"  ({mname} raised {type(e).__name__}: {e})")
            survivors += [f"{mname}: {n}" for n in must_fail if mres.get(n, True)]
    for n, ok, f in res:
        print(f"  {'PASS' if ok else 'FAIL'}  {n}" + ("" if ok else f"   (fails if: {f})"))
    print(f"  cells {len(res)}, failing {len(fails)}; mutants {len(MUTANTS)}, not applied {len(not_applied)}, "
          f"surviving {len(survivors)} (must be 0)" + ("" if not fails else "; mutants not run while cells fail"))
    for s in not_applied: print(f"  MUTANT NOT APPLIED: {s}")
    for s in unknown: print(f"  MUTANT NAMES NO CELL: {s}")
    for s in survivors: print(f"  MUTANT SURVIVED: {s}")
    if fails or survivors or not_applied or unknown:
        print("PREOPEN PAID-UNTIL FAIL"); return 1
    print("PREOPEN PAID-UNTIL ALL PASS"); return 0


if __name__ == "__main__":
    sys.exit(main())
