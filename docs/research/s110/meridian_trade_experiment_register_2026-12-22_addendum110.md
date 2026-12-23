<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_experiment_register_2026-12-22_addendum110.md (not yet in git; rides in the next engine patch) -->

# MERIDIAN TRADE experiment register — addendum 110 (Tue 22 Dec 2026, 06:07 IST, read from the clock)

**READ-2 stage 2, version 2 (the corrected atlas), thirteen weeks: run. Discovery; no verdict. Candidates only.**

Run by the operator on the box, main `4ac56ba` (PR #106); box test 73 of 73 at about 05:21 IST; the run was under way at 05:48 and its full output was pasted at 05:59 IST. Checks ALL YES; peak memory 385 MB. Atlas file `runtime/read2/READ2-S2-atlas-v2.json`, sha256 `7a2f2d39c5db8404dcd72d3684243d867f12eea148bfe384d6177430654626b6` (stays on the box). Reaches of a strike: NIFTY 459, SENSEX 759, on 63 days each. Every stored wall, pin and gamma-peak level lies on the strike grid.

**Correction to addendum 109:** its stamp (and that of access addendum 28) reads 05:15 IST "read from the clock". Both files were written at 05:12. The stamp ran three minutes ahead of the clock; engine fault.

## 1. Walls and pin against ordinary strikes

Shares are of reaches; "as far" is of 2,000 reshuffles inside each day. Both indices together unless said.

| Role | Asked | Role | Ordinary | Same-day gap (days) | As far |
|---|---|---|---|---|---|
| Largest call OI strike, from below | back first | 52 % (29) | 43 % (501) | +25 points (26) | 23 |
| | beyond at 15:10 | 47 % (32) | 53 % (532) | -6 (28) | 465 |
| Largest put OI strike, from above | back first | 40 % (35) | 46 % (498) | +14 (32) | 182 |
| | beyond at 15:10 | 67 % (39) | 53 % (528) | -7 (34) | 335 |
| Board call wall, from below | back first | 43 % (21) | 43 % (501) | +22 (20) | 79 |
| | beyond at 15:10 | 67 % (24) | 53 % (532) | -6 (21) | 572 |
| Board put wall, from above | back first | 38 % (13) | 46 % (498) | +11 (12) | 563 |
| | beyond at 15:10 | 73 % (15) | 53 % (528) | -14 (13) | 380 |
| Board pin, either side | near at 15:10 | 49 % (37) | 35 % (1,060) | +15 (20) | 65 |
| Gamma peak strike, either side | near at 15:10 | 57 % (46) | 35 % (1,060) | +13 (27) | 109 |

By index, "near": pin NIFTY 37 % (19), SENSEX 61 % (18); gamma peak NIFTY 52 % (23), SENSEX 61 % (23); ordinary 35 % on both. Seven of the 36 lines read under 100 of 2,000, where about two are expected; they are not seven separate facts (the Board call wall is the largest call OI strike on most rows; pin and gamma peak are often one strike; "both" contains each index).

**A fault in the same-day gap, found on reading the result.** It favours any strike that sits far from the day's start. The furthest strike reached from a side on a day is, almost by construction, where that move turned back, and the strikes passed on the way show "beyond first". A wall is far from the open, so when it is reached it is more often that furthest strike. The reshuffle inside the day does not cancel this. The dry run did not show it because its planted walls sat two strikes from the open. The engine's line in addendum 109, "both kinds were reached, so distance cancels", holds for distance to the strike and fails for position in the day's move.

**So, on walls:** the call-side "back first" gap is not usable as it stands. The measures that do not lean the walls' way show nothing: at 15:10 the index stood beyond the call-side strike about as often as beyond an ordinary one (47 % against 53 %), and beyond the put-side strike more often (67 % against 53 %). **On these thirteen weeks a wall is not shown to stop the index.** The put side shows nothing even with the lean in its favour.

**On pin and gamma peak:** the lean runs the other way (they sit near the open, are reached early, and an early reach has longer to drift off), so the result is the more notable: once touched, the index closed within a quarter of the day's unit of that strike about half the time, against about a third for an ordinary strike. Mostly SENSEX; 20 and 27 index-days. A candidate.

## 2. Gamma, with and without the VIX division

- Gamma family: 9 stable cells of 40; shuffled median 6, 95th 14; none unmatched.
- Gamma against gross against the next 60 minutes' range: VIX-scaled -0.08 -0.01 | -0.07 -0.10 (37 shuffles as strong); plain per cent -0.04 -0.00 | -0.03 -0.02 (51). **Taking VIX out did not strengthen it.**
- By fifth of gamma the range is a hump, not a slope: the top fifth is the narrowest (-0.07 NIFTY, -0.11 SENSEX), the bottom fifth is not wide. The day's VIX-based unit is a hump too, and small (within 0.04 of a percentage point). **Gamma and VIX do not say the same thing here; the engine's guess that VIX was hiding gamma's effect was wrong.**
- Concentration (top-strike share, HHI): not testable this way. Their extreme fifths fall on 1 to 4 days in a half.

**Gamma level, on these thirteen weeks, does not tell wide hours from narrow ones beyond chance, either way of measuring.**

## 3. In order, by the size of the push

| Push | NIFTY gap | SENSEX gap | Shuffles as strong on both |
|---|---|---|---|
| Index move, 30 minutes | -0.09 | +0.05 | signs differ |
| Futures price, 30 minutes | -0.09 | +0.06 | signs differ |
| Breadth, 30 minutes | +0.09 | +0.19 | 4 of 200 |
| Basis, 30 minutes | +0.07 | -0.04 | signs differ |

Gap = carry where gamma is low less carry where it is high. Gamma does not decide whether a price push carries. A breadth push carried further when gamma was low on both indices; breadth is one reading for both, so this is one observation, a weak candidate.

## 4. Every reading against every primary outcome

Stable cells 247 of 1,311; shuffled median 196, 95th 244; above 192 of 200 shuffles. Cells no shuffle matched: 34, against a median of 4 for a single shuffle (95th 12). By family (stable / matched by 2 or fewer / by none): price 56 / 11 / 5; gamma 24 / 0 / 0; OI strikes 29 / 7 / 5; Board 37 / 19 / 13; premium 43 / 8 / 4; futures 32 / 3 / 3; breadth 26 / 5 / 4.

- **The Board family, now tested:** of its 13 unmatched cells, 11 are geometry or follow from it (distance to a wall against that wall or its twin being passed; place in the corridor; corridor width; pin distance). One, concentration against the call wall being passed, rests on 7 days in its thinner fifth and is set aside as likely a calendar effect. One is neither: **open interest at the put wall rising over 30 minutes goes with the move in progress continuing over the next 60** (+0.13 +0.11 | +0.14 +0.15; 14 days). A candidate.
- **Candidates A and B of addendum 108 stand** (down on the day, wider; VIX up on the day, wider): the same breadth, price, futures-price and VIX cells are unmatched again.
- **Candidate C** (a stretched day continues) is not among the 40 printed cells; its counts are read from the file (section 6).
- New and unmatched: futures open interest rising over 30 minutes against a wider next 60 minutes (+0.10 +0.07 | +0.09 +0.06; 17 days). Call-side open interest built since the open against the put-side strike being passed by the close (6 to 8 days): likely the day's direction seen through open interest.

## 5. Expectations (addendum 109, section 5), scored

| # | Expectation | Outcome |
|---|---|---|
| 1 | Call and put OI strikes: positive same-day gap on "back first"; at most one under 100 of 2,000 | Held as written (+25 at 23; +14 at 182). The gap itself is faulty (section 1) |
| 2 | Board walls: too few days on at least one index | Held (SENSEX put wall, 4 days) |
| 3 | Pin and gamma peak "near" higher than ordinary; neither under 100 | Higher: held. **Wrong** on the count: the pin reads 65 |
| 4 | Gamma against plain-per-cent range negative in four quarters, matched by fewer shuffles than the VIX-scaled one; the unit falls across fifths of gamma | Negative: held. **Wrong** on both other parts (51 against 37; a hump) |
| 5 | In order: index push gap positive on both; over 10 of 200 | **Wrong:** the indices differ in sign |
| 6 | Board family: a primary cell matched by 2 or fewer | Held (19), nearly all geometry |
| 7 | Count stays under the 95th | **Wrong, narrowly:** 247 against 244 |
| 8 | 25 to 35 minutes; under 450 MB | Memory held (385 MB). Time not measured; within about 37 minutes |

## 6. Registered before it is run: a file-only reading of the atlas (no database)

Purpose: the like-against-like control the same-day gap lacked, a check on when pins are reached, and candidate C's counts. It reads `READ2-S2-atlas-v2.json` only and prints counts, shares and times of day; no strike or level.

1. **Walls.** For each reach: steps = strikes beyond the day's first reached strike, in the direction of the reach (-1 behind it, to 4 or more). "Ended here" = the furthest strike reached from that side that day. For each wall reach, the expected value is the share among ordinary strikes of the same index, side and steps. Observed against expected, for "ended here" and "beyond at 15:10". On the random-walk file this gave observed close to expected (29 against 25.9; 9 against 10.6; 17 against 14.4; 6 against 6.5).
2. **Pin and gamma peak.** Median time of reach against ordinary strikes; "near" for reaches before 12:00 and from 12:00.
3. **Candidate C.** The four quarters and shuffle counts of five cells.

Expectations: (1) for the largest call and put OI strikes, "ended here" observed within 3 of expected; (2) pin and gamma peak are reached earlier than ordinary strikes, and their "near" share is higher than ordinary in both parts of the day; (3) distance from the open against continuation to the close is still stable, with 0 to 3 shuffles as strong.

```python
import json, statistics
a = json.load(open("runtime/read2/READ2-S2-atlas-v2.json"))
R = [e for v in a["reaches"].values() for e in v]
STEP = {"NIFTY": 50.0, "SENSEX": 100.0}
grp, first = {}, {}
for e in sorted(R, key=lambda e: e["t"]):
    grp.setdefault((e["sym"], e["day"], e["side"]), []).append(e["strike"] * e["side"])
    first.setdefault((e["sym"], e["day"]), e["strike"])
for e in R:
    e["far"] = e["strike"] * e["side"] == max(grp[(e["sym"], e["day"], e["side"])])
    e["steps"] = max(-1, min(4, round(e["side"] * (e["strike"] - first[(e["sym"], e["day"])]) / STEP[e["sym"]])))
def pc(g, y):
    v = [e[y] for e in g if e[y] is not None]
    return "   - of   0" if not v else f"{100 * sum(v) / len(v):3.0f}% of {len(v):>3}"
print("1. WALLS, LIKE AGAINST LIKE. steps = how many strikes beyond the day's first reached strike, in the direction of the reach (-1: behind it; 4: four or more).")
print("   ended here = this was the furthest strike reached from that side that day. expected = what ordinary strikes at the same steps, index and side gave.")
for role, side in (("op_call", 1), ("op_put", -1), ("cw", 1), ("pw", -1)):
    W = [e for e in R if role in e["roles"] and e["side"] == side]
    O = [e for e in R if not e["roles"] and e["side"] == side]
    for y, name in (("far", "ended here"), ("beyond", "beyond at 15:10")):
        obs = n = 0
        exp = 0.0
        for e in W:
            m = [o[y] for o in O if o["sym"] == e["sym"] and o["steps"] == e["steps"] and o[y] is not None]
            if e[y] is None or not m:
                continue
            n += 1
            obs += e[y]
            exp += sum(m) / len(m)
        print(f"   {role:<8} {name:<16} wall reaches matched {n:>3} of {len(W):>3} | observed {obs:>4.0f} | expected {exp:5.1f} | by steps: "
              + ", ".join(f"{s}: {pc([e for e in W if e['steps'] == s], y)} against {pc([e for e in O if e['steps'] == s], y)}" for s in range(-1, 5)))
print("2. PIN AND GAMMA PEAK: when they are reached, and 'near at 15:10' for reaches before 12:00 and from 12:00")
for name, g in (("pin", [e for e in R if "pin" in e["roles"]]), ("g_peak", [e for e in R if "g_peak" in e["roles"]]), ("ordinary", [e for e in R if not e["roles"]])):
    t = sorted(e["t"][11:16] for e in g)
    early, late = [e for e in g if e["t"][11:16] < "12:00"], [e for e in g if e["t"][11:16] >= "12:00"]
    print(f"   {name:<9} reaches {len(g):>4} | median time {t[len(t) // 2] if t else '-'} | near: before 12:00 {pc(early, 'near')}, from 12:00 {pc(late, 'near')}"
          + " | by index: " + ", ".join(f"{s} {pc([e for e in g if e['sym'] == s], 'near')}" for s in sorted(STEP)))
print("3. THE 'STRETCHED DAYS CONTINUE' CELLS (four quarters; shuffles as strong)")
four = {(c["reading"], c["outcome"]): c["four"] for c in a["cells"]}
for k in ("abs_ret_open_u|cont_close", "abs_ret_open_u|cont_60", "range_u|cont_close", "vix_dopen|cont_close", "vix_prev_pct|cont_close"):
    r, o = k.split("|")
    p = a["chance"]["per_cell"][k]
    print(f"   {k:<28} " + " ".join("    -" if x is None else f"{x:+.2f}" for x in four[(r, o)]) + f" | {'not stable' if p['deals_as_strong'] is None else p['deals_as_strong']}")
```

## 7. Standing

Thirteen weeks; each wall, pin and peak line rests on tens of reaches. Candidates carried to the read: A, B, C (pending section 6), the pin and gamma peak as a place the close is drawn to, put-wall open interest building, futures open interest building. Not carried: gamma level as a guide to range; walls as barriers. The hold-out is untouched; the year is not built.
