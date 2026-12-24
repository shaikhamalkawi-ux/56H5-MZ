"""Direct evaluation of archived attained exact margins and held decisions
using rebuilt integer ledgers, independent of the optimization search."""
from pathlib import Path
import json,sys,csv
import pandas as pd,numpy as np
from fractions import Fraction as F
sys.path.insert(0,'inputs/ottawa')
from independent_ottawa import GROUPS,ledger
from partial_maxsat import verify,le
P=Path('inputs/ottawa');R=P/'results';O=Path('results')
source={'ZERO_MEAN_FIXED':pd.read_csv(R/'MZ140_centered_features.csv'),'ORIGINAL_RAW':pd.read_csv(P/'inputs/original.csv'),'ACC15k':pd.read_csv(R/'MZ140_accelerometer_15kHz_features.csv')}
res=pd.concat([pd.read_csv(R/'MZ140_exact_folds.csv'),pd.read_csv(R/'MZ140_accelerometer_15kHz_folds.csv')])
res={(z.variant,z.scope,z.representation,int(z.held_bearing)):z for _,z in res.iterrows()}
rows=[]
for v in json.loads((R/'MZ140_exact_witnesses.json').read_text())+json.loads((R/'MZ140_accelerometer_15kHz_witnesses.json').read_text()):
 k=(v['variant'],v['scope'],v['representation'],v['held_bearing']);refrow=res[k];D=source[k[0]]
 ids=list(range(1,11))+list(range(16,21)) if k[1]=='load400_only' else list(range(1,21))
 b=k[3];ref=np.flatnonzero((D.stage==0)&D.bearing.isin(set(ids)-{b})).tolist();dam=np.flatnonzero((D.stage!=0)&D.bearing.isin(set(ids)-{b})).tolist();held=np.flatnonzero(D.bearing==b).tolist()
 assert D.file.iloc[ref].tolist()==v['reference_files'] and list(D.stage.iloc[held])==[0,1,2]
 groups=GROUPS[k[2]];assert groups==v['groups'];dist=ledger(D,ref,groups)
 H=[[dist[i,j,:].tolist() for j in range(len(ref)) if j!=idx] for idx,i in enumerate(ref)]
 W=[dist[i,j,:].tolist() for i in dam for j in range(len(ref))]
 p=[int(x) for x in v['corner']];r=[F(x) for x in v['margin_radii']];gamma=F(v['gamma'])
 assert len(verify(H,W,p))==len(H) and len(verify(H,W,r))==len(H)
 ratios=[]
 for wrong in W:
  if any(a==0 and w>0 for a,w in zip(p,wrong)):continue
  ratios.append(max([F(w,a) for a,w in zip(p,wrong) if a]+[F(0)]))
 assert min(ratios)==gamma==F(refrow.gamma_exact)
 assert r==[F(2)*gamma/(1+gamma)*a for a in p]
 for label,rad in [('min',p),('margin',r)]:
  dec=[any(le(dist[i,j,:],rad) for j in range(len(ref))) for i in held]
  assert int(dec[0])==int(refrow['held_H_'+label]) and 2-sum(dec[1:])==int(refrow['held_D_rej_'+label])
 rows.append(dict(variant=k[0],scope=k[1],representation=k[2],bearing=b,attained_exact_margin=True,minimum_radius_valid=True,maximum_margin_radius_valid=True,held_selector_parity=True))
assert len(rows)==82
pd.DataFrame(rows).to_csv(O/'ottawa_attained_witness_checks.csv',index=False)
print('PASS 82 exact attained margin and held selector witness checks')
