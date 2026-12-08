#!/usr/bin/env python3
"""Replay the prespecified computations from the saved AR integer ledger.

This is derived-data replay, not re-extraction of AR coefficients from signals.
The two supplied oracle algorithms are re-executed; this script is not counted
as a third independent mathematical implementation.
"""
from pathlib import Path
from fractions import Fraction
import csv, hashlib, json
from analyze_paderborn_r1 import sweep, maximal_corners

ROOT=Path(__file__).resolve().parent
R=ROOT/'results_R1'
LOCK_SHA='34a62766b01778bd2c95858d3867930d684892fa85eaebec48235ca8adadb33c'
assert hashlib.sha256((ROOT/'ANALYSIS_LOCK.json').read_bytes()).hexdigest()==LOCK_SHA
cfg=json.loads((ROOT/'ANALYSIS_LOCK.json').read_text())
channels=cfg['representation']['channels'];ctx=cfg['selection']['operating_context']
def rows(name):
 with (R/name).open(newline='') as f:return list(csv.DictReader(f))
def names(b):return [f'{ctx}_{b}_{i}.mat' for i in range(1,21)]
def distance(a,b):
 return tuple(sum((x-y)**2 for x,y in zip(u,v)) for u,v in zip(a,b))
def inside(a,b):return all(x<=y for x,y in zip(a,b))
data={}
for row in rows('FEATURES.csv'):
 key=(row['file'],row['channel']);assert key not in data
 data[key]=tuple(int(row[f'ar{k}_q']) for k in range(1,6))
assert len(data)==300
features={name:tuple(data[name,ch] for ch in channels)
          for b in ['K001','K002','K003','KA04','KI04'] for name in names(b)}
refs=names('K001');cal=names('K002')
scale=tuple(max(distance(features[u],features[v])[j] for u in refs for v in refs) for j in range(3))
assert all(s>0 for s in scale)
def score(n):
 return min(max(Fraction(v,s) for v,s in zip(distance(features[n],features[r]),scale)) for r in refs)
lam=max(score(n) for n in cal);radius=tuple(lam*s for s in scale)
stored=json.loads((R/'FROZEN_MODEL.json').read_text())
assert stored['references']==refs and stored['calibration']==cal
assert stored['scale_exact']==list(scale)
assert Fraction(stored['lambda_exact'])==lam
assert tuple(map(Fraction,stored['radii_exact']))==radius
decisions=rows('FROZEN_DECISIONS.csv');assert len(decisions)==60
counts={}
for row in decisions:
 n=row['file'];q=score(n);decision='RETAIN_HEALTHY' if q<=lam else 'REJECT'
 assert Fraction(row['score_exact'])==q and row['decision']==decision
 assert (decision=='RETAIN_HEALTHY')==any(inside(distance(features[n],features[r]),radius) for r in refs)
 counts.setdefault(row['bearing'],{'retained':0,'rejected':0})
 counts[row['bearing']]['retained' if decision=='RETAIN_HEALTHY' else 'rejected']+=1
ledger=rows('EXACT_DISTANCE_LEDGER.csv');assert len(ledger)==1200
for row in ledger:
 assert tuple(int(row[f'd{j}']) for j in range(3))==distance(features[row['target']],features[row['exemplar']])
healthy=names('K003');damaged=names('KA04')+names('KI04')
A=[tuple(distance(features[n],features[r]) for r in refs) for n in healthy]
W=[distance(features[n],features[r]) for n in damaged for r in refs]
p=sweep(A,W);q=maximal_corners(A,W)
assert p['ceiling']==q['ceiling'] and set(p['optimal_masks'])==set(q['optimal_masks'])
saved=json.loads((R/'EXACT_RETENTION_AUDIT.json').read_text())
assert saved['primary_method']['ceiling']==p['ceiling']
assert {o['mask'] for o in saved['all_optimal_sets']}==set(p['optimal_masks'])
for optimum in saved['all_optimal_sets']:
 r=optimum['radius'];assert not any(inside(w,r) for w in W)
 retained=[n for n,bag in zip(healthy,A) if any(inside(a,r) for a in bag)]
 assert retained==optimum['retained']
 assert len(retained)==optimum['retained_count']==p['ceiling']
 for n,ref in optimum['coherent_exemplar_witnesses'].items():
  assert ref in refs and n in retained and inside(distance(features[n],features[ref]),r)
result={'status':'PASS','level':'Derived coefficient replay; no raw-source AR extraction',
        'analysis_version':'R1_AMENDED','analysis_lock_sha256':LOCK_SHA,'amendment_sha256':stored['amendment_sha256'],'coefficient_rows':len(data),
        'held_decisions_replayed':len(decisions),'distance_rows_recomputed':len(ledger),
        'frozen_counts':counts,'retention_ceiling':p['ceiling'],
        'optimum_identity_sets':len(p['optimal_masks']),
        'two_supplied_oracle_algorithms_reexecuted':True,
        'third_independent_implementation_claimed':False}
(R/'COMPACT_REPLAY_AUDIT.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
