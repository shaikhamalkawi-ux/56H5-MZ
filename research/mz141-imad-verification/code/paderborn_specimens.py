"""Private Paderborn audit: direct decisions and specimen counts, independent
retrospective exact optimum. All source-derived record-level files stay private."""
from pathlib import Path
from collections import defaultdict
from fractions import Fraction as F
import csv,json
from partial_maxsat import solve
P=Path('inputs/mz138');out=Path('results')
def read(p):return list(csv.DictReader(p.open()))
cfg=json.loads(next((P/'r4/inputs').glob('*FREEZE.json')).read_text())
model=json.loads((P/'r4/inputs/FROZEN_MODEL.json').read_text())
scales=model['scale_exact'];cut=F(model['lambda_exact'])
bags=defaultdict(list);bearing={};truth={}
for r in read(P/'r4/results/EXACT_DISTANCE_LEDGER.csv'):
 t=r['target'];bearing[t]=r['bearing'];truth[t]=r['healthy']=='True';bags[t].append(tuple(int(r['d'+str(i)]) for i in range(3)))
new=set(bags);assert len(new)==299 and all(len(bags[t])==20 for t in new)
feat={(r['file'],r['channel']):[int(r[f'ar{k}_q']) for k in range(1,6)] for r in read(P/'r4/inputs/FEATURES.csv')}
old=set()
for r in read(P/'r4/inputs/FROZEN_DECISIONS.csv'):
 t=r['file'];bearing[t]=r['bearing'];truth[t]=r['role']=='held_healthy';old.add(t)
 bags[t]=[tuple(sum((a-b)**2 for a,b in zip(feat[t,cfg['channels'][j]],ref[j])) for j in range(3)) for ref in cfg['reference_coefficients']]
assert len(old)==60 and not new&old
def pred(t,r,j=(1,2)):return any(all(v[k]<=lim for k,lim in zip(j,r)) for v in bags[t])
def radius(x,j=(1,2)):return tuple(x*scales[k] for k in j)
for t in new|old:assert pred(t,radius(cut))==pred(t,radius(cut,(0,1,2)),(0,1,2))
archive={(r['scope'],r['bearing']):r for r in json.loads((P/'r5/results/h5_lobo_results.json').read_text())['folds']}
saved={(r['scope'],r['target']):r for r in read(P/'margin/results/decisions.csv')}
rows=[];n=0
for r in read(P/'margin/results/folds.csv'):
 sc,b=r['scope'],r['bearing'];prev=archive[sc,b];test=sorted(t for t in new if bearing[t]==b)
 train=(new-set(test))|(old if sc=='prior_panel_plus_new' else set());assert all(bearing[t]!=b for t in train)
 rules={'frozen':radius(cut),'scalar':radius(F(prev['scalar_cutoff'])),'lex':(int(prev['free_r1']),int(prev['free_r2'])),'margin':(F(r['radius1']),F(r['radius2']))}
 assert all(pred(t,rules['lex'])==truth[t] and pred(t,rules['margin'])==truth[t] for t in train)
 # Every damage-to-reference pair remains hard, including those in any
 # unretained target. Direct evaluation verifies strict/non-strict boundary.
 for name,rr in rules.items():
  pp=[pred(t,rr) for t in test]
  assert all(v==(saved[sc,t][name]=='True') for t,v in zip(test,pp))
  hit=sum(v==truth[t] for t,v in zip(test,pp));assert hit==int(r[name+'_correct']);n+=len(test)
  rows.append(dict(scope=sc,bearing=b,healthy=truth[test[0]],admitted=len(test),expected=20,HOLD=20-len(test),selector=name,correct=hit,all_admitted_correct=hit==len(test),complete_correct=hit==20,status='all_correct' if hit==20 else 'hold_present' if hit==len(test) else 'none_correct' if hit==0 else 'partial'))
def write(f,rows):
 with (out/f).open('w') as s:w=csv.DictWriter(s,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
write('paderborn_specimens.csv',rows)
summary=[]
for sc in sorted(set(r['scope'] for r in rows)):
 for sel in rules:
  for h in [True,False]:
   z=[r for r in rows if r['scope']==sc and r['selector']==sel and r['healthy']==h]
   summary.append(dict(scope=sc,selector=sel,healthy=h,bearings=len(z),records_admitted=sum(r['admitted'] for r in z),records_correct=sum(r['correct'] for r in z),all_admitted_correct=sum(r['all_admitted_correct'] for r in z),complete_correct=sum(r['complete_correct'] for r in z),holds=sum(r['HOLD'] for r in z)))
write('paderborn_specimen_summary.csv',summary)
print('PASS',n,'record-selector comparisons and 30 development folds; frozen parity on 359 held records',flush=True)
# Independent new optimization for all retrospective panels and both menus.
# Use exactly one soft Boolean for each healthy recording; damage rows all hard.
rows2=[]
for panel,targets in [('initial',old),('additional',new),('combined',old|new)]:
 for J in [(1,2),(0,1,2)]:
  H=[[tuple(p[j] for j in J) for p in bags[t]] for t in sorted(targets) if truth[t]]
  W=[tuple(p[j] for j in J) for t in sorted(targets) if not truth[t] for p in bags[t]]
  x=solve(H,W,len(J),60000)
  score={t:min(max(F(p[j],scales[j]) for j in J) for p in bags[t]) for t in targets}
  md=min(score[t] for t in targets if not truth[t])
  best_scalar=sum(score[t]<md for t in targets if truth[t])
  x.update(panel=panel,menu=len(J),healthy=len(H),damage=sum(not truth[t] for t in targets),scalar_ceiling=best_scalar,frozen_healthy=sum(pred(t,radius(cut,J),J) for t in targets if truth[t]))
  rows2.append(x)
  print(panel,len(J),x['status'],x.get('count'),best_scalar,flush=True)
  (out/'paderborn_retrospective_maxsat.json').write_text(json.dumps(rows2,indent=2))
assert all(r['status']=='OPTIMAL' and r['count']==r['healthy'] for r in rows2)
