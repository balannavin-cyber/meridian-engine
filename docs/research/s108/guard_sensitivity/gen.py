"""Generator for the guard-sensitivity study SQL. One statement per calendar month; read-only; each returns one JSON value."""
import sys, hashlib, datetime as dt
TPL = r"""
-- guard study, statement {n}: {a} to {b} (exclusive). Read-only. Returns one row, one JSON column.
with runs as (
  select run_id, symbol, expiry_date, ts, net_cr as st_net, n_map as st_nmap
  from public.gex_run_v2
  where rule_version = 'v2-1.2-gss' and ts >= '{a} 00:00+05:30' and ts < '{b} 00:00+05:30'
), legs as (
  select r.run_id, r.symbol, r.ts, r.st_net, r.st_nmap, g.dte,
         g.strike as k, g.spot as s, g.spot::float8 as sf,
         greatest(coalesce(g.oi_call, 0), 0)::float8 as oc,
         greatest(coalesce(g.oi_put, 0), 0)::float8 as op,
         case when g.gamma_call > 0 then g.gamma_call::float8 end as gc,
         case when g.gamma_put  > 0 then g.gamma_put::float8  end as gp,
         (abs(g.strike - g.spot) > 0.05 * g.spot) as far,
         abs(g.strike - g.spot) / g.spot as dist
  from runs r
  join public.gex_strike_snapshots g
    on g.run_id = r.run_id and g.expiry_date = r.expiry_date
  where g.strike > 0
), l2 as (
  select * from legs where oc + op > 0
), vx as (
  select l.*, v.v,
    case when l.gc is null then null
         when not l.far then l.gc
         when v.v = 'V0'  and l.gc > 5e-5 then null
         when v.v = 'VS1' and l.gc * l.sf > 1.2 then null
         when v.v = 'VS2' and l.gc * l.sf > 4.0 then null
         when v.v = 'VA'  then null
         else l.gc end as gcv,
    case when l.gp is null then null
         when not l.far then l.gp
         when v.v = 'V0'  and l.gp > 5e-5 then null
         when v.v = 'VS1' and l.gp * l.sf > 1.2 then null
         when v.v = 'VS2' and l.gp * l.sf > 4.0 then null
         when v.v = 'VA'  then null
         else l.gp end as gpv
  from l2 l cross join (values ('V0'), ('VN'), ('VS1'), ('VS2'), ('VA')) as v(v)
), sx as (
  select *,
    (gc is not null or gp is not null) as in_map,
    case when gcv is not null and gpv is not null then (gcv + gpv) / 2.0
         else coalesce(gcv, gpv) end as gs
  from vx
), sy as (
  select *, coalesce(gs * (oc - op) * sf * sf / 1e7, 0.0) as net,
            coalesce(gs * (oc + op) * sf * sf / 1e7, 0.0) as gross
  from sx
), rv as (
  select run_id, symbol, ts, v, min(dte) as dte, min(st_net) as st_net, min(st_nmap) as st_nmap,
    coalesce(sum(net) filter (where in_map), 0.0) as net,
    coalesce(sum(abs(net)) filter (where in_map), 0.0) as a,
    max(abs(net)) filter (where in_map) as mx,
    (array_agg(k order by abs(net) desc, abs(k - s) asc, k asc) filter (where in_map))[1] as peak,
    count(*) filter (where in_map) as nmap,
    coalesce(sum(gross) filter (where far), 0.0) as fgross,
    coalesce(sum(gross) filter (where not far), 0.0) as bgross,
    count(*) filter (where far and ((gc is not null and gcv is null) or (gp is not null and gpv is null))) as n_rm
  from sy group by run_id, symbol, ts, v
), cmp as (
  select x.run_id, x.symbol, x.ts, x.v, x.dte,
    (x.ts at time zone 'Asia/Kolkata')::date as d,
    case when (x.ts at time zone 'Asia/Kolkata')::time <  '09:15' then 'pre'
         when (x.ts at time zone 'Asia/Kolkata')::time >= '15:30' then 'post' else 'in' end as sess,
    case when x.dte <= 0 then 'd0' when x.dte <= 2 then 'd1_2' else 'd3p' end as dstr,
    x.net, x.a, x.peak, x.fgross, x.bgross, x.n_rm,
    b.net as net0, b.a as a0, b.peak as peak0, b.n_rm as n_rm0, b.nmap as nmap0, b.st_net, b.st_nmap,
    n.a as an, n.fgross as fgross_n, n.net as netn,
    case when x.a > 0 then x.mx / x.a end as top, case when b.a > 0 then b.mx / b.a end as top0,
    case when x.a > 0 then abs(x.net) / x.a end as z, case when b.a > 0 then abs(b.net) / b.a end as z0,
    case when x.symbol = 'NIFTY' then 50 else 100 end as step
  from rv x
  join rv b on b.run_id = x.run_id and b.symbol = x.symbol and b.v = 'V0'
  join rv n on n.run_id = x.run_id and n.symbol = x.symbol and n.v = 'VN'
), fl as (
  select *,
    (a > 0 and a0 > 0) as valid,
    (a > 0 and a0 > 0 and net <> 0 and net0 <> 0 and sign(net) <> sign(net0)) as flip,
    (a > 0 and a0 > 0 and peak <> peak0) as pk,
    case when a > 0 and a0 > 0 then abs(peak - peak0) / step end as pk_steps,
    (a > 0 and a0 > 0 and abs(top - top0) >= 0.05) as topmv,
    case when a > 0 and a0 > 0 and an > 0 then abs(net - net0) / an end as dn
  from cmp
), agg as (
  select d, symbol, sess, dstr, v,
    count(*) as n_runs,
    count(*) filter (where valid) as n_valid,
    count(*) filter (where flip) as n_flip,
    count(*) filter (where flip and z >= 0.05 and z0 >= 0.05) as n_flip_robust,
    count(*) filter (where pk) as n_peak,
    count(*) filter (where pk and pk_steps >= 2) as n_peak_2,
    count(*) filter (where pk and pk_steps >= 5) as n_peak_5,
    count(*) filter (where topmv) as n_top,
    count(*) filter (where dn >= 0.10) as n_net,
    count(*) filter (where valid and (flip or pk or topmv or dn >= 0.10)) as n_any,
    percentile_cont(0.5) within group (order by dn) as med_dn,
    count(*) filter (where n_rm <> n_rm0) as n_differs,
    count(*) filter (where z0 < 0.05) as n_nearzero0,
    sum(fgross) as far_gross, sum(fgross_n) as far_gross_n, sum(bgross) as band_gross,
    count(*) filter (where v = 'V0' and abs(net0 - st_net) > 1e-6 + 1e-9 * abs(st_net)) as c1_fail,
    count(*) filter (where v = 'V0' and nmap0 <> st_nmap) as c2_fail,
    count(*) filter (where v = 'VN' and n_rm0 = 0 and abs(net - net0) > 1e-9 * greatest(an, 1.0)) as c4_fail
  from fl group by d, symbol, sess, dstr, v
), c3 as (
  select symbol,
    case when dist <= 0.075 then 'b05_075' when dist <= 0.10 then 'b075_10' else 'b10p' end as bin,
    count(*) filter (where gc > 5e-5) + count(*) filter (where gp > 5e-5) as legs_above,
    count(*) filter (where gc is not null) + count(*) filter (where gp is not null) as legs_with_gamma,
    count(*) filter (where gc * sf > 1.2) + count(*) filter (where gp * sf > 1.2) as legs_above_s1,
    count(*) filter (where gc * sf > 4.0) + count(*) filter (where gp * sf > 4.0) as legs_above_s2
  from l2 where far group by 1, 2
)
select json_build_object(
  'statement', {n}, 'from', '{a}', 'to', '{b}',
  'runs', (select count(*) from runs),
  'runs_without_strike_rows', (select count(*) from runs r where not exists (select 1 from legs l where l.run_id = r.run_id)),
  'rows', (select coalesce(json_agg(row_to_json(agg) order by d, symbol, sess, dstr, v), '[]'::json) from agg),
  'c3', (select coalesce(json_agg(row_to_json(c3) order by symbol, bin), '[]'::json) from c3)
) as result;
"""
def months(a, b):
    cur = a
    while cur < b:
        nxt = (cur.replace(day=1) + dt.timedelta(days=32)).replace(day=1)
        yield cur, min(nxt, b); cur = min(nxt, b)
if __name__ == "__main__":
    a = dt.date.fromisoformat(sys.argv[1]); b = dt.date.fromisoformat(sys.argv[2]); out = sys.argv[3]
    for i, (x, y) in enumerate(months(a, b), 1):
        s = TPL.format(n=i, a=x.isoformat(), b=y.isoformat()).strip() + "\n"
        fn = f"{out}/{i:02d}_guard_{x.isoformat()}.sql"; open(fn, "w").write(s)
        print(fn, hashlib.sha256(s.encode()).hexdigest()[:12])
