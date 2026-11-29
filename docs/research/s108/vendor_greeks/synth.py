"""Synthetic chain for the rehearsal, with planted answers. Writes gm.csv, ocs.csv and truth.json.
Vendor convention planted: Black-Scholes on the parity forward F = S*exp(r*T), T calendar to 15:30 IST on expiry / 365 (= spec P1).
Plants:
 A  NIFTY, in band, strikes that are multiples of 200: below F the CALL gamma x3 (so the put is nearer), at/above F the PUT gamma x3 (call nearer).
 B  NIFTY, 6-7.5 % from spot: vendor gamma x3 (artefact); 5-6 %: exact (real).
 C  SENSEX: IV stored as a fraction (100 times too small).
 P  poison: runs at IST minute 7 of a quarter (not sampled): gamma x100; post-close runs on non-expiry days: gamma x100.
 D  duplicates: every 9th leg also has a second row with gamma 0.5x (DISTINCT ON must keep the larger).
"""
import csv, json, math, random, uuid, datetime as dt
random.seed(20261127)
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
R = 0.07
def ncdf(x): return 0.5 * (1 + math.erf(x / math.sqrt(2)))
def bs(F, K, sig, T):
    sd = sig * math.sqrt(T); d1 = (math.log(F / K) + sd * sd / 2) / sd; d2 = d1 - sd
    c = F * ncdf(d1) - K * ncdf(d2); p = c - (F - K)
    g_over_S = math.exp(-d1 * d1 / 2) / math.sqrt(2 * math.pi) / sd   # gamma = this / S
    return c, p, g_over_S, d1
def expiries(d, wd):
    e = d + dt.timedelta(days=(wd - d.weekday()) % 7)
    out = [e]
    if d.weekday() == 0: out.append(e + dt.timedelta(days=7))
    return out
gm = open("gm.csv", "w", newline=""); ocs = open("ocs.csv", "w", newline="")
wg, wo = csv.writer(gm), csv.writer(ocs)
wg.writerow(["run_id", "symbol", "ts"])
wo.writerow(["id", "ts", "symbol", "expiry_date", "spot", "strike", "option_type", "ltp", "bid", "ask", "iv", "gamma", "vega", "run_id"])
d = dt.date(2026, 8, 31); end = dt.date(2026, 11, 27); nrow = 0
spot = {"NIFTY": 24000.0, "SENSEX": 80000.0}; step = {"NIFTY": 100, "SENSEX": 200}; wday = {"NIFTY": 1, "SENSEX": 3}
while d < end:
    if d.weekday() < 5:
        for sym in ("NIFTY", "SENSEX"):
            spot[sym] *= math.exp(random.gauss(0, 0.008))
            times = [dt.time(9, 15 + 15 * q % 60 if False else 0) for q in []]
            mins = [(9 * 60 + 15) + 15 * q for q in range(25)]            # 09:15 .. 15:15 sampled quarter starts
            stamps = [(m, 0) for m in mins] + [(mins[q] + 7, 1) for q in (3, 11, 19)]   # minute 7 of a quarter: poison
            exps = expiries(d, wday[sym])
            post = d in exps
            stamps += [(15 * 60 + 30, 2), (15 * 60 + 35, 2)]               # post-close runs every day; poison unless expiry day
            for m, kind in stamps:
                ts = dt.datetime.combine(d, dt.time(m // 60, m % 60, 5), IST)
                rid = str(uuid.uuid4()); S = round(spot[sym] * (1 + random.gauss(0, 0.0005)), 2)
                wg.writerow([rid, sym, ts.isoformat()])
                for e in exps:
                    T = ((dt.datetime.combine(e, dt.time(15, 30), IST) - ts).total_seconds()) / 86400 / 365
                    if T <= 0:
                        if e != d: continue
                        # expiry day after the close: the vendor is planted on the to-midnight convention (P3) here
                        T = ((dt.datetime.combine(e + dt.timedelta(days=1), dt.time(0, 0), IST) - ts).total_seconds()) / 86400 / 365
                    F = S * math.exp(R * T)
                    k0 = math.ceil(S * 0.92 / step[sym]) * step[sym]
                    k = k0
                    while k <= S * 1.08:
                        x = math.log(k / F); sig = 0.13 + 80 * x * x
                        c, p, gS, _ = bs(F, k, sig, T)
                        for cp, px in (("CE", c), ("PE", p)):
                            g = gS / S
                            m_ = abs(k / S - 1)
                            if sym == "NIFTY" and m_ <= 0.05 and k % 200 == 0:
                                if (k < F and cp == "CE") or (k >= F and cp == "PE"): g *= 3
                            if sym == "NIFTY" and 0.06 < m_ <= 0.075: g *= 3
                            if kind == 1 or (kind == 2 and not post): g *= 100
                            g = round(g, 5)
                            iv = sig * 100
                            if sym == "SENSEX": iv = iv / 100
                            vega = S * math.exp(-0.5 * 0) * (gS * sig * T) * S / 100 if False else S * math.sqrt(T) * math.exp(-bs(F, k, sig, T)[3] ** 2 / 2) / math.sqrt(2 * math.pi) / 100
                            bid = round(max(px - 0.5, 0), 2) if px > 1 else 0.0
                            ask = round(px + 0.5, 2) if px > 1 else 0.0
                            ltp = round(px, 2) if px > 0.05 else 0.0
                            row = [nrow, ts.isoformat(), sym, e.isoformat(), S, k, cp, ltp, bid, ask, iv, g, vega, rid]
                            wo.writerow(row); nrow += 1
                            if nrow % 9 == 0:
                                wo.writerow([nrow, ts.isoformat(), sym, e.isoformat(), S, k, cp, ltp, bid, ask, iv, round(g * 0.5, 5), vega, rid]); nrow += 1
                        k += step[sym]
    d += dt.timedelta(days=1)
gm.close(); ocs.close()
print("rows", nrow)
