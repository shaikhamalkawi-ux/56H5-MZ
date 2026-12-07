"""Independent small-grid, shared-mode and quantizer checks; no physical data."""
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import random

from sensor_distance_bridge import (pair_bounds, squared_distance_box, relative_radius,
                                    quantized_interval, propagate_records, demo,
                                    endpoint_feasibility, metrology_readiness)

SEED = 20261207
rng = random.Random(SEED)
counts = {"box_extrema": 0, "shared_mode_containment": 0,
          "quantizer_cells": 0, "family_endpoint_containment": 0,
          "positive_scale_family_invariance": 0, "endpoint_oracle": 0,
          "edge_checks": 0, "admission_checks": 0}


def families(A, W):
    # Independent exhaustive radius grid: all critical coordinates plus zero.
    # This intentionally does not call the paper's frontier or ceiling routine.
    points = [tuple(sorted({F(0)} | {a[j] for options in A for a in options}))
              for j in range(len(A[0][0]))]
    result = set()
    for r in product(*points):
        if any(all(w[j] <= r[j] for j in range(len(r))) for w in W):
            continue
        retained = [t for t, options in enumerate(A)
                    if any(all(a[j] <= r[j] for j in range(len(r))) for a in options)]
        for mask in range(1 << len(retained)):
            result.add(tuple(retained[k] for k in range(len(retained)) if mask >> k & 1))
    return result


for _ in range(250):
    n = rng.randint(1, 4)
    z = [F(rng.randint(-20, 20), 4) for _ in range(n)]
    h = [F(rng.randint(0, 10), 4) for _ in range(n)]
    bound = squared_distance_box(z, h)
    # Exhaust all endpoint vertices for the maximum, and independent clipped
    # stationary/endpoints for the minimum. This checks zero crossings too.
    vertices = list(product(*[(a - b, a + b) for a, b in zip(z, h)]))
    minimum_candidates = list(product(*[
        tuple({a - b, a + b} | ({F(0)} if a - b <= 0 <= a + b else set()))
        for a, b in zip(z, h)]))
    norm = lambda x: sum(v * v for v in x)
    assert bound["upper"] == max(map(norm, vertices))
    assert bound["lower"] == min(map(norm, minimum_candidates))
    counts["box_extrema"] += 1

for _ in range(100):
    y, c = [F(rng.randint(-10, 10)) for k in range(3)], [F(rng.randint(-10, 10)) for k in range(3)]
    ay = [[rng.randint(-2, 2) for l in range(2)] for k in range(3)]
    ac = [[rng.randint(-2, 2) for l in range(2)] for k in range(3)]
    pb, ry, rc = [F(1, 4), F(1, 3)], [F(1, 10)] * 3, [F(1, 20)] * 3
    b = pair_bounds(y, c, ry, rc, ay, ac, pb)
    # Exhaust all 2^8 vertices in the original shared-parameter/residual model.
    for signs in product((-1, 1), repeat=8):
        th = [s * v for s, v in zip(signs[:2], pb)]
        yp = [y[k] + sum(ay[k][l] * th[l] for l in range(2)) + signs[2+k]*ry[k] for k in range(3)]
        cp = [c[k] + sum(ac[k][l] * th[l] for l in range(2)) + signs[5+k]*rc[k] for k in range(3)]
        distance = sum((a-b)**2 for a, b in zip(yp, cp))
        assert b["lower"] <= distance <= b["upper"]
        counts["shared_mode_containment"] += 1

for base in range(-8, 9):
    for halfwidth in (F(0), F(1, 4), F(1, 2), F(3, 4), F(1)):
        nominal = F(base, 2)
        lo, hi = quantized_interval(nominal, halfwidth, 1)
        vals = [nominal - halfwidth + (2 * halfwidth * k) / 40 for k in range(41)]
        # Fraction.__round__ independently implements nearest-even exact rounding.
        expected = [round(v) for v in vals]
        assert lo == min(expected) and hi == max(expected)
        counts["quantizer_cells"] += 1

for _ in range(150):
    A = [[tuple(F(rng.randint(0, 7)) for j in range(2)) for opt in range(2)] for t in range(3)]
    W = [tuple(F(rng.randint(0, 7)) for j in range(2)) for w in range(3)]
    # Heterogeneous absolute envelopes, including zero entries and exact ties.
    alo = [[tuple(max(F(0), v-F(1, 2)) for v in a) for a in options] for options in A]
    ahi = [[tuple(v+F(1, 2) for v in a) for a in options] for options in A]
    wlo = [tuple(max(F(0), v-F(1, 3)) for v in w) for w in W]
    whi = [tuple(v+F(1, 3) for v in w) for w in W]
    fm, fp = families(ahi, wlo), families(alo, whi)
    rows = []
    for t,(low,high) in enumerate(zip(alo,ahi)):
        for i,(lv,uv) in enumerate(zip(low,high)):
            for ch,(l,u) in enumerate(zip(lv,uv)):
                rows.append({"target":str(t),"exemplar":str(i),"role":"true","target_role":"represented",
                             "channel":str(ch),"adverse":u,"favorable":l})
    for i,(lv,uv) in enumerate(zip(wlo,whi)):
        for ch,(l,u) in enumerate(zip(lv,uv)):
            rows.append({"target":"excluded","exemplar":str(i),"role":"wrong","target_role":"exclusion_only",
                         "channel":str(ch),"adverse":l,"favorable":u})
    for ep,family in (("adverse",fm),("favorable",fp)):
        result = endpoint_feasibility(rows,ep)
        assert (result["verdict"] == "FEASIBLE") == ((0,1,2) in family)
        counts["endpoint_oracle"] += 1
    for _interior in range(5):
        ai = [[tuple(l+(u-l)*F(rng.randint(0, 4),4) for l,u in zip(la,ua))
               for la,ua in zip(lo,hi)] for lo,hi in zip(alo,ahi)]
        wi = [tuple(l+(u-l)*F(rng.randint(0, 4),4) for l,u in zip(lo,hi)) for lo,hi in zip(wlo,whi)]
        assert fm <= families(ai,wi) <= fp
        counts["family_endpoint_containment"] += 1
    factors = (F(rng.randint(1, 9),3), F(rng.randint(1, 9),5))
    asc = [[tuple(v*factors[j] for j,v in enumerate(a)) for a in options] for options in A]
    wsc = [tuple(v*factors[j] for j,v in enumerate(w)) for w in W]
    assert families(A,W) == families(asc,wsc)
    counts["positive_scale_family_invariance"] += 1

cancel = pair_bounds([1, 3], [4, 5], y_modes=[[1, 2], [3, 4]],
                     c_modes=[[1, 2], [3, 4]], parameter_bounds=[999, 999])
assert cancel["lower"] == cancel["upper"] == 13
counts["edge_checks"] += 1
assert relative_radius([squared_distance_box([0], [1])]) is None
counts["edge_checks"] += 1
assert relative_radius([squared_distance_box([0], [0])]) == 0
counts["edge_checks"] += 1
assert relative_radius([squared_distance_box([2], [1])]) == F(5, 4)
counts["edge_checks"] += 1
try:
    pair_bounds([1.1], [0])
    raise AssertionError("binary float accepted")
except TypeError:
    counts["edge_checks"] += 1
try:
    pair_bounds([1], [0], residual_y=[-1])
    raise AssertionError("negative bound accepted")
except ValueError:
    counts["edge_checks"] += 1
sample = propagate_records(demo())
assert sample["physical_calibration_performed"] is False
assert sample["distance_records"][0]["difference_halfwidth"] == (F(3,20), F(3,20))
assert sample["relative_radius"] == F(309,2600)
counts["edge_checks"] += 1
assert sample["mathematical_status"] == "ROBUST_FEASIBLE"
assert sample["metrology_readiness"]["status"] == "HOLD_MISSING_EVIDENCE"
counts["edge_checks"] += 1

def single_pair_demo(true_feature, wrong_feature, bound):
    return [{"target":"q", "exemplar":role, "channel":"c1", "role":role,
             "target_role":"represented",
             "y":[0], "c":[value], "residual_c":[bound]}
            for role,value in (("true",true_feature),("wrong",wrong_feature))]

assert propagate_records(single_pair_demo(1,2,0))["mathematical_status"] == "ROBUST_FEASIBLE"
counts["edge_checks"] += 1
assert propagate_records(single_pair_demo(2,1,0))["mathematical_status"] == "ROBUST_INFEASIBLE"
counts["edge_checks"] += 1
assert propagate_records(single_pair_demo(1,2,2))["mathematical_status"] == "UNDETERMINED_FROM_ENCLOSURE"
counts["edge_checks"] += 1
zero = propagate_records(single_pair_demo(0,2,"1/10"))
assert zero["mathematical_status"] == "ROBUST_FEASIBLE" and zero["relative_radius"] is None
counts["edge_checks"] += 1
capped_rows = single_pair_demo(2,1,0)
capped_rows.insert(1, {"target":"q", "target_role":"represented", "exemplar":"second_true",
                       "channel":"c1", "role":"true", "y":[0], "c":[0]})
capped = propagate_records(capped_rows, max_assignments=1)
assert capped["mathematical_status"] == "HOLD_COMPUTATION"
counts["edge_checks"] += 1
fields = ("measurement_model", "instrument_chain_identity", "calibration_reference",
          "operating_conditions", "joint_error_set", "preprocessing_quantization")
gate = metrology_readiness({k:"user supplied locator" for k in fields})
assert gate["status"] == "DOCUMENTATION_FIELDS_PRESENT_VERIFICATION_REQUIRED"
assert not gate["evidence_verified_by_adapter"]
counts["edge_checks"] += 1

def must_reject(action):
    try:
        action()
    except ValueError:
        counts["admission_checks"] += 1
    else:
        raise AssertionError("Invalid admission was accepted")

wrong_only = [single_pair_demo(1,2,0)[1]]
must_reject(lambda: propagate_records(wrong_only))
wrong_only_excluded = [dict(wrong_only[0], target_role="exclusion_only")]
assert propagate_records(wrong_only_excluded)["mathematical_status"] == "ROBUST_FEASIBLE"
counts["admission_checks"] += 1
all_excluded_zero = [dict(wrong_only_excluded[0], c=[0])]
assert propagate_records(all_excluded_zero)["mathematical_status"] == "ROBUST_INFEASIBLE"
counts["admission_checks"] += 1
must_reject(lambda: propagate_records([dict(single_pair_demo(1,2,0)[0],target_role="exclusion_only")]))
inconsistent = single_pair_demo(1,2,0)
inconsistent[1]["target_role"] = "exclusion_only"
must_reject(lambda: propagate_records(inconsistent))
contradictory = single_pair_demo(1,2,0)
contradictory[1]["exemplar"] = "true"
must_reject(lambda: propagate_records(contradictory))
incomplete = single_pair_demo(1,2,0)
incomplete.append(dict(incomplete[0],channel="c2"))
must_reject(lambda: propagate_records(incomplete))
missing_role = single_pair_demo(1,2,0)
missing_role[0].pop("target_role")
must_reject(lambda: propagate_records(missing_role))
bad_endpoint = [{"target":"q", "exemplar":"a", "channel":"c", "target_role":"represented",
                 "role":"true", "adverse":-1, "favorable":0}]
must_reject(lambda: endpoint_feasibility(bad_endpoint,"adverse"))
for invalid in (0,-1,True,1.5,"10"):
    must_reject(lambda invalid=invalid: propagate_records(single_pair_demo(1,2,0),max_assignments=invalid))

qa = {"status":"PASS", "seed":SEED, "purpose":"Adapter verification only; no physical experiment",
      "checks":counts, "total_checks":sum(counts.values()),
      "all_arithmetic":"Python Fraction; exact rational comparisons",
      "independent_oracles":"explicit coordinate extrema, shared-mode vertex enumeration, Fraction rounding, complete critical-radius grids"}
Path(__file__).with_name("SENSOR_BRIDGE_QA.json").write_text(json.dumps(qa,indent=2)+"\n")
print(json.dumps(qa,indent=2))
