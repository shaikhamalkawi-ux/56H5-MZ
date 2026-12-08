# MZ136-EP1: focused methods and new external evidence

This release supports **Exact feasibility and retention certificates for finite-library mechanical fault diagnosis under shared channel bounds**. It adds a source-based calibration contribution and one external bearing-rig evaluation, while placing secondary methodological branches outside the manuscript and journal supplement.

## Reading and reproduction map

| Material | Location | Purpose |
| --- | --- | --- |
| Extended Methods, PDF and editable source | [extended_methods](extended_methods/) | Secondary apparatus protocols, conflict-order details, and partial-measurement/stopping results |
| Calibration-component calculation | [calibration](calibration/) | Four reported frequency bands, 24 sensitivity contributions, six boundary holds and common-gain interpretation |
| External bearing study | [paderborn](paderborn/) | Original design, R0 admission hold, pre-outcome R1 amendment, coefficients, frozen decisions, witnesses and verification |
| Historical Technical Companion | [Immutable earlier release](https://github.com/shaikhamalkawi-ux/56H5-MZ/tree/3e1db2b51b41d5af60c7d0ec084e563906144056/research/mz135-ep9) | Unchanged complete historical experiment matrices and C-prefixed account |

The manuscript and journal supplement contain the central measurement contract, three certificate propositions, the essential UPC integer witness, supporting assumptions, and the compact external result. This directory does not replace the source providers or claim a journal submission. The compact Paderborn outcomes are in the main article and their protocol is in the supplement; the study guide preserves an earlier editorial placement recommendation.

## External evaluation: what was observed

At the source's nominal `N15_M07_F10` context, K001 supplies 20 coherent healthy references and K002 supplies 20 threshold-calibration records. K003, KA04 and KI04 are distinct held bearings, each with 20 complete recordings. The frozen rule retains all 20 K003 healthy recordings and rejects all 20 recordings from each damage bearing. A separate retrospective radius witness retains all 20 healthy targets while excluding all 800 damage-to-reference vectors.

The independent unit is the bearing identity: **three held bearings on one additional laboratory rig**, with clustered repeats. These counts are not an estimate of population accuracy or field performance. The smallest KI04 score is about 160.6455 against a threshold of 160.1106; that score separation is not an instrument-error allowance.

R0 stopped at a source-duration assumption. R1 corrected the admission check using the common native coordinate before any score, threshold or decision calculation. Features from 99 records were already available. All 100 complete records, feature choices, split and decision rules were retained. The source's native time and signal unit fields are empty; AR(5) is used as a sample-index feature, and the published 64 kHz rate remains nominal. The original hold and amendment are part of the released record.

## Calibration scope

The recovered source certificate reports expanded sensitivity uncertainties of 1.5–2.8%, with coverage factor 2 and stated confidence 95%. The calculation characterizes that parameter contribution only. Recording-to-device linkage, physical-unit conversion and the complete in-use acquisition model remain unresolved. No certificate percentage is substituted for the UPC relative distance-entry boundary. Original certificate scans are not redistributed here.

## Run the compact checks

From this directory, with the stated Python dependencies installed:

```bash
python calibration/calibration_components.py
python calibration/check_common_gain.py
python paderborn/evidence_ep11/validation/replay_compact.py
python paderborn/committee_ep11/verify_paderborn_r1.py
```

The Paderborn compact replay checks calculations conditional on saved coefficients. Its [reproduction guide](paderborn/evidence_ep11/validation/PROTOCOL_AND_REPRODUCTION.md) separately describes acquisition from the original institution and extraction from the original signals. The historical `evidence_ep11` paths and EP11 candidate identifiers are deliberately preserved inside locked records; they are provenance identifiers for work integrated into MZ136.

Two failure-log absolute runtime paths are redacted in the public copy. [The redaction register](paderborn/PUBLIC_LOG_REDACTIONS.json) records original and public hashes. Historical compact/R0 manifests retain the original log hashes; `MANIFEST_SHA256.json` at this release root describes the actual public files. No numerical source, coefficient, decision, error message, lock or algorithm is changed by the path redaction.

See [rights and attribution](RIGHTS_AND_ATTRIBUTION.md) before reusing third-party data or derived files.

## Historical companion navigation

The unchanged companion uses C-prefixed sections: C2, mathematical contract and stopping; C3–C4, Ljubljana/UPC protocols and complete outcomes; C5, every external apparatus outcome; C13–C15, complexity, quantization and retained-family verification; C16, source/representation and protected-ceiling audits; C17, excitation ablations and historical sensor-availability tests; C18, Ottawa, ROSS and Saarland.

## Reconstructing from the original Paderborn source

From this release root, run in a fresh work copy:

```bash
cd paderborn/evidence_ep11/validation
python acquire_paderborn.py
python analyze_paderborn_r1.py
```

This requires NumPy, SciPy, the Python `libarchive-c` binding, a system libarchive with RAR support, and network access to the original institution. Both compact and raw-reconstruction commands can regenerate their output/QA files; compare hashes against an untouched release copy. The preserved R0 script intentionally reproduces the original admission hold.
