"""Exact replay of the published two-record UPC conflict; standard library only.

The input contains previously reported derived squared distances, not raw signals.
This verifies a fixed finite ledger; no physical calibration or new experiment.
"""
from pathlib import Path
from fractions import Fraction
import csv,json,itertools,argparse

def dominates(radius,vector):
    return all(v<=r for v,r in zip(vector,radius))

def score(radius,wrong):
    return min(max(Fraction(v,r) for v,r in zip(w,radius)) for w in wrong)

def run(source):
    rows=list(csv.DictReader(source.open(newline='')))
    assert [r['target'] for r in rows]==['1:19','1:28']
    arrays=[json.loads(r['correct']) for r in rows]
    pools=[json.loads(r['wrong']) for r in rows]
    wrong=sum(pools,[])
    assert [len(v) for v in arrays]==[40,40] and len(wrong)==80
    own=[sum(not any(dominates(a,w) for w in w0) for a in arr) for arr,w0 in zip(arrays,pools)]
    pooled=[sum(not any(dominates(a,w) for w in wrong) for a in arr) for arr in arrays]
    assert own==[5,38] and pooled==[5,0]
    values=[];shared_scale_checks=0
    scales=[Fraction(7,5),Fraction(4,3),Fraction(9,2)]
    wrong_scaled=[[v*c for v,c in zip(w,scales)] for w in wrong]
    for a,b in itertools.product(*arrays):
        p=list(map(max,zip(a,b)))
        g=score(p,wrong)
        ps=[v*c for v,c in zip(p,scales)]
        assert score(ps,wrong_scaled)==g
        shared_scale_checks+=1
        values.append(g)
    gamma=max(values)
    assert len(values)==1600 and all(g<=1 for g in values)
    assert gamma==Fraction(118648728968511,119747212457750)
    eps=(1-gamma)/(1+gamma)
    assert (1+eps)*gamma==1-eps
    assert (1+Fraction(46,10000))*gamma<1-Fraction(46,10000)
    after=eps+Fraction(1,10**12)
    assert (1+after)*gamma>1-after
    return {'status':'PASS','source_role':'published derived distances; fixed-ledger verification',
            'assignments':len(values),'all_joint_assignments_blocked':True,
            'individually_safe_own_wrong_pools':own,'individually_safe_fixed_union_wrong_pool':pooled,
            'gamma_exact':str(gamma),'stable_infeasibility_boundary_exact':str(eps),
            'stable_infeasibility_boundary_percent_display':float(100*eps),
            'shared_positive_channel_scale_checks':shared_scale_checks,
            'equality_is_infeasible':True,'physical_calibration':'NOT_ESTABLISHED',
            'new_measured_experiments':0}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--data',type=Path,default=Path(__file__).resolve().parents[1]/'data/published_figure_inputs/upc_two_targets.csv');p.add_argument('--output',type=Path)
    args=p.parse_args();result=run(args.data);s=json.dumps(result,indent=2)+'\n'
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(s)
    print(s)
