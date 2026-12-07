# Conditional measurement-to-distance interface

This package addresses the mathematical interface missing between an externally justified measurement/feature error set and the existing finite-library distance audit. It does not supply a sensor calibration, add a new physical experiment, change the MZ135 scientific results, or import the separate MZ134 rank analysis.

## Files and execution

- `sensor_distance_bridge.py`: dependency-free exact rational adapter, component/shared-mode uncertainty propagation, grid endpoint handling, relative-box admissibility, absolute endpoint feasibility, and separate metrology documentation status.
- `test_sensor_distance_bridge.py`: independent small-grid extrema, shared-error vertex enumeration, quantizer checks, exhaustive retention-family comparison, and status/edge tests.
- `main_sensor_bridge.tex`: compact journal-facing insertion.
- `supplement_sensor_bridge.tex`: detailed mathematical interface and limits; this is a composition of standard interval propagation with the already stated monotonicity, not a new general metrology theorem.
- `REFERENCES_TO_ADD.tex`: four verified official primary references.

Run `python test_sensor_distance_bridge.py` in this directory. Run `python sensor_distance_bridge.py --demo` for an explicitly constructed fixture. CLI input can be a list of pair records or an object with `records` and optional `evidence`. See the module docstring for its exact input schema. Fractions and decimal strings preserve input values; direct Python binary floats are rejected. No network or private research data are required.

Every pair row must explicitly identify `target_role` as `represented` or `exclusion_only`. A represented target with no true option is an input-admission error, never silently reclassified as exclusion-only. Exclusion-only targets cannot have true options. The adapter rejects inconsistent target roles, contradictory option labels, incomplete or duplicate channel rows, negative squared-distance endpoints, and nonpositive/noninteger assignment limits. An explicitly declared all-exclusion ledger is valid and is evaluated at the zero radius when there are no positive requirements.

## How the result is used

1. Establish a justified joint measurement/feature-error set from external evidence, including feature extraction and quantization.
2. Supply component bounds and common error modes; the adapter subtracts shared effects before enclosing each squared distance.
3. Feed the adverse and favorable endpoint ledgers to the existing exact audit. The bundled exhaustive oracle supports small complete menus and returns a computational hold at its cap.
4. Report mathematical status separately from evidence status. `ROBUST_FEASIBLE` or `ROBUST_INFEASIBLE` is conditional on the supplied input set. `UNDETERMINED_FROM_ENCLOSURE` does not mean a physical failure exists. A complete documentation form is still not validated calibration evidence.

The bundled tests use constructed values only. They test formulas, implementation, strict exclusions and arithmetic edge cases. Their counts are not experimental sample sizes or statistical evidence.

## Calibration finding from the recovered source audit

The verified Saarland calibration audit describes frequency-point sensitivity measurements and transverse-sensitivity measurements. It explicitly leaves unresolved continuous-frequency/phase coverage, recording-specific chain traceability, and CSV conversion. The archive states that no expanded-uncertainty entries were transcribed from the small print; therefore this review does **not** claim that the original certificate contains no uncertainty information. What is missing is an established, complete, in-use propagated uncertainty set for the analyzed records.

The original certificate and its identifying scan are protected evidence and are not included. No measured sensitivity percentage is substituted for the paper's relative distance-entry perturbation percentage. No SI noise budget is invented.

## Shared nuisance interpretation

An identical additive effect at the feature-difference level cancels. A shared positive channel scale preserves the feasible and retained-record families when the corresponding channel radii are also transformed. Constant-gain invariance of demeaned AR, defined kurtosis and normalized spectral features does not apply to frequency-dependent response, record-specific gains, arbitrary preprocessing, or re-quantization without a separate bound. With fixed deployed radii, scale invariance of the retrospective existence problem is not a deployed-decision invariance claim.

## Verified primary sources

- JCGM 100:2008, §5.2 (correlation and covariance): https://www.iso.org/sites/JCGM/GUM/JCGM100/C045315e-html/C045315e_FILES/MAIN_C045315e/05_e.html
- JCGM GUM-6:2020, measurement models and calibration models: https://www.bipm.org/en/doi/10.59161/JCGMGUM-6-2020
- JCGM 102:2011, multivariate propagation/coverage: https://www.bipm.org/en/doi/10.59161/JCGM102-2011
- JCGM 100:2008/Amd.1:2026, nonlinearity: https://www.bipm.org/documents/20126/2071204/JCGM_100_Amd1_2026.pdf/18b8a72a-6caf-69e8-8bbd-dd13056a4a84
- VIM 2.39, calibration: https://jcgm.bipm.org/vim/en/2.39.html
- VIM 2.41, metrological traceability: https://jcgm.bipm.org/vim/en/2.41.html

Current BIPM index checked 2026-12-07: https://www.bipm.org/en/committees/jc/jcgm/publications
