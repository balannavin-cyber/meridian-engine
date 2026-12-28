"""S90_CHILD_RUN — offline test for core.execution_log.log_child_run (no network: requests is stubbed)."""
import sys; sys.path.insert(0, '.')
import core.execution_log as el

calls = []
class R:  # minimal response
    status_code = 201; text = ''
class Stub:
    @staticmethod
    def post(url, **kw): calls.append(('POST', kw['json'])); return R()
    @staticmethod
    def patch(url, **kw): calls.append(('PATCH', kw['json'], kw['params'])); return R()
el.requests = Stub
el._SUPABASE_URL, el._SUPABASE_KEY = 'https://example.invalid', 'k'

# 1. successful extra-expiry leg -> opening row + final row, both carrying the leg's run_id and product
el.log_child_run('ingest_option_chain_local.py', 'NIFTY', 'rid-2', 'option_chain_snapshots', 412, notes='extra expiry 2026-10-13')
(op, body), (op2, fin, prm) = calls[0], calls[1]
assert op == 'POST' and body['run_id'] == 'rid-2' and body['product'] == 'option_chain_snapshots:NIFTY' and body['kind'] == 'run', body
assert op2 == 'PATCH' and fin['exit_reason'] == 'SUCCESS' and fin['actual_writes'] == {'option_chain_snapshots': 412}, fin
assert fin['contract_met'] is True and fin['run_id'] == 'rid-2' and prm['invocation_id'] == f"eq.{body['invocation_id']}", fin
print('PASS success leg', fin['status'])

# 2. empty leg -> DATA_ERROR row, exit_code 1, error recorded
calls.clear()
el.log_child_run('ingest_option_chain_local.py', 'SENSEX', 'rid-3', 'option_chain_snapshots', 0, error='0 rows extracted')
fin = calls[1][1]
assert fin['exit_reason'] == 'DATA_ERROR' and fin['exit_code'] == 1 and fin['error_message'] == '0 rows extracted', fin
print('PASS empty leg', fin['status'])

# 3. ledger unreachable -> never raises
class Boom:
    @staticmethod
    def post(*a, **k): raise ConnectionError('down')
    patch = post
el.requests = Boom
el.log_child_run('ingest_option_chain_local.py', 'NIFTY', 'rid-4', 'option_chain_snapshots', 1)
print('PASS ledger down does not raise')

# 4. the ingest logs a child row for each extra-expiry outcome, read with ast (FX-65 / TD-S110-NEW-11).
#    Exactly three call sites, each named by its reason and by the branch it sits in:
#      zero_rows  error="0 rows extracted", count 0, under `if not _rows:`
#      oi_guard   error=f"S110_OI_GUARD: ...", count 0, under an `if` that tests _x_stale (daf03ab)
#      captured   no error, count len(_rows), not under any `if` inside the leg loop
#    All three must sit inside the extra-expiry leg loop `for _ed in ...`.
#    A text count of 2 stood here until daf03ab added the OI-guard call; it then failed on main
#    from 15 Dec with its error discarded by run_offline.sh. Mutants below: each call removed,
#    a fourth added, two reasons swapped -- each must fail the check.
import ast, copy

WANT = ['captured', 'oi_guard', 'zero_rows']

def _reason(call, parents):
    if not (call.args and isinstance(call.args[0], ast.Constant)
            and call.args[0].value == 'ingest_option_chain_local.py' and len(call.args) >= 5):
        return 'unrecognised'
    err = next((k.value for k in call.keywords if k.arg == 'error'), None)
    n = call.args[4]
    node, branch, in_leg_loop = call, None, False
    while node in parents:            # climb to the extra-expiry leg loop `for _ed in ...`
        par = parents[node]
        if isinstance(par, ast.For) and ast.unparse(par.target) == '_ed':
            in_leg_loop = True; break
        if branch is None and isinstance(par, ast.If) and node in par.body:
            branch = ast.unparse(par.test)   # nearest `if` inside the loop whose BODY holds the call
        node = par
    if not in_leg_loop:
        return 'unrecognised'
    zero = isinstance(n, ast.Constant) and n.value == 0
    if err is None:
        ok = (ast.unparse(n) == 'len(_rows)' and branch is None)
        return 'captured' if ok else 'unrecognised'
    text = ast.unparse(err)
    if isinstance(err, ast.Constant) and err.value == '0 rows extracted':
        return 'zero_rows' if (zero and branch == 'not _rows') else 'unrecognised'
    if 'S110_OI_GUARD' in text:
        return 'oi_guard' if (zero and branch is not None and '_x_stale' in branch) else 'unrecognised'
    return 'unrecognised'

def child_reasons(tree):
    parents = {c: p for p in ast.walk(tree) for c in ast.iter_child_nodes(p)}
    return sorted(_reason(c, parents) for c in ast.walk(tree)
                  if isinstance(c, ast.Call) and isinstance(c.func, ast.Name) and c.func.id == 'log_child_run')

def _calls(tree):
    parents = {c: p for p in ast.walk(tree) for c in ast.iter_child_nodes(p)}
    out = []
    for c in ast.walk(tree):
        if isinstance(c, ast.Call) and isinstance(c.func, ast.Name) and c.func.id == 'log_child_run':
            stmt = c
            while not isinstance(stmt, ast.stmt):
                stmt = parents[stmt]
            out.append((c, stmt, parents[stmt]))
    return out

tree = ast.parse(open('ingest_option_chain_local.py').read())
got = child_reasons(tree)
assert got == WANT, f'child-run call sites {got}, want exactly {WANT}'
print('PASS three child-run call sites by reason', got)

caught = 0
for i in range(3):                                   # M-REMOVE-i: each call removed
    t = copy.deepcopy(tree)
    c, stmt, par = _calls(t)[i]
    for field in ('body', 'orelse', 'finalbody'):
        lst = getattr(par, field, None)
        if isinstance(lst, list) and stmt in lst:
            lst[lst.index(stmt)] = ast.Pass()
    assert child_reasons(t) != WANT, f'mutant remove {i} not caught'; caught += 1
t = copy.deepcopy(tree)                              # M-FOURTH: a fourth call added beside one
c, stmt, par = _calls(t)[0]
for field in ('body', 'orelse', 'finalbody'):
    lst = getattr(par, field, None)
    if isinstance(lst, list) and stmt in lst:
        lst.insert(lst.index(stmt), copy.deepcopy(stmt)); break
assert child_reasons(t) != WANT, 'mutant fourth call not caught'; caught += 1
t = copy.deepcopy(tree)                              # M-SWAP: the two error reasons swapped
errs = [k for c, _, _ in _calls(t) for k in c.keywords if k.arg == 'error']
assert len(errs) == 2, errs
errs[0].value, errs[1].value = errs[1].value, errs[0].value
assert child_reasons(t) != WANT, 'mutant swapped reasons not caught'; caught += 1
print(f'PASS mutants caught {caught}/5')
print('CHILD RUN ALL PASS')
