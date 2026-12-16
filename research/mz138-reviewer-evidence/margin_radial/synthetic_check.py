"""Independent exhaustive synthetic check of the two-axis margin algorithm."""
import ast,itertools,json,random
from fractions import Fraction as F
from pathlib import Path
root=Path(__file__).resolve().parent
src=ast.parse((root/'replay_margin_radial.py').read_text());ns={'F':F}
exec(compile(ast.Module(body=[x for x in src.body if isinstance(x,ast.FunctionDef)],type_ignores=[]),'<functions>','exec'),ns)
rng=random.Random(56152026);n=300;multi=0;ties=0;positive=0
for i in range(n):
 H=[[(rng.randint(1,20),rng.randint(1,20)) for _ in range(rng.randint(1,4))] for _ in range(rng.randint(1,4))];W=[(rng.randint(1,35),rng.randint(1,35)) for _ in range(rng.randint(1,8))]
 joins={tuple(max(z[j] for z in combo) for j in range(2)) for combo in itertools.product(*H)}
 front=sorted(p for p in joins if not any(q!=p and all(a<=b for a,b in zip(q,p)) for q in joins))
 values={p:min(max(F(w[j],p[j]) for j in range(2)) for w in W) for p in front};g=max(values.values());opts=sorted(p for p,v in values.items() if v==g)
 a,b,k,_=ns['primary'](H,W);c,d,l=ns['independent'](H,W);assert (a,b,k)==(c,d,l)==(g,opts,len(front))
 multi+=len(front)>1;ties+=len(opts)>1
 if g>1:
  positive+=1;p=opts[0];e=(g-1)/(g+1);r=[2*g/(1+g)*x for x in p];assert ns['check_perturb'](H,W,r,e/2) and not ns['check_perturb'](H,W,r,e)
res={'status':'PASS','seed':56152026,'cases':n,'multiple_healthy_frontier_cases':multi,'tied_optimum_cases':ties,'positive_margin_cases':positive,'exact_comparison':'Exhaustive coherent exemplar products + both sweeps; direct half-margin and boundary checks on positive-margin cases.'}
print(json.dumps(res,indent=2));(root/'synthetic_QA.json').write_text(json.dumps(res,indent=2)+'\n')
