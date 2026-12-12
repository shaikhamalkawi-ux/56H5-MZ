# MZ137 — finite-library certificates and expanded bearing reproducibility

This code-and-evidence release extends the earlier [MZ136-EP1 release](../mz136-ep1/) without altering it. It accompanies the locked MZ137 research; the subsequent EP9-R4/File 5 manuscript is an editorial author-review candidate and is not deposited here. No new measurements, refit, calibration, or journal submission.

## What the new release covers

- Exact source-member registry (400 original nominal-condition MAT records; 399 admitted; 20 reference, 20 calibration, 359 held). Obtain the original files from the institutional source URLs in the registry and obey the source terms. No measurement files or coefficient arrays are supplied here.
- Portable raw replay and complete compact certificate replay: retrospective scalar/free-radius ceilings, 30 exploratory bearing-blocked fits, complete optimum-set acceptance ranges, and agreement-only routing. The historical compact stage matched all four canonical output commitments and the 30 alternate-axis checks. Raw-stage verification actually covered 80/400 members (79 admitted), not a completed 400-member portable end-to-end run. See the historical receipts and [rights](RIGHTS_AND_ATTRIBUTION.md).
- Exact proof checks (synthetic ledgers, strict boundary, empty feasibility, retained-set distinction, and the already public UPC 1,600-assignment witness). Tests are not a proof of general novelty or physical measurement accuracy.
- Portable figure redraw and Practitioner R2 generic code modules without measured application examples.

## Reproduce

Use a fresh local checkout and Python 3.13.5 (historical environment). Install `requirements.txt`. Obtain the exact original MAT members listed in `MEMBER_REGISTRY.json` from the Paderborn source and extract locally. Do not use Python `-O` (assertions are part of the verification).

```bash
python replay_mat.py /path/to/original_mat --bearings K001 K002 K004 KI16 --out results_partial
python replay_mat.py /path/to/original_mat --out results_full
python replay_certificates.py results_full/DISTANCE_LEDGER.csv --out certificate_results
python proof_checks/audit_math.py
python proof_checks/audit_witness.py
python proof_checks/independent_audit.py
node practitioner/test_constructed.js
```

The second command requires all 400 source files; the third rejects incomplete or changed ledgers. Check `RECEIPT.json` and `CERTIFICATE_RECEIPT.json`. With NumPy and Matplotlib installed, `python figures/build_visuals.py --out figures_public` draws the constructed geometry and public UPC figure. Add `--decisions results_full/DECISIONS.csv --envelope certificate_results/OPTIMUM_ENVELOPE.json` to draw the Paderborn figure from the locally reproduced inputs. Use a new output directory each time. No measured row-level plot inputs are committed.

## Locked findings and boundaries

- UPC: all 1,600 coherent assignments for the two-record conflict fail; exact independent relative-entry transition is 1098483489239/238395941426261 (about 0.460781%). This is arithmetic, not sensor accuracy.
- Jacket: local, pooled-with-separate-radii, and common-radii ceilings 24, 23, 20; the frozen rule rejected all 40 new healthy recordings. Earlier detailed evidence remains in the historical technical companion.
- Expanded Paderborn panel: 299/300 admitted; frozen rule retains 20/60 healthy and rejects 239/239 admitted damage. A scalar ex-post ceiling is 40/60; freely adjustable channel radii attain 60/60 using outcome labels. The development-only free selector still misses the two healthy bearings K004/K005. The exact optima permit different held outcomes; their foldwise extrema do not establish a deployable selector. The post-outcome consensus demonstration issues 227 or 247 correct decisions with 72 or 52 disagreement holds, plus one separate source hold. These are observed panel results, not zero population risk. See `LOCKED_RESULT_SUMMARY.json`.

Original source files and data rights remain with their providers. Project code and exact tests are released for review; final author declarations, legal reviewer access to private derived ledgers and manuscript submission remain distinct. No DOI or open-source licence is invented.
