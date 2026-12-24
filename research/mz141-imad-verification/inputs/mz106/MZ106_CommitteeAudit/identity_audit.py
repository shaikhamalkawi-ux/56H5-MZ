#!/usr/bin/env python3
"""Retrospective retention-set audit; never fit or deploy bounds. Integer arithmetic."""
import argparse,csv,json,itertools,bisect,hashlib
from pathlib import Path
from collections import defaultdict
import numpy as np

def read(path):
    with path.open() as f:return list(csv.DictReader(f))
def write(path,rows):
    with path.open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def min3(points):
    # independent 3D skyline, arbitrary-precision integer inputs
    out=[]; ys=[]; zs=[]
    for x,y,z in sorted(set(map(tuple,points))):
        i=bisect.bisect_right(ys,y)-1
        if i>=0 and zs[i]<=z:continue
        i=bisect.bisect_left(ys,y);k=i
        while k<len(ys) and zs[k]>=z:k+=1
        ys[i:k]=[y];zs[i:k]=[z];out.append((x,y,z))
    return out
def max3(points):return sorted(tuple(-v for v in q) for q in min3([tuple(-v for v in p) for p in points]))
def ranked(A,W,tf,wf):
    # All scaling and sorting on Python integers, not floating point.
    av=[[(tuple(tf*v for v in p)) for p in bag] for bag in A];wv=[tuple(wf*v for v in p) for p in W]
    vals=[sorted({0}|{p[j] for bag in av for p in bag}|{p[j] for p in wv}) for j in range(3)]
    maps=[{x:i for i,x in enumerate(v)} for v in vals]
    def rank(p):return tuple(maps[j][p[j]] for j in range(3))
    return [[rank(p) for p in bag] for bag in av],[rank(p) for p in wv]
def maskset(A,points):
    if not points:return -1,set(),set(),0
    P=np.array(points,dtype=np.int64); R=np.zeros((len(P),len(A)),dtype=bool)
    for j,a in enumerate(A):
        if a:R[:,j]=np.any(np.all(P[:,None,:]>=np.array(a)[None,:,:],axis=2),axis=1)
    counts=R.sum(axis=1);m=int(counts.max())
    def enc(row):return sum(1<<int(j) for j in np.flatnonzero(row))
    return m,{enc(row) for row in R[counts==m]},set(np.flatnonzero(R.any(axis=0)).tolist()),len(points)
def solve(A,W,tf=1,wf=1,grid=False):
    A,W=ranked(A,W,tf,wf); B=min3(W);cap=tuple(max((p[j] for a in A for p in a),default=0) for j in range(3));U=[cap]
    # Method 1: split forbidden orthants, then remove dominated upper corners.
    for w in B:
        C=[]
        for u in U:
            if all(x<=y for x,y in zip(w,u)):
                C.extend(u[:j]+(w[j]-1,)+u[j+1:] for j in range(3) if w[j]>0)
            else:C.append(u)
        U=max3(C)
    # Method 2: sweep all two-dimensional critical cuts with raw (unpruned) wrong vectors.
    # For each x,y retain maximal safe z; all maximum-retention record sets occur here.
    cut=[sorted({cap[j]}|{w[j]-1 for w in B if 0<w[j]<=cap[j]}) for j in range(2)]
    BW=np.array(W,dtype=np.int64).reshape(-1,3);S=[]
    for x,y in itertools.product(*cut):
        b=BW[(BW[:,0]<=x)&(BW[:,1]<=y),2];z=min(cap[2],int(b.min())-1) if len(b) else cap[2]
        if z>=0:S.append((x,y,z))
    p=maskset(A,U);s=maskset(A,S)
    assert p[:3]==s[:3] and U==max3(S)
    if grid:
        # Method 3: full integer-grid brute force, no skyline or sweep.
        safe=[r for r in itertools.product(*[range(c+1) for c in cap]) if not any(all(v<=t for v,t in zip(w,r)) for w in W)]
        assert p[:3]==maskset(A,safe)[:3]
    return p[:3],len(S),len(U)
def status(i,O,possible):
    if not O:return 'NO_SAFE_BOUND'
    hit=[bool(q&(1<<i)) for q in O]
    return 'MANDATORY' if all(hit) else 'OPTIONAL' if any(hit) else 'SUBOPTIMAL_ONLY' if i in possible else 'IMPOSSIBLE'
def main(root,retention,out):
    out.mkdir(parents=True,exist_ok=True); rows=[];records=[];families=[];qa={'cases':0,'endpoint_solvers_agree':0,'synthetic_grid_cases':0,'synthetic_nested_checks':0,'real_count_matches':0}
    for ref in read(retention):
        case=ref['case'];part='upc'+case.split('/')[1];r=[x for x in read(root/part/'distance_ledger.csv') if x['case']==case]
        A=[json.loads(x['correct']) for x in r if json.loads(x['correct'])];ids=[x['target'] for x in r if json.loads(x['correct'])];W=[w for x in r for w in json.loads(x['wrong'])]
        n,q=int(ref['epsilon_numerator']),int(ref['epsilon_denominator']);res=[];sz=[]
        for t,w in [(q+n,q-n),(1,1),(q-n,q+n)]:
            v,s,u=solve(A,W,t,w);res.append(v);sz.append((s,u));qa['endpoint_solvers_agree']+=1
        (m0,o0,p0),(m1,o1,p1),(m2,o2,p2)=res
        assert [m0,m1,m2]==[int(ref[k]) for k in ['adverse_ceiling','nominal_ceiling','favorable_ceiling']];qa['real_count_matches']+=3
        assert p0<=p1<=p2
        assert m0==m1==m2>=0 and o0<=o1<=o2
        ss=[[status(i,o,p) for i in range(len(ids))] for _,o,p in res]
        for i,k in enumerate(ids):
            records.append(dict(case=case,target=k,adverse=ss[0][i],nominal=ss[1][i],favorable=ss[2][i],mandatory_all_ledgers=ss[2][i]=='MANDATORY',possible_optimal_every_ledger=ss[0][i] in ['MANDATORY','OPTIONAL'],possible_optimal_any_ledger=ss[2][i] in ['MANDATORY','OPTIONAL'],impossible_every_ledger=ss[2][i]=='IMPOSSIBLE'))
        for label,(m,o,p) in zip(['adverse','nominal','favorable'],res):
            for mask in sorted(o):families.append(dict(case=case,scenario=label,retained_count=m,retained_ids=json.dumps([k for i,k in enumerate(ids) if mask>>i&1],separators=(',',':'))))
        row=dict(case=case,n=len(ids),ceiling=m1,adverse_optimal_sets=len(o0),nominal_optimal_sets=len(o1),favorable_optimal_sets=len(o2),optimal_family_invariant=o0==o2,all_four_statuses_invariant=ss[0]==ss[2],nominal_mandatory=ss[1].count('MANDATORY'),nominal_optional=ss[1].count('OPTIONAL'),nominal_suboptimal_only=ss[1].count('SUBOPTIMAL_ONLY'),nominal_impossible=ss[1].count('IMPOSSIBLE'),robust_mandatory=ss[2].count('MANDATORY'),robust_never_optimal=ss[2].count('SUBOPTIMAL_ONLY')+ss[2].count('IMPOSSIBLE'),robust_impossible=ss[2].count('IMPOSSIBLE'),sweep_points=sum(s for s,u in sz))
        rows.append(row);qa['cases']+=1;print(case, m1,len(o0),len(o1),len(o2),row['nominal_mandatory'],row['nominal_impossible'],flush=True)
    # Independent exhaustive test of exact set identities, including zero vectors and empty safe set.
    rng=np.random.default_rng(10601)
    for _ in range(300):
        A=[rng.integers(0,5,(int(rng.integers(1,4)),3)).tolist() for _ in range(int(rng.integers(1,6)))];W=rng.integers(0,5,(int(rng.integers(1,6)),3)).tolist();R=[]
        for t,w in [(5,3),(1,1),(3,5)]:
            v,_,_=solve(A,W,t,w,grid=True);R.append(v);qa['synthetic_grid_cases']+=1
        (m0,o0,p0),(m1,o1,p1),(m2,o2,p2)=R
        assert m0<=m1<=m2 and p0<=p1<=p2
        if m0==m2 and m0>=0:assert o0<=o1<=o2;qa['synthetic_nested_checks']+=1
    # Explicit counterexample: invariant maximum count does not imply invariant retained IDs.
    A=[[(10,40,0)],[(40,10,0)]];W=[(30,30,0),(41,10,0)]
    R=[solve(A,W,t,w,grid=True)[0] for t,w in [(11,9),(1,1),(9,11)]]
    assert [r[0] for r in R]==[1,1,1] and R[0][1]=={1} and R[1][1]==R[2][1]=={1,2}
    qa['counterexample_pass']=True;qa['optimal_family_invariant_cases']=sum(r['optimal_family_invariant'] for r in rows);qa['status_invariant_cases']=sum(r['all_four_statuses_invariant'] for r in rows);qa['record_case_rows']=len(records);qa['optimal_set_rows']=len(families)
    write(out/'upc_identity_summary.csv',rows);write(out/'upc_record_identity.csv',records);write(out/'upc_optimal_families.csv',families);(out/'identity_qa.json').write_text(json.dumps(qa,indent=2)+'\n');print(qa,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('retention',type=Path);p.add_argument('out',type=Path);a=p.parse_args();main(a.root,a.retention,a.out)
