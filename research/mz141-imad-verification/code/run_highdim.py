"""All real Ljubljana 24D contracts, blind MaxSAT check and instrumented
archived bitset branch-and-bound. Fresh process per instance, node cap 100000."""
from pathlib import Path
import sys,csv,json,subprocess,time,resource,concurrent.futures as cf
from partial_maxsat import solve,verify
ROOT=Path('inputs/mz106/MZ106_CommitteeAudit')
sys.path.insert(0,str(ROOT))
import highdim_ceiling as geom
def load():
 data={}
 for r in csv.DictReader((ROOT/'inputs/lj/distance_ledger.csv').open()):data.setdefault(r['case'],[]).append(r)
 return data,{(r['case'],r['contract']):int(r['lower']) for r in csv.DictReader((ROOT/'results/lj_highdim_ceiling.csv').open())}
def one(case,contract,method):
 data,expected=load();A=[];W=[]
 for x in data[case]:
  a=json.loads(x['correct']);W.extend(json.loads(x['wrong']))
  if contract=='excluded_cut' and x['target'].startswith('3:'):W.extend(a)
  elif a:A.append(a)
 d=len(W[0]);assert d==24
 if method=='maxsat':r=solve(A,W,d,60000)
 else:
  peak=[1];orig=geom.heapq.heappush
  def push(heap,x):
   orig(heap,x);peak[0]=max(peak[0],len(heap))
  geom.heapq.heappush=push
  st=time.perf_counter();r=geom.solve(A,W,limit=100000);elapsed=time.perf_counter()-st
  assert r['lower']==len(verify(A,W,r['radius']))
  r=dict(status='OPTIMAL' if r['exact'] else 'HOLD', count=r['lower'],lower=r['lower'],upper=r['upper'],nodes=r['nodes'],peak_pending_states=peak[0],elapsed_s=elapsed,peak_RSS_MiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024)
 r.update(case=case,contract=contract,method=method,dimension=d,targets=len(A),true_options=sum(map(len,A)),rival_options=len(W),archived_ceiling=expected[case,contract],matches=r['status']=='OPTIMAL' and r.get('count')==expected[case,contract])
 return r
if __name__=='__main__':
 if len(sys.argv)>1:print(json.dumps(one(*sys.argv[1:])))
 else:
  _,ref=load();tasks=[(c,t,m) for c,t in ref for m in ('maxsat','bitset')]
  def work(z):return json.loads(subprocess.check_output([sys.executable,__file__,*z],text=True))
  with cf.ThreadPoolExecutor(max_workers=3) as exe,open('results/lj_highdim_validation.jsonl','w') as f:
   for x in exe.map(work,tasks):
    f.write(json.dumps(x)+'\n');f.flush();print(x['case'],x['contract'],x['method'],x['status'],x.get('count'),flush=True)
