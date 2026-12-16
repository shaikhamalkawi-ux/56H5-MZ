"""Portable replay from publisher MAT members, independent of local ZIP layout.
Full scope requires all 400 members; --bearings explicitly limits scope.
Python 3, NumPy and SciPy. No network access or private Drive IDs required.
"""
import argparse,csv,hashlib,io,json,os,zlib
from pathlib import Path
from fractions import Fraction
os.environ.setdefault('OPENBLAS_NUM_THREADS','1');os.environ.setdefault('OMP_NUM_THREADS','1')
import numpy as np,scipy
from scipy.io import loadmat
from scipy.linalg import lstsq

def require(ok,msg):
    if not ok:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(x):return sha(json.dumps(x,sort_keys=True,separators=(',',':')).encode())
def d2(a,b):return sum((x-y)**2 for x,y in zip(a,b))
def verify_member(path,row,channels):
    raw=path.read_bytes();require(len(raw)==row['bytes'] and sha(raw)==row['sha256'] and f'{zlib.crc32(raw):08x}'==row['crc32'],'Source member identity mismatch: '+row['file'])
    m=loadmat(io.BytesIO(raw),simplify_cells=True);n=path.stem
    require([k for k in m if not k.startswith('__')]==[n],'MAT root mismatch '+n)
    root=m[n];Y={y['Name']:y for y in root['Y']};require(all(c in Y for c in channels),'Missing channel '+n)
    idx={int(Y[c]['XIndex']) for c in channels};require(len(idx)==1,'Distinct native axes '+n)
    t=np.asarray(root['X'][idx.pop()-1]['Data'],float).reshape(-1);v=[np.asarray(Y[c]['Data'],float).reshape(-1) for c in channels]
    require(len(t)>5 and np.isfinite(t).all() and np.all(np.diff(t)>0) and all(len(x)==len(t) and np.isfinite(x).all() for x in v),'Invalid native axis/signals '+n)
    duration=float(t[-1]-t[0]);admitted=3.9<=duration<=4.1
    require(admitted==(row['admission']=='ADMIT'),'Admission mismatch '+n)
    if not admitted:return None,{'file':row['file'],'native_span':duration,'samples':len(t),'reason':'Frozen native span gate; no features or decision'}
    out=[]
    for c,x in zip(channels,v):
        expected=row['features'][c];require(sha(np.ascontiguousarray(x,dtype='<f8').tobytes())==expected['signal_sha256'],'Signal identity mismatch '+n+' '+c)
        y=x-x.mean();A=np.column_stack([y[5-j:len(y)-j] for j in range(1,6)]);b=y[5:]
        p,_,rank,_=np.linalg.lstsq(A,b,rcond=None);q,_,rank2,_=lstsq(A,b,cond=None,lapack_driver='gelsy')
        require(rank==rank2==5 and np.isfinite(p).all() and np.isfinite(q).all(),'Rank/finiteness '+n+' '+c)
        a=np.rint(p*1e6).astype(np.int64).tolist();r=np.rint(q*1e6).astype(np.int64).tolist()
        require(a==r and digest(a)==expected['feature_sha256'],'Rounded coefficient mismatch '+n+' '+c);out.append(a)
    return out,None

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('mat_dir',type=Path);ap.add_argument('--bearings',nargs='+');ap.add_argument('--out',type=Path,required=True);args=ap.parse_args()
    reg=json.loads(Path(__file__).with_name('MEMBER_REGISTRY.json').read_text());allrows=reg['records'];B={r['bearing'] for r in allrows};sel=B if not args.bearings else set(args.bearings)
    require(sel<=B and {'K001','K002'}<=sel,'Unknown bearing or missing K001/K002')
    rows=[r for r in allrows if r['bearing'] in sel];wanted={r['file'] for r in rows};found={}
    for p in args.mat_dir.rglob('*.mat'):
        if p.name in wanted:
            require(p.name not in found,'Duplicate selected filename '+p.name);found[p.name]=p
    require(set(found)==wanted,'Missing selected files: '+str(sorted(wanted-set(found))))
    require(not args.out.exists(),'Output already exists; choose new directory');args.out.mkdir(parents=True)
    feats={};holds=[]
    for row in rows:
        f,h=verify_member(found[row['file']],row,reg['channels'])
        if h:holds.append(h)
        else:feats[row['file']]=f
        if row['file'].endswith('_20.mat'):print(row['bearing'],'verified',flush=True)
    refs=[feats[r['file']] for r in rows if r['role']=='reference'];cal=[feats[r['file']] for r in rows if r['role']=='calibration']
    require(len(refs)==len(cal)==20,'Reference or calibration count')
    scales=[max(d2(a[j],b[j]) for a in refs for b in refs) for j in range(3)];require(scales==reg['scales'],'Scale mismatch')
    def distances(f):return [[d2(f[j],r[j]) for j in range(3)] for r in refs]
    def score(D,J):return min(max(Fraction(d[j],scales[j]) for j in J) for d in D)
    cal_scores=[str(score(distances(f),[0,1,2])) for f in cal];threshold=max(map(Fraction,cal_scores));require(str(threshold)==reg['threshold'] and digest(cal_scores)==reg['calibration_score_sha256'],'Threshold or calibration-score mismatch')
    dec=[];Drows=[]
    for r in rows:
        n=r['file']
        if n not in feats or 'score_sha256' not in r:continue
        D=distances(feats[n]);f=score(D,[0,1,2]);g=score(D,[1,2]);o={'full_score':str(f),'full_accept':f<=threshold,'reduced_score':str(g),'reduced_accept':g<=threshold}
        require(digest({k:o[k] for k in r['score_fields']})==r['score_sha256'],'Score/decision mismatch '+n)
        dec.append({'file':n,'bearing':r['bearing'],'role':r['role'],**o,'full_correct':o['full_accept']==r['role'].endswith('_healthy'),'reduced_correct':o['reduced_accept']==r['role'].endswith('_healthy')})
        Drows.extend({'file':n,'ref':i+1,'d0':d[0],'d1':d[1],'d2':d[2]} for i,d in enumerate(D))
    def writecsv(name,rr):
        if rr:
            with (args.out/name).open('w',newline='') as f:
                w=csv.DictWriter(f,fieldnames=list(rr[0]));w.writeheader();w.writerows(rr)
    writecsv('DECISIONS.csv',dec);writecsv('DISTANCE_LEDGER.csv',Drows)
    by=[]
    for b in sorted(sel):
        d=[r for r in dec if r['bearing']==b];by.append({'bearing':b,'admitted':sum(r['bearing']==b and r['file'] in feats for r in rows),'holds':sum(h['file'].split('_')[-2]==b for h in holds),'decisions':len(d),'full_correct':sum(r['full_correct'] for r in d),'reduced_correct':sum(r['reduced_correct'] for r in d)})
    summary={'status':'PASS_FULL_SOURCE_SCOPE' if sel==B else 'PASS_EXPLICIT_PARTIAL_SCOPE','source_files_verified':len(rows),'registry_files':len(allrows),'selected_bearings':sorted(sel),'admitted_files':len(feats),'verified_rounded_vectors':3*len(feats),'verified_rounded_coordinates':15*len(feats),'recomputed_scales':scales,'recomputed_threshold':str(threshold),'verified_frozen_scores':sum(len(r['score_fields'])//2 for r in rows if 'score_sha256' in r and r['file'] in feats),'distance_vectors_reconstructed':len(Drows),'holds':holds,'by_bearing':by,'numpy':np.__version__,'scipy':scipy.__version__,'scope':'Raw-member replay and frozen decision parity only; no prospective trial, no full retention or LOBO optimization replay in this script. No claim about unselected files or a physical calibration.'}
    (args.out/'RECEIPT.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
