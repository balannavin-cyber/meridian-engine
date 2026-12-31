#!/usr/bin/env python3
"""Kite Connect paid-until notice (fix lane FIX1; engine order 30 Dec 2026, register SUBSCRIPTIONS.md: "same check,
from 15 Jan"), and --no-price for the probe's output (engine caution 30 Dec ~18:12 IST: the NIFTY price-against-close
line must not be pasted on or after a reserved day).

preopen_probe.py reads a second parameter, 'kite.connect.paid_until' (text, ISO date), and gives it the same notice as
the Dhan one, judged against THIS run's Kite check: 7 days before -> WARN; past with Kite OK -> WARN "out of date";
past with Kite refused -> "lapsed" inside the probe's own CRITICAL; missing -> WARN "not set". Both notices, when due on
the same run, go out as ONE warning. The notice never changes the exit or the verdict.

Offline: tests/test_preopen_probe.py's harness (stub brokers, sender, calendar, ledger); the date readers injected.

What each cell would catch (Rule 0):
  K1 Kite more than 7 days left: anything sent, or the Kite date missing from the ledger notes
  K2 Kite 7 days left: no WARN naming Kite Connect and its key
  K3 Dhan and Kite both due: two messages instead of one, or one of the two names missing
  K4 Kite past, Kite token OK: a CRITICAL instead of the "out of date" WARN, or judged on Dhan's checks
  K5 Kite past, Kite token refused: the probe's one CRITICAL does not say Kite Connect lapsed
  K6 Kite date not set: no WARN naming kite.connect.paid_until
  K7 Kite past and OK while Dhan fails: the Kite line inside the CRITICAL says "lapsed" (judged on the wrong broker)
  K8 show_price=False: the NIFTY price line still appears in the output, the ledger notes or the page context;
     and with the default it does appear (the control)
  K9 main() does not pass the Kite reader (kite.connect.paid_until) and does not map --no-price to show_price=False
  K10 show_price=False and Dhan's answers carry no NIFTY price: the raw answers (here the SENSEX level 73709.69 and
      an intraday open 73001.55) still reach the output, the ledger notes or the page; the line must read only
      "no NIFTY price" / "no intraday bars" (engine, 31 Dec 06:07 IST). With the default they do appear (the control)
Run: python3 tests/test_preopen_kite_paid_until.py   (exit 0 PASS, 1 FAIL)
"""
from __future__ import annotations

import ast
import contextlib
import io
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_preopen_probe import NOW, PREV, PROBE, Dhan, Kite, Ledger, load  # noqa: E402

KEY = "kite.connect.paid_until"                      # NOW is Mon 2026-10-26 09:09:05 IST


def case(P, *, kite_until=None, dhan_until="2026-12-31", kite=None, dhan=None, show_price=None, kite_reader=True):
    dhan = dhan or Dhan(ltp=22850.0)
    sent, warned, led = [], [], Ledger()
    kw = dict(read_paid_until=lambda: dhan_until, warn=lambda m, c: warned.append((m, c)) or True)
    if kite_reader:
        kw["read_kite_paid_until"] = lambda: kite_until
    if show_price is not None:
        kw["show_price"] = show_price
    with contextlib.redirect_stdout(io.StringIO()) as out:
        rc = P.run(NOW, dhan_factory=lambda: dhan, kite_factory=lambda: kite or Kite(),
                   send=lambda m, c: sent.append((m, c)) or True, is_trading_day=lambda: True,
                   prev_trading_day=lambda d: PREV, log=led, sleep=lambda s: None, **kw)
    return rc, sent, warned, led.final, out.getvalue()


def cells(P) -> dict[str, bool]:
    c = {}
    try:
        rc, sent, warned, fin, _ = case(P, kite_until="2026-12-31")
        c["K1"] = rc == 0 and sent == [] and warned == [] and "Kite Connect paid until 2026-12-31" in (fin[2] or "")
        rc, sent, warned, fin, _ = case(P, kite_until="2026-11-02")
        c["K2"] = (rc == 0 and len(warned) == 1 and "Kite Connect paid until 2026-11-02: 7 days left" in warned[0][0]
                   and "Dhan" not in warned[0][0])
        rc, sent, warned, fin, _ = case(P, kite_until="2026-11-01", dhan_until="2026-11-02")
        c["K3"] = (rc == 0 and len(warned) == 1 and "Kite Connect paid until 2026-11-01" in warned[0][0]
                   and "Dhan data API paid until 2026-11-02" in warned[0][0])
        rc, sent, warned, fin, _ = case(P, kite_until="2026-10-20")
        c["K4"] = (rc == 0 and sent == [] and len(warned) == 1 and "Kite Connect paid until 2026-10-20" in warned[0][0]
                   and "out of date" in warned[0][0] and KEY in warned[0][0])
        rc, sent, warned, fin, _ = case(P, kite_until="2026-10-20", kite=Kite(exc=RuntimeError("TokenException")))
        c["K5"] = (rc == 1 and len(sent) == 1 and "Kite Connect paid until 2026-10-20: lapsed 6 days ago" in sent[0][0]
                   and warned == [])
        rc, sent, warned, fin, _ = case(P, kite_until=None)
        c["K6"] = (rc == 0 and len(warned) == 1 and f"Kite Connect end date not set ({KEY})" in warned[0][0])
        refused = Dhan(fail={"expiry": [RuntimeError("Dhan HTTP error | status=400 | 806 DH-902 not subscribed")]})
        rc, sent, warned, fin, _ = case(P, kite_until="2026-10-20", dhan=refused)
        c["K7"] = (rc == 1 and len(sent) == 1 and "Kite Connect paid until 2026-10-20" in sent[0][0]
                   and "out of date" in sent[0][0] and "Kite Connect paid until 2026-10-20: lapsed" not in sent[0][0])
        bad = Dhan(fail={"expiry": [RuntimeError("Dhan HTTP error | status=400 | 806 DH-902 not subscribed")]}, ltp=22850.0)
        rc, sent, warned, fin, out = case(P, kite_until="2026-12-31", dhan=bad, show_price=False)
        hidden = all("NIFTY LTP" not in s for s in (out, fin[2] or "", str(sent)))
        rc2, sent2, warned2, fin2, out2 = case(P, kite_until="2026-12-31",
                                               dhan=Dhan(fail={"expiry": [RuntimeError("Dhan HTTP error | status=400 | 806 DH-902 not subscribed")]}, ltp=22850.0))
        shown = "NIFTY LTP" in out2 and "NIFTY LTP" in (fin2[2] or "")
        c["K8"] = hidden and shown
        class NoNifty(Dhan):
            def get_ltp(self, ids, exchange_segment):
                self._maybe("ltp"); return {"data": {"IDX_I": {"51": {"last_price": 73709.69}}}}

            def _post(self, path, payload):
                self._maybe("intraday"); return {"open": [73001.55], "close": []}
        rc, sent, warned, fin, out = case(P, kite_until="2026-12-31", dhan=NoNifty(), show_price=False)
        blob = " ".join((out, fin[2] or "", fin[3] or "", str(sent)))
        hidden = ("73709" not in blob and "73001" not in blob and "no NIFTY price" in blob
                  and "no intraday bars" in blob and rc == 1)
        rc2, sent2, warned2, fin2, out2 = case(P, kite_until="2026-12-31", dhan=NoNifty())
        c["K10"] = hidden and "73709" in out2
    except TypeError as e:
        for k in ("K1", "K2", "K3", "K4", "K5", "K6", "K7", "K8", "K10"):
            c.setdefault(k, False)
        print(f"  (run() lacks the new arguments: {e})")
    return c


def wiring(src: str) -> bool:
    tree = ast.parse(src)
    mains = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "main"]
    calls = [x for m in mains for x in ast.walk(m) if isinstance(x, ast.Call)
             and isinstance(x.func, ast.Name) and x.func.id == "run"]
    kw_ok = bool(calls) and all({"read_kite_paid_until", "show_price"} <= {k.arg for k in x.keywords} for x in calls)
    return kw_ok and 'KITE_PAID_UNTIL_KEY = "kite.connect.paid_until"' in src and '"--no-price"' in src


MUTANTS = {
    "Q1 Kite judged on Dhan": ('        kite_ok = results.get("Kite token (profile)", (False, ""))[0]\n',
                               '        kite_ok = dhan_ok\n', ["K7"]),
    "Q2 two warnings": ('            delivered_w = warn(" ".join(t for t, _ in due), {"keys": ", ".join(k for _, k in due)})\n',
                        '            delivered_w = [warn(t, {}) for t, _ in due][-1]\n', ["K3"]),
    "Q3 price shown anyway": ("        if show_price and results[\"Dhan LTP\"][0] and closes:\n",
                              "        if results[\"Dhan LTP\"][0] and closes:\n", ["K8"]),
    "Q5 raw answer shown": ('            ok, ltp, cls = False, "ERROR: no NIFTY price" + (f" {str(ltp)[:MAX_ERR]}" if show_price else ""), "ERROR"\n',
                            '            ok, ltp, cls = False, f"ERROR: no NIFTY price {str(ltp)[:MAX_ERR]}", "ERROR"\n', ["K10"]),
    "Q6 raw bars shown": ('            ok, bars, cls = False, f"ERROR: no intraday bars for {prev}" + (f" {str(bars)[:MAX_ERR]}" if show_price else ""), "ERROR"\n',
                          '            ok, bars, cls = False, f"ERROR: no intraday bars for {prev} {str(bars)[:MAX_ERR]}", "ERROR"\n', ["K10"]),
    "Q4 Kite notice dropped": ("        notices.append((lvl, text, KITE_PAID_UNTIL_KEY))\n", "        pass\n", ["K1", "K2", "K6"]),
}


def main() -> int:
    src = PROBE.read_text(encoding="utf-8-sig")
    try:
        res = cells(load(src, "probe_kite_paid_until"))
    except Exception as e:  # noqa: BLE001
        res = {f"K* ({type(e).__name__}: {e})": False}
    res["K9"] = wiring(src)
    for k, v in res.items():
        print(("PASS  " if v else "FAIL  ") + k)
    bad = [k for k, v in res.items() if not v]
    caught, missing = 0, []
    if not bad:
        for i, (name, (old, new, named)) in enumerate(MUTANTS.items()):
            if src.count(old) != 1:
                missing.append(name); continue
            try:
                r = cells(load(src.replace(old, new), f"probe_kite_m{i}"))
            except Exception:  # noqa: BLE001
                r = {n: False for n in named}
            hit = [n for n in named if not r.get(n, True)]
            print(f"{name}: named {named} failing {hit} -> {'caught' if hit else 'NOT CAUGHT'}")
            caught += bool(hit)
    for s in missing: print(f"MUTANT NOT APPLIED: {s}")
    if bad or missing or caught != len(MUTANTS):
        print(f"PREOPEN KITE PAID-UNTIL FAIL (cells failing {bad}; mutants caught {caught}/{len(MUTANTS)}"
              + ("; mutants not run while cells fail" if bad else "") + ")")
        return 1
    print(f"PREOPEN KITE PAID-UNTIL PASS ({len(res)}/{len(res)} cells; mutants caught {caught}/{len(MUTANTS)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
