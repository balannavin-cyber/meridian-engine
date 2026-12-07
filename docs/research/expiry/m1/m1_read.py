# pk: lane=expiry; git=meridian-engine:docs/research/expiry/m1/m1_read.py
import json,statistics as st
A=json.load(open('/mnt/user-data/uploads/ad089fb0-attachment.txt'))
B=json.load(open('/mnt/user-data/uploads/1272484b-attachment.txt'))
f=lambda x: None if x is None else float(x)
print("M1-A rows",len(A),"M1-B rows",len(B))
for sym in ("NIFTY","SENSEX"):
    a=[r for r in A if r["symbol"]==sym]; b=[r for r in B if r["symbol"]==sym]
    cb=[f(r["r_control"]) for r in b]
    inrange=sum(1 for x in cb if 0.80<=x<=1.25)
    print(f"\n{sym}: expiry days {len(a)} ({a[0]['d']}..{a[-1]['d']}), control days {len(b)}; control in 0.80-1.25: {inrange}/{len(cb)}; control R min/med/max {min(cb):.3f}/{st.median(cb):.3f}/{max(cb):.3f}")
    for band,mid in (("a",292.5),("b",152.5),("c",62.5),("d",20.0)):
        vals=[f(r["r_"+band]) for r in a if r["r_"+band] is not None]
        n=[r["n_"+band] for r in a]
        ge=sum(1 for v in vals if v>=1.25)
        med=st.median(vals)
        Tv=(1/252)/med**2*525600
        print(f"  band {band.upper()}: days with R {len(vals)}/{len(a)}, runs {sum(n)}, R>=1.25 on {ge}/{len(vals)} days, R min/med/max {min(vals):.3f}/{med:.3f}/{max(vals):.3f}; implied vendor T {Tv:.0f} min vs {mid} min to 15:30 -> offset {Tv-mid:.0f} min")
    medc=st.median(cb); Tv=(1/252)/medc**2*525600
    print(f"  control: implied vendor T {Tv:.0f} min vs 1460 min to next 15:30 -> offset {Tv-1460:.0f} min")
    nb=sum(r["n_no_iv"] for r in a)+sum(r["n_no_iv"] for r in b); print("  n_no_iv total",nb, " max iv age", max(f(r["med_iv_age_min"]) for r in a))
