import sys; sys.path.insert(0,'.')
from datetime import datetime, timezone, timedelta
import check_contracts_shadow as m
U=timezone.utc
asof=datetime(2026,10,5,9,40,tzinfo=U)  # 15:10 IST
def win(vals, col='spot', n=4, rows=950, exp=2):
    w={}
    for i,v in enumerate(vals):
        t=asof-timedelta(minutes=5*(len(vals)-1-i))
        w[t]=[{col:v,'expiry_date':f'E{k%exp}','ts':t} for k in range(rows)]
    return w
ocs={'product':'ocs:N','cadence_min':5,'freshness_sla_min':10,'expected_per_cycle':{'rows':[800,1100],'expiries':[2,2]},'movement_cols':['spot'],'movement_window_cycles':3}
w=win([1,2,3,4]); nt=max(w)
r=m.own_status(ocs,nt,w[nt],w,asof,True,None); print('ocs normal ',r[0]); assert r[0]=='OK'
w=win([7,7,7,7]); r=m.own_status(ocs,nt,w[nt],w,asof,True,None); print('ocs 10-02  ',r[0],r[1]); assert r[0]=='STALE'
w=win([1,2,3,4],rows=400); r=m.own_status(ocs,nt,w[nt],w,asof,True,None); print('ocs partial',r[0],r[1]); assert r[0]=='DEGRADED'
old=asof-timedelta(minutes=30); r=m.own_status(ocs,old,[],{},asof,True,None); print('ocs stall  ',r[0],r[1]); assert r[0]=='MISSING'
r=m.own_status(ocs,None,[],{},asof,False,None); print('closed     ',r[0]); assert r[0]=='CLOSED'
daily={'product':'bid','cadence_min':1440,'freshness_sla_min':2880,'expected_per_cycle':{'rows':[1200,1400]},'movement_cols':[]}
r=m.own_status(daily,'2026-09-29',[{}]*815,{},asof,True,4); print('bid        ',r[0],r[1]); assert r[0]=='MISSING'
eil={'product':'eil','cadence_min':1440,'freshness_sla_min':1440,'expected_per_cycle':{'rows':[1200,1400]},'movement_cols':[]}
r=m.own_status(eil,asof,[{}]*1314,{},asof,True,0); print('eil        ',r[0]); assert r[0]=='OK'
wcb={'product':'wcb','cadence_min':5,'freshness_sla_min':10,'expected_per_cycle':{'rows':[1,1]},'movement_cols':['wcb_score'],'movement_window_cycles':3}
w=win([24.6]*4,col='wcb_score',rows=1,exp=1); r=m.own_status(wcb,nt,w[nt],w,asof,True,None); print('wcb own    ',r[0]); assert r[0]=='STALE'
own={'wcb':('STALE','frozen'),'bid':('MISSING','4 behind'),'eil':('OK',None),'gm':('OK',None),'ocs':('OK',None),'gch':('MISSING','no row')}
f=m.propagate(own,[('wcb','bid'),('wcb','eil'),('gch','gm'),('gm','ocs')]); print('propagated ',f); assert f['wcb'][0]=='STALE' and f['gm'][0]=='OK'
own={'gm':('OK',None),'ocs':('STALE','frozen')}
f=m.propagate(own,[('gm','ocs')]); print('gm<-ocs    ',f['gm']); assert f['gm'][0]=='STALE'
own={'gm':('CLOSED',None),'ocs':('MISSING','x')}
f=m.propagate(own,[('gm','ocs')]); assert f['gm'][0]=='CLOSED'
assert m.worse('CLOSED','OK')=='OK' and m.worse('STALE','MISSING')=='MISSING'
# S90_SESSION_END: spot capture ends 15:14 by design; judged at 15:15 once past it
spot={'product':'spot:N','cadence_min':1,'freshness_sla_min':5,'expected_per_cycle':{'rows':[1,1]},'movement_cols':[],'session_end_ist':'15:15:00'}
a2=datetime(2026,10,5,9,54,tzinfo=U)  # 15:24 IST
last=datetime(2026,10,5,9,44,tzinfo=U)  # 15:14 IST
r=m.own_status(spot,last,[{}],{},a2,True,None); print('spot 15:24 ',r[0],r[2]); assert r[0]=='OK' and r[2].get('judged_at_session_end')=='15:15'
died=datetime(2026,10,5,9,39,tzinfo=U)  # 15:09 IST: feed died before the end -> still caught
r=m.own_status(spot,died,[{}],{},a2,True,None); print('spot died  ',r[0],r[1]); assert r[0]=='MISSING'
r=m.own_status({**spot,'session_end_ist':None},last,[{}],{},a2,True,None); print('no end col ',r[0]); assert r[0]=='MISSING'
mid=datetime(2026,10,5,8,30,tzinfo=U)  # 14:00 IST, before the end: clamp inactive
r=m.own_status(spot,mid-timedelta(minutes=8),[{}],{},mid,True,None); print('spot 14:00 ',r[0]); assert r[0]=='MISSING' and 'judged_at_session_end' not in r[2]
print('ALL PASS')
# S110 E1: the scoring window follows the trading date (15:30 to 4 Dec 2026, 15:45 from 7 Dec)
td=lambda d: True
c_old=datetime(2026,12,4,10,10,tzinfo=U)   # 15:40 IST, 4 Dec: past the old close
c_new=datetime(2026,12,8,10,10,tzinfo=U)   # 15:40 IST, 8 Dec: inside the new close
c_end=datetime(2026,12,8,10,16,tzinfo=U)   # 15:46 IST, 8 Dec: past the new close
c_edge=datetime(2026,12,8,10,15,tzinfo=U)  # 15:45 IST exactly: inside
print('close 4 Dec 15:40', m.session_open_at(c_old,td), '| 8 Dec 15:40', m.session_open_at(c_new,td),
      '| 8 Dec 15:45', m.session_open_at(c_edge,td), '| 8 Dec 15:46', m.session_open_at(c_end,td))
assert m.session_open_at(c_old,td) is False and m.session_open_at(c_new,td) is True
assert m.session_open_at(c_edge,td) is True
# S110 E1b: judged on the 5-minute cycle mark, because the checker runs seconds after the mark
I=lambda d,h,mi,sec=0: datetime(2026,12,d,h,mi,sec,tzinfo=U)
e1b={'8 Dec 15:45:20': (I(8,10,15,20), True), '8 Dec 15:46': (c_end, True), '8 Dec 15:49:59': (I(8,10,19,59), True),
     '8 Dec 15:50:00': (I(8,10,20,0), False), '8 Dec 09:14:59': (I(8,3,44,59), False), '8 Dec 09:15:00': (I(8,3,45,0), True),
     '4 Dec 15:30:20': (I(4,10,0,20), True), '4 Dec 15:34:59': (I(4,10,4,59), True), '4 Dec 15:35:00': (I(4,10,5,0), False)}
for k,(t,want) in e1b.items():
    got=m.session_open_at(t,td); print('E1b',k,got); assert got is want, k
import inspect, types
src=inspect.getsource(m)
for name,(old_,new_) in {'M-E1b wall clock, not the mark': ('SESSION_OPEN <= mark <= session_close_on', 'SESSION_OPEN <= local.time() <= session_close_on'),
                         'M-E1b mark rounded up': ('local.minute - local.minute % 5', 'local.minute + (5 - local.minute % 5) % 5 if local.minute < 56 else local.minute')}.items():
    assert src.count(old_)==1, name
    mm=types.ModuleType('mut'); mm.__file__=m.__file__; exec(compile(src.replace(old_,new_),'mut','exec'),mm.__dict__)
    bad=[k for k,(t,want) in e1b.items() if mm.session_open_at(t,td) is not want]
    print(name,'-> caught by',bad); assert bad, name+' NOT CAUGHT'
assert m.session_open_at(c_new,lambda d: False) is False  # a closed day stays closed
# the index price ends 15:30: judged at its end, a live feed is OK at 15:44, a feed that died at 15:20 is caught
spot2={**spot,'session_end_ist':'15:30:00'}
r=m.own_status(spot2,datetime(2026,12,8,9,59,tzinfo=U),[{}],{},datetime(2026,12,8,10,14,tzinfo=U),True,None)
print('spot 8 Dec 15:44',r[0],r[2]); assert r[0]=='OK' and r[2].get('judged_at_session_end')=='15:30'
r=m.own_status(spot2,datetime(2026,12,8,9,50,tzinfo=U),[{}],{},datetime(2026,12,8,10,14,tzinfo=U),True,None)
print('spot died 15:20',r[0]); assert r[0]=='MISSING'
print('S110 E1 PASS')
# S110 E2: a newest-run-only view. The checker starts at 09:25:01; the 09:25:05 run is stored at 09:25:27; the view is read
# after that, at 09:25:31. Its only row (09:25:05) is newer than the start, so the as-of read finds nothing.
# Live: read again up to the present -> newest 09:25:05, one row, one expiry -> OK. Replay (not live): still nothing.
# A table with history (09:20:05 and 09:25:05) answers the first read with 09:20:05 and must NOT be moved to 09:25:05.
class Fake:
    def __init__(self, rows): self.rows, self.calls = rows, 0
    def select(self, table, columns='*', filters=None, order=None, ascending=True, limit=None, offset=None):
        self.calls += 1
        out = [r for r in self.rows.get(table, [])]
        for k, v in (filters or {}).items():
            op, val = v.split('.', 1)
            if op == 'eq': out = [r for r in out if str(r[k]) == val]
            if op == 'lte': out = [r for r in out if m.parse_ts(r[k]) <= m.parse_ts(val)]
            if op == 'gte': out = [r for r in out if m.parse_ts(r[k]) >= m.parse_ts(val)]
        out = sorted(out, key=lambda r: m.parse_ts(r[order]), reverse=not ascending) if order else out
        out = out[(offset or 0):]
        return out[:limit] if limit else out
T=lambda h,mi,sec: datetime(2026,12,14,h,mi,sec,tzinfo=U).isoformat()
card={'product':'v_gex_pin_gross:SENSEX','relation_name':'v_gex_pin_gross','scope_symbol':'SENSEX','scope_col':'symbol','time_col':'ts',
      'cadence_min':5,'freshness_sla_min':10,'expected_per_cycle':{'rows':[1,1],'expiries':[1,1]},'movement_cols':[]}
tab={**card,'product':'gss:SENSEX','relation_name':'gss'}
start=datetime(2026,12,14,3,55,1,tzinfo=U)
def e2(mod):
    mod._now=lambda: datetime(2026,12,14,3,55,31,tzinfo=U)
    view={'v_gex_pin_gross':[{'symbol':'SENSEX','ts':T(3,55,5),'expiry_date':'2026-12-17'}],
          'gss':[{'symbol':'SENSEX','ts':T(3,50,5),'expiry_date':'2026-12-17'},{'symbol':'SENSEX','ts':T(3,55,5),'expiry_date':'2026-12-17'}]}
    live=mod.read_product(Fake(view),card,start,live=True)
    st=mod.own_status(card,live[0],live[1],live[2],start,True,None)[0] if live[0] is not None else 'MISSING'
    replay=mod.read_product(Fake(view),card,start,live=False)[0]
    empty=mod.read_product(Fake({'v_gex_pin_gross':[]}),card,start,live=True)[0]
    future=mod.read_product(Fake({'v_gex_pin_gross':[{'symbol':'SENSEX','ts':T(3,56,0),'expiry_date':'x'}]}),card,start,live=True)[0]
    table=mod.read_product(Fake(view),tab,start,live=True)[0]
    return {'live_newest':live[0]==datetime(2026,12,14,3,55,5,tzinfo=U) and len(live[1])==1,'live_status':st=='OK','replay_none':replay is None,
            'empty_none':empty is None,'future_none':future is None,'table_unmoved':table==datetime(2026,12,14,3,50,5,tzinfo=U)}
r=e2(m); print('E2',r); assert all(r.values()), r
src=inspect.getsource(m)
for name,(old_,new_,want) in {
    'M-E2 no second read': ('    if not head and live and not is_daily(c):', '    if False:', 'live_newest'),
    'M-E2 second read in replay too': ('    if not head and live and not is_daily(c):', '    if not head and not is_daily(c):', 'replay_none'),
    'M-E2 always read up to the present': ("filters={**scope_filters(c), t: f\"lte.{bound}\"},\n                     order=t, ascending=False, limit=1)\n    if not head and live",
                                           "filters={**scope_filters(c), t: f\"lte.{_now().isoformat()}\"},\n                     order=t, ascending=False, limit=1)\n    if not head and live", 'table_unmoved'),
    'M-E2 the second read has no upper bound': ('t: f"lte.{_now().isoformat()}"},\n                         order=t', 't: "gte.2000-01-01T00:00:00+00:00"},\n                         order=t', 'future_none')}.items():
    assert src.count(old_)==1, (name, src.count(old_))
    mm=types.ModuleType('mut'); mm.__file__=m.__file__; exec(compile(src.replace(old_,new_),'mut','exec'),mm.__dict__)
    got=e2(mm); print(name,'-> failing',[k for k,v in got.items() if not v]); assert not got[want], name+' NOT CAUGHT'
print('S110 E2 PASS')
