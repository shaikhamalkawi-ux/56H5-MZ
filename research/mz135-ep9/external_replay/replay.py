#!/usr/bin/env python3
"""Independent finite-ledger reconstruction, not a new physical experiment.

Uses the frozen Saarland decimal features and Ottawa integer features.
Does not import either original analysis implementation and does not read raw signals.
The Saarland joint ceiling is found by exhaustive enumeration of all useful
three-coordinate thresholds, without branch pruning or a numerical optimizer.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import itertools
import json
from collections import Counter
from decimal import Decimal, ROUND_HALF_EVEN, localcontext
from fractions import Fraction
from pathlib import Path


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def rows(path):
    with Path(path).open(newline="") as handle:
        return list(csv.DictReader(handle))


def write_csv(path, data):
    with Path(path).open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(data[0]))
        writer.writeheader()
        writer.writerows(data)


def verify_manifest(root):
    manifest = json.loads((root / "MANIFEST_SHA256.json").read_text())
    for name, entry in manifest.items():
        path = root / name
        assert path.stat().st_size == entry["bytes"], name
        assert sha(path) == entry["sha256"], name
    return len(manifest)


def joint_grid(a, w):
    """Exhaust all coordinatewise true thresholds, including zero.

    For every retained subset, its coordinatewise true-distance maximum is a
    grid point, retains at least that subset and cannot admit a newly forbidden
    vector when obtained by lowering a safe radius. Thus this grid suffices.
    Keep every wrong vector, including those of nonretained target records.
    """
    coordinates = [sorted({0} | {v[j] for v in a}) for j in range(3)]
    masks = []
    for j, values in enumerate(coordinates):
        masks.append([
            (r,
             sum(1 << i for i, v in enumerate(a) if v[j] <= r),
             sum(1 << i for i, v in enumerate(w) if v[j] <= r))
            for r in values
        ])
    best = -1
    best_radius = None
    best_mask = None
    total = 0
    for x, y, z in itertools.product(*masks):
        total += 1
        if x[2] & y[2] & z[2]:
            continue
        retained = x[1] & y[1] & z[1]
        count = retained.bit_count()
        if count > best:
            best = count
            best_radius = (x[0], y[0], z[0])
            best_mask = retained
    assert total == len(coordinates[0]) * len(coordinates[1]) * len(coordinates[2])
    if best >= 0:
        assert all(any(v[j] > best_radius[j] for j in range(3)) for v in w)
        direct = [i for i, v in enumerate(a) if all(v[j] <= best_radius[j] for j in range(3))]
        assert len(direct) == best
        assert sum(1 << i for i in direct) == best_mask
    return best, best_radius, total


def reconstruct_saarland(root, out):
    source = rows(root / "inputs/saarland_features.csv")
    assert len(source) == 72
    index = {(int(r["bearing"]), int(r["target_rpm"]), r["role"], r["axis"]): r for r in source}
    assert len(index) == 72
    fields = {
        "RMS": ("rms_numeric_units", "1e9"),
        "KURTOSIS": ("pearson_kurtosis", "1e6"),
        "CENTROID_HZ": ("centroid_0_3000hz", "1e3"),
        "CENTROID_ORDER": ("centroid_0_3000hz", "1e6"),
        "BAND_ENERGY_FRACTION": ("energy_fraction_0_3000hz", "1e9"),
    }
    pair_expected = {(r["feature"], r["scenario"]): int(r["feasible"])
                     for r in rows(root / "expected/SAARLAND_RECIPROCAL_RECONSTRUCTION.csv")}
    joint_expected = {r["feature"]: int(r["independent_joint_ceiling"])
                      for r in rows(root / "expected/SAARLAND_CENTRAL_RECONSTRUCTION.csv")}
    features_checked = 0
    distance_rows_checked = 0
    summaries = []
    pair_rows = []
    grid_total = 0
    bearings = (10, 20, 30)
    speeds = (85, 392, 706, 969)
    roles = ("healthy", "damaged")
    for feature, (field, multiplier) in fields.items():
        coordinates = {}
        for b, speed, role in itertools.product(bearings, speeds, roles):
            values = []
            for axis in "XYZ":
                r = index[b, speed, role, axis]
                with localcontext() as ctx:
                    ctx.prec = 60
                    value = Decimal(r[field])
                    if feature == "CENTROID_ORDER":
                        value = value * 60 / Decimal(r["recorded_rpm"])
                    q = int((value * Decimal(multiplier)).to_integral_value(rounding=ROUND_HALF_EVEN))
                features_checked += 1
                values.append(q)
            coordinates[b, speed, role] = tuple(values)

        def ledger(directions, scenario):
            nonlocal distance_rows_checked
            a, w, names = [], [], []
            for b, ref_speed, target_speed in directions:
                assert ref_speed != target_speed
                for role, other in (("healthy", "damaged"), ("damaged", "healthy")):
                    target = coordinates[b, target_speed, role]
                    correct = coordinates[b, ref_speed, role]
                    wrong = coordinates[b, ref_speed, other]
                    true_distance = tuple((x-y)**2 for x, y in zip(target, correct))
                    wrong_distance = tuple((x-y)**2 for x, y in zip(target, wrong))
                    name = f"B{b}:{ref_speed}->{target_speed}:{role}"
                    distance_rows_checked += 1
                    a.append(true_distance)
                    w.append(wrong_distance)
                    names.append(name)
            return a, w, names

        feasible_pairs = 0
        for b in bearings:
            for s, t in itertools.combinations(speeds, 2):
                scenario = f"B{b}_{s}_{t}_RECIPROCAL"
                a, w, _ = ledger([(b, s, t), (b, t, s)], scenario)
                radius = tuple(max(v[j] for v in a) for j in range(3))
                feasible = all(any(v[j] > radius[j] for j in range(3)) for v in w)
                assert feasible == bool(pair_expected[feature, scenario])
                feasible_pairs += feasible
                pair_rows.append(dict(feature=feature, scenario=scenario, targets=4,
                                      feasible=int(feasible), radius=json.dumps(radius)))
        directions = [(b, s, t) for b in bearings for s, t in itertools.permutations(speeds, 2)]
        a, w, names = ledger(directions, "ALL_BEARINGS_COMMON")
        assert len(a) == len(w) == 72
        ceiling, witness, grid_points = joint_grid(a, w)
        assert ceiling == joint_expected[feature]
        grid_total += grid_points
        retained = [name for name, v in zip(names, a) if all(v[j] <= witness[j] for j in range(3))]
        summaries.append(dict(feature=feature, independent_joint_ceiling=ceiling,
                              directed_target_occurrences=72, feasible_reciprocal_pairs=feasible_pairs,
                              reciprocal_pair_count=18, exact_grid_points=grid_points,
                              witness_radius=json.dumps(witness), retained_occurrences=json.dumps(retained)))
    write_csv(out / "SAARLAND_CENTRAL_RECONSTRUCTION.csv", summaries)
    write_csv(out / "SAARLAND_RECIPROCAL_RECONSTRUCTION.csv", pair_rows)
    return dict(feature_sha256=sha(root / "inputs/saarland_features.csv"), quantized_coordinates_reconstructed=features_checked,
                reconstructed_distance_rows=distance_rows_checked, exact_cartesian_grid_points=grid_total,
                joint_ceiling_checks=len(summaries), reciprocal_feasibility_checks=len(pair_rows),
                joint_ceilings=[r["independent_joint_ceiling"] for r in summaries],
                feasible_pairs=[r["feasible_reciprocal_pairs"] for r in summaries])


def round_even_ratio(numerator, denominator):
    q, r = divmod(numerator, denominator)
    return q + int(2*r > denominator or (2*r == denominator and q % 2 != 0))


def reconstruct_ottawa(root, out):
    source = rows(root / "inputs/ottawa_features.csv")
    assert len(source) == 23
    reference = [r for r in source if r["role"] == "reference"]
    queries = [r for r in source if r["role"] != "reference"]
    assert len(reference) == 9 and len(queries) == 14
    assert {int(r["bearing"]) for r in reference}.isdisjoint(int(r["bearing"]) for r in queries)
    assert all(int(r["stage"]) == 0 for r in reference)
    expected = {(r["file"], r["method"]): r for r in rows(root / "expected/OTTAWA_RANK_RECONSTRUCTION.csv")}
    result = []
    counts = Counter()

    def squared_distance(a, b):
        return sum((x-y)**2 for x, y in zip(a, b))

    for query in queries:
        augmented = reference + [query]
        for method in ("AR5_FULL", "AR5_CENTROID", "AR5_NN", "RMS_NN"):
            fields = ["rms_q"] if method == "RMS_NN" else [f"ar{j}_q" for j in range(1,6)]
            points = [tuple(int(r[f]) for f in fields) for r in augmented]
            scores = []
            for i, point in enumerate(points):
                remaining = [p for k, p in enumerate(points) if k != i]
                center = tuple(round_even_ratio(sum(p[j] for p in remaining), len(remaining))
                               for j in range(len(fields)))
                if method == "AR5_FULL":
                    scale = max(squared_distance(p, center) for p in remaining)
                    assert scale > 0
                    score = Fraction(squared_distance(point, center), scale)
                elif method == "AR5_CENTROID":
                    score = Fraction(squared_distance(point, center))
                else:
                    score = Fraction(min(squared_distance(point, p) for p in remaining))
                scores.append(score)
            rank_numerator = sum(score >= scores[-1] for score in scores)
            rank = Fraction(rank_numerator, len(scores))
            decision = "ALERT" if rank <= Fraction(1,10) else "NONREJECT"
            saved = expected[query["file"], method]
            assert rank == Fraction(saved["p_exact"])
            assert scores[-1] == Fraction(saved["query_score_exact"])
            assert decision == saved["decision"]
            assert saved["decision_alpha_005"] == "HOLD_RESOLUTION"
            counts[method, int(query["stage"]), decision] += 1
            result.append(dict(file=query["file"], bearing=query["bearing"], stage=query["stage"],
                               method=method, p_exact=str(rank), query_score_exact=str(scores[-1]),
                               decision=decision, alpha="1/10", decision_alpha_005="HOLD_RESOLUTION"))
    summary = [dict(method=method, stage=stage, alerts=counts[method,stage,"ALERT"],
                    nonrejections=counts[method,stage,"NONREJECT"])
               for method in ("AR5_FULL", "AR5_CENTROID", "AR5_NN", "RMS_NN") for stage in (0,1,2)]
    write_csv(out / "OTTAWA_RANK_RECONSTRUCTION.csv", result)
    write_csv(out / "OTTAWA_ALERT_RECONSTRUCTION.csv", summary)
    return dict(feature_sha256=sha(root / "inputs/ottawa_features.csv"), rank_and_score_checks=len(result),
                disjoint_reference_bearing_ids=sorted({int(r["bearing"]) for r in reference}),
                disjoint_held_bearing_ids=sorted({int(r["bearing"]) for r in queries}),
                full_rank_alerts_by_stage=[counts["AR5_FULL",stage,"ALERT"] for stage in (0,1,2)],
                stage_denominators=[6,4,4], nonrandom_rank_resolution="1/10",
                source_raw_signal_replay=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--out", type=Path, default=Path("replay_output"))
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    report = {
        "status": "PASS",
        "scope": "Independent computational reconstruction from preserved features; no new empirical validation or raw-signal replay.",
        "verified_manifest_entries": verify_manifest(args.root),
    }
    report["saarland"] = reconstruct_saarland(args.root, args.out)
    report["ottawa"] = reconstruct_ottawa(args.root, args.out)
    (args.out / "EXTERNAL_EVIDENCE_VERIFICATION.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
