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
