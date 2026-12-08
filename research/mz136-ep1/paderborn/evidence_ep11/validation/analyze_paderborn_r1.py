#!/usr/bin/env python3
"""R1 source-duration amendment; all scientific choices otherwise locked."""
from pathlib import Path
import csv, hashlib, json, math, sys
from fractions import Fraction
from collections import Counter
import numpy as np
from scipy.io import loadmat
from scipy.linalg import lstsq as qr_lstsq

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'results_R1';OUT.mkdir(exist_ok=True)
LOCK_SHA='34a62766b01778bd2c95858d3867930d684892fa85eaebec48235ca8adadb33c'
assert hashlib.sha256((ROOT/'ANALYSIS_LOCK.json').read_bytes()).hexdigest()==LOCK_SHA
AMENDMENT_SHA='00e8e86e6ea40ae68ab333cf8448c8afd1314b292efaac2560b97eafa86a5f2d'
assert hashlib.sha256((ROOT/'AMENDMENT_R1.json').read_bytes()).hexdigest()==AMENDMENT_SHA
CFG=json.loads((ROOT/'ANALYSIS_LOCK.json').read_text())
CHANNELS=CFG['representation']['channels'];CONTEXT=CFG['selection']['operating_context']
ROLES={'K001':'reference','K002':'calibration','K003':'held_healthy','KA04':'held_exclusion_only','KI04':'held_exclusion_only'}

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write_csv(name,rows):
 if not rows:return
 keys=list(dict.fromkeys(k for row in rows for k in row))
 with (OUT/name).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(rows)
def d2(a,b):return sum((int(x)-int(y))**2 for x,y in zip(a,b))
def dist(a,b):return tuple(d2(x,y) for x,y in zip(a,b))
def inside(v,r):return all(x<=y for x,y in zip(v,r))

def parse_mat(p):
 d=loadmat(p,simplify_cells=True)
 keys=[k for k in d if not k.startswith('__')]
 assert len(keys)==1 and keys[0]==p.stem,('MAT root',keys,p.stem)
 root=d[keys[0]];assert isinstance(root,dict)
 y=root['Y'];y=list(y) if isinstance(y,(list,np.ndarray)) else [y]
 channels={str(r['Name']):r for r in y}
 assert all(name in channels for name in CHANNELS),list(channels)
 values=[];metadata=[];indexes=[]
 for name in CHANNELS:
  row=channels[name];a=np.asarray(row['Data'],dtype=np.float64).reshape(-1)
  assert np.isfinite(a).all() and a.size>5
  values.append(a);metadata.append({k:str(v) for k,v in row.items() if k!='Data'})
  index=int(row['XIndex']);assert float(row['XIndex'])==index
  indexes.append(index)
 assert len(set(len(v) for v in values))==1
 assert len(set(indexes))==1,('inconsistent native time axes',indexes)
 axes=root['X'];axes=list(axes) if isinstance(axes,(list,np.ndarray)) else [axes]
 assert 1<=indexes[0]<=len(axes)
 t=np.asarray(axes[indexes[0]-1]['Data'],dtype=np.float64).reshape(-1)
 assert len(t)==len(values[0]) and np.isfinite(t).all() and (np.diff(t)>0).all()
 duration=float(t[-1]-t[0])
 assert 3.9<=duration<=4.1,('unexpected native-axis record duration',duration)
 return values,metadata

def extract():
 manifest=json.loads((ROOT/'RAW_ACQUISITION_MANIFEST.json').read_text())
 assert manifest['status']=='PASS' and manifest['source_recording_count']==100
 provenance={Path(r['saved_path']).name:r for r in manifest['members']}
 feats={};rows=[];qa=[]
 for bearing,role in ROLES.items():
  for repeat in range(1,21):
   name=f'{CONTEXT}_{bearing}_{repeat}.mat';p=ROOT/'raw'/bearing/name
   rec=provenance[name];record=dict(file=name,bearing=bearing,role=role,repeat=repeat,source_mat_sha256=rec['original_mat_sha256'],status='HOLD')
   try:
    assert sha(p)==rec['original_mat_sha256']
    signals,meta=parse_mat(p);coeff=[]
    for j,(ch,y) in enumerate(zip(CHANNELS,signals)):
     y=y-y.mean()
     A=np.column_stack([y[5-l:len(y)-l] for l in range(1,6)]);b=y[5:]
     c,_,rank,singular=np.linalg.lstsq(A,b,rcond=None)
     cc,_,rank2,_=qr_lstsq(A,b,cond=None,lapack_driver='gelsy')
     assert rank==rank2==5 and np.isfinite(c).all() and np.isfinite(cc).all(),('rank/finiteness',ch,rank,rank2)
     q=tuple(int(v) for v in np.rint(c*1e6));qq=tuple(int(v) for v in np.rint(cc*1e6))
     assert q==qq,('rounded solver mismatch',ch,q,qq)
     coeff.append(q)
     rows.append(dict(file=name,bearing=bearing,role=role,repeat=repeat,channel=ch,samples=len(y),nominal_source_sampling_hz=64000,raw_signal_sha256=hashlib.sha256(np.ascontiguousarray(signals[j],dtype='<f8').tobytes()).hexdigest(),**{f'ar{k+1}_q':v for k,v in enumerate(q)},**{f'ar{k+1}':float(v) for k,v in enumerate(c)},rank=int(rank),condition_2=float(singular[0]/singular[-1]),independent_solver_max_abs_difference=float(np.max(np.abs(c-cc))),native_channel_metadata=json.dumps(meta[j],sort_keys=True)))
    feats[name]=tuple(coeff);record.update(status='PASS',samples=len(signals[0]),channels=3)
   except Exception as e:record['error']=f'{type(e).__name__}: {e}'
   qa.append(record);print(name,record['status'],record.get('error',''),flush=True)
 write_csv('FEATURES.csv',rows);write_csv('FEATURE_ADMISSION.csv',qa)
 assert len(feats)==100 and all(r['status']=='PASS' for r in qa),'Incomplete primary feature admission; HOLD endpoints'
 return feats

def sweep(A,W):
 """Enumerate critical x/y; greatest safe z gives maximal count for each pair."""
 xs=sorted({0}|{v[0] for bag in A for v in bag})
 ys=sorted({0}|{v[1] for bag in A for v in bag})
 topz=max(v[2] for bag in A for v in bag)
 best=-1;optima={};scanned=0;safe=0
 for x in xs:
  wrongs=sorted((w[1],w[2]) for w in W if w[0]<=x)
  options=sorted((v[1],v[2],i) for i,bag in enumerate(A) for v in bag if v[0]<=x)
  wp=ap=0;z=topz;least=[None]*len(A)
  for y in ys:
   scanned+=1
   while wp<len(wrongs) and wrongs[wp][0]<=y:
    z=min(z,wrongs[wp][1]-1);wp+=1
   while ap<len(options) and options[ap][0]<=y:
    _,d,i=options[ap];least[i]=d if least[i] is None else min(least[i],d);ap+=1
   if z<0:continue
   safe+=1;mask=sum(1<<i for i,v in enumerate(least) if v is not None and v<=z)
   n=mask.bit_count()
   if n>best:best=n;optima={mask:(x,y,z)}
   elif n==best:optima.setdefault(mask,(x,y,z))
 for mask,r in optima.items():
  assert not any(inside(w,r) for w in W)
  assert mask==sum(1<<i for i,bag in enumerate(A) if any(inside(v,r) for v in bag))
 return {'ceiling':best,'optimal_masks':optima,'grid_points':scanned,'safe_grid_points':safe,'coordinate_counts':[len(xs),len(ys)]}

def maximal_corners(A,W):
 """Independent dual oracle: split/prune safe upper corners using every blocker."""
 upper=tuple(max(v[j] for bag in A for v in bag) for j in range(3))
 minimal=[]
 for w in sorted(set(W)):
  if not any(inside(u,w) for u in minimal):minimal.append(w)
 corners={upper};processed=0
 for w in minimal:
  updated=set()
  for u in corners:
   if not inside(w,u):updated.add(u);continue
   for j in range(3):
    if w[j]>0:
     q=list(u);q[j]=w[j]-1;updated.add(tuple(q))
  maximal=[]
  for u in sorted(updated,reverse=True):
   if not any(inside(u,v) for v in maximal):maximal.append(u)
  corners=set(maximal);processed+=1
 best=-1;opts={}
 for r in sorted(corners):
  assert not any(inside(w,r) for w in W),'Full unpruned exclusion witness failed'
  mask=sum(1<<i for i,bag in enumerate(A) if any(inside(v,r) for v in bag));n=mask.bit_count()
  if n>best:best=n;opts={mask:r}
  elif n==best:opts.setdefault(mask,r)
 return {'ceiling':best,'optimal_masks':opts,'maximal_corner_count':len(corners),'minimal_wrong_count':len(minimal),'all_wrong_count':len(W),'processed_wrong_vectors':processed}

def main():
 feats=extract()
 names=lambda b:[f'{CONTEXT}_{b}_{i}.mat' for i in range(1,21)]
 refs=names('K001');cal=names('K002')
 scales=tuple(max(d2(feats[u][j],feats[v][j]) for u in refs for v in refs) for j in range(3))
 assert all(s>0 for s in scales),'Unsupported zero channel scale'
 def score(name):
  scores=[max(Fraction(d,scales[j]) for j,d in enumerate(dist(feats[name],feats[r]))) for r in refs]
  q=min(scores);i=scores.index(q)
  return q,refs[i]
 cal_scores=[score(n)[0] for n in cal];lam=max(cal_scores);radii=tuple(lam*s for s in scales)
 assert lam>=0
 # Persist the fitted rule before evaluating held outcomes.
 model={'analysis_version':'R1_AMENDED','amendment_sha256':AMENDMENT_SHA,'analysis_lock_sha256':LOCK_SHA,'references':refs,'calibration':cal,'scale_exact':list(scales),'lambda_exact':str(lam),'radii_exact':[str(r) for r in radii],'lambda_float':float(lam),'calibration_scores_exact':[str(q) for q in cal_scores],'source_roles_disjoint':True}
 (OUT/'FROZEN_MODEL.json').write_text(json.dumps(model,indent=2)+'\n')
 decisions=[]
 for bearing in ['K003','KA04','KI04']:
  for name in names(bearing):
   q,witness=score(name);retain=q<=lam
   direct=any(inside(dist(feats[name],feats[r]),radii) for r in refs)
   assert retain==direct
   decisions.append(dict(file=name,bearing=bearing,role=ROLES[bearing],score_exact=str(q),score_float=float(q),threshold_exact=str(lam),decision='RETAIN_HEALTHY' if retain else 'REJECT',best_coherent_exemplar=witness,exact_score_direct_box_parity=True))
 write_csv('FROZEN_DECISIONS.csv',decisions)
 stats=[]
 for bearing in ['K003','KA04','KI04']:
  selected=[r for r in decisions if r['bearing']==bearing];ct=Counter(r['decision'] for r in selected)
  stats.append(dict(bearing=bearing,role=ROLES[bearing],physical_bearings=1,recordings=20,retained=ct['RETAIN_HEALTHY'],rejected=ct['REJECT']))
 write_csv('FROZEN_SUMMARY.csv',stats)
 healthy=names('K003');damage=names('KA04')+names('KI04')
 A=[tuple(dist(feats[n],feats[r]) for r in refs) for n in healthy]
 W=[dist(feats[n],feats[r]) for n in damage for r in refs]
 ledger=[]
 for role,ns in [('represented',healthy),('hard_exclusion',damage)]:
  for n in ns:
   for r in refs:
    v=dist(feats[n],feats[r]);ledger.append(dict(role=role,target=n,exemplar=r,d0=v[0],d1=v[1],d2=v[2]))
 write_csv('EXACT_DISTANCE_LEDGER.csv',ledger)
 primary=sweep(A,W);independent=maximal_corners(A,W)
 assert primary['ceiling']==independent['ceiling']
 assert set(primary['optimal_masks'])==set(independent['optimal_masks'])
 optimal=[]
 for mask,r in sorted(primary['optimal_masks'].items()):
  retained=[n for i,n in enumerate(healthy) if mask&(1<<i)]
  witnesses={n:refs[next(k for k,v in enumerate(A[i]) if inside(v,r))] for i,n in enumerate(healthy) if mask&(1<<i)}
  optimal.append(dict(mask=mask,retained_count=mask.bit_count(),radius=list(r),retained=retained,coherent_exemplar_witnesses=witnesses))
 audit={'primary_method':{k:v for k,v in primary.items() if k!='optimal_masks'},'independent_method':{k:v for k,v in independent.items() if k!='optimal_masks'},'exact_count_and_optimum_identity_parity':True,'healthy_targets':20,'coherent_options_per_target':20,'excluded_damage_records':40,'fixed_forbidden_distance_vectors':800,'all_optimal_sets':optimal,'interpretation':'Retrospective feasibility/retention oracle using held labels; not a fitted or deployed decision rule.'}
 (OUT/'EXACT_RETENTION_AUDIT.json').write_text(json.dumps(audit,indent=2)+'\n')
 summary={'study':'PADERBORN_NOMINAL_SPECIMEN_HOLDOUT_R1_AMENDED','amendment_sha256':AMENDMENT_SHA,'original_R0_status':'HOLD_source_duration_check','lock_sha256':LOCK_SHA,'source_files':100,'features':300,'feature_coordinates':1500,'reference_bearings':1,'calibration_bearings':1,'held_bearings':3,'held_recordings':60,'nominal_context':CONTEXT,'frozen_rule':model,'held_results':stats,'retrospective_ceiling':primary['ceiling'],'required_healthy_retention':20,'retrospective_optimum_identity_count':len(primary['optimal_masks']),'independent_oracle_parity':True,'new_field_collection':False,'complete_physical_uncertainty_calibration':False,'no_post_test_retuning':True}
 (OUT/'SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n')
 print(json.dumps(summary,indent=2),flush=True)

if __name__=='__main__':main()
