# Threshold repairability — MZ141 scientific verification
24 December 2026. Independent exact verification of the finite-ledger diagnostic contract supporting the manuscript. Not a prospective validation or a manuscript publication.

## Reproduce
Python 3.12, NumPy, pandas, native Z3 4.13.3 (Linux). A local pip installation of z3-solver also exposes its native library; set Z3_LIBRARY to the absolute shared-library path if needed. Install requirements, run these from this release directory, and use a separate working copy if preserving result files:
```bash
python -m pip install -r requirements.txt
python code/test_small.py
python code/ottawa_matched.py
python code/ottawa_witness_check.py
```
These three commands require no restricted input. In the second, the three Ottawa feature ledgers and archived fold reference outcomes are included (derived data, CC BY 4.0, see attribution). Results are computed from the features using training-only scale and exact integer distances; every held bearing is excluded before forming development references. We independently check feasibility in all 315 folds and strict improvement beyond the 82 previously attained exact positive margins, and directly verify all 82 attained exact witnesses and held-selector outcomes. The matched cohort uses the same 15 held specimens, 14 vs 19 development bearings. Changes in fault class, specimen composition, and reference scaling are confounded with load: no causal effect is claimed.

## Controlled evidence
- UPC: 42 nominal ledgers × 3 perturbation scenarios, 126 blind Partial MaxSAT optima plus fresh strict-improvement UNSAT queries; full-library 78/80 and 77/80 with 7,800 forbidden vectors at each node. One soft target Boolean, all rivals hard. No timeout accepted as a proof. Re-executed original family/identity and forced-retention algorithms also reproduce all five result CSVs (2,912 record-case rows, 165 optimal-family rows, 160 forced-retention results, 40 impossible-option witnesses).
- 248 independently enumerated small synthetic cases (including exact ties, duplicate reference options, zero-rival infeasibility, empty desired bags and dropped-target rivals), plus permutation check.
- Ljubljana: 24 real 24-dimensional contracts, independent MaxSAT and instrumented bitset branch-and-bound; all 48 method/case results agree with the archived ceiling. Timing and peak pending states reported separately from 3D Pareto frontier.
- Jacket: seven independently solved local, pooled and common radius contracts using actual 24-channel context-specific feature ledgers; exact nested ceilings 24, 23 and 20.
- Paderborn: six independent retrospective ceiling calculations (three panels × two menus); 2,392 direct record-selector checks across 30 developmental folds, 359 held record frozen-menu parity checks. Separate specimen-level aggregate and record-level counts; omitted source recording remains a HOLD. No fresh independent physical cohort.

## Restricted evidence and scripts
The original UPC, Ljubljana and Paderborn source-derived exact record-level input ledgers and full witnesses are **not redistributed**. See restricted_input_commitments.json for exact input SHA-256 commitments and the source/replay resources in the project index. With authorized local copies placed at the named input paths, run:
```bash
python code/run_upc.py
python code/benchmark_geometry.py
# with the same authorized inputs, replay archived identity and forced inclusion:
python inputs/mz106/MZ106_CommitteeAudit/identity_audit.py inputs/mz106/MZ106_CommitteeAudit/inputs inputs/mz106/MZ106_CommitteeAudit/inputs/retention_stability.csv results/identity_replay
python inputs/mz106/MZ106_CommitteeAudit/repair_price.py inputs/mz106/MZ106_CommitteeAudit/inputs inputs/mz106/MZ106_CommitteeAudit/inputs/retention_stability.csv results/identity_replay
python code/run_highdim.py
python code/jacket_maxsat.py
python code/paderborn_specimens.py
```
The UPC, Ljubljana, jacket and Paderborn scripts verify against archived results or use locked models only where appropriate; see script comments. Additional archived inputs (including original highdim ceilings, locked Paderborn model, feature and decision files) are required under their original package layout. Inspect the manuscript supplement and older version-pinned resource index for source provenance and replay paths. Requests for non-public evidence must follow source terms; the repository cannot authorize transfer of restricted records.

## Interpretation and termination
All thresholds are finite-library mathematical quantities. Desired matches use non-strict componentwise acceptance; a rival is excluded only by a strict excess in at least one component. Critical true levels give a lossless domain for a count optimum. Native Z3 reports SAT/UNSAT, with exact integer Boolean comparisons; no independent DRAT proof checker was used. A solver timeout or unresolved bound is HOLD, never certified optimal. The original integer geometry and bitset replays are independent algorithmic corroboration. Timing is a measured resource profile, not a generic scaling guarantee. No physical sensor uncertainty is inferred from distance perturbations.
