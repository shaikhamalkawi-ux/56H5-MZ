"""Unmodified archived 3D algorithm, instrument its frontier calls; fresh
worker per case measures total search time including independent 2D sweep."""
import sys,csv,json,time,resource,subprocess,platform
sys.path.insert(0,'inputs/mz106/MZ106_CommitteeAudit')
import identity_audit as g
from run_upc import case_data,load
if len(sys.argv)>1:
 c=sys.argv[1];A,W,ids,ex,expected=case_data(c)
 real=g.max3;pre=[];post=[]
 def wrap(points):
  pre.append(len(points));v=real(points);post.append(len(v));return v
 g.max3=wrap
 st=time.perf_counter();x,sweep,front=g.solve(A,W);wall=time.perf_counter()-st
 assert post[-2]==post[-1]==front
 print(json.dumps(dict(case=c,retained=x[0],expected=expected,correct=x[0]==expected,elapsed_s=wall,peak_RSS_MiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,peak_pruned_frontier=max([1]+post[:-1]),peak_unpruned_candidates=max([1]+pre[:-1]),terminal_frontier=front,split_calls=len(post)-1,sweep_points=sweep,true_options=sum(map(len,A)),rival_options=len(W))))
else:
 with open('results/upc_geometry_benchmark.jsonl','w') as f:
  for c in sorted(load()[0]):
   x=json.loads(subprocess.check_output([sys.executable,__file__,c],text=True));assert x['correct'];f.write(json.dumps(x)+'\n');f.flush()
 print('PASS 42 geometry/sweep benchmarks',platform.platform(),sys.version)
