"""Exact conditional feature-error -> squared-distance envelope adapter.

This module propagates supplied bounds. It neither estimates sensor uncertainty
nor infers a physical error bound from a calibration curve or sample scatter.
All input numbers must be integers or decimal/rational strings; binary floats are
rejected to make the arithmetic contract explicit. No third-party dependency.

Run: python sensor_distance_bridge.py --demo
Or:  python sensor_distance_bridge.py --input input.json --output output.json

Input JSON is a list of pair records. Required fields: target, exemplar, channel,
target_role (represented/exclusion_only), role (true/wrong), y and c (feature
vectors). A represented target must have a true option; an exclusion-only target
must not have one. Optional residual_y/residual_c are
nonnegative component bounds; y_modes/c_modes contain one row per feature and
one column per shared parameter; parameter_bounds bounds those same parameters.
All perturbation bounds concern the actual feature representation passed to the
distance, including any quantization or numerical extraction error.
"""
from __future__ import annotations

import argparse
import json
from fractions import Fraction
from itertools import product
from pathlib import Path


def rational(value):
    if isinstance(value, bool) or isinstance(value, float):
        raise TypeError("Use an integer or exact decimal/rational string, not float/bool")
    if not isinstance(value, (int, str, Fraction)):
        raise TypeError("Unsupported exact-number input")
    return Fraction(value)


def vector(values, dimension=None, nonnegative=False):
    answer = tuple(rational(v) for v in values)
    if dimension is not None and len(answer) != dimension:
        raise ValueError("Feature/bound dimensions differ")
    if nonnegative and any(v < 0 for v in answer):
        raise ValueError("Bounds must be nonnegative")
    return answer


def squared_distance_box(difference, halfwidth):
    """Tight range for sum z_k^2 over independent closed coordinate intervals.

    The resulting interval is still a valid outer bound when actual coordinates
    are correlated. Different pairwise intervals need not be jointly attainable.
    """
    z = vector(difference)
    if not z:
        raise ValueError("An empty feature vector is not an admitted channel")
    h = vector(halfwidth, len(z), True)
    lower = sum((max(abs(a) - b, 0) ** 2 for a, b in zip(z, h)), Fraction())
    upper = sum(((abs(a) + b) ** 2 for a, b in zip(z, h)), Fraction())
    nominal = sum((a * a for a in z), Fraction())
    return {"nominal": nominal, "lower": lower, "upper": upper}


def pair_bounds(y, c, residual_y=None, residual_c=None, y_modes=None,
                c_modes=None, parameter_bounds=None):
    """Propagate y'=y+Ay theta+ey and c'=c+Ac theta+ec.

    |theta_l|<=parameter_bounds_l and |ey_k|,|ec_k| are supplied residual bounds.
    The same theta is shared by both records. Equal mode rows cancel exactly.
    Across different pairs, the caller must retain the same parameter meaning.
    """
    y = vector(y)
    c = vector(c, len(y))
    n = len(y)
    ry = vector([0] * n if residual_y is None else residual_y, n, True)
    rc = vector([0] * n if residual_c is None else residual_c, n, True)
    pb = vector([] if parameter_bounds is None else parameter_bounds, nonnegative=True)
    ay = tuple(vector(row, len(pb)) for row in
               ([[0] * len(pb) for _ in y] if y_modes is None else y_modes))
    ac = tuple(vector(row, len(pb)) for row in
               ([[0] * len(pb) for _ in c] if c_modes is None else c_modes))
    if len(ay) != n or len(ac) != n:
        raise ValueError("Shared-mode matrix row count must equal feature dimension")
    h = tuple(ry[k] + rc[k] + sum((abs(a - b) * p
              for a, b, p in zip(ay[k], ac[k], pb)), Fraction()) for k in range(n))
    answer = squared_distance_box(tuple(a - b for a, b in zip(y, c)), h)
    answer["difference_halfwidth"] = h
    return answer


def relative_radius(bounds):
    """Smallest symmetric relative box containing these scalar intervals.

    None means a zero nominal distance can become positive, so no relative
    distance-entry box contains the uncertainty. Values >=1 are returned but
    are outside the paper's epsilon<1 perturbation theorem.
    """
    result = Fraction()
    for item in bounds:
        d, lo, hi = (rational(item[key]) for key in ("nominal", "lower", "upper"))
        if not (0 <= lo <= d <= hi):
            raise ValueError("Invalid enclosure of a nonnegative nominal distance")
        if d == 0:
            if hi != 0:
                return None
        else:
            result = max(result, (d - lo) / d, (hi - d) / d)
    return result


def rounded_integer(value):
    """Nearest integer, ties to even, evaluated exactly."""
    value = rational(value)
    q, r = divmod(value.numerator, value.denominator)
    twice = 2 * r
    return q + int(twice > value.denominator or
                   (twice == value.denominator and q % 2 != 0))


def quantized_interval(nominal, halfwidth, step):
    """Exact endpoint image of a closed pre-round interval under ties-even.

    Returns integer grid coordinates, not physical units. 'nominal' is the
    pre-round nominal value; if only a rounded value is known, the caller must
    first include its pre-round uncertainty cell in halfwidth.
    """
    nominal, halfwidth, step = map(rational, (nominal, halfwidth, step))
    if halfwidth < 0 or step <= 0:
        raise ValueError("Require nonnegative halfwidth and positive step")
    return (rounded_integer((nominal - halfwidth) / step),
            rounded_integer((nominal + halfwidth) / step))


def endpoint_feasibility(records, endpoint, max_assignments=100000):
    """Small exact exhaustive oracle for endpoint common-bound feasibility.

    Larger problems should use the existing frontier implementation. Exhaustion
    limits produce HOLD_COMPUTATION rather than an infeasibility claim.
    """
    if endpoint not in ("adverse", "favorable"):
        raise ValueError("Select an endpoint ledger")
    if isinstance(max_assignments, bool) or not isinstance(max_assignments, int) or max_assignments < 1:
        raise ValueError("max_assignments must be a positive integer")
    required = ("target", "exemplar", "channel", "target_role", "role", "adverse", "favorable")
    target_roles, option_roles = {}, {}
    for row in records:
        if any(key not in row for key in required):
            raise ValueError("Every distance row requires explicit target and option admission roles")
        if any(not isinstance(row[key], str) or not row[key] for key in ("target", "exemplar", "channel")):
            raise ValueError("Target, exemplar and channel identifiers must be nonempty strings")
        if row["target_role"] not in ("represented", "exclusion_only"):
            raise ValueError("target_role must be represented or exclusion_only")
        if row["role"] not in ("true", "wrong"):
            raise ValueError("role must be true or wrong")
        prior = target_roles.setdefault(row["target"], row["target_role"])
        if prior != row["target_role"]:
            raise ValueError("A target has inconsistent admission roles")
        key = (row["target"], row["exemplar"])
        prior = option_roles.setdefault(key, row["role"])
        if prior != row["role"]:
            raise ValueError("The same target/exemplar cannot be both true and wrong")
        if row["target_role"] == "exclusion_only" and row["role"] == "true":
            raise ValueError("An exclusion-only target cannot have true options")
        if any(rational(row[name]) < 0 for name in ("adverse", "favorable")):
            raise ValueError("Squared-distance endpoints must be nonnegative")
    for target, admission in target_roles.items():
        if admission == "represented" and not any(t == target and role == "true"
                                                  for (t, _), role in option_roles.items()):
            raise ValueError("A represented target is missing its required true option")
    channels = tuple(dict.fromkeys(row["channel"] for row in records))
    if not channels:
        raise ValueError("An empty ledger has no declared channel menu")
    groups = {}
    for row in records:
        key = (row["target"], row["exemplar"], row["role"])
        group = groups.setdefault(key, {})
        if row["channel"] in group:
            raise ValueError("Duplicate distance row")
        group[row["channel"]] = rational(row[endpoint])
    A, W = {}, []
    for (target, exemplar, role), group in groups.items():
        if set(group) != set(channels):
            raise ValueError("All options must use the same complete channel menu")
        v = tuple(group[ch] for ch in channels)
        if role == "true":
            A.setdefault(target, []).append(v)
        else:
            W.append(v)
    checked = 0
    for assignment in product(*A.values()):
        if checked >= max_assignments:
            return {"verdict":"HOLD_COMPUTATION", "assignments_checked":checked}
        checked += 1
        radius = tuple(max((a[j] for a in assignment), default=FRACTION_ZERO)
                       for j in range(len(channels)))
        if all(any(w[j] > radius[j] for j in range(len(channels))) for w in W):
            return {"verdict":"FEASIBLE", "radius":radius,
                    "assignments_checked":checked}
    return {"verdict":"INFEASIBLE", "assignments_checked":checked}


FRACTION_ZERO = Fraction(0)


def metrology_readiness(evidence=None):
    """Documentation gate, independent of mathematical result.

    Presence checks are not authentication or scientific validation of evidence.
    """
    evidence = {} if evidence is None else evidence
    fields = ("measurement_model", "instrument_chain_identity", "calibration_reference",
              "operating_conditions", "joint_error_set", "preprocessing_quantization")
    missing = [field for field in fields if not evidence.get(field)]
    return {"status": "HOLD_MISSING_EVIDENCE" if missing else
                      "DOCUMENTATION_FIELDS_PRESENT_VERIFICATION_REQUIRED",
            "missing_fields":missing, "evidence_verified_by_adapter":False}


def propagate_records(records, evidence=None, max_assignments=100000):
    """Build exact pairwise envelopes and monotone endpoint ledger records.

    The adverse ledger takes true upper bounds and wrong lower bounds; the
    favorable ledger reverses these. Existing exact frontier/retention routines
    can consume the output fractions. Boundaries remain closed and exclusions
    strict. No claim is made that either box endpoint is physically attainable.
    """
    output = []
    for row in records:
        if "target_role" not in row:
            raise ValueError("Every pair requires explicit target_role admission")
        if row["role"] not in ("true", "wrong"):
            raise ValueError("role must be true or wrong")
        allowed = ("y", "c", "residual_y", "residual_c", "y_modes", "c_modes",
                   "parameter_bounds")
        b = pair_bounds(**{key: row[key] for key in allowed if key in row})
        adverse = b["upper"] if row["role"] == "true" else b["lower"]
        favorable = b["lower"] if row["role"] == "true" else b["upper"]
        output.append({key: row[key] for key in ("target", "exemplar", "channel", "target_role", "role")}
                      | b | {"adverse": adverse, "favorable": favorable})
    eps = relative_radius(output)
    adverse = endpoint_feasibility(output, "adverse", max_assignments)
    favorable = endpoint_feasibility(output, "favorable", max_assignments)
    if adverse["verdict"] == "FEASIBLE":
        mathematical_status = "ROBUST_FEASIBLE"
    elif favorable["verdict"] == "INFEASIBLE":
        mathematical_status = "ROBUST_INFEASIBLE"
    elif "HOLD_COMPUTATION" in (adverse["verdict"], favorable["verdict"]):
        mathematical_status = "HOLD_COMPUTATION"
    else:
        mathematical_status = "UNDETERMINED_FROM_ENCLOSURE"
    return {"evidence_status": "CONDITIONAL_ON_SUPPLIED_FEATURE_ERROR_SET",
            "physical_calibration_performed": False,
            "mathematical_status":mathematical_status,
            "metrology_readiness":metrology_readiness(evidence),
            "adverse_endpoint":adverse, "favorable_endpoint":favorable,
            "relative_radius": eps,
            "relative_theorem_admissible": eps is not None and eps < 1,
            "distance_records": output}


def json_exact(value):
    if isinstance(value, Fraction):
        return str(value)
    raise TypeError(type(value).__name__)


def demo():
    # Constructed values: a perfectly shared additive feature bias cancels,
    # while two record-specific residual components remain.
    return [{"target": "constructed_target", "exemplar": name, "channel": "c1",
             "target_role": "represented", "role": role, "y": [3, 4], "c": center,
             "residual_y": ["1/10", "1/10"],
             "residual_c": ["1/20", "1/20"],
             "y_modes": [[1], [1]], "c_modes": [[1], [1]],
             "parameter_bounds": [100]}
            for name, role, center in (("desired", "true", [1, 1]),
                                       ("rival", "wrong", [-1, -2]))]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--demo", action="store_true")
    args = parser.parse_args()
    if (args.input is None) == (not args.demo):
        parser.error("Select exactly one of --input or --demo")
    payload = demo() if args.demo else json.loads(args.input.read_text(), parse_float=str)
    records = payload["records"] if isinstance(payload, dict) else payload
    evidence = payload.get("evidence") if isinstance(payload, dict) else None
    result = json.dumps(propagate_records(records,evidence), indent=2, default=json_exact) + "\n"
    if args.output:
        args.output.write_text(result)
    else:
        print(result, end="")
