#!/usr/bin/env python3
"""MR-DATA step 5: THE BUILDER of the rebuilt 5-minute series (proposal DATA1_step5_proposal_2026-12-28.md, accepted by the engine 28 Dec 2026).

  ( ulimit -v 700000; nice -n 10 python3 -B docs/research/data/data1_build.py 2025-06 OUT.csv.gz )

Box, read-only (merdian_ro). Writes ONE file and no database row. NIFTY, front and next expiry, 71 marks a day, from hist_option_bars_1m and
hist_spot_bars_1m. Only a month listed in MONTHS is built; a month enters that list by a patch, after the engine's word.
The same input gives the same file, byte for byte.

HOW A READING IS MADE
  bar        both tables label the minute in IST written as UTC. A bar is used at a mark only if its minute is over by then
  sessions   weekdays on which the option table has bars. Open interest is carried from the ten sessions before, not further
  expiries   the two nearest the table holds that day
  leg        its last finished bar that day: price, open interest, start minute (this vendor has bars only where there was a trade). No bar yet: no price,
             and the open interest of its last bar in the ten sessions before
  change     the side's total less the side's total at the end of the previous session, both with carried legs. Blank before 10:00, and where the contract
             had no bar in the previous session
  max pain   least total payout over the strikes; the lower strike on a tie
  walls      the largest put and call open interest within 1.5 x spot x ATM IV x sqrt(max(dte, 1) / 252) of spot; the lower strike on a tie. ATM IV is OURS
  walls to   expiry day only (ADR-034, last trades for quotes): within 1.5 x the expected move of spot. Statuses NO_FORWARD, NO_USABLE_QUOTE,
  the stop   STRIKE_FAR, MOVE_ABOVE_FULL_DAY, WINDOW_EMPTY, LATE_EXPIRY, else OK. Its two stability rules need bid and ask and are NOT applied
  the solve  data1_solve.solve_mark, data1_g5.readings, data1_net.our_book on our own forward: the functions of gates G3, G5, G4 and N2, unchanged
A mark without a finished spot bar begun in the 5 minutes before it, or without any option bar yet, has no row and is named in the output.
"""
import csv
import gzip
import hashlib
import io
import math
import os
import sys
from collections import Counter
from datetime import date, datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(os.path.dirname(os.path.dirname(HERE)))]
import numpy as np  # noqa: E402
import data1_solve as S  # noqa: E402
import data1_g1b as G1  # noqa: E402
import data1_g5 as G5  # noqa: E402
import data1_net as N  # noqa: E402

BUILD = "data1-v1"
MONTHS = {"2025-06": ("NIFTY", date(2025, 6, 1), date(2025, 6, 30))}
MARKS, SESSIONS_BACK, BAND, WALL_TIE = range(560, 911, 5), 10, 1.5, 0.98
CODE = ("data1_build.py", "data1_solve.py", "expiry_solver.py", "data1_g1b.py", "data1_g3_formula.py", "data1_g3_own.py", "data1_g5.py", "data1_net.py")
LABELS = ("OPENING", "LATE_EXPIRY", "THIN", "THIN_FWD", "THIN_ATM", "FILLED_HIGH", "NEAR_TIE", "WALL_NEAR_TIE", "NET_SMALL", "SKEW_NOT_CHECKED", "DEX_NOT_CHECKED", "WALL_STOP_NOT_CHECKED", "FWD_NOT_PROVEN", "NO_PREV_CLOSE")
COLS = ("symbol ts trade_date expiry_date expiry_rank minutes_to_stop build_id code_sha256 chain_source chain_bar_ts last_trade_ts spot spot_source spot_bar_ts fwd_oldest_trade_ts prev_close_ts n_legs "
        "n_legs_no_bar carried_oi_pct oldest_carry_date call_oi put_oi call_oi_chg put_oi_chg max_pain put_wall call_wall wall_window_pts put_wall_stop call_wall_stop wall_stop_window_pts wall_stop_status solve_status "
        "forward atm_iv skew_put skew_call front_less_next exp_move_pts gross_band_cr net_cr net_sign gross_top_share pin_strike pin_runner_up_pct filled_share_pct dex_net_cr dex_gross_cr labels").split()
SMALL = {"carried_oi_pct", "wall_window_pts", "wall_stop_window_pts", "atm_iv", "skew_put", "skew_call", "front_less_next", "exp_move_pts", "gross_top_share", "pin_runner_up_pct", "filled_share_pct"}
SPOT = ("select string_agg((extract(epoch from bar_ts)::bigint % 86400 / 60)::text || '|' || close::text, ' ' order by bar_ts) as px from public.hist_spot_bars_1m "
        "where instrument_id = (select id from public.instruments where symbol = '{sym}') and bar_ts >= '{day} 09:10:00+00' and bar_ts < '{day} 15:11:00+00'")
LATER = ("select expiry_date::text as expiry_date, strike::text as strike, option_type, (array_agg((extract(epoch from bar_ts)::bigint % 86400 / 60)::text || '|' || oi::text order by bar_ts desc))[1] as last "
         "from public.hist_option_bars_1m where instrument_id = (select id from public.instruments where symbol = '{sym}') and trade_date = date '{day}' "
         "and bar_ts >= '{day} 09:15:00+00' and bar_ts < '{day} 15:30:00+00' and expiry_date > date '{a}' and expiry_date <= date '{b}' group by 1, 2, 3")
NEAR, FAR = 15, 32          # calendar days: every minute is read for expiries up to NEAR ahead, the day's last reading alone up to FAR


def code_sha():
    h = hashlib.sha256()
    root = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
    for p in [os.path.join(HERE, n) for n in CODE] + [os.path.join(root, "merdian_compute", "gamma_v2.py")]:
        with open(p, "rb") as f:
            h.update(f.read().replace(b"\r\n", b"\n"))
    return h.hexdigest()


# ------------------------------------------------------------------ the arithmetic: pure
def largest(oi, lo, hi):
    """(strike with the most open interest inside [lo, hi], lower on a tie; runner-up / leader)."""
    x = sorted((-q, k) for k, q in oi.items() if lo <= k <= hi and q > 0)
    return (x[0][1], x[1][0] / x[0][0] if len(x) > 1 else 0.0) if x else (None, 0.0)


def max_pain(call, put):
    K = np.array(sorted(set(call) | set(put)), dtype=float)
    c, p = (np.array([side.get(float(k), 0) for k in K], dtype=float) for side in (call, put))
    pay = [float(np.sum(c * np.maximum(x - K, 0)) + np.sum(p * np.maximum(K - x, 0))) for x in K]
    return float(K[int(np.argmin(pay))])


def full_window(spot, iv, dte):
    return BAND * spot * iv / 100.0 * math.sqrt(max(dte, 1) / 252.0)


def stop_walls(call, put, spot, r, day_window, left):
    """ADR-034 on last trades. (put wall, call wall, window, status)"""
    if r["blank"]:
        return None, None, None, "NO_FORWARD"
    K = np.array(sorted(set(call) | set(put)), dtype=float)
    F, move = r["forward"], r.get("exp. move")
    if move is None:
        return None, None, None, "NO_USABLE_QUOTE"
    k = float(K[int(np.argmin(np.abs(K - F)))])
    w, step = BAND * move, float(np.min(np.diff(K))) if len(K) > 1 else 0.0
    status = "STRIKE_FAR" if abs(k - F) > step else "MOVE_ABOVE_FULL_DAY" if w > day_window else "OK"
    p, c = largest(put, spot - w, spot + w)[0], largest(call, spot - w, spot + w)[0]
    if status == "OK" and (p is None or c is None):
        status = "WINDOW_EMPTY"
    if left <= 30:
        status = "LATE_EXPIRY"
    return (p, c, w, status) if status == "OK" else (None, None, w, status)


def gross_rows(spot, legs, s):
    """The per-strike rows behind a solve, made as data1_solve makes them; for the pin's runner-up, which that module does not hand back."""
    K = s["K"]
    with np.errstate(all="ignore"):
        g = {"CE": S.ES.leg_gamma(float(spot), s["forward"], K, s["wc"]), "PE": S.ES.leg_gamma(float(spot), s["forward"], K, s["wp"])}
    return S.V.build_v2_strike_rows([{"strike": repr(float(k)), "option_type": o, "oi": float((legs.get((float(k), o)) or (0, 0))[1] or 0), "spot": spot, "gamma": float(y) if math.isfinite(y) else None}
                                     for o in ("CE", "PE") for k, y in zip(K, g[o])], spot)


def one_row(day, expiry, rank, mark, spot, legs, prev, carried):
    """The figures of one row. legs: {(strike, type): (price, open interest, start of the last trade)}, carried ones with no price. prev: {'CE', 'PE': total} or None."""
    dte, late_day = (date.fromisoformat(expiry) - day).days, expiry == day.isoformat()
    left = dte * 1440 + N.stop(day) - mark
    call, put = ({k: q or 0 for (k, o), (_, q, _) in legs.items() if o == side} for side in ("CE", "PE"))
    x = {c: None for c in COLS}
    lab = set()
    x.update(minutes_to_stop=left, n_legs=len(legs), n_legs_no_bar=len(carried), call_oi=sum(call.values()), put_oi=sum(put.values()), max_pain=max_pain(call, put))
    total = x["call_oi"] + x["put_oi"]
    x["carried_oi_pct"] = 100.0 * sum(legs[k][1] or 0 for k in carried) / total if total else 0.0
    if prev is None:
        lab.add("NO_PREV_CLOSE")
    if mark < 600:
        lab.add("OPENING")
    elif prev is not None:
        x["call_oi_chg"], x["put_oi_chg"] = x["call_oi"] - prev["CE"], x["put_oi"] - prev["PE"]
    if late_day and left <= 30:
        lab.add("LATE_EXPIRY")
    S0 = float(spot)
    starts = [min(legs[(k, "CE")][2], legs[(k, "PE")][2]) for k in call if (k, "PE") in legs and abs(k / S0 - 1) <= S.ES.FWD_BAND
              and all(legs[(k, o)][2] is not None and legs[(k, o)][0] is not None and 0 < mark - legs[(k, o)][2] <= S.FORWARD_MIN for o in ("CE", "PE"))]
    G5.STOP = N.stop(day)                                    # the volatility code of gate G5 with this day's stop
    s, v = S.solve_mark(spot, legs, mark), G5.readings(spot, legs, mark, expiry, day)
    if s["blank"] != v["blank"]:
        raise SystemExit("STOPPED: two solves of one mark disagree on %s %s %d" % (day, expiry, mark))
    x["solve_status"] = s["blank"] or "OK"
    if s["blank"]:
        lab.add(s["blank"])
        if late_day:
            x["wall_stop_status"] = "LATE_EXPIRY" if left <= 30 else "NO_FORWARD"
        x["labels"] = lab
        return x
    F = s["forward"]
    x.update(forward=F, atm_iv=v["ATM IV"], skew_put=v["skew put"], skew_call=v["skew call"], exp_move_pts=v["exp. move"], fwd_oldest=min(starts))
    w = full_window(S0, v["ATM IV"], dte)
    (pw, pt), (cw, ct) = largest(put, S0 - w, S0 + w), largest(call, S0 - w, S0 + w)
    x.update(put_wall=pw, call_wall=cw, wall_window_pts=w)
    if max(pt, ct) >= WALL_TIE:
        lab.add("WALL_NEAR_TIE")
    if late_day:
        x["put_wall_stop"], x["call_wall_stop"], x["wall_stop_window_pts"], x["wall_stop_status"] = stop_walls(call, put, S0, v, w, left)
        if x["put_wall_stop"] is not None:
            lab.add("WALL_STOP_NOT_CHECKED")
        if x["skew_put"] is not None or x["skew_call"] is not None:
            lab.add("SKEW_NOT_CHECKED")
    book = N.our_book(spot, legs, mark, F, 1.0, {float(k) for k, _ in legs}, set())
    if book is not None:
        x["dex_net_cr"], x["dex_gross_cr"] = book
        if late_day:
            lab.add("DEX_NOT_CHECKED")
    if s["filled_high"]:
        lab.add("FILLED_HIGH")
    if rank == 1:
        gross, net = float(s["gross_band_cr"]), float(s["net_cr"])
        top, _, tie = S.pin(gross_rows(spot, legs, s))
        if top != s["pin"] or (tie >= S.NEAR_TIE) != s["near_tie"]:
            raise SystemExit("STOPPED: the pin of %s %d is not the solve's own" % (day, mark))
        small = abs(net) < (0.05 if late_day else 0.025) * gross or net == 0
        x.update(gross_band_cr=gross, net_cr=net, net_sign=None if small else 1 if net > 0 else -1, gross_top_share=float(s["gross_top_share"]), pin_strike=s["pin"], pin_runner_up_pct=100.0 * tie, filled_share_pct=100.0 * s["filled_share"])
        lab |= ({"NET_SMALL"} if small else set()) | ({"NEAR_TIE"} if s["near_tie"] else set())
    x["labels"] = lab
    return x


def day_rows(day, at, carry, prev_seen, spots, source, spot_source, sha, sym="NIFTY"):
    """at: {(expiry, strike, type): {mark: (price, open interest, start of the last trade)}} of the day. carry: {leg: (open interest, day)}, pruned.
    prev_seen: {expiry: start minute and day of its last bar in the previous session}. spots: {mark: (text, start minute)}. Returns rows, and marks without one."""
    d = day.isoformat()
    exps, rows, gaps = sorted({k[0] for k in at if k[0] >= d})[:2], [], []
    if len(exps) < 2:
        raise SystemExit("STOPPED: %s has %d expiries, two are needed" % (d, len(exps)))
    ts = lambda dd, m: datetime(dd.year, dd.month, dd.day, tzinfo=timezone.utc) + timedelta(minutes=m - 330)
    out = {}
    for rank, e in enumerate(exps, 1):
        old = {k[1:]: v for k, v in carry.items() if k[0] == e}
        prev = {o: sum(q for (_, t), (q, _) in old.items() if t == o) for o in ("CE", "PE")} if e in prev_seen else None
        today = {k[1:]: v for k, v in at.items() if k[0] == e}
        for m in MARKS:
            now = {k: v[m] for k, v in today.items() if m in v}
            if not now or m not in spots:
                gaps.append("%s %02d:%02d %s: %s" % (d, m // 60, m % 60, e, "no spot" if m not in spots else "no option bar yet"))
                continue
            carried = [k for k in old if k not in now]
            legs = {**now, **{k: (None, old[k][0], None) for k in carried}}
            x = one_row(day, e, rank, m, spots[m][0], legs, prev, carried)
            last = max(v[2] for v in now.values() if v[2] is not None)
            x.update(symbol=sym, ts=ts(day, m), trade_date=d, expiry_date=e, expiry_rank=rank, build_id=BUILD, code_sha256=sha, chain_source=source, chain_bar_ts=ts(day, last), last_trade_ts=ts(day, last), spot=spots[m][0],
                     spot_source=spot_source, spot_bar_ts=ts(day, spots[m][1]), fwd_oldest_trade_ts=ts(day, x.pop("fwd_oldest")) if x.get("fwd_oldest") is not None else None,
                     prev_close_ts=ts(prev_seen[e][1], prev_seen[e][0]) if e in prev_seen else None, oldest_carry_date=min(old[k][1] for k in carried) if carried else None)
            x.pop("fwd_oldest", None)
            out[(rank, m)] = x
    for m in MARKS:
        a, b = out.get((1, m)), out.get((2, m))
        if a and b and a["atm_iv"] is not None and b["atm_iv"] is not None:
            a["front_less_next"] = a["atm_iv"] - b["atm_iv"]
    return [out[k] for k in sorted(out, key=lambda k: (k[1], k[0]))], gaps


# ------------------------------------------------------------------ reading
def vendor_day(read, sym, day):
    """(at the marks, last reading of every leg {leg: (open interest, start minute)}) of one session, or None if the table has no bar that day."""
    raw = G1.old_bars(read, sym, day.isoformat(), (day + timedelta(NEAR)).isoformat())
    if not raw:
        return None
    last = {k: (v[-1][2], v[-1][0]) for k, v in raw.items()}
    for r in read(LATER.format(sym=sym, day=day, a=day + timedelta(NEAR), b=day + timedelta(FAR))):
        m, q = r["last"].split("|")
        last[(r["expiry_date"], float(r["strike"]), r["option_type"])] = (int(float(q)), int(m))
    return {k: G1.at_marks(v, MARKS) for k, v in raw.items()}, last


def spots_at(px):
    out = {}
    for m in MARKS:
        got = [(t, c) for t, c in px if m - 5 <= t <= m - 1]
        if got:
            out[m] = (repr(got[-1][1]), got[-1][0])
    return out


def spot_day(read, sym, day):
    got = read(SPOT.format(sym=sym, day=day))
    return spots_at([(int(m), float(c)) for m, c in (y.split("|") for y in ((got or [{}])[0].get("px") or "").split())])


class Carry:
    """The last open interest of every leg over the ten sessions before, and what the previous session showed."""
    def __init__(self):
        self.last, self.sessions = {}, []

    def close(self, day, last):
        self.sessions.append(day)
        for k, (q, m) in last.items():
            self.last[k] = (q, day, m)
        keep = set(self.sessions[-SESSIONS_BACK:])
        self.last = {k: v for k, v in self.last.items() if v[1] in keep and k[0] > day.isoformat()}

    def now(self):
        seen = {}
        for k, (q, d, m) in self.last.items():
            if self.sessions and d == self.sessions[-1] and m > seen.get(k[0], (-1,))[0]:
                seen[k[0]] = (m, d)
        return {k: (q, d) for k, (q, d, _) in self.last.items()}, seen


def build(read, month, out=print):
    if month not in MONTHS:
        raise SystemExit("STOPPED: %s is not a month the engine has accepted. Accepted: %s" % (month, ", ".join(MONTHS)))
    sym, first, end = MONTHS[month]
    if end >= date(2026, 3, 30):
        raise SystemExit("STOPPED: outside the older year")
    sha, back, d = code_sha(), [], first - timedelta(1)
    while len(back) < SESSIONS_BACK and first - d < timedelta(30):
        if d.weekday() < 5:
            x = vendor_day(read, sym, d)
            if x:
                back.append((d, x[1]))
        d -= timedelta(1)
    carry, rows, gaps, n = Carry(), [], [], 0
    for day, last in reversed(back):
        carry.close(day, last)
    out("sessions before the month, for carried open interest: %d, from %s to %s" % (len(back), back[-1][0] if back else "-", back[0][0] if back else "-"))
    for k in range((end - first).days + 1):
        day = first + timedelta(k)
        x = vendor_day(read, sym, day) if day.weekday() < 5 else None
        if not x:
            continue
        n += 1
        old, seen = carry.now()
        r, g = day_rows(day, x[0], old, seen, spot_day(read, sym, day), "hist_option_bars_1m", "hist_spot_bars_1m", sha, sym)
        rows += r
        gaps += g
        carry.close(day, x[1])
        c = Counter(l for y in r for l in y["labels"])
        out("%s  rows %3d of %d   %s" % (day, len(r), 2 * len(MARKS), "  ".join("%s %d" % (l, c[l]) for l in LABELS if c[l])))
    out("sessions %d   rows %d of %d   marks without a row %d" % (n, len(rows), n * 2 * len(MARKS), len(gaps)))
    for g in gaps:
        out("   NO ROW: %s" % g)
    return rows


# ------------------------------------------------------------------ the file
def text(c, v):
    if v is None:
        return ""
    if c == "labels":
        return "{%s}" % ",".join(l for l in LABELS if l in v)
    if isinstance(v, datetime):
        return v.strftime("%Y-%m-%d %H:%M:%S+00")
    if isinstance(v, (float, np.floating)):
        if not math.isfinite(v):
            raise SystemExit("STOPPED: %s is not a finite number" % c)
        return "%.7g" % v if c in SMALL else "%.15g" % v
    return str(v)


def write(rows, path):
    body = io.StringIO()
    w = csv.writer(body, lineterminator="\n")
    w.writerow(COLS)
    for x in rows:
        if set(x["labels"]) - set(LABELS) or set(x) - set(COLS):
            raise SystemExit("STOPPED: unknown label or column: %s" % sorted((set(x["labels"]) - set(LABELS)) | (set(x) - set(COLS))))
        w.writerow([text(c, x[c]) for c in COLS])
    with open(path + ".part", "wb") as f, gzip.GzipFile(filename="", mode="wb", fileobj=f, mtime=0) as g:
        g.write(body.getvalue().encode())
    os.replace(path + ".part", path)
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("give the month and the file to write: 2025-06 OUT.csv.gz")
    from replay_situations import psql_json
    import run_chain_store as CS
    gate = CS.Gate(psql_json)
    try:
        got = write(build(gate.read, sys.argv[1], lambda t: print(t, flush=True)), sys.argv[2])
        print("code sha256 %s\n%s  bytes %d  sha256 %s\nBUILD COMPLETE" % (code_sha(), sys.argv[2], os.path.getsize(sys.argv[2]), got))
    except CS.Stop as ex:
        print("STOPPED: %s\nNo file written" % ex)
        sys.exit(3)
