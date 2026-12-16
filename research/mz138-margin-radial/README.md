# MZ138 — Maximum-margin selection and radial repair replay

This public code and aggregate-evidence release accompanies the threshold-repairability study. It extends, but does not replace, the [version-pinned MZ137 source and certificate replay](https://github.com/shaikhamalkawi-ux/56H5-MZ/tree/246dc3bd10c33b753194c1fc776615916d6fc38b/research/mz137-reproducibility). It does not publish the unpublished manuscript, private review archive, or measurement-derived record-level arrays.

## Reproduction workflow

1. Obtain the original 400 nominal-condition MAT members from the [Paderborn Bearing DataCenter](https://mb.uni-paderborn.de/en/kat/research/bearing-datacenter/data-sets-and-download), using the pinned `MEMBER_REGISTRY.json` and the source terms. Extract the original members locally. Use the Python version and dependencies declared in the earlier repository's `requirements.txt` and README. Do not use Python `-O`: assertions are part of verification.
2. From a checkout of the public repository, run the pinned earlier replay (use that pinned checkout for its script and registry):

```bash
python /path/to/pinned/mz137-reproducibility/replay_mat.py /path/to/original_mat --out local_raw
python /path/to/pinned/mz137-reproducibility/replay_certificates.py local_raw/DISTANCE_LEDGER.csv --out local_certificates
```

3. From this folder run the new standard-library exact replay with the outputs from step 2:

```bash
python replay_margin_radial.py local_raw/DISTANCE_LEDGER.csv local_certificates/BLOCKED_FITS.json /path/to/pinned/mz137-reproducibility/MEMBER_REGISTRY.json local_margin_radial
python synthetic_check.py
python plot_radial.py local_margin_radial radial_transfer.pdf
```

The last command requires Matplotlib. Use fresh output directories; local record-level outputs should not be committed. The new adapter requires all 7,180 distance vectors (359 held records x 20 references), verifies the canonical distance-ledger and blocked-fit commitments, then checks all four CSV outputs and two JSON summary commitments against the archived MZ138 analysis. `OUTPUT_COMMITMENTS.json` contains hashes, not source arrays. The four CSV checks compare exact bytes; the JSON checks use canonical key-sorted compact JSON, excluding historical private-archive manifest counters. The adapter retains exact integer/Fraction decisions and the independently implemented axis-swapped comparison. `synthetic_check.py` extracts the actual functions from the new adapter and independently tests them against exhaustive small ledgers (300 constructed cases; not empirical validation).

## Verification scope

The new adapter was executed successfully on a full compact ledger reconstructed from the locked historical integer-distance and rounded-feature evidence and the committed prior blocked-fit output. All four CSV outputs were byte-identical to MZ138; both canonical summaries matched. The 30 maximum-margin fits and 598 record-scope ray checks are the already-inspected Paderborn panel, not a fresh prospective test. The earlier public raw-stage receipt verifies 80/400 original members, not all 400. The full raw-to-certificate-to-margin chain is provided as an executable procedure but has not been executed end to end on all 400 original MAT members. Do not conflate mathematical repairability, physical measurement uncertainty, or field safety with this replay.

## Available files and rights

- `AGGREGATE_RESULTS.json`: selected aggregate findings from the two development scopes.
- `replay_margin_radial.py`, `synthetic_check.py`, `plot_radial.py`: executable analysis and plotting code.
- `OUTPUT_COMMITMENTS.json`, `synthetic_QA.json`, `QA.json`, `MANIFEST_SHA256.json`: checks and reproducibility commitments.
- Earlier public source registry, proofs, portable raw replay, certificate replay and teaching application remain available through the named project index.

The original Paderborn source is licensed CC BY-NC 4.0, with attribution. Christian Lessmeier, James Kuria Kimotho, Detmar Zimmer and Walter Sextro, Chair of Design and Drive Technology (KAt), Paderborn University, *Condition Monitoring of Bearing Damage in Electromechanical Drive Systems by Using Motor Current Signals of Electric Motors: A Benchmark Data Set for Data-Driven Classification*, PHM Europe 2016, https://doi.org/10.36001/phme.2016.v3i1.1577. Official terms: https://mb.uni-paderborn.de/en/kat/research/bearing-datacenter; https://creativecommons.org/licenses/by-nc/4.0/. Commercial source-data use requires contacting the source holder. No original measurements, coefficient arrays, per-record scores or distance arrays, private author-review documents, or third-party archives are redistributed here. Aggregate results are the project's transformations, not source-provider endorsement. No new repository-wide licence or unrestricted commercial-use permission is granted. The separate private archive retains exact witnesses and detailed derived outputs for permitted review subject to source terms and author approval. No new DOI, journal acceptance, or approval by all authors is asserted.
