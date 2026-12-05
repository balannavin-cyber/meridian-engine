"""Fixture runs for expiry_window_eval, and an independent computation of the expected result
(written from the spec text, not from the SQL). Prints SQL inserts and the expected rows."""
import json, math, statistics, uuid, sys
TICK=0.05; KCONV=0.798; FWD_BAND=0.004; BAND=1.5
def usable(b,a): return b is not None and a is not None and b>0 and a>=b and ((a-b)<=4*TICK+1e-12 or (a-b)<=0.05*(a+b)/2+1e-12)
def base(F=25710.0, spot=25700.0, tv0=60.0, spread=1.0, lo=25300, hi=26100, step=50):
    legs={}; oi={}
    for K in range(lo,hi+1,step):
        tv=tv0*math.exp(-abs(K-F)/150.0)
        c=max(F-K,0)+tv; p=max(K-F,0)+tv
        r2=lambda x: round(x*20)/20
        legs[K]={'cb':r2(c-spread/2),'ca':r2(c+spread/2),'pb':r2(p-spread/2),'pa':r2(p+spread/2)}
        oi[K]={'c':1000+ (K-lo), 'p':1000+(hi-K)}
    return {'spot':spot,'legs':legs,'oi':oi,'ist':'14:00','day':'2026-11-17','expiry':'2026-11-17','symbol':'NIFTY','iv':12.0}
def walls(f,half):
    el=[K for K in f['oi'] if abs(K-f['spot'])<=half+1e-12]
    pw=[(-f['oi'][K]['p'],K) for K in el if f['oi'][K]['p']>0]; cw=[(-f['oi'][K]['c'],K) for K in el if f['oi'][K]['c']>0]
    return (min(pw)[1] if pw else None, min(cw)[1] if cw else None)
def expect(f, stop='15:40', late_from='15:10'):
    if f['day']!=f['expiry']: return {'status':None}
    if f['ist']>=stop: return {'status':'POST_STOP'}
    e=_expect(f)
    if f['ist']>=late_from: e=dict(e,status='LATE_EXPIRY'); e.pop('pw',None); e.pop('cw',None)
    return e
def _expect(f):
    L=f['legs']; S=f['spot']
    ok=[K for K,q in L.items() if usable(q['cb'],q['ca']) and usable(q['pb'],q['pa']) and abs(K/S-1)<=FWD_BAND]
    if not ok: return {'status':'NO_FORWARD'}
    F=statistics.median([K+(L[K]['cb']+L[K]['ca'])/2-(L[K]['pb']+L[K]['pa'])/2 for K in ok])
    Flo=statistics.median([K+L[K]['cb']-L[K]['pa'] for K in ok]); Fhi=statistics.median([K+L[K]['ca']-L[K]['pb'] for K in ok])
    near=lambda x: min(L, key=lambda K:(abs(K-x),K))
    a0,alo,ahi=near(F),near(Flo),near(Fhi)
    out={'fwd':F,'anchor':a0,'alo':alo,'ahi':ahi}
    q=L[a0]
    if not (usable(q['cb'],q['ca']) and usable(q['pb'],q['pa'])): return dict(out,status='NO_USABLE_QUOTE')
    mv=lambda q:((q['cb']+q['pb'])/KCONV, ((q['cb']+q['ca'])/2+(q['pb']+q['pa'])/2)/KCONV, (q['ca']+q['pa'])/KCONV)
    mb,mm,ma=mv(q); out['move']=mm
    ks=sorted(f['oi']); step=min(b-a for a,b in zip(ks,ks[1:]))
    if abs(a0-F)>step: return dict(out,status='STRIKE_FAR')
    if f.get('iv') is None: return dict(out,status='NO_DAY_SIGMA')
    if mm > S*f['iv']/100.0*math.sqrt(1/252.0): return dict(out,status='MOVE_ABOVE_FULL_DAY')
    wm=walls(f,BAND*mm)
    if wm[0] is None or wm[1] is None: return dict(out,status='WINDOW_EMPTY')
    if walls(f,BAND*mb)!=walls(f,BAND*ma): return dict(out,status='WINDOW_UNSTABLE')
    for c in (alo,ahi):
        if c==a0: continue
        qc=L[c]
        if not (usable(qc['cb'],qc['ca']) and usable(qc['pb'],qc['pa'])): return dict(out,status='ANCHOR_UNSTABLE')
        if any(walls(f,BAND*m)!=wm for m in mv(qc)): return dict(out,status='ANCHOR_UNSTABLE')
    return dict(out,status='OK',pw=wm[0],cw=wm[1])
fx={}
fx['ok']=base()
f=base(); f['ist']='15:40'; fx['post_stop']=f
f=base(); f['day']='2026-11-16'; f['iv']=None; fx['not_expiry_day']=f   # no volatility row: it must not feed a later day's sigma
f=base()
for K in (25600,25650,25700,25750,25800): f['legs'][K]['cb']=0
fx['no_forward']=f
f=base(); f['legs'][25700]['pb']=0; fx['no_usable_quote']=f
f=base()
for K in (25650,25700,25750): del f['legs'][K]
fx['strike_far']=f
f=base(tv0=5.0, spread=0.2); f['oi'][25700]['p']=0; fx['window_empty']=f
# window_unstable: put OI peak placed between the bid half-width and the ask half-width
f=base(); e=expect(f); q=f['legs'][e['anchor']]
hb=BAND*(q['cb']+q['pb'])/KCONV; ha=BAND*(q['ca']+q['pa'])/KCONV
f['spot']=round(25500+(hb+ha)/2,2)       # strike 25500 sits at the mid half-width from spot
f['oi'][25500]['p']=999999
fx['window_unstable']=f
# anchor cases: forward just under a strike midpoint, so the highest admissible forward picks the next strike
f=base(F=25724.6); f['legs'][25750]['pb']=0; fx['anchor_unstable_unusable']=f
f=base(F=25724.6); fx['anchor_differs_walls_same']=f
f=base(F=25724.6); q0=f['legs'][25700]; qc=f['legs'][25750]
h0_ask=BAND*(q0['ca']+q0['pa'])/KCONV; hc_ask=BAND*(qc['ca']+qc['pa'])/KCONV
assert hc_ask>h0_ask, (h0_ask,hc_ask)
f['spot']=round(25500+(h0_ask+hc_ask)/2,2)   # 25500 lies outside every 25700 window, inside the 25750 ask window
f['oi'][25500]['p']=999999
fx['anchor_unstable_walls']=f
f=base(); f['ist']='15:15'; fx['late_expiry_would_be_ok']=f
f=base(); f['ist']='15:20'; f['legs'][25700]['pb']=0; fx['late_expiry_would_be_unusable']=f
f=base(); f['ist']='13:00'; f['iv']=5.0; fx['move_above_full_day']=f
f=base(); f['ist']='10:00'; f['iv']=None; fx['no_day_sigma']=f
if __name__=='__main__':
    exp={}; sql=["truncate gex_strike_snapshots, option_chain_snapshots;"]
    for name,f in fx.items():
        rid=str(uuid.uuid5(uuid.NAMESPACE_DNS,name)); exp[name]=dict(expect(f),run_id=rid)
        ts=f"{f['day']} {f['ist']}+05:30"
        for K,o in f['oi'].items():
            sql.append(f"insert into gex_strike_snapshots (run_id,symbol,ts,expiry_date,dte,strike,spot,oi_call,oi_put,gex_cr) values ('{rid}','{f['symbol']}','{ts}','{f['expiry']}',0,{K},{f['spot']},{o['c']},{o['p']},1);")
        for K,q in f['legs'].items():
            sql.append(f"insert into option_chain_snapshots (run_id,symbol,ts,expiry_date,spot,strike,option_type,bid,ask) values ('{rid}','{f['symbol']}','{ts}','{f['expiry']}',{f['spot']},{K},'CE',{q['cb']},{q['ca']}),('{rid}','{f['symbol']}','{ts}','{f['expiry']}',{f['spot']},{K},'PE',{q['pb']},{q['pa']});")
    sql.append("truncate volatility_snapshots;")
    for name,f in fx.items():
        if f.get('iv') is not None:
            sql.append(f"insert into volatility_snapshots (symbol, ts, atm_iv_avg) values ('{f['symbol']}', timestamptz '{f['day']} {f['ist']}+05:30' - interval '1 minute', {f['iv']});")
    open('/tmp/h1b_fix.sql','w').write("\n".join(sql)); json.dump(exp,open('/tmp/h1b_exp.json','w'),indent=1)
    for k,v in exp.items(): print(f"{k:34s} {v.get('status')}  anchor={v.get('anchor')} alo={v.get('alo')} ahi={v.get('ahi')} move={round(v['move'],4) if 'move' in v else None} walls={v.get('pw')},{v.get('cw')}")
