# Calibration-parameter component and common-gain interpretation

The source is the accelerometer calibration document in [Saarland dataset metadata](https://zenodo.org/records/15376390), member `Metadata/Acceleration-Sensor_Calibration-Certificate.pdf`.

- Original metadata archive SHA-256: `881dccff3f466fe903c87e4c120f26cd81cd683532903bfd17a2031ee2767435`.
- Original certificate SHA-256: `9e58f1887363b966a027e579ae1f7aadfd78790d12f19b41f38e1111f6a5a39c`.
- Sensor identified by the certificate: Dytran 3233A, serial 1905. This identifies the calibrated device; recording-specific serial linkage remains unresolved.

Two AI-assisted visual readings agreed on four printed frequency ranges: 1–20 Hz, 2.1%; 20–100 Hz, 1.9%; 100–2500 Hz, 1.5%; and 2500–10000 Hz, 2.8%. These are relative expanded uncertainties for the calibrated parameters, with `k = 2` and stated confidence 95%. The readings are not claimed as independent human metrological certification.

`calibration_components.py` calculates `U_S = S_hat * U_relative`, `u_S = U_S / 2`, and conditional sensitivity/reciprocal-factor intervals for tabulated points strictly inside one printed band. It produces 24 axis-frequency rows. Six rows at 20 and 100 Hz remain in `CALIBRATION_BOUNDARY_HOLDS.csv`; no favorable boundary assignment is selected. Source point values are in `saarland_r2/calibration_points.csv`.

The intervals characterize a calibration contribution. They are not hard physical error sets, simultaneous coverage statements, a broadband correction, or replacements for the UPC 0.46% distance-entry result. No raw recording or existing diagnostic result was changed. `TRACEABILITY_GATES.csv` identifies the unresolved instrument-linkage, conversion, acquisition, drift, response and dependence inputs.

`GAIN_STRUCTURE.md` records which ideal centered features are invariant to a nonzero constant gain within a record and which require a common gain across comparisons. `COMMON_GAIN_NOTE.tex` distinguishes a radius adapted to a realized common scale from a single radius valid across the scale interval. `check_common_gain.py` verifies constructed rational examples and edge cases; these examples are not sensor measurements.

The original certificate scans are not part of this public directory. Attribution and third-party rights are specified in the release-level rights record.
