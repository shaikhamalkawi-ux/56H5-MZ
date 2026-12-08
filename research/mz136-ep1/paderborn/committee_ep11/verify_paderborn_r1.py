#!/usr/bin/env python3
"""Independent exact certificate review from saved R1 coefficients.

Does not call production score, distance, sweep, corner or replay functions.
The full-retention upper bound is the number of represented targets; a verified
radius attaining that bound proves the exact ceiling without another search.
No raw-signal extraction, fitting changes, or source-result mutation occurs.
"""
from pathlib import Path
from fractions import Fraction
from collections import Counter
import ast
import csv
import hashlib
import json

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / 'evidence_ep11/validation'
R = BASE / 'results_R1'
LOCK = '34a62766b01778bd2c95858d3867930d684892fa85eaebec48235ca8adadb33c'
AMENDMENT = '00e8e86e6ea40ae68ab333cf8448c8afd1314b292efaac2560b97eafa86a5f2d'
CODE = 'af3772cc37cedba395e648d83a8477320741a394339cbfee4c337efb59039a1f'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


assert digest(BASE / 'ANALYSIS_LOCK.json') == LOCK
assert digest(BASE / 'AMENDMENT_R1.json') == AMENDMENT
assert digest(BASE / 'analyze_paderborn_r1.py') == CODE
cfg = json.loads((BASE / 'ANALYSIS_LOCK.json').read_text())
model = json.loads((R / 'FROZEN_MODEL.json').read_text())
summary = json.loads((R / 'SUMMARY.json').read_text())
audit = json.loads((R / 'EXACT_RETENTION_AUDIT.json').read_text())
assert model['analysis_lock_sha256'] == LOCK
assert model['amendment_sha256'] == AMENDMENT
channels = cfg['representation']['channels']
context = cfg['selection']['operating_context']


def read_rows(name):
    with (R / name).open(newline='') as f:
        return list(csv.DictReader(f))


def names(bearing):
    return [f'{context}_{bearing}_{i}.mat' for i in range(1, 21)]


# Compare the two existing mathematical implementations before reviewing data.
def function_trees(path):
    tree = ast.parse(path.read_text())
    return {n.name: ast.dump(n, include_attributes=False)
            for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)}


r0 = function_trees(BASE / 'R0_HOLD/analyze_paderborn.py')
r1 = function_trees(BASE / 'analyze_paderborn_r1.py')
unchanged_functions = ['d2', 'dist', 'inside', 'score', 'sweep', 'maximal_corners']
assert all(r0[name] == r1[name] for name in unchanged_functions)

features = {}
for row in read_rows('FEATURES.csv'):
    key = row['file'], row['channel']
    assert key not in features
    features[key] = tuple(int(row[f'ar{k}_q']) for k in range(1, 6))
all_names = [n for bearing in ['K001', 'K002', 'K003', 'KA04', 'KI04']
             for n in names(bearing)]
assert set(features) == {(n, channel) for n in all_names for channel in channels}


def squared_vector(left, right):
    result = []
    for channel in channels:
        a, b = features[left, channel], features[right, channel]
        result.append(sum((a[k] - b[k]) * (a[k] - b[k]) for k in range(5)))
    return tuple(result)


refs, cal = names('K001'), names('K002')
assert model['references'] == refs and model['calibration'] == cal
assert not set(refs).intersection(cal)
scales = tuple(max(squared_vector(a, b)[j] for a in refs for b in refs)
               for j in range(3))
assert all(s > 0 for s in scales)


def coherent_score(name):
    per_exemplar = []
    for ref in refs:
        d = squared_vector(name, ref)
        per_exemplar.append(max(Fraction(d[j], scales[j]) for j in range(3)))
    value = min(per_exemplar)
    witnesses = {ref for ref, q in zip(refs, per_exemplar) if q == value}
    return value, witnesses


cal_scores = [coherent_score(n)[0] for n in cal]
lam = max(cal_scores)
radii = tuple(lam * s for s in scales)
assert list(scales) == model['scale_exact']
assert lam == Fraction(model['lambda_exact'])
assert cal_scores == list(map(Fraction, model['calibration_scores_exact']))
assert radii == tuple(map(Fraction, model['radii_exact']))
assert all(coherent_score(n)[0] <= lam for n in cal)

decisions = read_rows('FROZEN_DECISIONS.csv')
held_names = names('K003') + names('KA04') + names('KI04')
assert len(decisions) == len(held_names) == 60
assert set(row['file'] for row in decisions) == set(held_names)
counts, ranges = {}, {}
for bearing in ['K003', 'KA04', 'KI04']:
    counts[bearing] = Counter()
    ranges[bearing] = []
for row in decisions:
    n = row['file']
    q, best_refs = coherent_score(n)
    expected = 'RETAIN_HEALTHY' if q <= lam else 'REJECT'
    box_accepts = any(all(squared_vector(n, ref)[j] <= radii[j] for j in range(3))
                      for ref in refs)
    assert Fraction(row['score_exact']) == q
    assert Fraction(row['threshold_exact']) == lam
    assert row['decision'] == expected
    assert row['best_coherent_exemplar'] in best_refs
    assert box_accepts == (expected == 'RETAIN_HEALTHY')
    assert n in names(row['bearing'])
    counts[row['bearing']][expected] += 1
    ranges[row['bearing']].append(q)

ledger = read_rows('EXACT_DISTANCE_LEDGER.csv')
expected_pairs = {(n, ref) for n in held_names for ref in refs}
assert len(ledger) == 1200
assert {(row['target'], row['exemplar']) for row in ledger} == expected_pairs
for row in ledger:
    assert tuple(int(row[f'd{j}']) for j in range(3)) == squared_vector(
        row['target'], row['exemplar'])
    expected_role = 'represented' if row['target'] in names('K003') else 'hard_exclusion'
    assert row['role'] == expected_role

healthy, damage = names('K003'), names('KA04') + names('KI04')
wrong = [squared_vector(n, ref) for n in damage for ref in refs]
assert len(wrong) == 800
assert len(audit['all_optimal_sets']) == 1
witness = audit['all_optimal_sets'][0]
radius = witness['radius']
assert len(radius) == 3 and all(isinstance(r, int) and r >= 0 for r in radius)
assert all(any(w[j] > radius[j] for j in range(3)) for w in wrong)
retained = [n for n in healthy
            if any(all(squared_vector(n, ref)[j] <= radius[j] for j in range(3))
                   for ref in refs)]
assert retained == healthy == witness['retained']
assert witness['retained_count'] == len(healthy) == 20
assert witness['mask'] == 2 ** len(healthy) - 1 == 1048575
assert set(witness['coherent_exemplar_witnesses']) == set(healthy)
for n, ref in witness['coherent_exemplar_witnesses'].items():
    assert ref in refs
    assert all(squared_vector(n, ref)[j] <= radius[j] for j in range(3))
assert audit['primary_method']['ceiling'] == audit['independent_method']['ceiling'] == 20
assert audit['fixed_forbidden_distance_vectors'] == 800
assert summary['retrospective_ceiling'] == 20
for row in summary['held_results']:
    assert row['retained'] == counts[row['bearing']]['RETAIN_HEALTHY']
    assert row['rejected'] == counts[row['bearing']]['REJECT']

result = {
    'status': 'PASS',
    'review_phase': 'Post-result exact arithmetic review, separate from pre-result method review',
    'analysis_version': 'R1_AMENDED',
    'analysis_lock_sha256': LOCK,
    'amendment_sha256': AMENDMENT,
    'production_r1_sha256': CODE,
    'unchanged_math_function_asts_R0_R1': unchanged_functions,
    'independent_score_and_distance_code': True,
    'production_search_algorithms_called': False,
    'verified_coefficient_rows': len(features),
    'recomputed_held_scores_and_decisions': len(decisions),
    'recomputed_distance_vectors': len(ledger),
    'full_fixed_forbidden_vectors_checked': len(wrong),
    'frozen_scale': list(scales),
    'frozen_threshold': str(lam),
    'threshold_attaining_calibration_records': [n for n, q in zip(cal, cal_scores) if q == lam],
    'held_counts': {b: dict(c) for b, c in counts.items()},
    'held_score_ranges_exact': {b: {'minimum': str(min(q)), 'maximum': str(max(q))}
                                for b, q in ranges.items()},
    'oracle_ceiling': 20,
    'oracle_proof': 'Verified radius retains all 20 targets and strictly excludes all 800 wrong vectors; the target-count upper bound is 20.',
    'oracle_radius': radius,
    'optimal_identity_mask': witness['mask'],
    'unique_optimum_identity_interpretation': 'Only one subset can contain all 20 represented targets; uniqueness is automatic at full retention and is not a separate demonstration of a nontrivial identity ambiguity.',
    'not_verified_here': ['Raw-signal AR extraction', 'Physical calibration uncertainty',
                          'Population accuracy', 'Prospective field performance'],
    'input_hashes': {name: digest(R / name) for name in [
        'FEATURES.csv', 'FROZEN_MODEL.json', 'FROZEN_DECISIONS.csv',
        'EXACT_DISTANCE_LEDGER.csv', 'EXACT_RETENTION_AUDIT.json', 'SUMMARY.json']},
}
(HERE / 'PADERBORN_R1_SECOND_REVIEW_QA.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps(result, indent=2))
