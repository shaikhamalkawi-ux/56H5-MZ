"""Independent second-pass finite-ledger audit. Python standard library only.
Usage: python independent_audit.py (from a repository clone with historical UPC inputs)
Tests synthetic ledgers and archived distance vectors, not raw signals.
"""
import csv, json, hashlib, itertools, math, sys
from pathlib import Path
from fractions import Fraction as F
from itertools import product, combinations
from pathlib import Path
import hashlib
PUBLIC_INPUTS=Path(__file__).resolve().parents[2]/'mz135-ep10'/'figure_revision'/'figures'/'inputs'
EXPECTED={'upc_two_targets.csv': 'e67deeb06cd0b6d6a67bea66732a1ab31f0a7f3c125e3398f4bd4b8f308412eb', 'upc_grid_exact.csv': '6983471f842fe45857e2d264f68f27edfd8f3cd53de1b02162da763510ab2b59'}
def public_input(name):
    p=PUBLIC_INPUTS/name
    if hashlib.sha256(p.read_bytes()).hexdigest()!=EXPECTED[name]: raise ValueError('Public archived input identity mismatch: '+name)
    return p
def le(a,b): return all(x<=y for x,y in zip(a,b))
def safe(r,W):return not any(le(w,r) for w in W)
def retain(r,A):return frozenset(i for i,bag in enumerate(A) if any(le(a,r) for a in bag))
def grid(A,W,m):
    # critical coordinates from ALL occurrences; arbitrary rational entries
    pts=[p for bag in A for p in bag]+list(W)
    return product(*(sorted({0,*[p[j] for p in pts]}) for j in range(m)))
def family(A,W,m):
    out=set()
    for r in grid(A,W,m):
        if safe(r,W):
            R=retain(r,A)
            out.update(frozenset(c) for n in range(len(R)+1) for c in combinations(R,n))
    return out
def opts(fam):
    k=max(map(len,fam),default=-1)
    return k,{t for t in fam if len(t)==k}
def scale(A,W,eps,adverse):
    a,w=(1+eps,1-eps) if adverse else (1-eps,1+eps)
    return [[tuple(a*v for v in p) for p in bag] for bag in A],[tuple(w*v for v in p) for p in W]
def ratio(w,p):return max((F(wj,pj) if pj else (math.inf if wj else F(0))) for wj,pj in zip(w,p))
def joins(A,m):return [tuple(max((p[j] for p in choice),default=0) for j in range(m)) for choice in product(*A)]
def gamma(A,W,m):return max(min((ratio(w,p) for w in W),default=math.inf) for p in joins(A,m))
counts={'synthetic_ledgers':0,'perturbation_endpoint_tests':0,'critical_equalities':0,'compact_witness_pairs':0}
# Exhaustively enumerate two nonempty option bags on the binary 2D domain,
# and all forbidden subsets, including the empty set and the zero vector.
pts=list(product(range(2),repeat=2)); bags=[tuple(c) for n in range(1,len(pts)+1) for c in combinations(pts,n)]
wrongs=[tuple(c) for n in range(len(pts)+1) for c in combinations(pts,n)]
for b1,b2,W in product(bags,bags,wrongs):
    A=[b1,b2]; G=gamma(A,W,2); fam=family(A,W,2)
    assert (opts(fam)[0]==2)==(G>1)
    # Direct real critical-coordinate enumeration vs finite integer maximal corner formula.
    u=tuple(max(p[j] for b in A for p in b) for j in range(2)); rs=[r for r in product(*(range(x+1) for x in u)) if safe(r,W)]
    upper=[r for r in rs if not any(q!=r and le(r,q) for q in rs)]
    assert max((len(retain(r,A)) for r in upper),default=-1)==opts(fam)[0]
    counts['synthetic_ledgers']+=1
    es={F(0),F(1,10),F(1,2)}
    if G!=math.inf and G>0:
        e=abs(G-1)/(G+1)
        if e<1:es.add(e);counts['critical_equalities']+=1
    for e in es:
        fm=family(*scale(A,W,e,True),2); fp=family(*scale(A,W,e,False),2)
        assert fm<=fam<=fp
        assert (opts(fm)[0]==2)==((1-e)*G>1+e)
        assert (opts(fp)[0]==2)==((1+e)*G>1-e)
        if opts(fm)[0]==opts(fp)[0]:assert opts(fm)[1]<=opts(fam)[1]<=opts(fp)[1]
        counts['perturbation_endpoint_tests']+=1
# Independent measured distance-ledger verification; compare every saved cell.
D=public_input('upc_two_targets.csv'); rows=list(csv.DictReader(D.open())); A=[json.loads(r['correct']) for r in rows]; wrong=[json.loads(r['wrong']) for r in rows]; W=wrong[0]+wrong[1]
G=gamma(A,W,3); E=(1-G)/(1+G)
assert G==F(118648728968511,119747212457750)
assert E==F(1098483489239,238395941426261)
ref=list(csv.DictReader(public_input('upc_grid_exact.csv').open())); expected={(int(r['exemplar_19']),int(r['exemplar_28'])):F(r['bottleneck_exact']) for r in ref}; assert len(expected)==1600
winners=[]; blockers=[]
for i,j in product(range(40),repeat=2):
    p=tuple(max(a,b) for a,b in zip(A[0][i],A[1][j])); score=min(ratio(w,p) for w in W)
    assert score==expected[i,j] and score<=1
    if score==G:winners.append([i,j])
    assert any(le(w,p) for w in W)
    # Direct endpoint test at exact transition, no floating comparison.
    assert any(le(tuple((1+E)*v for v in w),tuple((1-E)*v for v in p)) for w in W)
    counts['compact_witness_pairs']+=1
# Above the boundary the maximizing join becomes feasible, at equality it is not.
for i,j in winners:
    p=tuple(max(a,b) for a,b in zip(A[0][i],A[1][j])); e=E+F(1,1000000)
    assert safe(tuple((1-e)*v for v in p),[tuple((1+e)*v for v in w) for w in W])
# A separate constructed example: same unique optimum, different individual feasibility.
A2=[[(10,0)],[(10,0)],[(0,10)]]; W2=[(1,1),(0,11)]; e=F(1,10)
fm=family(*scale(A2,W2,e,True),2); fp=family(*scale(A2,W2,e,False),2)
assert opts(fm)==opts(fp)==(2,{frozenset({0,1})}) and frozenset({2}) not in fm and frozenset({2}) in fp
# Group count differs from ordinary point count; no measured claim.
A3=[[(1,0),(2,0),(3,0),(4,0)],[(0,1)],[(0,2)]]; W3=[(1,1)]
assert opts(family(A3,W3,2))[0]==2
pointmax=max((sum(le(p,r) for b in A3 for p in b) for r in grid(A3,W3,2) if safe(r,W3)))
assert pointmax==4
counts.update({'UPC_gamma':str(G),'UPC_boundary':str(E),'UPC_boundary_percent':float(100*E),'UPC_maximizers':winners,'same_optimum_different_individual_feasibility':'PASS','point_count_vs_target_count':'PASS','scope':'Archived UPC distances and exhaustive constructed binary 2D ledgers; no raw measurement replay.'})
print(json.dumps(counts,indent=2))
