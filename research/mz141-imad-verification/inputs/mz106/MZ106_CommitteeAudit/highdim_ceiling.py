#!/usr/bin/env python3
"""Exact finite-ledger ceiling by bitset search over true-exemplar options.
No radius fitting for prospective use. Node cap yields an explicit interval, never an exact claim.
"""
import argparse,csv,json,itertools,heapq,hashlib
from pathlib import Path
from collections import defaultdict
import numpy as np

def read(p):
    with p.open() as f:return list(csv.DictReader(f))
def write(p,r):
    with p.open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(r[0]));w.writeheader();w.writerows(r)
def solve(A,W,limit=200000):
    m=len(W[0]) if W else len(A[0][0]);n=len(A);k=max([len(b) for b in A]+[1]);V=[];labels=[];root=0;first=sum(1<<(i*k) for i in range(n))
    for i,bag in enumerate(A):
        for j,a in enumerate(bag):V.append(tuple(a));labels.append((i,i*k+j));root|=1<<(i*k+j)
    def count(s):
        r=s
        for q in range(1,k):r|=s>>q
        return (r&first).bit_count()
    if any(not any(w) for w in W):return dict(lower=-1,upper=-1,exact=True,nodes=0,retained=[],radius=[0]*m)
    # For each wrong vector, bit masks of true exemplars that meet/exceed it on a positive channel.
    # If a mask is empty the corresponding wrong is never admitted, so omit the whole constraint.
    cons=[]
    for w in W:
        q=[]
        for j,v in enumerate(w):
            if v:q.append(sum(1<<b for a,(_,b) in zip(V,labels) if a[j]>=v))
        if q and all(q):cons.append(tuple(sorted(set(q))))
    cons=sorted(set(cons))
    def joins(s):return [max((a[j] for a,(_,b) in zip(V,labels) if s>>b&1),default=0) for j in range(m)]
    def witness(s):
        r=joins(s);assert not any(all(x<=y for x,y in zip(w,r)) for w in W)
        ids=[i for i,bag in enumerate(A) if any(all(x<=y for x,y in zip(a,r)) for a in bag)]
        assert len(ids)==count(s);return ids,r
    # Start with the valid zero vector; also use deterministic greedy feasible lower bound.
    beststate=sum(1<<b for a,(_,b) in zip(V,labels) if not any(a));best=count(beststate);H=[(-count(root),root)];seen={root};nodes=0
    while H and nodes<limit:
        neg,s=heapq.heappop(H);upper=-neg
        if upper<=best: return dict(lower=best,upper=best,exact=True,nodes=nodes,retained=witness(beststate)[0],radius=witness(beststate)[1])
        nodes+=1;choice=None;score=None
        for blocks in cons:
            if not all(s&b for b in blocks):continue
            cand=set(s&~b for b in blocks);children=[]
            # Drop a child contained in a larger child: all its feasible descendants remain reachable.
            for c in sorted(cand,key=lambda a:(-a.bit_count(),a)):
                if not any(c&~p==0 for p in children):children.append(c)
            cts=[count(c) for c in children];z=(max(cts),sum(v==max(cts) for v in cts),len(children))
            if score is None or z<score:score=z;choice=children
            if score[0]<=best:break
        if choice is None:
            ids,r=witness(s);best=upper;beststate=s
            return dict(lower=best,upper=best,exact=True,nodes=nodes,retained=ids,radius=r)
        for c in choice:
            z=count(c)
            if z>best and c not in seen:seen.add(c);heapq.heappush(H,(-z,c))
    ub=max(best,-H[0][0] if H else best);ids,r=witness(beststate)
    return dict(lower=best,upper=ub,exact=best==ub,nodes=nodes,retained=ids,radius=r)
def main(root,out):
    out.mkdir(parents=True,exist_ok=True);rng=np.random.default_rng(10602);qa={'bruteforce':0,'witness_checks':0,'cases':0};rows=[]
    for _ in range(400):
        n=int(rng.integers(1,6));m=int(rng.integers(1,5));A=[rng.integers(0,5,(int(rng.integers(1,4)),m)).tolist() for _ in range(n)];W=rng.integers(0,5,(int(rng.integers(1,6)),m)).tolist();r=solve(A,W)
        cap=[max(a[j] for b in A for a in b) for j in range(m)];M=-1
        for x in itertools.product(*[range(v+1) for v in cap]):
            if any(all(a<=b for a,b in zip(w,x)) for w in W):continue
            M=max(M,sum(any(all(a<=b for a,b in zip(v,x)) for v in bag) for bag in A))
        assert r['exact'] and r['lower']==M,(A,W,r,M);qa['bruteforce']+=1
    cases=defaultdict(list)
    for x in read(root/'lj/distance_ledger.csv'):cases[x['case']].append(x)
    for case,rec in cases.items():
        # Retain all inherited cases as-is. Also evaluate strict withheld-cut rejection for every union.
        for contract in (['inherited_location','excluded_cut'] if case.endswith('/union') else ['inherited_location']):
            A=[];W=[];ids=[]
            for x in rec:
                a=json.loads(x['correct']);w=json.loads(x['wrong']);W.extend(w)
                if contract=='excluded_cut' and x['target'].startswith('3:'):W.extend(a)
                elif a:A.append(a);ids.append(x['target'])
            r=solve(A,W,limit=100000)
            if r['lower']>=0:
                assert not any(all(x<=y for x,y in zip(w,r['radius'])) for w in W)
                assert sum(any(all(x<=y for x,y in zip(a,r['radius'])) for a in bag) for bag in A)==r['lower'];qa['witness_checks']+=1
            row=dict(case=case,contract=contract,represented=len(A),wrong_vectors=len(W),lower=r['lower'],upper=r['upper'],exact=r['exact'],nodes=r['nodes'],retained_ids=json.dumps([ids[i] for i in r['retained']],separators=(',',':')),radius=json.dumps(r['radius'],separators=(',',':')))
            rows.append(row);qa['cases']+=1;print(case,contract,len(A),r['lower'],r['upper'],r['nodes'],flush=True)
            write(out/'lj_highdim_ceiling.csv',rows)
    qa['exact_cases']=sum(x['exact'] for x in rows);(out/'highdim_qa.json').write_text(json.dumps(qa,indent=2)+'\n');print(qa,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('out',type=Path);a=p.parse_args();main(a.root,a.out)
