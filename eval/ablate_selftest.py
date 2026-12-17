"""Paired ablation for Python + asserts: the same mutants of the same solutions, classified
with the selftest gate (pyt) and with every selftest() call stripped (plain py pipeline).
Proposed by the Phase 1 red-team. Usage: python3 eval/ablate_selftest.py
"""
import ast,json,random,sys,tempfile,collections
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,str(Path(__file__).resolve().parent))
from mutate import mutants
from langs import static_check, run_case, normalize
rows=[json.loads(l) for l in open('eval/results/mutation-pyt.jsonl')]
byws=collections.defaultdict(list)
for r in rows: byws[r['ws']].append(r)
class Strip(ast.NodeTransformer):
    def visit_Expr(self,n):
        c=n.value
        if isinstance(c,ast.Call) and isinstance(c.func,ast.Name) and c.func.id=='selftest': return ast.Pass()
        return n
jobs=[]
for ws,rs in byws.items():
    src=Path(ws,'solution.py').read_text()
    ms=mutants(src,'pyt'); random.Random(ws).shuffle(ms); ms=ms[:15]
    assert [d for d,_ in ms][:len(rs)]==[r['mutation'] for r in rs], ws
    for r,(d,m) in zip(rs,ms): jobs.append((r,m))
def stage(lang,p,td,vis,hid):
    if lang=='pyt':
        if not static_check('pyt',p,td/'b').ok: return 'static'
    for c in vis:
        ok,o,_=run_case('py',p,td,c['input'])
        if not ok or normalize(o)!=normalize(c['output']): return 'examples'
    for c in hid:
        ok,o,_=run_case('py',p,td,c['input'])
        if not ok or normalize(o)!=normalize(c['output']): return 'hidden'
    return 'equiv'
def go(j):
    r,m=j; t=r['task']
    vis=json.load(open(f'eval/cases/{t}/visible.json')); hid=json.load(open(f'eval/cases/{t}/hidden.json'))
    with tempfile.TemporaryDirectory() as td:
        td=Path(td); p=td/'solution.py'; p.write_text(m)
        a=stage('pyt',p,td,vis,hid)
        try:
            tr=ast.parse(m); tr=Strip().visit(tr); ast.fix_missing_locations(tr); q=td/'nost.py'; q.write_text(ast.unparse(tr))
            b=stage('py',q,td,vis,hid)
        except SyntaxError: b='syntax'
    return dict(r,rerun=a,noselftest=b)
with ThreadPoolExecutor(8) as ex, open('eval/results/mutation-pyt-paired.jsonl','w') as f:
    for o in ex.map(go,jobs): f.write(json.dumps(o)+'\n')
