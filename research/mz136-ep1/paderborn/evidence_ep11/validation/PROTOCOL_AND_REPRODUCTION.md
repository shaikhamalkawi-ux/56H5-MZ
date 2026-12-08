# Prespecified external retrospective validation

Executed study: `PADERBORN_NOMINAL_SPECIMEN_HOLDOUT_R1_AMENDED`, for the MZ136 EP1 author-review candidate. Original lock identifiers retain their historical EP11-candidate wording.

The immutable design is `ANALYSIS_LOCK.json`, SHA-256 `34a62766b01778bd2c95858d3867930d684892fa85eaebec48235ca8adadb33c`. It was saved before raw MAT inspection or feature/decision extraction. `PRE_RAW_CODE_MANIFEST.json` records the original implementation hashes. The first implementation stopped at a source-duration check; its code, log and 99 admitted feature records are preserved in `R0_HOLD/`.

`AMENDMENT_R1.json`, SHA-256 `00e8e86e6ea40ae68ab333cf8448c8afd1314b292efaac2560b97eafa86a5f2d`, documents a correction before any score, threshold or decision was computed. K002 recording 18 has 278265 samples but a native-coordinate span near four. The original parser incorrectly inferred duration from sample count divided by the nominal rate. R1 checks the finite, increasing common native axis and its span, while keeping every original sample and all scientific choices. The 99 previously computed features were available at amendment; this is not described as fully blinded. `SOURCE_UNITS_NOTE.json` records that native time and signal unit fields are empty: a span near four is consistent with the source's nominal four-second description, not a physical clock calibration. No crop, resampling or record removal was performed.

## Question and scope

On one additional physical electromechanical rig, can the prescribed healthy library retain a held healthy specimen while excluding two unrepresented damage specimens? The frozen operating rule and the ex post free-radius feasibility question are evaluated separately. This is a retrospective analysis of previously acquired public measurements. It does not establish prospective collection, field deployment, population accuracy or a complete sensor uncertainty budget.

The nominal context is `N15_M07_F10`: 1500 rpm, 0.7 Nm torque and 1000 N radial force. All twenty complete recordings in each selected specimen/context are used. No window is counted as an independent specimen.

| Physical bearing | Role | Complete source recordings |
|---|---|---:|
| K001 | Healthy reference library | 20 |
| K002 | Healthy threshold calibration | 20 |
| K003 | Held healthy target | 20 |
| KA04 | Held natural outer-ring damage, exclusion only | 20 |
| KI04 | Held natural inner-ring damage, exclusion only | 20 |

There are five physical bearings overall, including three held bearings on one apparatus. The twenty records from each bearing are clustered repeats. The source labels KA04 and KI04 as damage from accelerated lifetime testing; they are not field-acquired failures.

## Fixed representation and operating rule

Use the two motor-phase current signals and the housing vibration signal, described as synchronous by the source, at its nominal 64 kHz acquisition rate. Each complete ordered export is mean-centered and represented by whole-record sample-index least-squares AR(5). The native HostService coordinate is not treated as a calibrated or uniform physical clock. A second QR solver must confirm rank five, finite coefficients and the same rounded integer vector. The stored coefficients use nearest-even rounding after multiplication by one million. Rank/condition and numerical agreement are recorded; a failed record cannot be silently dropped or replaced.

All twenty K001 records remain separate, coherent three-channel exemplars. For each channel, the scale is the largest squared coefficient distance over pairs of K001 reference records. For a target, take the maximum normalized distance over its three channels to a single exemplar, then the minimum over complete exemplars. This order prevents constructing an artificial reference from different exemplars in different channels. The threshold is the largest such score among the twenty K002 calibration records. Every scale, exemplar and threshold is fixed before held outcomes are evaluated.

The ex post geometric audit uses all twenty K003 target bags and the complete fixed forbidden ledger of forty damage records times twenty reference exemplars. It computes the largest retainable healthy set under free nonnegative shared channel radii, subject to all 800 exclusions. Its witnesses use held labels and are not fitted operating performance. An exhaustive critical-value sweep and a separate safe-corner algorithm must agree on both the maximum count and all optimum retained identities. All returned radii are checked directly against the complete original ledger.

## Reproduction levels

1. **Original-source acquisition:** run `python acquire_paderborn.py`. It downloads only the selected members from original non-solid RAR archives, verifies source CRC32 and length, and records original MAT SHA-256 hashes in `RAW_ACQUISITION_MANIFEST.json`. Dependencies are Python, NumPy, SciPy, the Python `libarchive-c` binding, and a system libarchive with RAR support. The script requires external access to the original institution.
2. **Raw-signal extraction and complete amended analysis:** after source admission passes for all 100 records, run `python analyze_paderborn_r1.py`. It verifies both original and amendment hashes, then writes feature admission, features, the fitted model, every held score/decision, the full 1200-row distance ledger, exact witnesses and the summary under `results_R1/`. `analyze_paderborn.py` is the preserved R0 implementation and intentionally reproduces the original duration HOLD.
3. **Compact derived replay:** run `python replay_compact.py`. The released integer coefficient ledger replays all 60 frozen decisions, all 1200 distances and both exact oracle algorithms without raw recordings. This checks computations conditional on saved coefficients; only level 2 reproduces coefficients from original signals. It is not claimed as a third independently written algorithm. A separate reviewer implementation is supplied at `committee_ep11/verify_paderborn_r1.py` in the complete project layout.

Observed amended results are recorded in `results_R1/SUMMARY.json`: all 20 K003 records are retained; all 20 KA04 and all 20 KI04 records are rejected. The exact healthy-retention ceiling is 20 under all 800 exclusions. The smallest KI04 score is approximately 160.6455 against threshold 160.1106. That narrow score separation is not converted into a physical perturbation allowance.

The scripts use no alternate feature, additional bearing, additional context or test-selected threshold. The original source-duration HOLD is retained and the approved source-admission correction is explicit. All other source/feature gates, the fixed split and every endpoint remain as locked.

## Placement

Keep one compact result row and its specimen counts in the reading supplement. Keep the lock, provenance, code, coefficient/score/distance ledgers and all witnesses in the versioned technical package. The main article needs only a brief statement of what this held-specimen check adds to the central question. No additional figure is required.

See `SOURCE_REGISTER.md` for source admission and `RIGHTS_AND_ATTRIBUTION.md` for the third-party data terms.
