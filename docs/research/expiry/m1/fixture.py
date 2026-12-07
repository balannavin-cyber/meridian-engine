# pk: lane=expiry; git=meridian-engine:docs/research/expiry/m1/fixture.py
# Synthetic fixture with planted R. IST = UTC+5:30.
import datetime as dt, math
K=0.798*math.sqrt(1/252)
rows_g=[]; rows_v=[]
def ist(d,h,m): return dt.datetime.fromisoformat(f"{d}T{h:02d}:{m:02d}:00")-dt.timedelta(hours=5,minutes=30)
def run(sym,d,exp,h,m,R,spot=24000.0,iv=15.0,dup=False):
    t=ist(d,h,m); strad=spot*iv/100*K/R if R else 0
    rows_g.append((sym,t,spot,strad,exp))
    if dup: rows_g.append((sym,t,spot,strad,exp))
    rows_v.append((sym,t-dt.timedelta(minutes=1),iv))
bandR={'A':1.0,'B':1.5,'C':2.0,'D':3.0}
def band(h,m):
    x=h*60+m
    return 'A' if x<720 else 'B' if x<840 else 'C' if x<900 else 'D'
# NIFTY expiry 2026-11-24: runs 09:15..15:40 every 5 min
for x in range(9*60+15,15*60+45,5):
    h,m=divmod(x,60)
    if x<9*60+20 or x>=15*60+25: R=50.0
    else: R=bandR[band(h,m)]
    run('NIFTY','2026-11-24','2026-11-24',h,m,R,dup=(x==10*60))
# seen day must be excluded
for x in range(9*60+20,15*60+25,5): h,m=divmod(x,60); run('NIFTY','2026-09-29','2026-09-29',h,m,9.0)
# before window must be excluded
for x in range(9*60+20,15*60+25,5): h,m=divmod(x,60); run('NIFTY','2026-03-03','2026-03-03',h,m,9.0)
# SENSEX expiry 2026-11-26 with no vol rows (r NULL) and one zero straddle
for x in range(9*60+20,10*60,5):
    h,m=divmod(x,60); t=ist('2026-11-26',h,m); rows_g.append(('SENSEX',t,80000.0,100.0,'2026-11-26'))
rows_g.append(('SENSEX',ist('2026-11-26',10,30),80000.0,0.0,'2026-11-26'))
# control dte1 NIFTY 2026-11-23: R=1 in 15:00-15:24, R=7 earlier
for x in range(14*60,15*60+30,5):
    h,m=divmod(x,60); run('NIFTY','2026-11-23','2026-11-24',h,m,1.0 if 15*60<=x<15*60+25 else 7.0)
with open('fixture.sql','w') as f:
    f.write("DROP TABLE IF EXISTS gamma_metrics, volatility_snapshots;\nCREATE TABLE gamma_metrics(symbol text, ts timestamptz, spot numeric, straddle_atm numeric, expiry_date date, dte int);\nCREATE TABLE volatility_snapshots(symbol text, ts timestamptz, atm_iv_avg numeric);\n")
    for s,t,sp,st,e in rows_g: f.write(f"INSERT INTO gamma_metrics VALUES('{s}','{t.isoformat()}+00',{sp},{st!r},'{e}',NULL);\n")
    for s,t,iv in rows_v: f.write(f"INSERT INTO volatility_snapshots VALUES('{s}','{t.isoformat()}+00',{iv});\n")
