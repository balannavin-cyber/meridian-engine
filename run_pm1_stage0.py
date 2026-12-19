#!/usr/bin/env python3
"""PM-1 stage 0: the observation points of every baseline position and what followed them. File only. EXPLORATORY.

The frozen definition is docs/research/s110/meridian_trade_PM1_stage0_v0.2_FOR_FREEZE_2026-12-19.md (frozen by the
operator 2026-12-19 16:24 IST). This file builds what that text defines and nothing else. It reads the stored baseline
paths and the registered ENTRY-1 classification. It reads no database and no Board reading, tests no exit rule, and
leaves the 2 x stop exactly as it is.

  value      the booked result if the position were closed at that checkpoint (executable quotes, a tick a leg, charges)
  IHV        incremental holding value: the final booked result less the value at the observation

  python3 run_pm1_stage0.py
"""
from __future__ import annotations

import json
import os
import sys
from datetime import date, datetime, time
from decimal import Decimal
from statistics import median

ENGINE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ENGINE)
import run_s1 as R  # noqa: E402
import run_s2a as S2  # noqa: E402
from merdian_compute.situations import carry as K  # noqa: E402
from merdian_compute.situations import harvest as H  # noqa: E402
from merdian_compute.situations import stops as ST  # noqa: E402

VERSION = "PM1-STAGE0-v1 (definition v0.2)"
DEFINITION_SHA256 = "275899fc8fb8ddaf87dd0769ca408a0ceddaf4cdbfa3482143610684d95a840d"
LEVELS = (("P25", Decimal("0.25")), ("P50", Decimal("0.50")), ("P75", Decimal("0.75")))
BAND = Decimal("0.25")                       # 25 points of credit: GB, and the classes of section 5
EOS_AT, EOS_FRESH = time(15, 15), time(15, 0)
KINDS = ("P25", "P50", "P75", "GB", "Z", "XD", "EOS")
CLASSES = ("BETTER_NO_DIP", "BETTER_AFTER_DIP", "LITTLE_WORSE", "MUCH_WORSE")
FINALS = ("WON", "STOPPED", "LOST_NO_STOP")
RECORDED = {"NIFTY": {"PUT": 1854, "CALL": 25781}, "SENSEX": {"PUT": -46670, "CALL": -1823}}        # addendum 33
ZERO = Decimal(0)


# ------------------------------------------------------------------ one position's life
def life(p: dict, rates: dict):
    """The position from the checkpoint after entry to its exit: per checkpoint, time, value and cost to close."""
    legs = R.legs_of(p)
    cyc = ST.cycles_from(legs, p["path"])
    entry = datetime.fromisoformat(p["entry_ts"])
    xd = date.fromisoformat(p["expiry_day"])

    def at(d, hm):
        return datetime(d.year, d.month, d.day, hm[0], hm[1], tzinfo=entry.tzinfo)
    res = ST.staged_stop(legs, cyc, entry, at(entry.date(), R.ENTRY_UNTIL), at(xd, S2.EXITS["S2a"]), at(xd, R.LAST_EXIT), ST.constant("2"), R.SLIP)
    if res["status"] != "CLOSED":
        return None
    lot, ex = int(p["lot"]), p["exchange"]
    rows = [(c["cycle_ts"], H.leg_quotes(legs, c["run"]), p["path"][i][6]) for i, c in enumerate(cyc)]
    i_in = next(i for i, r in enumerate(rows) if r[0] == res["entry_ts"])
    i_out = next(i for i, r in enumerate(rows) if r[0] == res["exit_ts"])
    ts, vals, costs = [], [], []
    for t, q, s in rows[i_in + 1:i_out + 1]:
        ts.append(t)
        vals.append(None if q is None else K.campaign_rupees(legs, res["entry_quotes"], q, lot, rates, ex, R.SLIP))
        costs.append(None if q is None else H.close_cost(q) * lot)
    return {"week": p["week"], "left": int(p["cohort"]), "side": p["side"], "ts": ts, "vals": vals, "costs": costs,
            "credit_r": res["credit_quoted"] * lot, "rupees": vals[-1], "stopped": res["exit_reason"] == "RISK_EXIT",
            "entry_ts": res["entry_ts"], "xd": xd, "days": sorted({c["cycle_ts"].date() for c in cyc}), "spots": [(r[0], r[2]) for r in rows[i_in:i_out + 1] if r[2] is not None]}


def final_of(L: dict) -> str:
    return "STOPPED" if L["stopped"] else "WON" if L["rupees"] > 0 else "LOST_NO_STOP"


def measure(L: dict, kind: str, i: int, j) -> dict:
    """One observation at checkpoint index i, valued at checkpoint j (j == i except for EOS; None: no fresh quote)."""
    n = len(L["vals"])
    o = {"kind": kind, "week": L["week"], "left": L["left"], "side": L["side"], "final": final_of(L), "ts": L["ts"][i],
         "min_from_entry": (i + 1) * 5, "life_share": (i + 1) / n, "min_left": (n - 1 - i) * 5,
         "chances": sum(1 for k in range(i + 1, n - 1) if L["vals"][k] is not None),
         "night_ahead": L["ts"][-1].date() > L["ts"][i].date(), "fresh": j is not None, "credit_r": L["credit_r"]}
    o["no_chance"] = o["chances"] == 0 and L["stopped"] and i < n - 1
    later_days = [k for k in range(i + 1, n - 1) if L["vals"][k] is not None and L["ts"][k].date() > L["ts"][i].date()]
    o["next_open_stop"] = L["stopped"] and o["night_ahead"] and not later_days
    o["sessions_ahead"] = sum(1 for d in L["days"] if L["ts"][i].date() < d <= L["xd"])      # from the calendar, not from how long it lived
    if j is None:
        o.update({"value": None, "ihv": None, "cls": None})
        return o
    v = L["vals"][j]
    later = [x for x in L["vals"][i + 1:] if x is not None]
    band = BAND * L["credit_r"]
    ihv = L["rupees"] - v
    det = (min(later) - v) if later else ZERO
    o.update({"value": v, "share": float(v / L["credit_r"]), "ihv": ihv, "improve": (max(later) - v) if later else ZERO, "deteriorate": det,
              "premium_left": L["costs"][j], "room": 2 * L["credit_r"] - L["costs"][j],
              "cls": ("BETTER_AFTER_DIP" if det <= -band else "BETTER_NO_DIP") if ihv >= 0 else ("MUCH_WORSE" if ihv <= -band else "LITTLE_WORSE")})
    return o


def observations(L: dict) -> dict:
    """{"obs": [...], "stopped_at_xd_open": bool}. Every point uses only checkpoints up to and including its own."""
    vals, ts, C = L["vals"], L["ts"], L["credit_r"]
    n = len(vals)
    last = n - 1 if not L["stopped"] else n - 2          # the checkpoint at which the stop fires is the stop, not a point
    out, peak, done, p25_at = [], None, set(), None
    for i in range(0, last + 1):
        v = vals[i]
        if v is None:
            continue
        peak = v if peak is None else max(peak, v)
        for name, lvl in LEVELS:
            if name not in done and v >= lvl * C:
                done.add(name)
                out.append(measure(L, name, i, i))
                if name == "P25":
                    p25_at = i
        if "GB" not in done and peak >= BAND * C and v <= peak - BAND * C:
            done.add("GB")
            out.append(measure(L, "GB", i, i))
        if "Z" not in done and p25_at is not None and i > p25_at and v <= 0:
            done.add("Z")
            out.append(measure(L, "Z", i, i))
    exit_ts = ts[-1]
    for d in sorted({t.date() for t in ts} | {L["entry_ts"].date()}):
        if d == L["xd"]:
            continue
        cut = datetime(d.year, d.month, d.day, EOS_AT.hour, EOS_AT.minute, tzinfo=exit_ts.tzinfo)
        if not (L["entry_ts"] < cut < exit_ts):                           # open at 15:15: entered before, not exited at or before
            continue
        idx = [k for k in range(n) if ts[k].date() == d and ts[k] <= cut]
        if not idx:
            continue
        fresh = [k for k in idx if vals[k] is not None and ts[k].time() >= EOS_FRESH]
        out.append(measure(L, "EOS", idx[-1], fresh[-1] if fresh else None))
    stopped_at_open = False
    if exit_ts.date() == L["xd"] and L["entry_ts"].date() < L["xd"]:
        first = next((k for k in range(n) if ts[k].date() == L["xd"] and vals[k] is not None), None)
        if first is not None:
            if L["stopped"] and first == n - 1:
                stopped_at_open = True
            else:
                out.append(measure(L, "XD", first, first))
    return {"obs": out, "stopped_at_xd_open": stopped_at_open}


# ------------------------------------------------------------------ the calendar-matched comparison
def key5(t: datetime) -> datetime:
    return t.replace(minute=t.minute - t.minute % 5, second=0, microsecond=0)


def series_of(lives: list) -> dict:
    out = {}
    for L in lives:
        for t, s in L["spots"]:
            out[key5(t)] = float(s)
    return out


def fall_pct(levels: list):
    """Largest fall from the first level, in per cent (zero if it never fell)."""
    return max(0.0, (levels[0] - min(levels)) / levels[0] * 100) if levels else None


def matched(L: dict, other: dict, need: float = 0.9) -> dict:
    keys = [key5(t) for t, s in L["spots"]]
    own = fall_pct([float(s) for t, s in L["spots"]])
    seen = [other[k] for k in keys if k in other]
    ok = bool(keys) and len(seen) / len(keys) >= need
    return {"own": own, "other": fall_pct(seen) if ok else None, "comparable": ok}


# ------------------------------------------------------------------ printing
def n0(v, w=9):
    return f"{'-':>{w}}" if v is None else f"{float(v) + 0.0:>{w},.0f}"


def med(xs):
    xs = [float(x) for x in xs if x is not None]
    return median(xs) if xs else None


def pct(xs):
    m = med(xs)
    return None if m is None else m * 100


def ssum(xs):
    return sum((x for x in xs if x is not None), ZERO)


def block(name: str, g: list) -> None:
    """Two lines for one group of observations. Each position appears once in g."""
    v = [o for o in g if o["fresh"]]
    if not g:
        return
    f = {k: sum(1 for o in g if o["final"] == k) for k in FINALS}
    c = {k: sum(1 for o in v if o["cls"] == k) for k in CLASSES}
    print(f"   {name:<22} n {len(g):>3} | from entry {n0(med(o['min_from_entry'] for o in g), 5)} min, {n0(pct(o['life_share'] for o in g), 3)}% of life"
          f" | value {n0(pct(o['share'] for o in v), 4)}% | still to earn {n0(med(o['premium_left'] for o in v), 6)} room to stop {n0(med(o['room'] for o in v), 6)}"
          f" | won {f['WON']:>3} stopped {f['STOPPED']:>3} lost {f['LOST_NO_STOP']:>2}")
    print(f"   {'':<22}        | better {c['BETTER_NO_DIP']:>3}, better after a dip {c['BETTER_AFTER_DIP']:>3}, a little worse {c['LITTLE_WORSE']:>3}, much worse {c['MUCH_WORSE']:>3}"
          f" | IHV sum {n0(ssum(o['ihv'] for o in v))} mean {n0(float(ssum(o['ihv'] for o in v)) / len(v) if v else None, 7)} median {n0(med(o['ihv'] for o in v), 7)}"
          f" (those that won {n0(ssum(o['ihv'] for o in v if o['final'] == 'WON')).strip()}, the rest {n0(ssum(o['ihv'] for o in v if o['final'] != 'WON')).strip()})")
    print(f"   {'':<22}        | later best {n0(med(o['improve'] for o in v), 7)} later worst {n0(med(o['deteriorate'] for o in v), 7)} | time left {n0(med(o['min_left'] for o in g), 5)} min,"
          f" chances left {n0(med(o['chances'] for o in g), 4)} | no chance to act {sum(1 for o in g if o['no_chance']):>3} | no fresh quote {len(g) - len(v)}")


def report_index(sym: str, d: dict) -> None:
    lives, obs = d["lives"], d["obs"]
    print(f"\n================ {sym}: {len(lives)} positions with a result; without: {d['no_result']}")
    print("0. Reconciliation (positions)")
    print("   final outcome        n | " + " ".join(f"{k:>5}" for k in KINDS) + " | no point at all | stopped at expiry day's first quote")
    tot = 0
    for fin in FINALS:
        g = [L for L in lives if final_of(L) == fin]
        tot += len(g)
        have = lambda L, k: any(o["kind"] == k for o in d["by"][id(L)]["obs"])
        print(f"   {fin:<18} {len(g):>3} | " + " ".join(f"{sum(1 for L in g if have(L, k)):>5}" for k in KINDS)
              + f" | {sum(1 for L in g if not d['by'][id(L)]['obs']):>15} | {sum(1 for L in g if d['by'][id(L)]['stopped_at_xd_open']):>5}")
    print(f"   total {tot}; winners with P25 and P50: {sum(1 for L in lives if final_of(L) == 'WON' and {'P25', 'P50'} <= {o['kind'] for o in d['by'][id(L)]['obs']})}"
          f" of {sum(1 for L in lives if final_of(L) == 'WON')}; winners reaching P50 before any GB: "
          f"{sum(1 for L in lives if final_of(L) == 'WON' and p50_before_gb(d['by'][id(L)]['obs']))}")
    taken = d["taken"]
    for kind in ("P25", "P50", "P75", "GB", "Z", "XD"):
        g = [o for o in obs if o["kind"] == kind]
        print(f"\n{kind}")
        block("all", g)
        block("puts", [o for o in g if o["side"] == "PUT"])
        block("calls", [o for o in g if o["side"] == "CALL"])
        for left in (4, 3, 2, 1):
            block(f"{left} sessions at entry", [o for o in g if o["left"] == left])
        block("the read's positions", [o for o in g if (o["week"], o["left"], o["side"]) in taken])
        block("late puts (OBS-S1 cell)", [o for o in g if o["side"] == "PUT" and o["left"] in (1, 2)])
    print("\nEOS (15:15 on each session held, other than expiry day). One table per number of sessions still ahead, so a position appears once in each.")
    eos = [o for o in obs if o["kind"] == "EOS"]
    for ahead in sorted({o["sessions_ahead"] for o in eos}, reverse=True):
        g = [o for o in eos if o["sessions_ahead"] == ahead]
        print(f"  {ahead} session(s) ahead{' (the night before expiry day)' if ahead == 1 else ''}: followed by a stop at the next session's first quote: {sum(1 for o in g if o['next_open_stop'])}")
        block("all", g)
        block("in profit at the close", [o for o in g if o["fresh"] and o["value"] > 0])
        block("in loss at the close", [o for o in g if o["fresh"] and o["value"] <= 0])
        block("late puts, in profit", [o for o in g if o["fresh"] and o["value"] > 0 and o["side"] == "PUT" and o["left"] in (1, 2)])
        block("late puts, in loss", [o for o in g if o["fresh"] and o["value"] <= 0 and o["side"] == "PUT" and o["left"] in (1, 2)])
        block("the read's positions", [o for o in g if (o["week"], o["left"], o["side"]) in taken])


def p50_before_gb(obs: list) -> bool:
    t = {o["kind"]: o["ts"] for o in obs}
    return "P50" in t and ("GB" not in t or t["P50"] <= t["GB"])


def late_put(L: dict) -> bool:
    return L["side"] == "PUT" and L["left"] in (1, 2)


def report_s1(data: dict) -> None:
    print("\n================ OBS-S1 (retrospective): put spreads entered with two or one sessions left")
    for sym, d in data.items():
        lp = [L for L in d["lives"] if late_put(L)]
        st = [L for L in d["lives"] if L["stopped"]]
        for k in ("P25", "P50"):
            had = [L for L in st if any(o["kind"] == k for o in d["by"][id(L)]["obs"])]
            print(f"   {sym}: stopped positions that had reached {k}: {len(had)}; of them late puts: {sum(1 for L in had if late_put(L))}")
        tot = ssum(L["rupees"] for L in lp)
        wk = sorted({L["week"] for L in lp})
        print(f"   {sym}: late puts {len(lp)}, booked {n0(tot).strip()}; with one expiry week left out: " + ", ".join(
            f"{w} {n0(tot - ssum(L['rupees'] for L in lp if L['week'] == w)).strip()}" for w in wk))
    print("   Calendar-matched: each late put's own index against the other index over the same clock interval (largest fall, % of the level at entry)")
    for sym, other in (("SENSEX", "NIFTY"), ("NIFTY", "SENSEX")):
        rows = [matched(L, data[other]["series"]) for L in data[sym]["lives"] if late_put(L)]
        ok = [r for r in rows if r["comparable"]]
        print(f"   {sym}'s late-put intervals: {len(rows)}; comparable {len(ok)}, not comparable {len(rows) - len(ok)} | {sym} fell more than {other} on {sum(1 for r in ok if r['own'] > r['other'])},"
              f" less on {sum(1 for r in ok if r['own'] < r['other'])} | median fall: {sym} {med(r['own'] for r in ok) or 0:.2f}%, {other} {med(r['other'] for r in ok) or 0:.2f}%"
              f" | mean fall: {sym} {(sum(r['own'] for r in ok) / len(ok)) if ok else 0:.2f}%, {other} {(sum(r['other'] for r in ok) / len(ok)) if ok else 0:.2f}%")


def build(sym: str, positions: list, rates: dict, cls: list, check=None) -> dict:
    lives, none, bad = [], 0, 0
    for p in positions:
        if p["method"] != "DELTA-0.30":
            continue
        L = life(p, rates)
        if L is None:
            none += 1
            continue
        if check is not None and check(p, rates) != L["rupees"]:
            bad += 1
        lives.append(L)
    by = {id(L): observations(L) for L in lives}
    obs = [o for L in lives for o in by[id(L)]["obs"]]
    taken = {(c["week"], int(c["sessions_left"]), c["decision"]) for c in cls if c["decision"] != "FLAT"}
    return {"lives": lives, "by": by, "obs": obs, "no_result": none, "mismatch": bad, "taken": taken, "series": series_of(lives)}


def checks(data: dict) -> bool:
    ok = True
    for sym, d in data.items():
        sides = all(int(round(ssum(L["rupees"] for L in d["lives"] if L["side"] == s))) == want for s, want in RECORDED.get(sym, {}).items())
        ident = all(o["value"] + o["ihv"] == next(L for L in d["lives"] if (L["week"], L["left"], L["side"]) == (o["week"], o["left"], o["side"]))["rupees"]
                    for o in d["obs"] if o["fresh"])
        count = len(d["lives"]) == 92 and d["no_result"] == 0
        print(f"   {sym}: totals by side equal the record: {'YES' if sides else 'NO'}; each final result equals the stop arm's own: {'YES' if d['mismatch'] == 0 else 'NO'};"
              f" value + IHV = final at every observation: {'YES' if ident else 'NO'}; 92 positions: {'YES' if count else 'NO'}")
        ok &= sides and ident and count and d["mismatch"] == 0
    return ok


def main() -> int:
    import run_entry_join as J
    print(f"{VERSION}. EXPLORATORY: used weeks. Definition sha256 {DEFINITION_SHA256}. One lot. No Board reading; no exit rule; the 2 x stop unchanged.")
    data = {}
    for sym in ("NIFTY", "SENSEX"):
        cls, _, _ = J.load(sym)
        with open(os.path.join(R.OUT_DIR, f"S1-paths-{sym}.json"), encoding="utf-8") as fh:
            store = json.load(fh)
        rates = {(i, e): v for i, e, v in store["rates"]}
        data[sym] = build(sym, store["positions"], rates, cls, check=lambda p, r: S2.arms_of(p, r)["S2a"]["rupees"])
    for sym in data:
        report_index(sym, data[sym])
    report_s1(data)
    print("\n================ CHECKS")
    ok = checks(data)
    print(f"   {'all checks pass' if ok else 'A CHECK FAILED: the tables above are not to be used'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
