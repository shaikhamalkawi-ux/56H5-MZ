# Finite-library diagnosis: technical companion

This versioned companion supports **Exact feasibility and retention certificates for finite-library mechanical fault diagnosis under shared channel bounds**. It contains the extended technical account, published figure inputs, a small exact replay of the central steel-frame witness, compact independently implemented bearing replays, and a conditional measurement-to-distance interface.

## Read

- [Technical Companion PDF](technical/technical_companion.pdf): extended proofs, complete study tables, source protocols, operating failures and additional figures moved out of the concise article and reading supplement.
- [Technical source](technical/technical_companion.tex): editable LaTeX, with its references and authored figures in the same folder.
- [Measurement-model interface](measurement_interface/README.md): shared measurement influences, absolute squared-distance enclosures, rounding and separate evidence status.
- [External measured-evidence replay](external_replay/README.md): Saarland same-bearing speed comparisons and the negative Ottawa held-bearing pilot.
- [Source attribution](SOURCE_ATTRIBUTION.md) and [payload manifest](MANIFEST_SHA256.json).

The article and reading supplement remain separate author-review documents. This technical release preserves the existing numerical results; it does not promote a newly calibrated sensor study or a new physical validation campaign.

## Reproduce the compact checks

Python 3.10 or newer is sufficient for the following checks; these commands need no network access or additional Python packages.

```bash
python code/verify_published_witness.py --output verification/local_upc_witness.json
python measurement_interface/test_sensor_distance_bridge.py
python measurement_interface/sensor_distance_bridge.py --demo
python external_replay/replay.py --out verification/local_external_replay
```

The UPC replay checks all 1,600 coherent assignments, the exact bottleneck ratio, the strict boundary, and invariance under a common positive scaling of each channel's squared distances. The external replay reconstructs five joint Saarland ceilings, all 90 reciprocal feature/condition verdicts and 56 Ottawa scores/ranks from supplied frozen derived features. The measurement-interface tests use explicitly constructed values and verify formulas and software behavior.

To regenerate the selected authored figures, install NumPy, pandas and Matplotlib, then run:

```bash
python code/build_figures.py data/published_figure_inputs figures_rebuilt
```

For the Technical Companion PDF, a standard TeX installation with `elsarticle`, Latin Modern and the packages named in `technical/preamble.tex` is required. The supplied PDF was built with Tectonic. From the `technical` folder, run `tectonic technical_companion.tex`; a conventional TeX installation can instead compile `technical_companion.tex` three times with `pdflatex`.

## Scope of the public evidence

The included data are published figure inputs and minimal derived feature tables. Their source versions, transformations and SHA-256 hashes are recorded. Original dataset records are linked with attribution. Original raw recordings, private storage identifiers, correspondence, and identifying calibration scans are not included. This compact release supports the stated witness, figure and bearing calculations; the complete historical raw-acquisition and analysis lineage remains a separate empirical archive.

The source datasets use distinct apparatus, specimens and operating protocols. Repeated windows, axes, speed pairs and simulated cases are not independent specimens. Results are finite-ledger feasibility or retention quantities, not pooled diagnostic accuracies. The measurement adapter propagates a supplied, justified error set; it cannot create that physical error set from a sensitivity curve or from agreement with diagnostic outcomes.

## Calculator

The existing [independent-input calculator](https://shaikhamalkawi-ux.github.io/56H5-MZ/) remains available. It illustrates the declared decision contract. Its interface and code are separate from these verification scripts.
