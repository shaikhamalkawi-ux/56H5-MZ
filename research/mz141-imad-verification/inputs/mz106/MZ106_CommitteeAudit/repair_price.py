#!/usr/bin/env python3
"""Forced-inclusion cost of a record under the full-library UPC contract."""
import argparse,json,itertools
from pathlib import Path
import numpy as np
from identity_audit import read,write,ranked,min3

def main(root,retention,out):
    rows=[];witnesses=[]
    for ref in read(retention):
        case=ref['case']
        if not case.endswith('/all/held_plus_S3'):continue
        part='upc'+case.split('/')[1];records=[r for r in read(root/part/'distance_ledger.csv') if r['case']==case]
        A=[json.loads(r['correct']) for r in records if json.loads(r['correct'])];ids=[r['target'] for r in records if json.loads(r['correct'])];wrong=[(r['target'],i,w) for r in records for i,w in enumerate(json.loads(r['wrong']))];W=[r[2] for r in wrong]
        e,d=int(ref['epsilon_numerator']),int(ref['epsilon_denominator']);res=[]
        for tf,wf in [(d+e,d-e),(1,1),(d-e,d+e)]:
            a,w=ranked(A,W,tf,wf);cap=[max(v[j] for bag in a for v in bag) for j in range(3)];B=min3(w);cuts=[sorted({cap[j]}|{v[j]-1 for v in B if 0<v[j]<=cap[j]}) for j in range(2)];Wn=np.array(w);S=[]
            for x,y in itertools.product(*cuts):
                hit=Wn[(Wn[:,0]<=x)&(Wn[:,1]<=y),2];z=min(cap[2],int(hit.min())-1) if len(hit) else cap[2]
                if z>=0:S.append((x,y,z))
            R=np.column_stack([np.any(np.all(np.array(S)[:,None,:]>=np.array(bag)[None,:,:],axis=2),axis=1) for bag in a]);n=R.sum(axis=1);M=int(n.max());assert M==int(ref['nominal_ceiling'])
            res.append([int(n[R[:,i]].max()) if R[:,i].any() else -1 for i in range(len(A))])
        for i,k in enumerate(ids):
            lo,nom,hi=[v[i] for v in res];assert lo<=nom<=hi
            rows.append(dict(case=case,target=k,adverse_forced=lo,nominal_forced=nom,favorable_forced=hi,nominal_penalty=M-nom if nom>=0 else '',penalty_invariant=lo==hi))
            if hi==-1:
                # Exact individual obstruction at the favorable extreme; each true exemplar has a forbidden dominator.
                for j,a0 in enumerate(A[i]):
                    hits=[(t,k2,w) for t,k2,w in wrong if all((d+e)*w0<=(d-e)*a1 for w0,a1 in zip(w,a0))]
                    assert hits,(case,k,j)
                    t,k2,w=hits[0];witnesses.append(dict(case=case,target=k,true_option=j,blocking_record=t,blocking_wrong_option=k2,true_distance=json.dumps(a0,separators=(',',':')),wrong_distance=json.dumps(w,separators=(',',':')),epsilon_numerator=e,epsilon_denominator=d))
    write(out/'upc_forced_inclusion.csv',rows);write(out/'upc_impossible_exemplar_witnesses.csv',witnesses)
    print('records',len(rows),'invariant forced count',sum(r['penalty_invariant'] for r in rows),'impossible true options verified',len(witnesses))
    for r in rows:
        if r['nominal_penalty']!='' and r['nominal_penalty']>0 or r['nominal_forced']==-1:print(r)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('retention',type=Path);p.add_argument('out',type=Path);a=p.parse_args();main(a.root,a.retention,a.out)
