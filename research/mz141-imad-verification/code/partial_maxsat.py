"""Independent exact Boolean Partial MaxSAT for a finite coherent box.
No geometric search or archived optimum is consulted. One soft Boolean per
desired recording, mandatory rivals never conditional on a kept recording.
Integers are compared exactly. Z3 native C library (4.13.3 used in audit).
"""
import ctypes as c, ctypes.util, bisect, time, resource, os, itertools
P=c.c_void_p; I=c.c_int; U=c.c_uint; S=c.c_char_p
try:
 import z3
 from pathlib import Path
 libpath=next((Path(z3.__file__).parent/'lib').glob('libz3.so*'),None)
except ImportError:libpath=None
lib=c.CDLL(os.environ.get('Z3_LIBRARY') or (str(libpath) if libpath else None) or ctypes.util.find_library('z3') or 'libz3.so.4')
def api(n,r,*a):
 f=getattr(lib,'Z3_'+n);f.restype=r;f.argtypes=a;return f
mkconf=api('mk_config',P);setconf=api('set_param_value',None,P,S,S);delconf=api('del_config',None,P)
mkctx=api('mk_context',P,P);delctx=api('del_context',None,P)
mkopt=api('mk_optimize',P,P);oinc=api('optimize_inc_ref',None,P,P);odec=api('optimize_dec_ref',None,P,P)
oload=api('optimize_from_string',None,P,P,S);ocheck=api('optimize_check',I,P,P,U,P);omodel=api('optimize_get_model',P,P,P);oreason=api('optimize_get_reason_unknown',S,P,P)
mksol=api('mk_solver',P,P);sinc=api('solver_inc_ref',None,P,P);sdec=api('solver_dec_ref',None,P,P)
sload=api('solver_from_string',None,P,P,S);scheck=api('solver_check',I,P,P);smodel=api('solver_get_model',P,P,P);sreason=api('solver_get_reason_unknown',S,P,P)
minc=api('model_inc_ref',None,P,P);mdec=api('model_dec_ref',None,P,P)
mksym=api('mk_string_symbol',P,P,S);bsort=api('mk_bool_sort',P,P);mkconst=api('mk_const',P,P,P,P)
meval=api('model_eval',c.c_bool,P,P,P,c.c_bool,c.POINTER(P));bval=api('get_bool_value',I,P,P)
version=api('get_full_version',S)
def le(p,r):return all(x<=y for x,y in zip(p,r))
def join(form,x):
 x=list(x)
 return ('true' if form=='and' else 'false') if not x else x[0] if len(x)==1 else '('+form+' '+' '.join(x)+')'
def atleast(Y,n):
 return 'true' if n<=0 else 'false' if n>len(Y) else '((_ at-least '+str(n)+') '+' '.join(Y)+')'
def encode(A,W,d):
 # Every feasible solution may be rounded down to true critical levels
 # without losing any desired target or admitting any new wrong vector.
 L=[sorted({0}|{p[j] for bag in A for p in bag}) for j in range(d)]
 def atom(j,k):return 'true' if k==0 else f'b{j}_{k}'
 def cut(p):return tuple(bisect.bisect_left(L[j],x) for j,x in enumerate(p))
 D=[];B=[];Y=[f'y{i}' for i in range(len(A))]
 for j,l in enumerate(L):
  D += [f'(declare-const {atom(j,k)} Bool)' for k in range(1,len(l))]
  B += [f'(=> {atom(j,k)} {atom(j,k-1)})' for k in range(2,len(l))]
 # Deduplicate logically identical clauses only. Out-of-domain wrong
 # vector is automatically excluded; all originals checked on witness.
 cuts=sorted({cut(w) for w in W}); active=[u for u in cuts if all(k<len(L[j]) for j,k in enumerate(u))]
 for w in active:B.append(join('or',[f'(not {atom(j,k)})' for j,k in enumerate(w) if k]))
 for y,a in zip(Y,A):
  D.append(f'(declare-const {y} Bool)')
  opts=[join('and',[atom(j,k) for j,k in enumerate(cut(p)) if k]) for p in sorted(set(map(tuple,a)))]
  B.append(f'(= {y} {join("or",opts)})')
 return '\n'.join(D+['(assert '+b+')' for b in B]),L,Y,dict(variables=len(D),hard_clauses=len(B),encoded_rivals=len(active))
def decide(base,L,Y,opt=False,timeout_ms=30000):
 cfg=mkconf();setconf(cfg,b'timeout',str(timeout_ms).encode());ctx=mkctx(cfg);delconf(cfg)
 start=time.perf_counter()
 if opt:
  s=mkopt(ctx);oinc(ctx,s);oload(ctx,s,base.encode());status=ocheck(ctx,s,0,None);reason=oreason(ctx,s).decode() if status==0 else '';m=omodel(ctx,s) if status==1 else None
 else:
  s=mksol(ctx);sinc(ctx,s);sload(ctx,s,base.encode());status=scheck(ctx,s);reason=sreason(ctx,s).decode() if status==0 else '';m=smodel(ctx,s) if status==1 else None
 seconds=time.perf_counter()-start;r=None;ids=None
 if m:
  minc(ctx,m);bs=bsort(ctx)
  def b(n):
   v=P();assert meval(ctx,m,mkconst(ctx,mksym(ctx,n.encode()),bs),True,c.byref(v));return bval(ctx,v)==1
  r=[l[max([0]+[k for k in range(1,len(l)) if b(f'b{j}_{k}')])] for j,l in enumerate(L)]
  ids=[i for i,y in enumerate(Y) if b(y)];mdec(ctx,m)
 (odec if opt else sdec)(ctx,s);delctx(ctx)
 return status,reason,r,ids,seconds
def verify(A,W,r):
 assert not any(le(w,r) for w in W),'admitted rival'
 return [i for i,bag in enumerate(A) if any(le(p,r) for p in bag)]
def solve(A,W,d,timeout_ms=30000):
 assert all(len(v)==d and all(isinstance(x,int) and x>=0 for x in v) for v in list(W)+[p for bag in A for p in bag])
 st=time.perf_counter();base,L,Y,size=encode(A,W,d);enc=time.perf_counter()-st
 soft='\n'.join(f'(assert-soft {y} :weight 1)' for y in Y)
 s,reason,r,ids,sec=decide(base+'\n'+soft,L,Y,True,timeout_ms)
 x=dict(status='HOLD',reason=reason,dimension=d,target_count=len(A),true_options=sum(map(len,A)),rival_options=len(W),encoding_s=enc,optimize_s=sec,z3_version=version().decode(),**size)
 if s==1:
  assert verify(A,W,r)==ids
  k=len(ids)
  u,re,rr,ii,tt=decide(base+'\n(assert '+atleast(Y,k+1)+')',L,Y,False,timeout_ms)
  if u==1:raise AssertionError('strict improvement exists')
  x.update(status='OPTIMAL' if u==-1 else 'HOLD',count=k,radii=r,retained_indices=ids,upper_status={-1:'UNSAT',0:'HOLD'}[u],upper_s=tt,upper_reason=re)
 elif s==-1:
  u,re,rr,ii,tt=decide(base,L,Y,False,timeout_ms)
  x.update(status='NO_SAFE_RADIUS' if u==-1 else 'HOLD',count=None,upper_status={-1:'UNSAT',0:'HOLD',1:'SAT'}[u],upper_s=tt,upper_reason=re)
 x['peak_RSS_MiB']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024
 return x
def brute(A,W,d):
 # Original integer grid over all true and wrong entries, no geometric pruning.
 L=[sorted({0}|{v[j] for v in list(W)+[p for a in A for p in a]}) for j in range(d)]
 best=None
 for r in itertools.product(*L):
  if any(le(w,r) for w in W):continue
  k=sum(any(le(p,r) for p in bag) for bag in A);best=k if best is None else max(best,k)
 return best
