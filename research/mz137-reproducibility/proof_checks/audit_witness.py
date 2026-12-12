"""Fresh exact checks on EP8's archived UPC distances and synthetic fold sections."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import csv,json,random,math
from pathlib import Path
import hashlib
PUBLIC_INPUTS=Path(__file__).resolve().parents[2]/'mz135-ep10'/'figure_revision'/'figures'/'inputs'
EXPECTED={'upc_two_targets.csv': 'e67deeb06cd0b6d6a67bea66732a1ab31f0a7f3c125e3398f4bd4b8f308412eb', 'upc_grid_exact.csv': '6983471f842fe45857e2d264f68f27edfd8f3cd53de1b02162da763510ab2b59'}
def public_input(name):
    p=PUBLIC_INPUTS/name
    if hashlib.sha256(p.read_bytes()).hexdigest()!=EXPECTED[name]: raise ValueError('Public archived input identity mismatch: '+name)
    return p
p=public_input('upc_two_targets.csv')
rows=list(csv.DictReader(p.open()));A=[json.loads(r['correct']) for r in rows];W=[json.loads(r['wrong']) for r in rows];assert len(A)==2 and all(len(x)==40 for x in A) and all(len(x)==40 for x in W)
le=lambda a,b:all(x<=y for x,y in zip(a,b))
ledger={(int(r['exemplar_19']),int(r['exemplar_28'])):F(r['bottleneck_exact']) for r in csv.DictReader(public_input('upc_grid_exact.csv').open())}
values={}
for i,j in product(range(40),repeat=2):
 r=tuple(max(a,b) for a,b in zip(A[0][i],A[1][j]));values[i,j]=min(max(F(a,b) for a,b in zip(w,r)) for w in W[0]+W[1]);assert values[i,j]==ledger[i,j] and any(le(w,r) for w in W[0]+W[1])
G=max(values.values());assert G==F(118648728968511,119747212457750)
assert all(any(not any(le(w,a) for w in wbag) for a in abag) for abag,wbag in zip(A,W))
opts=[[a for a in bag if not any(b!=a and le(b,a) for b in bag)] for bag in A];assert list(map(len,opts))==[4,2]
for a,b in product(*opts):assert any(le(W[0][k],tuple(map(max,zip(a,b)))) for k in (3,7))
# Section test: exact integer 2D grid and all training-optimal safe pairs.
rng=random.Random(271828);cases=attempts=0
while cases<300 and attempts<20000:
 attempts+=1
 H=[[(rng.randrange(6),rng.randrange(6)) for _ in range(rng.randrange(1,4))] for _ in range(rng.randrange(1,4))];D=[[(rng.randrange(6),rng.randrange(6)) for _ in range(rng.randrange(1,4))] for _ in range(rng.randrange(1,4))];T=[[(rng.randrange(6),rng.randrange(6)) for _ in range(rng.randrange(1,4))] for _ in range(4)]
 acc=lambda B,r:frozenset(i for i,b in enumerate(B) if any(le(v,r) for v in b))
 full=[r for r in product(range(6),repeat=2) if len(acc(H,r))==len(H) and not acc(D,r)]
 if not full:continue
 # Clip at combined coordinate maxima, including held entries. Compare to complete grid.
 ymax=max(b for bag in H+D+T for _,b in bag);xs=sorted({0,*[a for bag in H+D+T for a,_ in bag]});en=[]
 for x in xs:
  L=max(min((b for a,b in bag if a<=x),default=math.inf) for bag in H)
  U=min(ymax,min((b-1 for bag in D for a,b in bag if a<=x),default=math.inf))
  if L<=U:en.extend([(x,L),(x,U)])
 truth={acc(T,r) for r in full};ends={acc(T,r) for r in en}
 assert min(map(len,truth))==min(map(len,ends)) and max(map(len,truth))==max(map(len,ends))
 assert set.intersection(*(set(x) for x in truth))==set.intersection(*(set(x) for x in ends)) and set.union(*(set(x) for x in truth))==set.union(*(set(x) for x in ends));cases+=1
print(json.dumps({'UPC_assignment_recheck':len(values),'all_blocked':True,'max_ratio':str(G),'attaining_assignments':[list(k) for k,v in values.items() if v==G],'deletion_singletons_feasible':2,'compact_blockers':8,'synthetic_full_optimum_section_checks':cases,'synthetic_attempts':attempts,'scope':'Archived measured-distance witness and synthetic endpoint method; not new physical measurements.'},indent=2))
