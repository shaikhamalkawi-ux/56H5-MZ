"""Exact synthetic counterexample search for EP8 finite-ledger statements.
Not a replay of measured signals or an automated proof. Python stdlib only.
"""
from itertools import product, combinations
from fractions import Fraction as F
from math import inf
import random,json
from pathlib import Path

def le(a,b):return all(x<=y for x,y in zip(a,b))
def safe(r,W):return not any(le(w,r) for w in W)
def retained(r,A):return frozenset(i for i,bag in enumerate(A) if any(le(a,r) for a in bag))
def minim(X):
 X=set(X);return {x for x in X if not any(y!=x and le(y,x) for y in X)}
def maxim(X):
 X=set(X);return {x for x in X if not any(y!=x and le(x,y) for y in X)}
def sub(X):
 X=list(X);return [frozenset(c) for k in range(len(X)+1) for c in combinations(X,k)]
def direct(A,W,m):
 # A nonnegative real radius can be replaced by the largest ledger value <= it,
 # independently on each axis, preserving all comparisons. No Pareto recursion.
 V=[v for b in A for v in b]+list(W)
 grid=product(*[sorted({0,*[v[j] for v in V]}) for j in range(m)])
 rays=[r for r in grid if safe(r,W)]
 masks={retained(r,A) for r in rays}
 fam=set().union(*(set(sub(T)) for T in masks)) if masks else set()
 n=max(map(len,masks),default=-1)
 return rays,masks,fam,n

def scale(A,W,a,b):return [tuple(tuple(a*x for x in v) for v in bag) for bag in A],tuple(tuple(b*x for x in v) for v in W)
def frontier(A,W,m):
 P={(0,)*m} if safe((0,)*m,W) else set()
 for bag in A:
  P=minim(r for p in P for a in bag if safe(r:=tuple(map(max,zip(p,a))),W))
 return P

def corners(A,W,m):
 u=tuple(max((v[j] for bag in A for v in bag),default=0) for j in range(m));U={u}
 for w in W:
  out=set()
  for v in U:
   if not le(w,v):out.add(v);continue
   for j in range(m):
    if w[j]>0:out.add(v[:j]+(w[j]-1,)+v[j+1:])
  U=maxim(out)
 return U,u

def gamma(A,W,m):
 # All full joins, no pruned recursion.
 P={tuple(max((v[j] for v in choice),default=0) for j in range(m)) for choice in product(*A)}
 return max(min((max(F(wj,pj) if pj else inf if wj else F(0) for wj,pj in zip(w,p)) for w in W),default=inf) for p in P)

qa=dict(nominal=0,prop1=0,prop2=0,prop3=0,family=0,singleton=0,uniform=0,boundary=0,degenerate={"gamma_zero":0,"gamma_one":0,"gamma_inf":0,"empty_true":0,"zero_forbidden":0},failures=[])
def check(A,W,m,full=False):
 # Empty bags designate exclusion-only, not missing represented labels.
 A=[tuple(b) for b in A if b];W=tuple(W)
 rays,masks,fam,n=direct(A,W,m); allr=[r for r in rays if len(retained(r,A))==len(A)]
 P=frontier(A,W,m);assert P==minim(allr),(A,W,P,allr)
 qa['prop1']+=1
 U,u=corners(A,W,m)
 # Independent full integer grid for upper corners, including w_j-1.
 box=[r for r in product(*(range(v+1) for v in u)) if safe(r,W)]
 assert U==maxim(box),(A,W,U,maxim(box))
 ufam=set().union(*(set(sub(retained(r,A))) for r in U)) if U else set()
 assert ufam==fam and max((len(retained(r,A)) for r in U),default=-1)==n
 qa['prop2']+=1;qa['nominal']+=1
 if all(len(b)==1 for b in A):
  p=tuple(max((b[0][j] for b in A),default=0) for j in range(m)); assert safe(p,W)==bool(P);qa['singleton']+=1
 G=gamma(A,W,m);assert (G>1)==bool(P)
 for k,cond in [('gamma_zero',G==0),('gamma_one',G==1),('gamma_inf',G==inf),('empty_true',not A),('zero_forbidden',(0,)*m in W)]:qa['degenerate'][k]+=int(cond)
 es={F(0),F(1,2)}
 if full:
  es|={F(1,10),F(9,10)}
 if G not in (0,inf):
  c=abs(1-G)/(1+G);es|={c,c/2,(c+1)/2}
 for e in sorted(es):
  loA,loW=scale(A,W,1+e,1-e);hiA,hiW=scale(A,W,1-e,1+e)
  lr,lm,lf,ln=direct(loA,loW,m);hr,hm,hf,hn=direct(hiA,hiW,m)
  assert (ln==len(A))==((1-e)*G>1+e)
  assert (hn==len(A))==((1+e)*G>1-e)
  assert lf<=fam<=hf and ln<=n<=hn
  if ln==hn and ln>=0:
   assert {t for t in lf if len(t)==ln}<={t for t in fam if len(t)==n}<={t for t in hf if len(t)==hn}
  # Uniform feasibility check: explicitly enforce BOTH extremes on a single r.
  V=[v for b in loA for v in b]+list(loW)+[v for b in hiA for v in b]+list(hiW)
  uniform=any(safe(r,loW) and safe(r,hiW) and len(retained(r,loA))==len(A) and len(retained(r,hiA))==len(A) for r in product(*[sorted({0,*[v[j] for v in V]}) for j in range(m)]))
  assert uniform==(ln==len(A));qa['uniform']+=1
  qa['prop3']+=1;qa['family']+=1
  if G not in (0,inf) and e==abs(1-G)/(1+G):qa['boundary']+=1

for m,pts in [(2,list(product(range(2),repeat=2))),(1,[(0,),(1,),(2,)])]:
 for A1,A2,W in product(sub(pts),repeat=3):check([A1,A2],W,m)
rng=random.Random(20261211)
for _ in range(160):
 m=rng.choice([2,3]);v=lambda:tuple(rng.randrange(5) for _ in range(m));A=[tuple(v() for _ in range(rng.randrange(1,4))) for _ in range(rng.randrange(1,4))];W=tuple(v() for _ in range(rng.randrange(5)));check(A,W,m,True)
# Published equal-count counterexample and exact UPC boundary fraction.
A=[((10,40),),((40,10),)];W=((30,30),(41,10));e=F(1,10)
a,b=scale(A,W,1+e,1-e);c,d=scale(A,W,1-e,1+e)
_,_,lf,ln=direct(a,b,2);_,_,nf,nn=direct(A,W,2);_,_,hf,hn=direct(c,d,2)
assert ln==nn==hn==1 and lf!=hf
G=F(118648728968511,119747212457750);critical=(1-G)/(1+G)
assert (1+critical)*G==1-critical
qa['published_counterexample']='PASS';qa['UPC_boundary_exact']=str(critical);qa['UPC_boundary_pct']=float(100*critical)
qa['scope']='Synthetic finite ledgers; not measured raw replay or proof of novelty.'
print(json.dumps(qa,indent=2))
