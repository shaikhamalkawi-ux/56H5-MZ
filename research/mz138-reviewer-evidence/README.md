# Ghassan Malkawi — MZ138 reviewer evidence

Companion reproducibility archive for *Threshold repairability in finite-library mechanical fault diagnosis: Exact feasibility and retention certificates*. This public folder is intended for editors and reviewers of the Measurement: Sensors submission. It is not the manuscript, a new research result, a DOI deposit, or a grant of new data rights.

## Contents

- `baseline/`: pinned MZ137 source-member registry, raw-to-feature and compact-certificate replay scripts, source attribution, dependencies, aggregate findings, commitments and prior verification receipts.
- `margin_radial/`: pinned MZ138 exact margin/ray replay, synthetic verification, plotting script, aggregate findings, output commitments and QA. The original public README is retained verbatim for provenance; use the commands in this top-level README for this reorganized archive.
- `PUBLIC_PAYLOAD_MANIFEST.json`: byte lengths, SHA-256 and exact originating commits/paths and Git blob IDs for the 19 copied public payloads.
- `verify_bundle.py`: checks the 19 files locally; optionally runs the original synthetic check in a temporary directory and compares its result with the published receipt.

All copied files were already public at the indicated commits. No raw measurement files, coefficient or distance arrays, recordwise decisions, private correspondence, unpublished manuscript, or private review ZIP are included.

## Review and reproduction

Clone/download the repository at the commit cited in the article. Change into this folder. Python 3.13.5 was the historical environment. Start with the standard-library check:

```bash
python verify_bundle.py --synthetic
```

For a full local reconstruction, obtain the 400 original MAT files listed in `baseline/MEMBER_REGISTRY.json` directly from the [Paderborn Bearing DataCenter](https://mb.uni-paderborn.de/en/kat/research/bearing-datacenter/data-sets-and-download), in accordance with its source terms. Extract them locally. Install dependencies, then use fresh output paths outside the repository:

```bash
python -m pip install -r baseline/requirements.txt
python baseline/replay_mat.py /path/to/original_mat --out /path/to/local_raw
python baseline/replay_certificates.py /path/to/local_raw/DISTANCE_LEDGER.csv --out /path/to/local_certificates
python margin_radial/replay_margin_radial.py /path/to/local_raw/DISTANCE_LEDGER.csv /path/to/local_certificates/BLOCKED_FITS.json baseline/MEMBER_REGISTRY.json /path/to/local_margin_radial
python -m pip install matplotlib
python margin_radial/plot_radial.py /path/to/local_margin_radial /path/to/radial_transfer.pdf
```

Do not use Python -O. Do not commit reconstructed measurement-derived outputs. The complete compact MZ138 replay has been checked against the historical locked ledger; four CSV commitments and two canonical JSON commitments match. The earlier portable raw-stage verification covered 80/400 source members. The full portable raw-to-certificate-to-margin chain on all 400 original files has not been executed end to end. The 30 fits and 598 record-scope checks reuse an already-inspected cohort, not independent validation.

The earlier structural examples and proofs are linked from the [pinned MZ136 Extended Methods](https://github.com/shaikhamalkawi-ux/56H5-MZ/blob/29566b4fddaa6b5ea57cb22846b14d3674c20660/research/mz136-ep1/extended_methods/extended_methods.pdf) and [pinned Technical Companion](https://github.com/shaikhamalkawi-ux/56H5-MZ/blob/3e1db2b51b41d5af60c7d0ec084e563906144056/research/mz135-ep9/technical/technical_companion.pdf). The [original MZ137 release](https://github.com/shaikhamalkawi-ux/56H5-MZ/tree/246dc3bd10c33b753194c1fc776615916d6fc38b/research/mz137-reproducibility) includes its proof checks and further navigation; the [original MZ138 release](https://github.com/shaikhamalkawi-ux/56H5-MZ/tree/5f381c7706ec544e6f83f9158342cba5c3d27113/research/mz138-margin-radial) remains intact.

## Access and rights

The original Paderborn data are CC BY-NC 4.0, with attribution. Cite Christian Lessmeier, James Kuria Kimotho, Detmar Zimmer and Walter Sextro, PHM Europe 2016, DOI [10.36001/phme.2016.v3i1.1577](https://doi.org/10.36001/phme.2016.v3i1.1577), and follow the original provider's terms. Other experimental data are accessed via the source-provider references in the manuscript and earlier technical resources. No new repository-wide license or commercial-use permission is granted.

Reviewers can access the public archive immediately without an invitation. For additional detailed non-public evidence, request the particular materials through the journal editor and corresponding author; any transfer must be individually checked against the original data terms and rights. Such access is not automatically granted by this public archive. No private sharing link or reviewer account has been created. The scientific scope, earlier releases and results are unchanged.
