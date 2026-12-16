#!/usr/bin/env python3
"""MZ138 portable maximum-margin and radial repair replay.
Input: the complete DISTANCE_LEDGER.csv and BLOCKED_FITS.json produced by the
pinned MZ137 public replay, plus its MEMBER_REGISTRY.json. No private archive
or measured arrays are distributed. Replay is not prospective validation.
Usage: python replay_margin_radial.py LEDGER BLOCKED_FITS REGISTRY OUT
Run without -O. The ledger and blocked fits are checked against locked commitments.
"""
import csv,json,sys,hashlib
from pathlib import Path
from fractions import Fraction as F
from collections import defaultdict

def digest(o):return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def require(ok,message):
 if not ok:raise ValueError(message)
def load(ledger,blocked,registry):
 reg=json.loads(registry.read_text());rec={r['file']:r for r in reg['records']}
 new=sorted(r['file'] for r in reg['records'] if r['role'].startswith('challenge_') and r['admission']=='ADMIT');old=[r['file'] for r in reg['records'] if r['role'].startswith('prior_') and r['admission']=='ADMIT'];targets=set(new+old)
 require(len(new)==299 and len(old)==60 and len(targets)==359,'Registry scope mismatch')
 D={}
 for r in csv.DictReader(ledger.open()):
  k=(r['file'],int(r['ref']));v=tuple(int(r['d'+str(j)]) for j in range(3));require(k[0] in targets and 1<=k[1]<=20 and k not in D and min(v)>=0,'Invalid ledger row');D[k]=v
 require(set(D)=={(t,j) for t in targets for j in range(1,21)},'Complete ledger required')
 require(digest([[n,j,*D[n,j]] for n,j in sorted(D)])=='11775284819313d28365ce6b650e1d6108ba2a18bd1182343c38222c4ec9e0d9','Ledger commitment mismatch')
 old_results=json.loads(blocked.read_text());require(digest(old_results)=='3a02baa8ccf102e44e129cedb33e5e7e754c6fb3e0ce2890625bbe596e4993a8','Blocked-fit commitment mismatch')
 truth={t:rec[t]['role'].endswith('_healthy') for t in targets};bearing={t:rec[t]['bearing'] for t in targets}
 by={t:[D[t,j][1:] for j in range(1,21)] for t in targets};require(all(x>0 and y>0 for bag in by.values() for x,y in bag),'Strictly positive two-channel distances required')
 require(len({bearing[t] for t in new})==15 and not ({bearing[t] for t in new}&{bearing[t] for t in old}), 'Specimen partition mismatch')
 scales=reg['scales'];cutoff=F(reg['threshold']);score={t:min(max(F(x,scales[1]),F(y,scales[2])) for x,y in bag) for t,bag in by.items()}
 return by,truth,bearing,new,old,score,cutoff,old_results

# Exact comparisons of rational numbers via cross multiplication; no floating decisions.
def lt(a,b):return a[0]*b[1]<b[0]*a[1]
def eq(a,b):return a[0]*b[1]==b[0]*a[1]
def ratio(w,p):
 x,y=w;a,b=p
 return (x,a) if x*b>=y*a else (y,b)
def minratio(W,p):
 best=None;block=None
 for w in W:
  v=ratio(w,p)
  if best is None or lt(v,best):best=v;block=w
 return best,block

def pareto(points):
 out=[];low=None
 for x,y in sorted(set(points)):
  if low is None or y<low:out.append((x,y));low=y
 return out

def frontier(H):
 # At each distinct healthy x, compute the smallest y retaining all H.
 fronts=[pareto(bag) for bag in H]; xs=sorted({x for f in fronts for x,y in f});
 state=[0]*len(fronts);prev=None;out=[]
 for x in xs:
  ys=[]
  for k,f in enumerate(fronts):
   i=state[k]
   while i<len(f) and f[i][0]<=x:i+=1
   state[k]=i
   if i==0:break
   ys.append(f[i-1][1])
  if len(ys)!=len(fronts):continue
  y=max(ys)
  if prev is None or y<prev:out.append((x,y));prev=y
 return out

def primary(H,W):
 ps=frontier(H);wf=pareto(W);g=None;opt=[]
 for p in ps:
  v,_=minratio(wf,p)
  if g is None or lt(g,v):g=v;opt=[p]
  elif eq(g,v):opt.append(p)
 assert g and opt
 return F(*g),sorted(opt),len(ps),len(wf)

def independent(H,W):
 # Separate implementation: enumerate all original y breakpoints, calculate
 # minimum x from the original unpruned bags, evaluate all original wrong vectors.
 # Ignore dominated candidate pairs only when the candidate x does not decrease.
 prev=None;g=None;opts=[];count=0
 for y in sorted({y for bag in H for x,y in bag}):
  needed=[min((x for x,b in bag if b<=y),default=None) for bag in H]
  if any(x is None for x in needed):continue
  x=max(needed)
  if prev is not None and x>=prev:continue
  prev=x;count+=1;p=(x,y)
  v=min(max(F(a,x),F(b,y)) for a,b in W)
  if g is None or v>g:g=v;opts=[p]
  elif v==g:opts.append(p)
 return g,sorted(opts),count

def accept(bag,r):return any(x<=r[0] and y<=r[1] for x,y in bag)
def check_perturb(H,W,r,eps):
 return all(any((1+eps)*x<=r[0] and (1+eps)*y<=r[1] for x,y in bag) for bag in H) and all((1-eps)*x>r[0] or (1-eps)*y>r[1] for x,y in W)

def main():
 ledger,blocked,registry,OUT=map(Path,sys.argv[1:5]);require(not OUT.exists(),"Choose a fresh output directory")
 by,truth,bearing,new,old,score,cutoff,old_results=load(ledger,blocked,registry);OUT.mkdir(parents=True)
 base={(r['scope'],r['bearing']):r for r in old_results['folds']}; rows=[];decisions=[]
 for scope in ('new_only','prior_panel_plus_new'):
  for b in sorted({bearing[t] for t in new}):
   test=[t for t in new if bearing[t]==b];train=[t for t in new if bearing[t]!=b]+(old if scope=='prior_panel_plus_new' else [])
   assert not set(test)&set(train) and all(bearing[t]!=b for t in train)
   H=[by[t] for t in train if truth[t]];W=[w for t in train if not truth[t] for w in by[t]]
   g,opts,nf,nw=primary(H,W);g2,opts2,nf2=independent(H,W);assert (g,opts,nf)==(g2,opts2,nf2),(scope,b,g,g2,opts,opts2)
   assert g>1 and len(opts)>0
   p=opts[0];ep=(g-1)/(g+1);alpha=2*g/(1+g);r=tuple(alpha*x for x in p)
   assert all(accept(bag,r) for bag in H) and not any(accept([w],r) for w in W)
   assert check_perturb(H,W,r,ep/2)
   assert not check_perturb(H,W,r,ep)
   # Ratio attaining W: equality at boundary, so actual damage enters at adverse extreme.
   witness=next(w for w in W if max(F(w[0],p[0]),F(w[1],p[1]))==g)
   assert max(F(witness[j],1)*(1-ep)/r[j] for j in range(2))==1
   # For every healthy target there is an exemplar in p; at boundary it remains retained.
   assert all(accept(bag,p) for bag in H)
   prev=base[scope,b];lex=(prev['free_r1'],prev['free_r2']);s=F(prev['scalar_cutoff']);res={k:0 for k in ('frozen','scalar','lex','margin')}
   for t in test:
    pred={'frozen':score[t]<=cutoff,'scalar':score[t]<=s,'lex':accept(by[t],lex),'margin':accept(by[t],r)}
    for k,v in pred.items():res[k]+=v==truth[t]
    decisions.append(dict(scope=scope,bearing=b,target=t,healthy=truth[t],**pred))
   assert (res['frozen'],res['scalar'],res['lex'])==(prev['frozen_correct'],prev['scalar_correct'],prev['free_correct'])
   rows.append(dict(scope=scope,bearing=b,healthy=truth[test[0]],admitted=len(test),expected=20,train_healthy=len(H),train_damage=len(W)//20,healthy_frontier=nf,damage_frontier=nw,optimal_corners=len(opts),gamma=str(g),margin=str(ep),margin_percent=float(100*ep),p1=p[0],p2=p[1],radius1=str(r[0]),radius2=str(r[1]),blocking_w1=witness[0],blocking_w2=witness[1],**{k+'_correct':v for k,v in res.items()}))
 summary={}
 for sc in ('new_only','prior_panel_plus_new'):
  rr=[row for row in rows if row['scope']==sc]; summary[sc]={}
  for k in ('frozen','scalar','lex','margin'):
   summary[sc][k]=dict(healthy_retained=sum(z[k+'_correct'] for z in rr if z['healthy']),damage_rejected=sum(z[k+'_correct'] for z in rr if not z['healthy']),all_admitted_correct=sum(z[k+'_correct']==z['admitted'] for z in rr),complete_correct=sum(z[k+'_correct']==z['expected'] for z in rr))
  summary[sc]['margin_percent_range']=[min(z['margin_percent'] for z in rr),max(z['margin_percent'] for z in rr)]
  summary[sc]['source_hold']=1
 for filename,data in [('folds.csv',rows),('decisions.csv',decisions)]:
  with (OUT/filename).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
 result=dict(status='PASS',folds=len(rows),exact_axis_parity=len(rows),baseline_parity=len(rows),direct_nominal_and_half_margin_checks=len(rows),boundary_checks=len(rows),scope='already-inspected exploratory specimen-blocked reanalysis; no raw replay or independent cohort',summary=summary)
 (OUT/'summary.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))

 prev={(r['scope'],r['target']):r for r in csv.DictReader((OUT/'decisions.csv').open())}
 rows=[];rec=[]
 def score(bag,p):return min(max(F(x,p[0]),F(y,p[1])) for x,y in bag)
 for f in csv.DictReader((OUT/'folds.csv').open()):
  sc,b=f['scope'],f['bearing'];p=int(f['p1']),int(f['p2']);G=F(f['gamma']);a=2*G/(1+G);assert int(f['healthy_frontier'])==1
  train=[t for t in new if bearing[t]!=b]+(old if sc=='prior_panel_plus_new' else []);test=[t for t in new if bearing[t]==b]
  assert not set(train)&set(test)
  H=[t for t in train if truth[t]];D=[t for t in train if not truth[t]]
  assert max(score(by[t],p) for t in H)==1 and min(score(by[t],p) for t in D)==G>1
  q={t:score(by[t],p) for t in test};eligible={t for t in test if q[t]<G};maxq=max([F(1)]+[q[t] for t in eligible]);assert maxq<G
  # A strict, attainable ray-ceiling witness; chosen for ex post diagnostic, never a deployed selector.
  cap=(G+maxq)/2;rad=tuple(cap*x for x in p)
  assert all(accept(by[t],rad)==truth[t] for t in train)
  assert {t for t in test if accept(by[t],rad)}==eligible
  assert not all(accept(by[t],tuple(G*x for x in p))==truth[t] for t in train)
  for t in test:
   nominal=q[t]<=a;assert nominal==(prev[sc,t]['margin']=='True');assert (q[t]<=1)==(prev[sc,t]['lex']=='True')
   rec.append(dict(scope=sc,bearing=b,target=t,healthy=truth[t],q=str(q[t]),q_decimal=float(q[t]),gamma=str(G),margin_multiplier=str(a),accepted_minimum=q[t]<=1,accepted_margin=nominal,ray_possible=t in eligible))
  rows.append(dict(scope=sc,bearing=b,healthy=truth[test[0]],admitted=len(test),gamma=str(G),gamma_decimal=float(G),margin_multiplier=str(a),margin_multiplier_decimal=float(a),min_q=str(min(q.values())),max_q=str(max(q.values())),min_q_decimal=float(min(q.values())),max_q_decimal=float(max(q.values())),minimum_accept=sum(v<=1 for v in q.values()),margin_accept=sum(v<=a for v in q.values()),ray_possible=len(eligible),ray_witness_multiplier=str(cap)))
 assert len(rows)==30 and len(rec)==598
 for name,data in [('radial_folds.csv',rows),('radial_records.csv',rec)]:
  with (OUT/name).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
 report={'status':'PASS','folds':len(rows),'record_scope_decisions':len(rec),'all_unique_minimal_corners':True,'strict_ray_witness_and_direct_replay':30,'scope':'retrospective, same already-inspected cohort, no new raw signal analysis','healthy_ray_ceiling':{sc:sum(r['ray_possible'] for r in rows if r['scope']==sc and r['healthy']) for sc in ('new_only','prior_panel_plus_new')},'focus':[{k:r[k] for k in ('scope','bearing','gamma_decimal','margin_multiplier_decimal','min_q_decimal','max_q_decimal','minimum_accept','margin_accept','ray_possible')} for r in rows if r['bearing'] in ('K004','K005','K006','KA15')]}
 (OUT/'radial_summary.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))

 # Verify byte-level fold and record outputs and canonical summary digests.
 expected=json.loads(Path(__file__).with_name('OUTPUT_COMMITMENTS.json').read_text())
 for n,h in expected['csv_sha256'].items():require(hashlib.sha256((OUT/n).read_bytes()).hexdigest()==h,'Output mismatch: '+n)
 for n,h in expected['summary_sha256_canonical_json'].items():require(digest(json.loads((OUT/n).read_text()))==h,'Summary mismatch: '+n)
 print('PASS: four exact CSV outputs and two summary commitments.')

if __name__=='__main__':main()
