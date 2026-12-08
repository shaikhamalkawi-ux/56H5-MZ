#!/usr/bin/env python3
"""Independent constructed-ledger check; no MAT/raw/held-result reads.

Only AST-selected pure functions are loaded from the locked production source.
The direct oracle does not call the production comparison predicate or sweep.
"""
import ast
import hashlib
import itertools
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parent / 'evidence_ep11/validation'
SOURCE = (BASE / 'R0_HOLD/analyze_paderborn.py'
          if (BASE / 'R0_HOLD/analyze_paderborn.py').is_file()
          else BASE / 'analyze_paderborn.py')
EXPECTED = '0ace5db7994a8569bd7d9f74181773dd010e53cb4b880498e47899da8617cd1f'
raw = SOURCE.read_bytes()
assert hashlib.sha256(raw).hexdigest() == EXPECTED
tree = ast.parse(raw, filename=str(SOURCE))
names = {'inside', 'sweep', 'maximal_corners'}
nodes = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in names]
assert {n.name for n in nodes} == names
namespace = {}
exec(compile(ast.Module(body=nodes, type_ignores=[]), str(SOURCE), 'exec'), namespace)


def direct_grid(bags, wrong):
    caps = [max(v[j] for bag in bags for v in bag) for j in range(3)]
    best = -1
    masks = set()
    for radius in itertools.product(*(range(cap + 1) for cap in caps)):
        if any(all(w[j] <= radius[j] for j in range(3)) for w in wrong):
            continue
        mask = 0
        for i, bag in enumerate(bags):
            if any(all(a[j] <= radius[j] for j in range(3)) for a in bag):
                mask |= 1 << i
        count = mask.bit_count()
        if count > best:
            best, masks = count, {mask}
        elif count == best:
            masks.add(mask)
    return best, masks


def check(bags, wrong):
    expected = direct_grid(bags, wrong)
    for method in ('sweep', 'maximal_corners'):
        actual = namespace[method](bags, wrong)
        got = actual['ceiling'], set(actual['optimal_masks'])
        assert got == expected, (method, bags, wrong, expected, got)
    return {'ceiling': expected[0], 'optimal_masks': sorted(expected[1])}


named = {
    'zero_forbidden_infeasible': ([[(1, 1, 1)]], [(0, 0, 0)]),
    'zero_true_positive_wrong': ([[(0, 0, 0)]], [(0, 0, 1)]),
    'empty_forbidden': ([[(2, 1, 0)], [(0, 2, 3)]], []),
    'strict_equality_excluded': ([[(1, 1, 1)]], [(1, 1, 1)]),
    'two_optimal_identities': ([[(1, 0, 0)], [(0, 1, 0)]], [(1, 1, 0)]),
    'coherent_relaxation_failure': (
        [[(1, 4, 0), (4, 1, 0)], [(2, 3, 0), (3, 2, 0)]],
        [(2, 4, 0), (4, 2, 0)]),
    'dominated_and_duplicate_wrong': (
        [[(2, 1, 0), (1, 2, 0)], [(1, 1, 1)]],
        [(2, 2, 0), (2, 2, 0), (3, 3, 1), (2, 1, 1)]),
    'third_coordinate_zero_cut': ([[(0, 0, 0)], [(3, 3, 0)]], [(2, 2, 0)]),
    'positive_third_coordinate_cut': ([[(1, 0, 2)], [(0, 1, 2)]], [(1, 1, 2)]),
}
details = {label: check(*ledger) for label, ledger in named.items()}
rng = random.Random(20261208)
random_cases = 1000
for _ in range(random_cases):
    bags = [[tuple(rng.randrange(5) for _ in range(3))
             for _ in range(rng.randrange(1, 4))]
            for _ in range(rng.randrange(1, 4))]
    wrong = [tuple(rng.randrange(5) for _ in range(3))
             for _ in range(rng.randrange(7))]
    check(bags, wrong)

# A coherent score must reject this example at threshold 2, although a
# channelwise mixed-exemplar surrogate would accept it.
options = [(1, 4, 4), (4, 1, 1)]
coherent_score = min(max(v) for v in options)
mixed_score = max(min(v[j] for v in options) for j in range(3))
assert coherent_score == 4 and mixed_score == 1
assert not any(all(v[j] <= 2 for j in range(3)) for v in options)

result = {
    'status': 'PASS',
    'production_source_sha256': EXPECTED,
    'scope': 'Constructed three-channel nonnegative integer ledgers only; '
             'no raw MAT, extracted measured features or held outcomes read.',
    'method': 'Exact direct full integer grid compared with both production algorithms',
    'random_seed': 20261208,
    'random_constructed_cases': random_cases,
    'named_boundary_cases': details,
    'checked_outputs': ['maximum retained count', 'all optimal retained masks'],
    'coherent_score_counterexample': {'correct_score': 4, 'mixed_score': 1,
                                     'threshold': 2, 'correct_decision': 'REJECT'},
    'not_a_proof_or_physical_validation': True,
}
(ROOT / 'PADERBORN_METHOD_SYNTHETIC_QA.json').write_text(
    json.dumps(result, indent=2) + '\n')
print(json.dumps(result, indent=2))
