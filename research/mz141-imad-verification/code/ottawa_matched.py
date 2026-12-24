"""Independent SAT rerun of all 315 Ottawa folds and matched held cohort.
Only archived processed features; excludes entire held specimen before
constructing reference scales/constraints. Test exact margin upper bound too.
"""
from pathlib import Path
import sys,time,json
from fractions import Fraction as F
import pandas as pd,numpy as np
sys.path.insert(0,'inputs/ottawa')
from independent_ottawa import GROUPS,ledger
from partial_maxsat import encode,decide,atleast,verify
P=Path('inputs/ottawa');R=P/'results';out=Path('results')
common=list(range(1,11))+list(range(16,21))
def q(A,W,d):
 base,L,Y,size=encode(A,W,d)
 s,reason,rad,ids,sec=decide(base+'\n(assert '+atleast(Y,len(Y))+')',L,Y,False,30000)
 if s==1:assert len(verify(A,W,rad))==len(A)
 return s,reason,sec,size
def main():
 archive=pd.concat([pd.read_csv(R/'MZ140_exact_folds.csv'),pd.read_csv(R/'MZ140_accelerometer_15kHz_folds.csv')],ignore_index=True)
 assert len(archive)==315 and not archive.duplicated(['variant','scope','representation','held_bearing']).any()
 ds={'ZERO_MEAN_FIXED':pd.read_csv(R/'MZ140_centered_features.csv'),'ORIGINAL_RAW':pd.read_csv(P/'inputs/original.csv'),'ACC15k':pd.read_csv(R/'MZ140_accelerometer_15kHz_features.csv')}
 result=[]
 for _,r in archive.iterrows():
  D=ds[r.variant];b=int(r.held_bearing);scope=r.scope
  assert len(D)==60 and all(D.groupby('bearing').size()==3)
  ids=common if scope=='load400_only' else list(range(1,21));rep=r.representation;groups=GROUPS[rep]
  ref=np.flatnonzero((D.stage==0)&D.bearing.isin(set(ids)-{b})).tolist();dam=np.flatnonzero((D.stage!=0)&D.bearing.isin(set(ids)-{b})).tolist()
  assert not D.bearing.iloc[ref+dam].eq(b).any()
  start=time.perf_counter();dist=ledger(D,ref,groups)
  H=[[dist[i,k,:].tolist() for k in range(len(ref)) if k!=j] for j,i in enumerate(ref)]
  W=[dist[i,k,:].tolist() for i in dam for k in range(len(ref))]
  s,re,sec,size=q(H,W,len(groups));agree=s!=0 and (s==1)==bool(r.feasible)
  upper='NA';t2=0
  if s==1 and r.optimum_status=='exact_global':
   g=F(r.gamma_exact)
   # At gamma*, strict additional slack would require g*p < a wrong
   # threshold in at least one coordinate for each rival. SAT query is exactly
   # the feasibility of this strict contract at g*. UNSAT = no higher gamma.
   H2=[[[g.numerator*x for x in p] for p in a] for a in H]
   W2=[[g.denominator*x for x in w] for w in W]
   s2,re2,t2,_=q(H2,W2,len(groups));upper={1:'SAT',-1:'UNSAT',0:'HOLD'}[s2]
  rec=dict(variant=r.variant,scope=scope,representation=rep,bearing=b,development_bearings=len(ref),true_options=sum(map(len,H)),rival_options=len(W),dimension=len(groups),status={1:'SAT',-1:'UNSAT',0:'HOLD'}[s],expected_feasible=bool(r.feasible),agrees=agree,margin_strict_upper=upper,seconds=sec,margin_seconds=t2,total_seconds=time.perf_counter()-start,reason=re,**size)
  result.append(rec)
  if len(result)%20==0:print('folds',len(result),flush=True);pd.DataFrame(result).to_csv(out/'ottawa_independent_sat.csv',index=False)
 pd.DataFrame(result).to_csv(out/'ottawa_independent_sat.csv',index=False)
 assert all(r['agrees'] for r in result) and all(r['margin_strict_upper'] in ('NA','UNSAT') for r in result)
 K=['variant','representation','held_bearing']
 cols=K+['fault_class','status','feasible','optimum_status','held_H_min','held_D_rej_min','held_H_margin','held_D_rej_margin']
 R1=archive[(archive.scope=='load400_only')&archive.held_bearing.isin(common)][cols]
 R2=archive[(archive.scope=='all')&archive.held_bearing.isin(common)][cols]
 m=R1.merge(R2,on=K,suffixes=('_restricted','_expanded'),validate='1:1')
 assert len(m)==135 and (m.fault_class_restricted==m.fault_class_expanded).all()
 m['development_bearings_restricted']=14;m['development_bearings_expanded']=19
 m.to_csv(out/'ottawa_matched_folds.csv',index=False)
 summ=[]
 for k,g in m.groupby(K[:2]):
  a=g.feasible_restricted;b=g.feasible_expanded
  summ.append(dict(variant=k[0],representation=k[1],paired=len(g),both_feasible=int((a&b).sum()),restricted_only=int((a&~b).sum()),expanded_only=int((~a&b).sum()),neither=int((~a&~b).sum())))
 pd.DataFrame(summ).to_csv(out/'ottawa_matched_summary.csv',index=False)
 print(pd.DataFrame(summ).to_string(index=False));print('PASS',len(result),'feasibility comparisons,',sum(r['margin_strict_upper']=='UNSAT' for r in result),'strict margin upper-bound checks')
if __name__=='__main__':main()
