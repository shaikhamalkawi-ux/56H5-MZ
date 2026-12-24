"""Independent new verification of seven fixed-context jacket contracts."""
import json
from pathlib import Path
from partial_maxsat import solve
p=next(Path('inputs/mz132').rglob('geometry_ledgers.json'));ls=json.loads(p.read_text());contexts=['A_05','A_1','A_2']
L=[next(l for l in ls if l['amplitude']==g and l['reference_amplitude']==g) for g in contexts]
assert [len(l['T']) for l in L]==[8,8,8]
A=sum([l['T'] for l in L],[]);W=sum([l['W'] for l in L],[])
assert len(A)==24 and len(W)==450 and len(W[0])==24
rows=[]
for l in L:
 for tag,w in [('local',l['W']),('pooled',W)]:
  r=solve(l['T'],w,24,60000);r.update(context=l['amplitude'],contract=tag);rows.append(r)
r=solve(A,W,24,60000);r.update(context='all',contract='common');rows.append(r)
assert all(x['status']=='OPTIMAL' and x['upper_status']=='UNSAT' for x in rows)
a=sum(x['count'] for x in rows if x['contract']=='local');b=sum(x['count'] for x in rows if x['contract']=='pooled');c=r['count'];assert (a,b,c)==(24,23,20)
Path('results/jacket_maxsat.json').write_text(json.dumps(rows,indent=2))
print('PASS',len(rows),'jacket exact optima',a,b,c)
