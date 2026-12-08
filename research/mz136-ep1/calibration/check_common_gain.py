"""Exact constructed checks for the common-gain quantifier consequence.

No measured data, instrument calibration or historical result is consumed.
The analytic proof handles the continuum; these finite checks guard the
strict/equality and empty/zero implementation conventions.
"""
from fractions import Fraction as F
from itertools import product, combinations
from pathlib import Path
import json, math

def below(a,r):return all(x<=y for x,y in zip(a,r))
def join(options,m):return tuple(max([F(0)]+[a[j] for a in options]) for j in range(m))
def ratio(w,p):
    return max((F(x,y) if y else (math.inf if x else F(0))) for x,y in zip(w,p))
def gamma(A,W,m):
    joins=[join(options,m) for options in product(*A)]
    return max(min((ratio(w,p) for w in W),default=math.inf) for p in joins)
def accepts(A,W,r,lam):
    return all(any(below(tuple(lam*x for x in a),r) for a in bag) for bag in A) and all(not below(tuple(lam*x for x in w),r) for w in W)
def robust_grid(A,W,m,lo,hi):
    # Search all actual true-entry breakpoints from three physical gain
    # realizations, without forming a synthetic adverse ledger or using Gamma.
    gains=(lo,(lo+hi)/2,hi)
    grid=[sorted({F(0)}|{g*a[j] for g in gains for bag in A for a in bag}) for j in range(m)]
    return any(all(accepts(A,W,r,g) for g in gains) for r in product(*grid))
def fixed_ledger(A,W,m):
    return any(all(not below(w,join(options,m)) for w in W) for options in product(*A))

def check_case(A,W,m,lo,hi):
    score=gamma(A,W,m)
    predicted=(score==math.inf or lo*score>hi)
    observed=robust_grid(A,W,m,lo,hi)
    assert predicted==observed,(A,W,lo,hi,score,predicted,observed)
    nominal=fixed_ledger(A,W,m)
    for lam in (lo,(lo+hi)/2,hi):
        assert fixed_ledger([[tuple(lam*x for x in a) for a in bag] for bag in A],[tuple(lam*x for x in w) for w in W],m)==nominal
    return {'gamma':'infinity' if score==math.inf else str(score),'uniform_radius_exists':observed,'adaptive_radius_exists':nominal}

intervals=[(F(1),F(1)),(F(1),F(2)),(F(1),F(4)),(F(1),F(3,2)),(F(1,2),F(2))]
vectors=[(F(i),) for i in range(3)]
bags=[list(c) for n in range(1,4) for c in combinations(vectors,n)]
wrongsets=[list(c) for n in range(4) for c in combinations(vectors,n)]
count=0
for target_count in range(3):
    for A in product(bags,repeat=target_count):
        for W in wrongsets:
            for lo,hi in intervals:
                check_case(A,W,1,lo,hi);count+=1
fixtures={
 'quantifier_gap':([[(F(1),)]],[(F(2),)],1,F(1),F(4)),
 'strict_boundary':([[(F(1),)]],[(F(2),)],1,F(1),F(2)),
 'strict_inside':([[(F(1),)]],[(F(2),)],1,F(1),F(3,2)),
 'collapsed_interval':([[(F(1),)]],[(F(2),)],1,F(1),F(1)),
 'zero_true_positive_wrong':([[(F(0),)]],[(F(1),)],1,F(1),F(4)),
 'zero_forbidden':([[(F(1),)]],[(F(0),)],1,F(1),F(4)),
 'empty_forbidden':([[(F(1),)]],[],1,F(1),F(4)),
 'no_represented_targets':([],[(F(1),)],1,F(1),F(4)),
 'empty_all':([],[],1,F(1),F(4)),
 'coherent_options_boundary':([[(F(1),F(3)),(F(3),F(1))]],[(F(3),F(3))],2,F(1),F(3)),
 'coherent_options_inside':([[(F(1),F(3)),(F(3),F(1))]],[(F(3),F(3))],2,F(1),F(2)),
 'channelwise_relaxation_failure':([[(F(1),F(4)),(F(4),F(1))],[(F(2),F(3)),(F(3),F(2))]],[(F(2),F(4)),(F(4),F(2))],2,F(1),F(2))
}
out={name:check_case(*args) for name,args in fixtures.items()}
result={'status':'PASS','scope':'Exact rational constructed regression only. The continuum statement rests on the analytic proof. No physical or historical data were reanalyzed.','exhaustive_one_dimensional_cases':count,'named_boundary_cases':out,'assumptions':['Finite nonnegative ledger','Every represented target has a nonempty desired bag; explicit exclusion-only targets contribute no desired bag','The same positive finite squared-distance gain multiplies every true and forbidden entry','One fixed radius must satisfy the complete declared contract for all gains','Weak true acceptance and strict wrong exclusion; equality does not pass']}
Path(__file__).with_name('COMMON_GAIN_QA.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['status'],'exhaustive_one_dimensional_cases':count,'named_boundary_cases':len(out)}))
