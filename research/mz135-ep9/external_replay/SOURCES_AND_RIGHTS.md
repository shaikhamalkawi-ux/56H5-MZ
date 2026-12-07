# Source attribution and derived-data scope

Primary repository licence records were checked on 7 December 2026. The original source data are distributed under Creative Commons Attribution 4.0 International. The included files are derived numerical feature tables, with modifications documented below; they are not the original raw recordings. No endorsement by the source creators is implied.

## Saarland CSV/Python dataset, version 1

**A Machine Learning Dataset of Artificial Inner Ring Damages on Cylindrical Roller Bearings Measured Under Varying Cross-Influences.** Christopher Schnur, Payman Goodarzi, Yannick Robin, Tizian Schneider, Julian Schauer, Houssam El Moutaouakil, Jannis Morsch, Ali Ali Ahmad, Yage Zhang and Andreas Schütze. Saarland University, 2025.

- Versioned source: [Zenodo record 15376390](https://zenodo.org/records/15376390).
- DOI: [10.5281/zenodo.15376390](https://doi.org/10.5281/zenodo.15376390).
- Descriptor: [10.3390/data10050077](https://doi.org/10.3390/data10050077).
- Source licence: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), explicitly stated under Rights in the versioned source record.

The original source covers three physical bearings and multiple recorded operating and assembly contexts. The present panel uses 24 recordings selected under the archived metadata-only protocol. Scalar features were previously computed from their full measured traces. This release retains only the fields needed for the base-grid calculation: bearing identity, nominal and recorded speed, condition, axis, centered RMS, Pearson kurtosis, 0–3 kHz energy fraction, and 0–3 kHz spectral centroid. The original decimal strings in those fields are unchanged. Rounding to integer grids and distance calculations are performed by the replay. Original sensor certificates, signatures, photographs and raw signal files are not included.

## Ottawa UORED-VAFCLS, version 5

**University of Ottawa Rolling-element Dataset – Vibration and Acoustic Faults under Constant Load and Speed conditions (UORED-VAFCLS).** Mert Sehri and Patrick Dumond. University of Ottawa, 2023.

- Versioned source: [Mendeley Data version 5](https://data.mendeley.com/datasets/y2px5tg92h/5).
- DOI: [10.17632/y2px5tg92h.5](https://doi.org/10.17632/y2px5tg92h.5).
- Descriptor by Mert Sehri, Patrick Dumond and Michel Bouchard: [10.1016/j.dib.2023.109327](https://doi.org/10.1016/j.dib.2023.109327).
- Source licence: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), explicitly stated under Licence in the versioned source record.

The original source has 20 bearings and three selected condition-stage recordings per bearing. The present frozen pilot uses nine healthy reference bearings, six different held healthy bearings and two fault stages of four of those held bearings. Demeaned AR(5) coefficients and centered RMS were previously calculated from one acceleration channel and rounded to their declared integer grids. The supplied feature file is byte-identical to that archived 23-record feature ledger. This release does not contain vibration, acoustic, temperature or speed/load trace files. Recorded operating stamps do not establish physically identical operating conditions or exchangeability.

## Reuse

Retain the source attribution, source DOI/version, [CC BY 4.0 licence link](https://creativecommons.org/licenses/by/4.0/) and transformation notice when reusing the derived feature tables. The source-data licence is not a statement that raw measurements have a certified physical uncertainty envelope. The replay implementation is authored for this companion; the repository's software licence applies to that implementation where provided.
