"""Re-execute one exact independent optimum for every measured ledger/scenario.
All input cases verified against archived geometric counts AFTER blind solve.
Run each case in a fresh subprocess for per-case process peak RSS.
"""
import csv,json,sys,time,subprocess,concurrent.futures as cf
from pathlib import Path
from partial_maxsat import solve
ROOT=Path('inputs/mz106/MZ106_CommitteeAudit/inputs')
def load():
 data={}
 for f in ROOT.glob('upc*/distance_ledger.csv'):
  for r in csv.DictReader(f.open()):data.setdefault(r['case'],[]).append(r)
 ref={r['case']:r for r in csv.DictReader((ROOT/'retention_stability.csv').open())}
 assert set(data)==set(ref) and len(data)==42
 return data,ref
def case_data(c,sc='nominal'):
 data,ref=load();rows=data[c];ref=ref[c]
 assert len({r['target'] for r in rows})==len(rows)
 ids=[r['target'] for r in rows if json.loads(r['correct'])]
 A=[json.loads(r['correct']) for r in rows if json.loads(r['correct'])]
 W=[w for r in rows for w in json.loads(r['wrong'])]
 n,q=int(ref['epsilon_numerator']),int(ref['epsilon_denominator'])
 a,w={'nominal':(1,1),'adverse':(q+n,q-n),'favorable':(q-n,q+n)}[sc]
 return [[[a*x for x in v] for v in bag] for bag in A],[[w*x for x in v] for v in W],ids,len(rows)-len(A),int(ref[sc+'_ceiling'])
def one(c,sc):
 A,W,ids,ex,expected=case_data(c,sc)
 x=solve(A,W,3,60000)
 x.update(case=c,scenario=sc,exclusion_only=ex,archived_ceiling=expected,matches=x['status']=='OPTIMAL' and x.get('count')==expected,retained_ids=[ids[i] for i in x.get('retained_indices',[])])
 return x
if __name__=='__main__':
 if len(sys.argv)>1:print(json.dumps(one(*sys.argv[1:])))
 else:
  data,_=load();tasks=[(c,sc) for sc in ['nominal','adverse','favorable'] for c in sorted(data,key=lambda s:(not s.endswith('/all/held_plus_S3'),s))]
  def run(z):return json.loads(subprocess.check_output([sys.executable,__file__,*z],text=True))
  with cf.ThreadPoolExecutor(max_workers=4) as e,open('results/upc_maxsat.jsonl','w') as f:
   for x in e.map(run,tasks):
    f.write(json.dumps(x)+'\n');f.flush();print(x['case'],x['scenario'],x['status'],x.get('count'),x['archived_ceiling'],flush=True)
