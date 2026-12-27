#!/usr/bin/env python3
"""FIX1 FX-12 (fix lane, 2026-12-23): data_contracts.session_start_ist in check_contracts_shadow.own_status.

Observed (cycle_health, 14-17 Dec): futures_oi_1m MISSING at 09:15 every day; tape_live_cycle/label/wall MISSING at
09:15 and 09:20 every day; first OK on 23 Dec at 09:20 (futures) and 09:25 (tape). The start values themselves are
the FOI and OFL lanes' to confirm; the values below are test fixtures, not the production values.

What each cell would catch (CLAUDE.md rule 0):
  S1 start 09:20, run 09:15:20, newest row yesterday -> CLOSED      (old code: MISSING)
  S2 start 09:20, run 09:20:20, newest row yesterday -> MISSING     (a dead feed is not hidden after the start)
  S3 start 09:20, run 09:20:20, newest row 09:20:00 today -> OK
  S4 no session_start_ist, run 09:15:20, newest yesterday -> MISSING (unchanged for every other product)
  S5 start 09:25, run 09:20:20 -> CLOSED; run 09:25:20 with newest yesterday -> MISSING
  S6 mark, not wall clock: start 09:20, run 09:19:59 -> CLOSED; run 09:20:00 -> judged (MISSING here)
  S7 a daily product ignores session_start_ist
  S8 a closed day keeps its own reason (order of the two checks)
  M1 mutant "<=" instead of "<" on the start -> caught by S6 (09:20:00 must be judged)
  M2 mutant ignoring the start -> caught by S1 and S5
Run from the repo root: python3 tests/test_fx12_session_start.py   (exit 0 PASS, 1 FAIL)
"""
import inspect
import sys
import types
from datetime import datetime, timedelta, timezone

sys.path.insert(0, '.')
import check_contracts_shadow as m  # noqa: E402

U = timezone.utc
fails = []


def ist(h, mi, sec=0):
    return datetime(2026, 12, 23, h, mi, sec, tzinfo=U) - timedelta(hours=5, minutes=30)


yesterday_last = datetime(2026, 12, 22, 15, 45, tzinfo=U) - timedelta(hours=5, minutes=30)
fut = {'product': 'futures_oi_1m:NIFTY', 'cadence_min': 1, 'freshness_sla_min': 5,
       'expected_per_cycle': {'rows': [1, 3]}, 'movement_cols': [], 'session_start_ist': '09:20:00'}
tape = {**fut, 'product': 'tape_live_cycle:NIFTY', 'cadence_min': 5, 'freshness_sla_min': 10,
        'expected_per_cycle': {}, 'session_start_ist': '09:25:00'}
daily = {'product': 'futures_oi_eod:NIFTY', 'cadence_min': 1440, 'freshness_sla_min': 1440,
         'expected_per_cycle': {}, 'movement_cols': [], 'session_start_ist': '09:20:00'}


def st(mod, c, newest, at, open_now=True, behind=None):
    rows = [{}] if newest is not None else []
    return mod.own_status(c, newest, rows, {}, at, open_now, behind)[0]


def cells(mod):
    out = {}
    out['S1'] = st(mod, fut, yesterday_last, ist(9, 15, 20)) == 'CLOSED'
    out['S2'] = st(mod, fut, yesterday_last, ist(9, 20, 20)) == 'MISSING'
    out['S3'] = st(mod, fut, ist(9, 20, 0), ist(9, 20, 20)) == 'OK'
    out['S4'] = st(mod, {**fut, 'session_start_ist': None}, yesterday_last, ist(9, 15, 20)) == 'MISSING'
    out['S5'] = (st(mod, tape, yesterday_last, ist(9, 20, 20)) == 'CLOSED'
                 and st(mod, tape, yesterday_last, ist(9, 25, 20)) == 'MISSING')
    out['S6'] = (st(mod, fut, yesterday_last, ist(9, 19, 59)) == 'CLOSED'
                 and st(mod, fut, yesterday_last, ist(9, 20, 0)) == 'MISSING')
    out['S7'] = st(mod, daily, '2026-12-22', ist(9, 15, 20), True, 0) == 'OK'
    r = mod.own_status(fut, None, [], {}, ist(9, 15, 20), False, None)
    out['S8'] = r[0] == 'CLOSED' and r[2].get('calendar') == 'closed'
    return out


got = cells(m)
for k, ok in got.items():
    print(k, 'ok' if ok else 'FAIL')
    if not ok:
        fails.append(k)

src = inspect.getsource(m)
for name, (old, new, must) in {
        'M1 <= on the start': ('if mark_min < sh * 60 + sm:', 'if mark_min <= sh * 60 + sm:', 'S6'),
        'M2 start ignored': ('if not daily and start and grid is None:', 'if False and start and grid is None:', 'S1'),
}.items():
    if src.count(old) != 1:
        fails.append(name + ' (anchor missing)')
        continue
    mm = types.ModuleType('mut')
    mm.__file__ = m.__file__
    exec(compile(src.replace(old, new), 'mut', 'exec'), mm.__dict__)
    caught = [k for k, ok in cells(mm).items() if not ok]
    print(name, '-> caught by', caught)
    if must not in caught:
        fails.append(name + ' NOT CAUGHT')

print('FX-12 PASS' if not fails else f'FX-12 FAIL ({len(fails)}): {fails}')
sys.exit(1 if fails else 0)
