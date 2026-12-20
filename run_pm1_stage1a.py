#!/usr/bin/env python3
"""PM-1 stage 1, part 1 of 2: structure, wall cover, the continuous index and spot candles at every observation.
COVERAGE ONLY. EXPLORATORY.

The frozen definition is docs/research/s110/meridian_trade_PM1_stage1_v0.5_FOR_FREEZE_2026-12-20.md (frozen by the
operator 2026-12-20 07:43 IST: "Freeze. Go ahead", which also authorises the read of its section 6).

Part 1 builds the readings that need no option chain: section 4 B from the per-cycle history (flip distance, net-peak
strike and the net peak as centre, walls, corridor; gross pin reported absent), section 4 C wall cover and the wall's
move since entry, section 4 E (the continuous index and the calendar-matched comparison), section 4 F (spot candles).
Candles are built to 15:15, where the one-minute snapshots stop: the day's candle is 09:15 to 15:15 and the last
"75-minute" candle is 14:15 to 15:15 (register addendum 71). A high or low of the last fifteen minutes is not seen.
Part 2 (run_pm1_stage1b.py, not yet written) adds what needs the chain: section 4 A, V2 gamma, open interest and
implied volatility at the wall, skew, section 4 D, and the expected-move scaling of the distances recorded here.

NO OUTCOME IS READ, PRINTED OR STORED: the moments come from the stage 0 code, and only their kind, time, week,
sessions left, side and strikes are kept.

The rule for time (text section 2), as built: the paths took, for the checkpoint at T, the earliest run stamped in
[T, T + 5 min). A Board row therefore counts for T if its own five-minute point is T, T - 5, T - 10 or T - 15 minutes
(nearest first) AND it was stored by T + 5 min. Rows exist but none stored in time: LATE. (v1.3 measured the clock from
each row's own stamp instead; the measurement of register addendum 75 showed that to be wrong, and v1.4 is v1.2's rule.) A candle counts only if its
last bar ends at or before T.

  python3 -u run_pm1_stage1a.py
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
from collections import Counter
from datetime import date, datetime, time, timedelta
from statistics import median

ENGINE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ENGINE)
import run_pm1_stage0 as PM  # noqa: E402
import run_spot1 as S  # noqa: E402

VERSION = "PM1-STAGE1A-v1.4 (definition v0.5; candles to 15:15; the frozen clock)"
DEFINITION_SHA256 = "37d1c49f346dab78d889ef6f436286a45a09151b09eba4d2fc5e9384ecf5caf4"
FROM = date(2026, 8, 24)
BACK_DAYS = 16
FIVE = timedelta(minutes=5)
STEPS_BACK = 3
EDGE_SHARE = 0.2                                 # corridor: within a fifth of the width from a wall
STRIKE_STEP = {"NIFTY": 50.0, "SENSEX": 100.0}
KINDS = PM.KINDS
MOMENT_KEYS = ("symbol", "pos", "kind", "ts", "week", "left", "side", "short", "long", "entry_ts")   # nothing that followed
DAY_END = time(15, 15)                           # the one-minute snapshots stop at 15:15 (operator, 20 Dec 17:42 IST: "yes")
LAST_BAR, DAY_BARS, MIN_BARS = time(15, 10), 72, 69
SLOT_END = [time(10, 30), time(11, 45), time(13, 0), time(14, 15), DAY_END]   # the last candle is 14:15 to 15:15, 60 minutes
F45_END = time(10, 0)


# ------------------------------------------------------------------ moments (no outcome kept)
def moments_of(symbol: str, positions: list, rates: dict) -> list:
    out = []
    for n, p in enumerate(positions):
        if p["method"] != "DELTA-0.30":
            continue
        L = PM.life(p, rates)
        if L is None:
            continue
        for o in PM.observations(L)["obs"]:
            out.append({"symbol": symbol, "pos": n, "kind": o["kind"], "ts": o["ts"], "week": p["week"], "left": int(p["cohort"]),
                        "side": p["side"], "short": float(p["short"]), "long": float(p["long"]), "entry_ts": L["entry_ts"]})
    return out


# ------------------------------------------------------------------ the Board rows and the rule for time
def by_point(rows: list) -> dict:
    """{five-minute point: the earliest row stamped in it}, as the paths chose their run (rule G-1)."""
    out = {}
    for r in sorted(rows, key=lambda r: r["ts"]):
        out.setdefault(PM.key5(r["ts"]), r)
    return out


def pick(points: dict, T: datetime, known_by: datetime = None) -> tuple:
    """(row, age in minutes) or (None, reason). Nearest of T, T-5, T-10, T-15 that was stored by known_by (T + 5 min)."""
    known_by = known_by or T + FIVE
    seen = False
    for back in range(STEPS_BACK + 1):
        r = points.get(T - back * FIVE)
        if r is None:
            continue
        seen = True
        if r["stored"] <= known_by:
            return r, back * 5
    return None, ("LATE" if seen else "MISSING")


def corridor(spot, pw, cw):
    if None in (spot, pw, cw) or cw <= pw:
        return None, None
    width = cw - pw
    if spot < pw or spot > cw:
        return "OUTSIDE", width / spot * 100
    return ("EDGE" if min(spot - pw, cw - spot) <= EDGE_SHARE * width else "MIDDLE"), width / spot * 100


def wall_cover(side: str, short: float, spot, pw, cw) -> tuple:
    """(state, gap % of spot). The wall on the position's side against the sold strike."""
    wall = pw if side == "PUT" else cw
    if wall is None or spot is None:
        return None, None
    gap = (wall - short if side == "PUT" else short - wall) / spot * 100
    if (side == "PUT" and spot < wall) or (side == "CALL" and spot > wall):
        return "WALL_PASSED", gap
    return ("AT" if gap == 0 else "COVERED" if gap > 0 else "UNCOVERED"), gap


def wall_move(side: str, now, then) -> str:
    if now is None or then is None:
        return None
    if now == then:
        return "SAME"
    return "TOWARD" if (now > then) == (side == "PUT") else "AWAY"


def board_reading(m: dict, pts: dict, first_day_points: dict) -> dict:
    """Section 4 B and C for one moment. pts: by_point() of every OPEN row of the moment's expiry in the window."""
    T, out = m["ts"], {"gross_pin": "ABSENT"}
    if not pts or T.date() < min(pts).date():
        return dict(out, status="BEFORE")
    now, age = pick(pts, T)
    if now is None:
        return dict(out, status=age)
    spot = now["spot"]
    out.update({"status": "OK", "age_min": age, "spot": spot, "peak": now["peak"], "pw": now["pw"], "cw": now["cw"], "flip": now["flip"],
                "net_v1_sign": None if now["net"] is None else ("POS" if now["net"] > 0 else "NEG"), "conc_top1_v1": now["conc"]})
    if spot:
        out["flip_dist_pct"] = None if now["flip"] is None else (spot - now["flip"]) / spot * 100
        out["peak_dist_pct"] = None if now["peak"] is None else (spot - now["peak"]) / spot * 100
        out["corridor"], out["corridor_width_pct"] = corridor(spot, now["pw"], now["cw"])
        out["wall_cover"], out["wall_gap_pct"] = wall_cover(m["side"], m["short"], spot, now["pw"], now["cw"])
    # the other three views
    side_wall = "pw" if m["side"] == "PUT" else "cw"
    ent, _ = pick(pts, PM.key5(m["entry_ts"]))
    day_first = next((r for t, r in sorted(pts.items()) if t.date() == T.date() and t <= T and r["stored"] <= T + FIVE), None)
    ago, _ = pick(pts, T - timedelta(minutes=30), T + FIVE)
    for name, ref in (("entry", ent), ("session", day_first), ("m30", ago)):
        out[f"view_{name}"] = ref is not None
        if ref is not None:
            out[f"peak_moved_{name}"] = None if None in (now["peak"], ref["peak"]) else now["peak"] != ref["peak"]
            out[f"wall_move_{name}"] = wall_move(m["side"], now[side_wall], ref[side_wall])
            out[f"flip_dist_chg_{name}"] = (None if None in (now["flip"], ref["flip"]) or not spot or not ref["spot"]
                                            else out["flip_dist_pct"] - (ref["spot"] - ref["flip"]) / ref["spot"] * 100)
    # the net peak as the week's centre
    closes = {}
    for t, r in sorted(pts.items()):
        if t.date() < T.date() and r["stored"] <= T + FIVE:
            closes[t.date()] = r["peak"]
    last3 = [closes[d] for d in sorted(closes)[-3:]]
    out["peak_same_3_closes"] = None if len(last3) < 3 or now["peak"] is None else all(x == now["peak"] for x in last3)
    wk = first_day_points
    out["peak_drift_pct"] = None if wk is None or None in (wk["peak"], now["peak"]) or not spot else (now["peak"] - wk["peak"]) / spot * 100
    return out


# ------------------------------------------------------------------ candles
def bars_from(points: list) -> list:
    """One-minute (ts IST, spot) -> five-minute rows (label, o, h, l, c) for run_spot1.sessions_of."""
    out = {}
    for t, s in sorted(points):
        k = t.replace(minute=t.minute - t.minute % 5, second=0, microsecond=0, tzinfo=None)
        b = out.get(k)
        out[k] = [s, s, s, s] if b is None else [b[0], max(b[1], s), min(b[2], s), s]
    return [(k, v[0], v[1], v[2], v[3]) for k, v in sorted(out.items())]


def sessions(rows: list) -> tuple:
    """({day: [bar]}, {day: reason}). A session is 09:15 to 15:15: its 09:15 and 15:10 bars and at least 69 of its 72 bars."""
    by_day = {}
    for t, o, h, l, c in rows:
        if S.FIRST_BAR <= t.time() < DAY_END:
            by_day.setdefault(t.date(), []).append((t, float(o), float(h), float(l), float(c)))
    good, dropped = {}, {}
    for d, bars in sorted(by_day.items()):
        bars.sort()
        times = {b[0].time() for b in bars}
        if S.FIRST_BAR not in times or LAST_BAR not in times:
            dropped[d] = "no 09:15 or no 15:10 bar"
        elif len(times) < MIN_BARS or len(times) != len(bars):
            dropped[d] = f"{len(times)} bars of {DAY_BARS}"
        else:
            good[d] = bars
    return good, dropped


def candle_reading(m: dict, stream: list, span: dict, days: list, lean, walls: tuple, step: float) -> dict:
    """Section 4 F. Only candles whose last bar ends at or before the moment are read."""
    T = m["ts"].replace(tzinfo=None)
    d = T.date()
    if d not in span:
        return {"status": "NO_SESSION"}
    a, b = span[d]
    done = next((i for i in range(a, b) if stream[i][0] + FIVE > T), b)          # bars a..done-1 are complete at T
    if done == a and days.index(d) == 0:
        return {"status": "NO_BARS"}
    put = m["side"] == "PUT"
    spot = stream[done - 1][4] if done > 0 else None
    out = {"status": "OK", "spot": spot, "day_ends": "15:15"}

    def shape(c):
        share = S.body_share(c)
        return S.colour_of(c), (None if share is None else S.band_of(share))

    def first45(day):
        if day not in span or day > d or (day == d and T.time() < F45_END):       # not complete at the moment
            return None
        x, y = span[day]
        return S.candle(stream, x, S.idx_from(stream, x, y, F45_END), "F45", day)
    f = first45(d)
    out["f45_today"] = "NOT_FORMED"
    if f is not None:
        col, band = shape(f)
        out.update({"f45_today": None if col is None else ("SUPPORTS" if (col == "G") == put else "AGAINST"), "f45_today_band": band})
    fe = first45(m["entry_ts"].replace(tzinfo=None).date())
    out["f45_entry_vs_lean"] = None
    if fe is not None and S.colour_of(fe) is not None:
        col = S.colour_of(fe)
        out["f45_entry_vs_lean"] = "NO_LEAN" if lean not in ("UP", "DOWN") else ("AGREE" if (lean == "UP") == (col == "G") else "OPPOSE")
        out["f45_entry_band"] = shape(fe)[1]
    # the last completed 75-minute candle (it may be the previous session's last one)
    last75 = None
    for day in reversed(days[:days.index(d) + 1]):
        x, y = span[day]
        cuts = [S.idx_from(stream, x, y, s) for s in S.SLOTS] + [y]
        for k in range(4, -1, -1):
            if cuts[k + 1] > cuts[k] and (day < d or cuts[k + 1] <= done) and (day < d or datetime.combine(d, SLOT_END[k]) <= T):
                last75 = S.candle(stream, cuts[k], cuts[k + 1], "75m", day, slot=k)
                break
        if last75 is not None:
            break
    i = days.index(d)
    prev_day = S.candle(stream, *span[days[i - 1]], "D", days[i - 1]) if i > 0 else None
    wall = walls[0] if put else walls[1]
    for name, c in (("c75", last75), ("pday", prev_day)):
        if c is None or spot is None:
            out[f"{name}_level"] = None
            continue
        level = c["l"] if put else c["h"]
        col, band = shape(c)
        through = any((stream[j][3] < level) if put else (stream[j][2] > level) for j in range(c["b"], done))
        out.update({f"{name}_level": level, f"{name}_colour": col, f"{name}_band": band, f"{name}_wick": band == "<25" if band else None,
                    f"{name}_dist_pct": ((spot - level) if put else (level - spot)) / spot * 100, f"{name}_through": through,
                    f"{name}_strike": "BEYOND" if ((m["short"] < level) if put else (m["short"] > level)) else "INSIDE",
                    f"{name}_strike_gap_pct": ((level - m["short"]) if put else (m["short"] - level)) / spot * 100,
                    f"{name}_wall": None if wall is None else ("TOGETHER" if abs(wall - level) <= step else "APART")})
    return out


# ------------------------------------------------------------------ build
def build(symbol: str, store: dict, cls: list, read=None) -> dict:
    import replay_situations as RS
    import run_read1_stage0 as RD
    import run_s1 as R1
    import run_x1_put_wall as X1
    read = read or RS.psql_json
    hi = date.fromisoformat(X1.WINDOW_END[symbol])
    RS.refuse_reserved(symbol, hi - timedelta(days=1))
    rates = {(i, e): v for i, e, v in store["rates"]}
    moms = moments_of(symbol, store["positions"], rates)
    for m in moms:
        RS.refuse_reserved(symbol, m["ts"].date())
        assert FROM <= m["ts"].date() < hi, f"a moment outside the window: {m['ts']}"
    s, f = f"symbol = '{symbol}'", lambda v: None if v is None else float(v)
    board = {}
    for a, b in RD.chunks(FROM, hi, 14):
        for r in read("select ts, created_at, expiry_date::text as e, spot, flip_level as flip, pin_leader_strike as peak, conc_top1_share as conc, "
                      f"put_wall_strike as pw, call_wall_strike as cw, net_gex as net from public.gex_cycle_history where {s} "
                      f"and session_gate_state = 'OPEN' and {RD.rng('ts', a, b)}"):
            board.setdefault(r["e"], []).append({"ts": RS.ts(r["ts"]), "stored": RS.ts(r["created_at"]), "spot": f(r["spot"]), "flip": f(r["flip"]),
                                                 "peak": f(r["peak"]), "conc": f(r["conc"]), "pw": f(r["pw"]), "cw": f(r["cw"]), "net": f(r["net"])})
    pts = []
    for a, b in RD.chunks(FROM - timedelta(days=BACK_DAYS), hi, 7):
        pts += [(RS.ts(r["ts"]), float(r["spot"])) for r in read(f"select ts, spot from public.market_spot_snapshots where {s} and {RD.rng('ts', a, b)} and spot is not null")]
    pts = [(t, v) for t, v in pts if t.date() < hi]
    good, dropped = sessions(bars_from(pts))
    stream, span, days = S.stream_of(good)
    series = {}
    for t, v in sorted(pts):
        series.setdefault(PM.key5(t), v)                                        # the first point of each five-minute bucket
    lean = {(c["week"], int(c["sessions_left"])): c["lean"] for c in cls}
    defect = R1.OI_DEFECT.get(symbol, [])
    week_first = {}
    for e, rows in board.items():
        d0 = min((r["ts"].date() for r in rows if r["ts"].date() >= date.fromisoformat(e) - timedelta(days=6)), default=None)
        first = [r for r in rows if r["ts"].date() == d0]
        week_first[e] = min(first, key=lambda r: r["ts"]) if first else None
    rows_out, points = [], {e: by_point(rows) for e, rows in board.items()}
    for m in moms:
        bd = board_reading(m, points.get(m["week"], {}), week_first.get(m["week"]))
        cd = candle_reading(m, stream, span, days, lean.get((m["week"], m["left"])), (bd.get("pw"), bd.get("cw")), STRIKE_STEP[symbol])
        rows_out.append({"moment": {k: m[k] for k in MOMENT_KEYS}, "defect_day": any(a <= m["ts"].date() <= b for a, b in defect), "board": bd, "candle": cd})
    return {"symbol": symbol, "rows": rows_out, "series": series, "sessions": len(days), "dropped": dropped, "spot_points": len(pts),
            "board_rows": sum(len(v) for v in board.values()), "board_from": min((r["ts"].date() for v in board.values() for r in v), default=None), "hi": hi}


def late_put_matched(positions: list, rates: dict, other_series: dict) -> list:
    """Section 4 E: stage 0's calendar-matched comparison on every late put, against the other index's continuous series."""
    out = []
    for p in positions:
        if p["method"] != "DELTA-0.30":
            continue
        L = PM.life(p, rates)
        if L is not None and PM.late_put(L):
            out.append(PM.matched(L, other_series))
    return out


# ------------------------------------------------------------------ report (coverage only)
def mix(vals: list) -> str:
    c = Counter("unavailable" if v is None else str(v) for v in vals)
    return ", ".join(f"{k} {n}" for k, n in sorted(c.items(), key=lambda kv: (-kv[1], kv[0])))


def spread(vals: list) -> str:
    xs = sorted(v for v in vals if v is not None)
    return "none" if not xs else f"n {len(xs)}, median {median(xs):.2f}, range {xs[0]:.2f} to {xs[-1]:.2f}"


def report(res: dict) -> list:
    L, rows = [], res["rows"]
    sym = res["symbol"]
    L.append(f"\n===== {sym} =====")
    L.append(f"observations {len(rows)}; distinct moments {len({(r['moment']['week'], r['moment']['ts']) for r in rows})}; on defect days {sum(r['defect_day'] for r in rows)}")
    L.append(f"Board rows read {res['board_rows']}, first on {res['board_from']}; spot points {res['spot_points']}; sessions with candles {res['sessions']}; sessions dropped {len(res['dropped'])}: {mix(res['dropped'].values())}")
    for kind in KINDS:
        g = [r for r in rows if r["moment"]["kind"] == kind]
        if not g:
            continue
        ok = [r["board"] for r in g if r["board"]["status"] == "OK"]
        L.append(f"\n--- {sym} | {kind} | {len(g)} observations ---")
        L.append(f"Board status: {mix(r['board']['status'] for r in g)}" + (f" | thin (under half covered)" if len(ok) * 2 < len(g) else ""))
        if ok:
            L.append(f"  age in minutes: {mix(b['age_min'] for b in ok)}")
            L.append(f"  views formed: since entry {sum(b['view_entry'] for b in ok)}, since session start {sum(b['view_session'] for b in ok)}, 30 minutes {sum(b['view_m30'] for b in ok)}")
            L.append(f"  net gamma sign (earlier stored figure): {mix(b['net_v1_sign'] for b in ok)}")
            L.append(f"  flip distance % of spot: {spread(b.get('flip_dist_pct') for b in ok)}")
            L.append(f"  net peak distance % of spot: {spread(b.get('peak_dist_pct') for b in ok)}")
            L.append(f"  net peak same at last three closes: {mix(b['peak_same_3_closes'] for b in ok)}; drift since the week's first run %: {spread(b['peak_drift_pct'] for b in ok)}")
            L.append(f"  net peak moved: since entry {mix(b.get('peak_moved_entry') for b in ok)} | 30 minutes {mix(b.get('peak_moved_m30') for b in ok)}")
            L.append(f"  top-strike share (earlier stored figure): {spread(b['conc_top1_v1'] for b in ok)}")
            L.append(f"  corridor: {mix(b.get('corridor') for b in ok)}; width % of spot: {spread(b.get('corridor_width_pct') for b in ok)}")
            L.append(f"  wall cover of the sold strike: {mix(b.get('wall_cover') for b in ok)}; gap % of spot: {spread(b.get('wall_gap_pct') for b in ok)}")
            L.append(f"  that wall since entry: {mix(b.get('wall_move_entry') for b in ok)} | since session start: {mix(b.get('wall_move_session') for b in ok)}")
        L.append("  gross pin: ABSENT at every observation (not replaced)")
        cs = [r["candle"] for r in g]
        okc = [c for c in cs if c["status"] == "OK"]
        L.append(f"Candle status: {mix(c['status'] for c in cs)}")
        if okc:
            L.append(f"  first 45 minutes today: {mix(c['f45_today'] for c in okc)}; body: {mix(c.get('f45_today_band') for c in okc if c['f45_today'] != 'NOT_FORMED')}")
            L.append(f"  first 45 minutes of the entry day against the lean: {mix(c['f45_entry_vs_lean'] for c in okc)}")
            for name, title in (("c75", "last 75-minute candle"), ("pday", "previous day's candle")):
                have = [c for c in okc if c.get(f"{name}_level") is not None]
                L.append(f"  {title}: formed {len(have)}; body {mix(c[f'{name}_band'] for c in have)}")
                L.append(f"    level traded through since: {mix(c[f'{name}_through'] for c in have)}; sold strike: {mix(c[f'{name}_strike'] for c in have)}; "
                         f"with a wall: {mix(c[f'{name}_wall'] for c in have)}")
                L.append(f"    level distance % of spot: {spread(c[f'{name}_dist_pct'] for c in have)}; strike gap % of spot: {spread(c[f'{name}_strike_gap_pct'] for c in have)}")
    return L


def evidence(res: dict) -> str:
    def j(x):
        if isinstance(x, (datetime, date)):
            return x.isoformat()
        raise TypeError(type(x))
    return json.dumps({"version": VERSION, "symbol": res["symbol"], "rows": res["rows"]}, default=j, indent=1, sort_keys=True)


def checks(res: dict, expect_obs: int) -> list:
    rows = res["rows"]
    return [("every stage 0 observation has a row", len(rows) == expect_obs and expect_obs > 0),
            ("no outcome field is kept", all(set(r["moment"]) == set(MOMENT_KEYS) for r in rows)),
            ("no moment on or after the window end", all(r["moment"]["ts"].date() < res["hi"] for r in rows)),
            ("no Board row younger than the moment or stored after it", all(
                r["board"]["status"] != "OK" or 0 <= r["board"]["age_min"] <= 5 * STEPS_BACK for r in rows)),
            ("candles were formed for at least nine sessions in ten", res["sessions"] >= 9 * len(res["dropped"])),
            ("gross pin absent everywhere", all(r["board"]["gross_pin"] == "ABSENT" for r in rows))]


def main() -> int:
    import run_entry_join as J
    text = os.path.join(ENGINE, "docs", "research", "s110", "meridian_trade_PM1_stage1_v0.5_FOR_FREEZE_2026-12-20.md")
    got = hashlib.sha256(open(text, "rb").read()).hexdigest()
    print(f"{VERSION}; definition sha256 {'matches' if got == DEFINITION_SHA256 else 'DOES NOT MATCH'}; part 1 of 2; coverage only, no outcome joined")
    if got != DEFINITION_SHA256:
        return 1
    ok, results, stores = True, {}, {}
    for sym in ("NIFTY", "SENSEX"):
        cls, _, _ = J.load(sym)
        with open(os.path.join(ENGINE, "runtime", "s1", f"S1-paths-{sym}.json"), encoding="utf-8") as fh:
            stores[sym] = json.load(fh)
        res = results[sym] = build(sym, stores[sym], cls)
        print("\n".join(report(res)))
        rates = {(i, e): v for i, e, v in stores[sym]["rates"]}
        for name, good in checks(res, len(moments_of(sym, stores[sym]["positions"], rates))):
            ok &= good
            print(f"check: {name}: {'YES' if good else 'NO'}")
        body = evidence(res)
        with open(os.path.join(ENGINE, "runtime", "s1", f"PM1-S1A-{sym}.json"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(body)
        print(f"written runtime/s1/PM1-S1A-{sym}.json sha256 {hashlib.sha256(body.encode('utf-8')).hexdigest()}")
    print("\n===== Section 4 E: calendar-matched, every late put against the other index's continuous series =====")
    for sym, other in (("SENSEX", "NIFTY"), ("NIFTY", "SENSEX")):
        rates = {(i, e): v for i, e, v in stores[sym]["rates"]}
        rows = late_put_matched(stores[sym]["positions"], rates, results[other]["series"])
        c = [r for r in rows if r["comparable"]]
        print(f"{sym}'s late-put intervals: {len(rows)}; comparable {len(c)} | {sym} fell more than {other} on {sum(1 for r in c if r['own'] > r['other'])}, "
              f"less on {sum(1 for r in c if r['own'] < r['other'])}, the same on {sum(1 for r in c if r['own'] == r['other'])} | "
              f"median fall: {sym} {median([r['own'] for r in c]) if c else 0:.2f}%, {other} {median([r['other'] for r in c]) if c else 0:.2f}%")
    print(f"\nchecks: {'ALL YES' if ok else 'NOT ALL YES'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
