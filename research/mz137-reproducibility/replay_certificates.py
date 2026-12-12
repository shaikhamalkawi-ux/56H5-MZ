"""Reproduce the locked retrospective ceiling, blocked fits and optimal-set envelope.
Input: DISTANCE_LEDGER.csv emitted by the full replay_mat.py execution.
The compact ledger must match the committed historical digest; no private archives
or precomputed distance vectors are distributed. This is replay, not new validation.
"""
from pathlib import Path
import argparse,csv,json,hashlib,math
from fractions import Fraction as F
import numpy as np
from collections import defaultdict

def digest(x):
 return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def require(ok,message):
 if not ok: raise ValueError(message)

def pareto(points):
 pts=sorted(set(points));m=len(pts[0]) if pts else 0;out=[]
 if m==0:return []
 if m==1:return pts[:1]
 if m==2:
  best=math.inf
  for p in pts:
   if p[1]<best:out.append(p);best=p[1]
  return out
 ys=sorted({p[1] for p in pts});idx={y:i+1 for i,y in enumerate(ys)};tree=[math.inf]*(len(ys)+1)
 for p in pts:
  i=idx[p[1]];z=math.inf;k=i
  while k:z=min(z,tree[k]);k-=k&-k
  if z<=p[2]:continue
  out.append(p);k=i
  while k<len(tree):tree[k]=min(tree[k],p[2]);k+=k&-k
 return out

def maxima(points):return [tuple(-x for x in p) for p in pareto([tuple(-x for x in p) for p in points])]

def le(a,b):return all(x<=y for x,y in zip(a,b))

def exact(T,J,label):
 H=[t for t in T if truth[t]];D=[t for t in T if not truth[t]];m=len(J);bags=[[tuple(by[t][r][j] for j in J) for r in refs] for t in H];w=[tuple(by[t][r][j] for j in J) for t in D for r in refs];W=pareto(w);u=tuple(max(a[j] for A in bags for a in A) for j in range(m));U=[u]
 for v in W:
  C=[]
  for a in U:
   if not le(v,a):C.append(a);continue
   for j in range(m):
    if v[j]>0:C.append(a[:j]+(v[j]-1,)+a[j+1:])
  U=maxima(C)
 assert U and all(not le(z,r) for r in U for z in w)
 def mask(r):return tuple(i for i,A in enumerate(bags) if any(le(a,r) for a in A))
 M=max(len(mask(r)) for r in U);opt=[(r,mask(r)) for r in U if len(mask(r))==M];FAM={x[1] for x in opt};possible=set().union(*(set(mask(r)) for r in U));mandatory=set.intersection(*(set(f) for f in FAM));some=set.union(*(set(f) for f in FAM))
 # Independent exact sweep: for every critical first m-1 coordinate, set last to largest safe cap.
 # Use true thresholds only; for every optimum choose its smallest required thresholds.
 # Vectorized prefix feasibility for m=3. Each grid row evaluated against all Pareto wrongs and true bags.
 # Count only; identity certification remains by upper-corner proof and direct witnesses.
 wr=np.array(w,dtype=np.int64);ba=np.array(bags,dtype=np.int64);coords=[sorted({0,*ba[:,:,j].ravel().tolist()}) for j in range(m-1)]
 check=-1;n=0
 if m==2:
  for x in coords[0]:
   cap=min(u[-1],min((int(v[-1])-1 for v in wr if v[0]<=x),default=u[-1]))
   if cap<0:continue
   k=int(np.any((ba[:,:,0]<=x)&(ba[:,:,1]<=cap),axis=1).sum());check=max(k,check);n+=1
 else:
  # for each first coordinate, sweep all second values by wrong prefix-min, and true last-min.
  # memory bounded by (healthy,20) times second coordinate, iterated per x.
  ycoords=np.array(coords[1],dtype=np.int64);sweep=np.array(W,dtype=np.int64)
  for x in coords[0]:
   wa=sweep[sweep[:,0]<=x];order=np.argsort(wa[:,1]);wy=wa[order,1];wz=wa[order,2];minz=np.minimum.accumulate(wz) if len(wz) else np.array([],dtype=np.int64);pos=np.searchsorted(wy,ycoords,side='right')-1;caps=np.full(len(ycoords),u[-1],dtype=np.int64);has=pos>=0;caps[has]=np.minimum(caps[has],minz[pos[has]]-1)
   # for each healthy target, build last-distance staircase for given x and each y.
   count=np.zeros(len(ycoords),dtype=np.int16)
   for A in ba:
    a=A[A[:,0]<=x];o=np.argsort(a[:,1]);a=a[o];cy=np.searchsorted(a[:,1],ycoords,side='right')-1;valid=cy>=0
    if len(a):
     minlast=np.minimum.accumulate(a[:,2]);count[valid]+=(minlast[cy[valid]]<=caps[valid])
   valid=caps>=0
   if np.any(valid):check=max(check,int(count[valid].max()));n+=int(valid.sum())
 assert check==M,(check,M)
 # Retrospective scalar separation and maximal retention without any admitted damage.
 scores={t:min(max(F(a[j],sc[j]) for j in J) for a in by[t].values()) for t in T};hmax=max(scores[t] for t in H);dmin=min(scores[t] for t in D);scalarH=[t for t in H if scores[t]<dmin];frozenH=[t for t in H if scores[t]<=q];frozenD=[t for t in D if scores[t]>q];assert len(scalarH)>=len(frozenH) if len(frozenD)==len(D) else True
 witness,maskw=opt[0];Hret=[H[i] for i in maskw];assert all(any(le(a,witness) for a in bags[i]) for i in maskw) and all(not le(a,witness) for a in w)
 # direct impossibility witness for each option of a never-attainable record: a dominated by at least one wrong vector.
 blockers={}
 for i,t in enumerate(H):
  if i not in possible:
   blockers[t]=[dict(true_reference=refs[k],wrong_record=D[z//len(refs)],wrong_reference=refs[z%len(refs)],true_vector=a,wrong_vector=w[z]) for k,a in enumerate(bags[i]) for z in [next(z for z,v in enumerate(w) if le(v,a))]]
 out=dict(panel=label,menu=[ch[j] for j in J],healthy=len(H),damage=len(D),frozen_healthy=len(frozenH),frozen_damage=len(frozenD),scalar_full_feasible=hmax<dmin,scalar_healthy_max=str(hmax),scalar_damage_min=str(dmin),scalar_healthy_max_float=float(hmax),scalar_damage_min_float=float(dmin),scalar_retention_ceiling=len(scalarH),free_retention_ceiling=M,free_full_feasible=M==len(H),safe_maximal_corners=len(U),wrong_minimal=len(W),independent_grid_points=n,independent_ceiling=check,optimum_identity_sets=len(FAM),mandatory=len(mandatory),optional=len(some-mandatory),suboptimal_only=len(possible-some),impossible=len(H)-len(possible),witness_radius=witness,witness_retained=Hret,impossible_records=[H[i] for i in range(len(H)) if i not in possible],scalar_retained=scalarH,by_bearing={b:{'represented':sum(bearing[t]==b for t in H),'frozen':sum(bearing[t]==b for t in frozenH),'scalar':sum(bearing[t]==b for t in scalarH),'one_free_witness':sum(bearing[t]==b for t in Hret),'individually_possible':sum(bearing[H[i]]==b for i in possible)} for b in sorted({bearing[t] for t in H})},blockers=blockers,scope='Post-outcome retrospective finite ledger. Not new operating settings. One missing record remains excluded by frozen gate; results on admitted subset only.')
 print({k:v for k,v in out.items() if k not in ('witness_retained','impossible_records','scalar_retained','blockers','scope')},flush=True);return out

def accept(t,r):return r is not None and any(x<=r[0] and y<=r[1] for x,y in by[t])

def fit(train):
 H=[t for t in train if truth[t]];D=[t for t in train if not truth[t]]; assert H and D
 dmin=min(score[t] for t in D); allowed=[score[t] for t in H if score[t]<dmin]
 scalar=max(allowed,default=F(0)) if dmin>0 else None
 # Candidate first-coordinate breakpoints: 0 and every healthy reference x.
 # For each x, damage limits y strictly below min forbidden y; select minimum y
 # that retains all individually attainable healthy records at x. Lexicographic tie-break.
 bad=sorted({p for t in D for p in by[t]}); xs=sorted({0,*[p[0] for t in H for p in by[t]]})
 k=0; cap=None; best=(-1,None); grid=0
 for x in xs:
  while k<len(bad) and bad[k][0]<=x:
   cap=bad[k][1]-1 if cap is None else min(cap,bad[k][1]-1); k+=1
  if cap is not None and cap<0:continue
  ys=[]
  for t in H:
   v=min((b for a,b in by[t] if a<=x),default=None)
   if v is not None and (cap is None or v<=cap):ys.append(v)
  r=(x,max(ys,default=0)); n=len(ys); grid+=1
  if n>best[0]:best=(n,r)
 n,r=best; assert r is not None and n==sum(accept(t,r) for t in H) and not any(accept(t,r) for t in D)
 assert not any(scalar is not None and score[t]<=scalar for t in D)
 assert sum(scalar is not None and score[t]<=scalar for t in H)==len(allowed)
 # Independent check: damage Pareto frontier caps, explicit direct coherent acceptance.
 # Dominance allows the first-coordinate grid to be checked at the largest safe y.
 dfront=[]; low=None
 for a,b in bad:
  if low is None or b<low:dfront.append((a,b));low=b
 ymax=max(p[1] for t in H for p in by[t]); check=-1
 for x in xs:
  y=min([ymax]+[b-1 for a,b in dfront if a<=x]);
  if y>=0:check=max(check,sum(accept(t,(x,y)) for t in H))
 assert check==n
 return scalar,r,n,len(allowed),grid

def accepts(t,r): return any(x<=r[0] and y<=r[1] for x,y in by[t])

def audit(train,test,by,truth):
 # Full-retention training optimum only (verified by direct checks in caller).
 H=[t for t in train if truth[t]];D=[t for t in train if not truth[t]];T=sorted(test);assert H and D and T
 events=sorted((x,y,t) for t in train+T for x,y in by[t]); xs=sorted({0,*[x for x,y,t in events]});ymax=max(y for x,y,t in events)
 inf=ymax+1; m={t:inf for t in train+T};i=0;mn=len(T)+1;mx=-1;minw=maxw=None;possible=set();necessary=set(T);feasible=0;regions=[]
 for j,x in enumerate(xs):
  while i<len(events) and events[i][0]<=x:
   _,y,t=events[i];m[t]=min(m[t],y);i+=1
  L=max(m[t] for t in H);U=min(m[t] for t in D)-1 # ymax if unbounded
  if L>U:continue
  feasible+=1; lo={t for t in T if m[t]<=L};hi={t for t in T if m[t]<=U};possible|=hi;necessary&=lo
  if len(lo)<mn:mn=len(lo);minw=(x,L)
  if len(hi)>mx:mx=len(hi);maxw=(x,U)
  regions.append((x,L,U,len(lo),len(hi)))
 assert feasible and minw is not None and maxw is not None
 return {'accept_min':mn,'accept_max':mx,'min_witness':minw,'max_witness':maxw,'possible_accepted':sorted(possible),'necessary_accepted':sorted(necessary),'feasible_x_breakpoints':feasible,'total_x_breakpoints':len(xs),'regions':regions}


def main():
 global by,truth,bearing,refs,ch,sc,scales,q,score
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('ledger',type=Path);ap.add_argument('--out',type=Path,required=True);args=ap.parse_args()
 require(not args.out.exists(),'Output already exists')
 here=Path(__file__).parent;reg=json.loads((here/'MEMBER_REGISTRY.json').read_text());comm=json.loads((here/'CERTIFICATE_COMMITMENTS.json').read_text())
 rec={r['file']:r for r in reg['records']};refs=[r['file'] for r in reg['records'] if r['role']=='reference'];ch=reg['channels'];sc=scales=reg['scales'];q=F(reg['threshold'])
 new_order=[r['file'] for r in reg['records'] if r['role'].startswith('challenge_') and r['admission']=='ADMIT'];old=[r['file'] for r in reg['records'] if r['role'].startswith('prior_') and r['admission']=='ADMIT'];targets=new_order+old
 require(len(new_order)==299 and len(old)==60 and len(refs)==20 and len(set(targets))==359,'Registry scope mismatch')
 D={}
 with args.ledger.open(newline='') as f:
  for r in csv.DictReader(f):
   k=(r['file'],int(r['ref']));v=tuple(int(r[f'd{j}']) for j in range(3));require(k[0] in targets and 1<=k[1]<=20 and k not in D and min(v)>=0,'Invalid, duplicate or out-of-scope ledger entry');D[k]=v
 require(len(D)==7180 and set(D)=={(n,j) for n in targets for j in range(1,21)},'Complete 359-by-20 ledger required')
 rows_c=[[n,j,*D[n,j]] for n in sorted(targets) for j in range(1,21)];require(digest(rows_c)==comm['ledger_sha256_canonical_json'],'Historical ledger commitment mismatch')
 truth={n:rec[n]['role'].endswith('_healthy') for n in targets};bearing={n:rec[n]['bearing'] for n in targets}
 by={n:{r:D[n,j] for j,r in enumerate(refs,1)} for n in targets}
 retuning=[exact(T,J,label) for T,label in [(new_order,'remaining admitted 299'),(targets,'combined admitted 359')] for J in [(0,1,2),(1,2)]]
 require(digest(retuning)==comm['retuning_sha256_canonical_json'],'Retuning output mismatch')
 by={n:[D[n,j][1:] for j in range(1,21)] for n in targets};new=sorted(new_order)
 score={t:min(max(F(x,scales[1]),F(y,scales[2])) for x,y in by[t]) for t in by}
 assert all((score[t]<=q)==truth[t] for t in old)
 rows=[]
 for scope in ['new_only','prior_panel_plus_new']:
  for b in sorted({bearing[t] for t in new}):
   test=[t for t in new if bearing[t]==b]; train=[t for t in new if bearing[t]!=b]+(old if scope=='prior_panel_plus_new' else [])
   assert not set(test)&set(train) and all(bearing[t]!=b for t in train)
   s,r,n,ns,grid=fit(train); y=truth[test[0]];assert all(truth[t]==y for t in test)
   row={'scope':scope,'bearing':b,'healthy':y,'admitted':len(test),'expected':20,'train_healthy':sum(truth[t] for t in train),'train_damage':sum(not truth[t] for t in train),'train_scalar_retained':ns,'train_free_retained':n,'scalar_cutoff':str(s),'free_r1':r[0],'free_r2':r[1],'grid_points':grid}
   for key,fn in [('frozen',lambda t:score[t]<=q),('scalar',lambda t:s is not None and score[t]<=s),('free',lambda t:accept(t,r))]:
    row[key+'_correct']=sum(fn(t)==truth[t] for t in test)
   rows.append(row)
 summary={}
 for scope in ['new_only','prior_panel_plus_new']:
  R=[r for r in rows if r['scope']==scope]; summary[scope]={k:{'healthy_retained':sum(r[k+'_correct'] for r in R if r['healthy']),'damage_rejected':sum(r[k+'_correct'] for r in R if not r['healthy']),'admitted_bearings_all_correct':sum(r[k+'_correct']==r['admitted'] for r in R),'complete_bearings_all_correct':sum(r[k+'_correct']==r['expected'] for r in R)} for k in ['frozen','scalar','free']}
 assert summary['new_only']['frozen']=={'healthy_retained':20,'damage_rejected':239,'admitted_bearings_all_correct':13,'complete_bearings_all_correct':12}
 r5={'summary':summary,'folds':rows}
 require(digest(r5)==comm['blocked_sha256_canonical_json'],'Blocked-fold output mismatch')
 rows=[]
 for f in r5['folds']:
  scope,b=f['scope'],f['bearing'];test=[t for t in new if bearing[t]==b];train=[t for t in new if bearing[t]!=b]+(old if scope=='prior_panel_plus_new' else [])
  assert f['train_free_retained']==sum(truth[t] for t in train)
  a=audit(train,test,by,truth)
  # Witnesses and previous illustrative selection checked directly on ledger.
  for k in ('min','max'):
   r=a[k+'_witness'];assert all(accepts(t,r)==truth[t] for t in train);assert sum(accepts(t,r) for t in test)==a['accept_'+k]
  r=(f['free_r1'],f['free_r2']);assert all(accepts(t,r)==truth[t] for t in train)
  r5a=sum(accepts(t,r) for t in test);assert a['accept_min']<=r5a<=a['accept_max']
  healthy=truth[test[0]];assert all(truth[t]==healthy for t in test);n=len(test)
  a.update(scope=scope,bearing=b,healthy=healthy,admitted=n,expected=20,r5_accepted=r5a,correct_min=a['accept_min'] if healthy else n-a['accept_max'],correct_max=a['accept_max'] if healthy else n-a['accept_min'])
  a.pop('regions');rows.append(a)
 summary={}
 for scope in ['new_only','prior_panel_plus_new']:
  R=[r for r in rows if r['scope']==scope];summary[scope]={'healthy_retention_range':[sum(r['correct_'+k] for r in R if r['healthy']) for k in ('min','max')],'damage_rejection_range':[sum(r['correct_'+k] for r in R if not r['healthy']) for k in ('min','max')],'all_admitted_correct_bearings_range':[sum(r['correct_'+k]==r['admitted'] for r in R) for k in ('min','max')],'complete_correct_bearings_range':[sum(r['correct_'+k]==r['expected'] for r in R) for k in ('min','max')], 'perfect_possible_folds':sum(r['correct_max']==r['admitted'] for r in R),'perfect_necessary_folds':sum(r['correct_min']==r['admitted'] for r in R)}
 envelope={'summary':summary,'folds':rows}
 require(digest(envelope)==comm['envelope_sha256_canonical_json'],'Optimum-envelope output mismatch')
 # Independent axis-swapped verification against every set, rather than only aggregate counts.
 consensus={}; cr=[]
 for row in envelope['folds']:
  b=row['bearing'];scope=row['scope'];T=sorted(t for t in new if bearing[t]==b);R=[t for t in new if bearing[t]!=b]+(old if scope=='prior_panel_plus_new' else [])
  H=[t for t in R if truth[t]];D0=[t for t in R if not truth[t]]
  e=sorted((y,x,t) for t in R+T for x,y in by[t]);xs=max(x for y,x,t in e);sentinel=xs+1;v={t:sentinel for t in R+T};j=0;lo=1000;hi=-1;always=set(T);ever=set();n=0
  for y in sorted({0,*[a for a,_,_ in e]}):
   while j<len(e) and e[j][0]<=y:
    _,x,t=e[j];v[t]=min(v[t],x);j+=1
   left=max(v[t] for t in H);right=min(v[t] for t in D0)-1
   if left>right:continue
   n+=1;lower={t for t in T if v[t]<=left};upper={t for t in T if v[t]<=right};lo=min(lo,len(lower));hi=max(hi,len(upper));always&=lower;ever|=upper
  assert n and (lo,hi)==(row['accept_min'],row['accept_max']);assert sorted(always)==row['necessary_accepted'] and sorted(ever)==row['possible_accepted']
  reject=set(T)-ever;hold=ever-always;true=truth[T[0]];cr.append({'scope':scope,'bearing':b,'healthy':true,'accept':len(always),'reject':len(reject),'hold':len(hold),'correct_decisions':len(always if true else reject),'incorrect_decisions':len(reject if true else always)})
 for scope in ('new_only','prior_panel_plus_new'):
  R=[r for r in cr if r['scope']==scope];consensus[scope]={k:sum(r[k] for r in R) for k in ('accept','reject','hold','correct_decisions','incorrect_decisions')};consensus[scope]['source_hold']=1;consensus[scope]['healthy_hold']=sum(r['hold'] for r in R if r['healthy']);consensus[scope]['damage_hold']=sum(r['hold'] for r in R if not r['healthy'])
 require(digest(consensus)==comm['consensus_sha256_canonical_json'],'Consensus output mismatch')
 args.out.mkdir();results={'RETUNING_AUDIT.json':retuning,'BLOCKED_FITS.json':r5,'OPTIMUM_ENVELOPE.json':envelope,'CONSENSUS.json':consensus,'CERTIFICATE_RECEIPT.json':{'status':'PASS_LOCKED_COMPACT_REPLAY','distance_vectors':7180,'retuning_cases':4,'blocked_fits':30,'envelope_checks':30,'consensus':consensus,'scope':'Frozen integer-ledger replay, not independent raw acquisition or prospective validation.'}}
 for name,obj in results.items():(args.out/name).write_text(json.dumps(obj,indent=2,sort_keys=True)+'\n')
 print(json.dumps(results['CERTIFICATE_RECEIPT.json'],indent=2))

if __name__=='__main__':main()
