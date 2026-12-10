import json, hashlib
v = {r['relname']: r for r in json.load(open('views_t22b.json'))}
ANCH = {
 'v_dex_repriced_zero': ("          GROUP BY s.symbol, s.ts, s.front_expiry\n        ), legs AS (",
                         "          GROUP BY s.symbol, s.ts, s.front_expiry\n         HAVING max(s.spot) > 0::numeric\n        ), legs AS ("),
 'v_gex_greeks_l2_leg': ("          GROUP BY s.symbol, s.ts, s.expiry_date\n        ), gate AS MATERIALIZED (",
                         "          GROUP BY s.symbol, s.ts, s.expiry_date\n         HAVING max(s.spot) > 0::numeric\n        ), gate AS MATERIALIZED ("),
 'v_iv_surface': ("          GROUP BY p_1.symbol, p_1.ts, p_1.expiry_date, p_1.leg\n        ), atm AS (",
                  "          GROUP BY p_1.symbol, p_1.ts, p_1.expiry_date, p_1.leg\n         HAVING max(p_1.spot) > 0::numeric\n        ), atm AS ("),
}
OPTS = {'v_gex_greeks_l2_leg': ' WITH (security_invoker=false)'}
for name, r in v.items():
    a, b = ANCH[name]
    assert r['body'].count(a) == 1, name
    opt = OPTS.get(name, '')
    open(f'live_{name}.sql','w').write(f"CREATE OR REPLACE VIEW public.{name}{opt} AS{r['body']}\n")
    open(f'orig_{name}.sql','w').write(f"CREATE OR REPLACE VIEW public.orig_{name} AS{r['body']}\n")
    open(f'new_{name}.sql','w').write(f"CREATE OR REPLACE VIEW public.{name}{opt} AS{r['body'].replace(a,b)}\n")
print("ok")
