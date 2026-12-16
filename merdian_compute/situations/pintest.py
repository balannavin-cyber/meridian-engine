"""PIN-1: does a firm pin mark a contained expiry? Pure functions; no I/O, no clock, no network.

S110_PIN1. Frozen text: docs/research/s110/meridian_trade_PIN1_firm_pin_containment_v1.1_FOR_FREEZE_2026-12-16.md
(frozen by the operator, Wed 16 Dec 2026 12:09 IST). Where this file and that text differ, the text governs.

Input: the rows of the pin study's run file (one run every 15 minutes, 09:30 to 15:15 IST, front expiry).
States are formed only from runs at or before the observation (rule 0a; asserted in tests/test_pin1.py).

Readings made while building, none of them a new parameter:
  R1  A session's "previous session" is the one before it in the file for that index.
  R2  When the first run of the observation sequence is absent or invalid, the price-only benchmark is UNKNOWN for
      that expiry. It stays in the FIRM / NOT FIRM groups and is left out of the four benchmark cells, counted.
  R3  The rank-sum p-value is the normal approximation with a tie correction and a continuity correction.
"""
from __future__ import annotations

import math
from datetime import date, timedelta
from statistics import median
from typing import Optional

SLOTS = [f"{h:02d}:{m:02d}" for h in range(9, 16) for m in (0, 15, 30, 45) if (9, 30) <= (h, m) <= (15, 15)]
END = "15:15"
OBS = {"P": (0, "10:00"), "S1": (1, "10:00"), "S2": (1, "15:15")}   # sessions before expiry day, IST time
SEQ = 8                 # scheduled runs in the observation sequence
LEAD_MIN = 0.05         # the pin study's near-tie line
GROUP_MIN = 10          # expiries a group, at the primary observation
CELL_MIN = 5            # expiries in each of the four benchmark cells
ALPHA = 0.05
NEAR = 0.5              # starting distance from the pin, in expected moves
YEAR_MIN = 525600       # minutes in a 365-day year, the pin study's own basis
STEP = {"NIFTY": 50.0, "SENSEX": 100.0}
OUTCOME_KEYS = ("D", "max_abs", "max_up", "max_down", "end_points", "max_abs_points", "max_up_points",
                "max_down_points", "pin_steps", "atm_steps", "toward_pin")


def _f(v) -> Optional[float]:
    try:
        x = float(v)
    except (TypeError, ValueError):
        return None
    return x if math.isfinite(x) else None


def _i(v) -> Optional[int]:
    x = _f(v)
    return None if x is None else int(x)


def parse(row: dict) -> dict:
    return {"symbol": row["symbol"], "day": date.fromisoformat(row["day"]), "t": row["tname"],
            "valid": str(row.get("valid", "")).strip() == "1", "S": _f(row.get("S")), "sigma": _f(row.get("sigma_atm")),
            "T": _f(row.get("T_minutes")), "dte_cal": _i(row.get("dte_cal")), "dte_sess": _i(row.get("dte_sess")),
            "ATM": _f(row.get("ATM")), "pin": _f(row.get("T_g")), "lead": _f(row.get("T_g_lead"))}


def index(rows) -> dict:
    """rows -> {symbol: {"days": [sorted sessions], "runs": {(day, time): run}}}. Symbols are kept apart."""
    out: dict = {}
    for row in rows:
        r = parse(row)
        s = out.setdefault(r["symbol"], {"days": set(), "runs": {}})
        s["days"].add(r["day"])
        s["runs"][(r["day"], r["t"])] = r
    for s in out.values():
        s["days"] = sorted(s["days"])
    return out


def ok(run: Optional[dict]) -> bool:
    return bool(run) and run["valid"] and run["S"] is not None and run["S"] > 0


def expiry_of(run: dict) -> Optional[date]:
    if run is None or run["dte_cal"] is None:
        return None
    return run["day"] + timedelta(days=run["dte_cal"])


def step(i: int, s: int, k: int) -> Optional[tuple]:
    """(session index, slot index) moved k scheduled slots; None before the first session of the file."""
    n = i * len(SLOTS) + s + k
    if n < 0:
        return None
    return divmod(n, len(SLOTS))


def run_at(sym: dict, pos: Optional[tuple]) -> Optional[dict]:
    if pos is None or pos[0] >= len(sym["days"]):
        return None
    return sym["runs"].get((sym["days"][pos[0]], SLOTS[pos[1]]))


def expiry_days(sym: dict) -> list:
    return sorted({r["day"] for r in sym["runs"].values() if r["valid"] and r["dte_sess"] == 0})


def expected_move(run: dict) -> Optional[float]:
    if not ok(run) or not run["sigma"] or run["sigma"] <= 0 or not run["T"] or run["T"] <= 0:
        return None
    return run["S"] * run["sigma"] * math.sqrt(run["T"] / YEAR_MIN)


def observe(sym: dict, symbol: str, expiry: date, oid: str) -> dict:
    """One expiry at one observation: its state, from runs at or before the observation only. No outcome is read."""
    back, t = OBS[oid]
    o = {"symbol": symbol, "expiry": expiry.isoformat(), "obs": oid, "excluded": None}
    i_exp = sym["days"].index(expiry)
    i_obs = i_exp - back
    if i_obs < 0:
        return dict(o, excluded="no earlier session in the file")
    slot = SLOTS.index(t)
    run = run_at(sym, (i_obs, slot))
    if not ok(run):
        return dict(o, excluded="no valid run at the observation")
    if expiry_of(run) != expiry:
        return dict(o, excluded="the observation's front expiry is a different expiry")
    E = expected_move(run)
    if E is None or run["pin"] is None or run["ATM"] is None:
        return dict(o, excluded="no expected move, pin or at-the-money strike at the observation")
    if not ok(sym["runs"].get((expiry, END))):
        return dict(o, excluded="no valid 15:15 run on expiry day")
    keys = [step(i_obs, slot, -k) for k in range(SEQ - 1, -1, -1)]
    held = True
    for pos in keys:
        r = run_at(sym, pos)
        if not ok(r) or expiry_of(r) != expiry:
            held = False  # a gap or another expiry breaks the sequence; it is never skipped over
            continue
        if r["pin"] != run["pin"]:
            held = False
    clear = run["lead"] is not None and run["lead"] >= LEAD_MIN
    first = run_at(sym, keys[0])
    fig = abs(run["S"] - first["S"]) / E if ok(first) else None
    days = {sym["days"][p[0]] for p in keys if p is not None}
    o.update(day=run["day"].isoformat(), i_obs=i_obs, slot=slot, S=run["S"], ATM=run["ATM"], pin=run["pin"],
             lead=run["lead"], sigma=run["sigma"], E=E, held=held, clear=clear, firm=bool(held and clear),
             quiet_fig=fig, quiet=None, crosses=len(days) > 1 or None in keys,
             sessions=sorted(d.isoformat() for d in days))
    return o


def observations(data: dict) -> list:
    out = []
    for symbol in sorted(data):
        for expiry in expiry_days(data[symbol]):
            for oid in OBS:
                out.append(observe(data[symbol], symbol, expiry, oid))
    return out


def quiet_cut(all_obs: list, symbol: str, oid: str) -> Optional[float]:
    figs = [o["quiet_fig"] for o in all_obs
            if o["symbol"] == symbol and o["obs"] == oid and not o["excluded"] and o["quiet_fig"] is not None]
    return median(figs) if figs else None


def finish(all_obs: list) -> dict:
    """Sets QUIET on every observation from its own index's median at its own observation time. Returns the cuts."""
    cuts = {}
    for symbol in sorted({o["symbol"] for o in all_obs}):
        for oid in OBS:
            cut = quiet_cut(all_obs, symbol, oid)
            cuts[f"{symbol}:{oid}"] = cut
            for o in all_obs:
                if o["symbol"] == symbol and o["obs"] == oid and not o["excluded"]:
                    o["quiet"] = None if (cut is None or o["quiet_fig"] is None) else o["quiet_fig"] <= cut
    return cuts


def group(all_obs: list, symbol: str, oid: str) -> list:
    return [o for o in all_obs if o["symbol"] == symbol and o["obs"] == oid and not o["excluded"]]


def counts(all_obs: list, symbol: str, oid: str) -> dict:
    mine = [o for o in all_obs if o["symbol"] == symbol and o["obs"] == oid]
    g = group(all_obs, symbol, oid)
    reasons: dict = {}
    for o in mine:
        if o["excluded"]:
            reasons[o["excluded"]] = reasons.get(o["excluded"], 0) + 1

    def cell(firm, quiet):
        return sum(1 for o in g if o["firm"] is firm and o["quiet"] is quiet)
    return {"expiries": len(mine), "valid": len(g), "excluded": reasons,
            "held": sum(1 for o in g if o["held"]), "clear_lead": sum(1 for o in g if o["clear"]),
            "firm": sum(1 for o in g if o["firm"]), "not_firm": sum(1 for o in g if not o["firm"]),
            "quiet": sum(1 for o in g if o["quiet"] is True), "not_quiet": sum(1 for o in g if o["quiet"] is False),
            "quiet_unknown": sum(1 for o in g if o["quiet"] is None),
            "firm_quiet": cell(True, True), "firm_not_quiet": cell(True, False),
            "not_firm_quiet": cell(False, True), "not_firm_not_quiet": cell(False, False),
            "crosses_a_session": sum(1 for o in g if o["crosses"])}


def large_enough(c: dict) -> bool:
    return c["firm"] >= GROUP_MIN and c["not_firm"] >= GROUP_MIN


def outcome(sym: dict, o: dict) -> dict:
    """What the index did after the observation. Called in stage 1 only."""
    expiry = date.fromisoformat(o["expiry"])
    end = sym["runs"].get((expiry, END))
    E, S0, pin = o["E"], o["S"], o["pin"]
    i_exp = sym["days"].index(expiry)
    last = (i_exp, SLOTS.index(END))
    path, pos = [], step(o["i_obs"], o["slot"], 1)
    while pos is not None and pos <= last:
        r = run_at(sym, pos)
        if ok(r):
            path.append(r["S"] - S0)
        pos = step(pos[0], pos[1], 1)
    up = max([p for p in path if p > 0], default=0.0)
    down = max([-p for p in path if p < 0], default=0.0)
    big = max(up, down)
    st = STEP.get(o["symbol"], 1.0)
    out = {"D": abs(end["S"] - S0) / E, "max_abs": big / E, "max_up": up / E, "max_down": down / E,
           "end_points": end["S"] - S0, "max_abs_points": big, "max_up_points": up, "max_down_points": down,
           "pin_steps": abs(end["S"] - pin) / st, "atm_steps": abs(end["S"] - o["ATM"]) / st,
           "toward_pin": (abs(S0 - pin) - abs(end["S"] - pin)) / E,
           "start_dist": abs(S0 - pin) / E, "near_pin": abs(S0 - pin) / E <= NEAR,
           "seq_move": o["quiet_fig"], "gap": None, "morning": None}
    obs_day = sym["days"][o["i_obs"]]
    first_today = sym["runs"].get((obs_day, SLOTS[0]))
    if SLOTS[o["slot"]] == "10:00" and ok(first_today):       # the 09:30 to 10:00 move, for a 10:00 observation
        out["morning"] = (S0 - first_today["S"]) / E
    if o["i_obs"] > 0 and o["crosses"]:
        prev_last = sym["runs"].get((sym["days"][o["i_obs"] - 1], END))
        if ok(first_today) and ok(prev_last):
            out["gap"] = (first_today["S"] - prev_last["S"]) / E
    return out


def rank_sum(firm: list, other: list) -> dict:
    """One-sided: is FIRM smaller? share = the share of (FIRM, NOT FIRM) pairs in which FIRM moved less."""
    n1, n2 = len(firm), len(other)
    if not n1 or not n2:
        return {"n_firm": n1, "n_other": n2, "share_firm_less": None, "p": None}
    u = sum((1.0 if a < b else 0.5 if a == b else 0.0) for a in firm for b in other)
    both = sorted(firm + other)
    n = n1 + n2
    ties, k = 0.0, 0
    while k < n:
        j = k
        while j < n and both[j] == both[k]:
            j += 1
        t = j - k
        ties += t ** 3 - t
        k = j
    var = n1 * n2 / 12.0 * ((n + 1) - ties / (n * (n - 1))) if n > 1 else 0.0
    if var <= 0:
        return {"n_firm": n1, "n_other": n2, "share_firm_less": u / (n1 * n2), "p": 1.0}
    z = (u - n1 * n2 / 2.0 - 0.5) / math.sqrt(var)
    return {"n_firm": n1, "n_other": n2, "share_firm_less": u / (n1 * n2), "p": 0.5 * math.erfc(z / math.sqrt(2))}


def verdict(obs: list) -> dict:
    """obs: one index, the primary observation; each has firm, quiet (True, False or None) and D."""
    firm = [o["D"] for o in obs if o["firm"]]
    other = [o["D"] for o in obs if not o["firm"]]
    test = rank_sum(firm, other)
    res = {"test": test, "median_firm": median(firm) if firm else None, "median_other": median(other) if other else None}
    if len(firm) < GROUP_MIN or len(other) < GROUP_MIN:
        return dict(res, result="INADEQUATE")
    res["median_difference"] = res["median_other"] - res["median_firm"]
    if not (res["median_firm"] < res["median_other"] and test["p"] <= ALPHA):
        return dict(res, result="NOT SHOWN")
    cells = {(f, q): [o["D"] for o in obs if o["firm"] is f and o["quiet"] is q] for f in (True, False) for q in (True, False)}
    res["cells"] = {f"{'firm' if f else 'not_firm'}_{'quiet' if q else 'not_quiet'}":
                    {"n": len(v), "median": median(v) if v else None} for (f, q), v in cells.items()}
    if any(len(v) < CELL_MIN for v in cells.values()):
        return dict(res, result="COUNT MET, BENCHMARK INADEQUATE")
    inside = all(median(cells[(True, q)]) < median(cells[(False, q)]) for q in (True, False))
    return dict(res, result="NOMINATED" if inside else "COUNT MET, BENCHMARK NOT")


def describe(obs: list, keys) -> dict:
    out = {}
    for name, sel in (("firm", lambda o: o["firm"]), ("not_firm", lambda o: not o["firm"])):
        g = [o for o in obs if sel(o)]
        out[name] = {"n": len(g)}
        for k in keys:
            vals = [o[k] for o in g if o.get(k) is not None]
            out[name][k] = {"n": len(vals), "median": median(vals) if vals else None}
    return out
