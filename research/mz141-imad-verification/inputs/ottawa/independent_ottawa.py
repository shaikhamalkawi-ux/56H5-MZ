"""MZ140 independent raw replay and exact finite-corner audit.
Usage: python independent_ottawa.py --raw raw --archived original.csv --out audit
Raw inputs: V5 source CSVs (DOI 10.17632/y2px5tg92h.5), named as in the dataset.
No held outcome enters reference construction, scaling, candidate generation, or margin choice.
"""
import argparse, bisect, hashlib, json, math, time
from fractions import Fraction as F
from pathlib import Path
import numpy as np
import pandas as pd

NAMES=['Accelerometer','Acoustic']
SUFFIX=['rms','kurtosis','band_0_1000','band_1000_5000','band_5000_10000','band_10000_20000']
FEATURES=[f'{x}_{s}' for x in NAMES for s in SUFFIX]
GROUPS={'summed_2D':[list(range(6)),list(range(6,12))],
        'bands_2D':[list(range(2,6)),list(range(8,12))],
        'bands_8D':[[j] for j in [2,3,4,5,8,9,10,11]],
        'refined_12D':[[j] for j in range(12)]}
BANDS=[(0,1000),(1000,5000),(5000,10000),(10000,20000)]
def hashfile(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()

def extract_raw(arch,raw_dir):
    rows=[];check=[]
    for _,r in arch.iterrows():
        f=raw_dir/r.file
        sha=hashfile(f); assert sha==r.sha256,(f,sha,r.sha256)
        df=pd.read_csv(f); assert len(df)==420000 and list(df)==['Accelerometer','Acoustic','Speed','Load','Temperature Difference']
        assert np.isfinite(df.to_numpy()).all()
        n=len(df);freq=np.fft.rfftfreq(n,1/42000)
        result={k:r[k] for k in ['file','bearing','stage','source_state','samples','sha256']}
        lod=df.Load.to_numpy();spd=df.Speed.to_numpy()
        result.update(load_first=float(lod[0]),speed_first=float(spd[0]))
        detail={**result,'load_nonzero_count':int(np.count_nonzero(lod)),'speed_nonzero_count':int(np.count_nonzero(spd)),
                'load_matches_source':bool(lod[0]==(0 if r.source_state=='B' else 400))}
        for name in NAMES:
            x=df[name].to_numpy(dtype=np.float64); mu=x.mean();z=x-mu
            v=np.mean(z*z); raw_v=np.mean(x*x); rms=np.sqrt(v)
            # One-sided rectangular-window periodogram energy, centered before FFT.
            spec=np.abs(np.fft.rfft(z))**2/n**2;spec[1:-1]*=2
            energie=[float(spec[(freq>a)&(freq<=b)].sum()) for a,b in BANDS]
            fvals=[rms,float(np.mean(z**4)/v**2)]+energie
            for su,val in zip(SUFFIX,fvals):result[name+'_'+su]=val
            detail.update({name+'_mean':float(mu),name+'_raw_rms':float(np.sqrt(raw_v)),
                           name+'_centered_rms':float(rms),name+'_DC_percent':float(100*mu*mu/raw_v),
                           name+'_parseval_abs_relative_error':float(abs(spec.sum()-v)/v),
                           name+'_archive_rms_relative_error':float(abs(rms-r[name+'_rms'])/rms),
                           name+'_archive_kurt_relative_error':float(abs(fvals[1]-r[name+'_kurtosis'])/fvals[1])})
        rows.append(result);check.append(detail)
        if len(rows)%10==0:print('raw replay',len(rows),'of',len(arch),flush=True)
    return pd.DataFrame(rows),pd.DataFrame(check)

def pareto(A):
    A=np.unique(A,axis=0)
    if len(A)<2:return A
    keep=[]
    for q in sorted(A.tolist(),key=lambda x:(sum(x),x)):
        if not any(np.all(k<=q) for k in keep):keep.append(np.array(q,dtype=np.int32))
    return np.stack(keep) if keep else np.empty((0,A.shape[1]),np.int32)

class Search:
    """Exact ordinal branch and bound; each state is a coordinatewise maximum.
    At target g>=1 search for corner p with every h attained and for every w
    some coordinate g*p_j < w_j.  Finite rank cuts use arbitrary-size integers.
    A failed exhaustive search certifies nonexistence for the finite ledger.
    """
    def __init__(self,H,W):
        self.m=len(W[0]);self.W=W
        self.levels=[sorted({0,*[int(q[j]) for h in H for q in h]}) for j in range(self.m)]
        self.H=[pareto(np.array([[bisect.bisect_left(self.levels[j],int(q[j])) for j in range(self.m)] for q in h],dtype=np.int32)) for h in H]
        self.nodes=0;self.calls=0
    def actual(self,p):return [self.levels[j][v] for j,v in enumerate(p)]
    def gamma(self,corner):
        p=self.actual(corner);out=None
        for w in self.W:
            if any(pj==0 and wj>0 for pj,wj in zip(p,w)):continue
            vals=[F(wj,pj) for pj,wj in zip(p,w) if pj]
            val=max(vals,default=F(0))
            if out is None or val<out:out=val
        return out # None = +infinity
    def decision(self,g,limit=500000):
        self.calls+=1
        n,d=g.numerator,g.denominator
        cuts=[]
        for w in self.W:
            c=[bisect.bisect_left(self.levels[j],(int(x)*d+n-1)//n) for j,x in enumerate(w)]
            if all(cj<len(self.levels[j]) for j,cj in enumerate(c)):cuts.append(c)
        W=pareto(np.array(cuts,dtype=np.int32)) if cuts else np.empty((0,self.m),np.int32)
        def safe(Q):
            if not len(W):return np.ones(len(Q),dtype=bool)
            return ~np.any(np.all(Q[:,None,:]>=W[None,:,:],axis=2),axis=1)
        H=[h[safe(h)] for h in self.H]
        if any(len(h)==0 for h in H):return None,'singleton_blocked',0
        memo=set();nodes=0
        def dfs(p):
            nonlocal nodes
            key=tuple(p.tolist())
            if key in memo:return None
            nodes+=1
            if nodes>limit:raise TimeoutError('exhaustive search node cap')
            # Choose the unsatisfied healthy target with fewest safe expansions.
            best=None
            for h in H:
                if np.any(np.all(h<=p,axis=1)):continue
                Q=np.maximum(h,p)
                Q=Q[safe(Q)]
                if not len(Q):memo.add(key);return None
                if best is None or len(Q)<len(best):
                    best=Q
                    if len(best)==1:break
            if best is None:return p
            best=pareto(best)
            for q in best:
                answer=dfs(q)
                if answer is not None:return answer
            memo.add(key)
            return None
        try:
            p=dfs(np.zeros(self.m,np.int32))
        except TimeoutError:
            self.nodes+=nodes;return None,'node_cap',nodes
        self.nodes+=nodes
        return p,('feasible' if p is not None else 'joint_infeasible'),nodes

def ledger(D,reference,groups):
    # Exact integer micro-log features.  Population variance in development
    # healthy references; rescale each group by an exact common positive factor.
    X=np.rint(np.log(D[FEATURES].to_numpy(float))*1e6).astype(np.int64).astype(object)
    n=len(reference)
    v=[int(n*sum(int(X[i,j])**2 for i in reference)-sum(int(X[i,j]) for i in reference)**2) for j in range(12)]
    assert min(v)>0
    A=np.empty((len(D),n,len(groups)),dtype=object)
    for g,cols in enumerate(groups):
        l=math.lcm(*(v[j] for j in cols));weight=[l//v[j] for j in cols]
        for i in range(len(D)):
            for k,r in enumerate(reference):
                A[i,k,g]=sum((int(X[i,j])-int(X[r,j]))**2*w for j,w in zip(cols,weight))
    return A

def exact_opt(s,p,archived_eps):
    g=s.gamma(p)
    if g is None:return p,g,'unbounded'
    # Archived reported margin merely seeds search.  A strict-improvement
    # exhaustive search at the final exact ratio certifies global optimality.
    if archived_eps is not None and archived_eps>0.01:
        e=F(str(round(archived_eps-0.01,4)))/100
        trial=(1+e)/(1-e)
        if trial>g:
            q,status,_=s.decision(trial)
            if q is not None:
                p=q;g=s.gamma(p)
                if g is None:return p,g,'unbounded'
    # First ask whether the current exact ratio is globally optimal.
    for i in range(40):
        q,status,_=s.decision(g)
        if status=='node_cap':return p,g,'unresolved_optimum'
        if q is None:return p,g,'exact_global'
        g2=s.gamma(q)
        if g2 is None:return q,g2,'unbounded'
        assert g2>g
        p,g=q,g2
        if i==3:
            # Accelerate with exact rational bisection of epsilon.
            low=(g-1)/(g+1);high=F(1)
            for _ in range(14):
                mid=(low+high)/2;target=(1+mid)/(1-mid)
                z,st,_=s.decision(target)
                if st=='node_cap':break
                if z is None:high=mid
                else:
                    new=s.gamma(z)
                    if new is None:return z,new,'unbounded'
                    assert new>g
                    p,g=z,new;low=(g-1)/(g+1)
    return p,g,'unresolved_optimum'

def benchmark(D,variant,old_folds,optimize=True):
    out=[];witnesses=[]
    for scope in ['load400_only','all']:
        ids=list(range(1,21)) if scope=='all' else list(range(1,11))+list(range(16,21))
        for rep,groups in GROUPS.items():
            for b in ids:
                reference=np.flatnonzero((D.stage==0)&D.bearing.isin(set(ids)-{b})).tolist()
                damage=np.flatnonzero((D.stage!=0)&D.bearing.isin(set(ids)-{b})).tolist()
                held=np.flatnonzero(D.bearing==b).tolist()
                A=ledger(D,reference,groups)
                H=[[A[i,k,:].tolist() for k in range(len(reference)) if k!=j] for j,i in enumerate(reference)]
                W=[A[i,k,:].tolist() for i in damage for k in range(len(reference))]
                s=Search(H,W);p,status,nodes=s.decision(F(1))
                row={'variant':variant,'scope':scope,'representation':rep,'held_bearing':b,'fault_class':D.loc[(D.bearing==b)&(D.stage==1),'source_state'].iloc[0],
                     'status':status,'feasible':p is not None,'optimum_status':'not_applicable','gamma_exact':'','margin_percent':None,'held_H_min':None,'held_D_rej_min':None,'held_H_margin':None,'held_D_rej_margin':None,'nodes':0,'calls':0}
                if p is not None:
                    eps=old_folds.get((variant,scope,rep,b))
                    p,g,ost=exact_opt(s,p,eps) if optimize else (p,s.gamma(p),'feasible_witness')
                    row['optimum_status']=ost
                    pp=s.actual(p);row['gamma_exact']='inf' if g is None else str(g)
                    row['margin_percent']=100.0 if g is None else float(100*(g-1)/(g+1))
                    # Infinite gamma: zero-coordinates give strict rejection; use 2*p
                    # (finite radius). All positive dimensions, if any, can double.
                    m=F(2) if g is None else 2*g/(1+g)
                    rr=[m*q for q in pp]
                    # For positive corner calculations, acceptance and strict exclusion
                    # of complete healthy/rival development lists checked independently.
                    assert all(any(all(x<=y for x,y in zip(q,pp)) for q in h) for h in H)
                    assert all(any(x>y for x,y in zip(q,pp)) for q in W)
                    assert all(any(all(x<=y for x,y in zip(q,rr)) for q in h) for h in H)
                    assert all(any(x>y for x,y in zip(q,rr)) for q in W)
                    for radii,tag in [(pp,'min'),(rr,'margin')]:
                        decisions=[any(all(x<=y for x,y in zip(A[i,k,:],radii)) for k in range(len(reference))) for i in held]
                        assert len(held)==3 and list(D.stage.iloc[held])==[0,1,2]
                        row['held_H_'+tag]=int(decisions[0]);row['held_D_rej_'+tag]=int(not decisions[1])+int(not decisions[2])
                        row['held_D_false_'+tag]=','.join(D.file.iloc[i] for i,accept in zip(held[1:],decisions[1:]) if accept)
                    witnesses.append({'variant':variant,'scope':scope,'representation':rep,'held_bearing':b,'corner':[str(x) for x in pp],'gamma':row['gamma_exact'],'margin_radii':[str(x) for x in rr],'groups':groups,'reference_files':D.file.iloc[reference].tolist(),'optimum_status':ost})
                row['nodes']=s.nodes;row['calls']=s.calls;out.append(row)
            subset=out[-len(ids):]
            print(variant,scope,rep,'feasible',sum(z['feasible'] for z in subset),'of',len(ids),'exact opt',sum(z['optimum_status'] in ['exact_global','unbounded'] for z in subset),'nodes',sum(z['nodes'] for z in subset),flush=True)
    return pd.DataFrame(out),witnesses

def summarize(x):
    r=[]
    for key,g in x.groupby(['variant','scope','representation'],sort=False):
        f=g[g.feasible]
        r.append(dict(zip(['variant','scope','representation'],key)) | {'folds':len(g),'feasible':len(f),'indeterminate':int((g.status=='node_cap').sum()),'exact_optimum':int(f.optimum_status.isin(['exact_global','unbounded']).sum()),'median_margin_percent':f.margin_percent.median() if len(f) else None,'held_H_min':int(f.held_H_min.sum()),'held_D_rej_min':int(f.held_D_rej_min.sum()),'held_H_margin':int(f.held_H_margin.sum()),'held_D_rej_margin':int(f.held_D_rej_margin.sum()),'H_evaluated':len(f),'D_evaluated':2*len(f),'nodes':int(g.nodes.sum())})
    return pd.DataFrame(r)

def main():
    p=argparse.ArgumentParser();p.add_argument('--raw',type=Path,required=True);p.add_argument('--archived',type=Path,required=True);p.add_argument('--old-folds',type=Path);p.add_argument('--old-zero-mean',type=Path);p.add_argument('--out',type=Path,required=True);p.add_argument('--only-extract',action='store_true');p.add_argument('--no-opt',action='store_true');a=p.parse_args()
    a.out.mkdir(exist_ok=True,parents=True)
    orig=pd.read_csv(a.archived);assert orig.file.nunique()==60 and len(orig)==60
    feature_path=a.out/'MZ140_centered_features.csv'
    audit_path=a.out/'MZ140_raw_replay.csv'
    if not feature_path.exists() or not audit_path.exists():
        center,audit=extract_raw(orig,a.raw);center.to_csv(feature_path,index=False);audit.to_csv(audit_path,index=False)
    else:center=pd.read_csv(feature_path);audit=pd.read_csv(audit_path)
    assert audit.load_matches_source.all()
    print('Raw SHA checks: 60/60. Source nominal load verified in first row; max nonzero entries:',audit.load_nonzero_count.max(), 'speed:',audit.speed_nonzero_count.max(),flush=True)
    if a.old_zero_mean:
        prev=pd.read_csv(a.old_zero_mean).set_index('file').loc[center.file,FEATURES].to_numpy()
        now=center[FEATURES].to_numpy()
        delta=np.abs(now-prev)/np.maximum(np.abs(now),1e-300)
        print('Center features independently reconstructed; max relative difference with saved MZ139:',float(delta.max()),flush=True)
        pd.DataFrame({'feature':FEATURES,'max_rel_error':delta.max(axis=0),'archived_vs_center_max_rel_error':np.max(np.abs(orig[FEATURES].to_numpy()-now)/np.abs(now),axis=0)}).to_csv(a.out/'MZ140_feature_comparison.csv',index=False)
    if a.only_extract:return
    old={}
    if a.old_folds:
        f=pd.read_csv(a.old_folds)
        for r in f.itertuples(index=False,name=None):
            old[(r[0],r[1],r[2],r[3])]=r[8]
    rows=[];wit=[]
    # Evaluate the confirmed centered representation first.
    for D,var in [(center,'ZERO_MEAN_FIXED'),(orig,'ORIGINAL_RAW')]:
        f,w=benchmark(D,var,old,not a.no_opt);rows.append(f);wit+=w
        x=pd.concat(rows,ignore_index=True)
        x.to_csv(a.out/'MZ140_exact_folds.csv',index=False);summarize(x).to_csv(a.out/'MZ140_exact_summary.csv',index=False)
        (a.out/'MZ140_exact_witnesses.json').write_text(json.dumps(wit,indent=2))
    print(summarize(x).to_string(index=False),flush=True)
if __name__=='__main__':main()
