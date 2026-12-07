# MZ135-EP10: focused reading guide, figure revision and proposed validation plan

This release accompanies an author-review revision of the 56H5 finite-library mechanical-diagnosis study. It makes the mathematical scope and measurement interpretation explicit, provides a source-faithful figure cleanup, and records a proposed next validation study. It does not report new measured or simulated outcomes.

The scientific Technical Companion and the compact measurement-interface and external replays remain at the immutable [EP9 release](https://github.com/shaikhamalkawi-ux/56H5-MZ/tree/3e1db2b51b41d5af60c7d0ec084e563906144056/research/mz135-ep9). Its 56-page companion, complete result tables, original authored figures, equations, proofs and frozen inputs are unchanged. The new reading version retains the central proofs and exact UPC witness in the main paper or journal supplement.

## Contents

- `SCOPE_AND_EVIDENCE.md`: the central question, established foundations, specific certificates, evidence levels and navigation.
- `validation/PROSPECTIVE_VALIDATION_PROTOCOL.md`: **proposed, not registered, not executed**. It separates calculation checks, frozen-rule performance and physical measurement uncertainty.
- `validation/PROSPECTIVE_FREEZE_REGISTER.csv`: required pre-study decisions with empty values and provenance fields.
- `validation/PROSPECTIVE_UNIT_ASSIGNMENT_TEMPLATE.csv`: header-only physical-unit assignment template; no enrolled units or observations.
- `figure_revision/redraw_upc_conflict.py`: exports the UPC figure from frozen plotting inputs without rerunning the assignment analysis.
- `figure_revision/figures/`: final and original figure, paired color/grayscale atlas, frozen inputs and fidelity records.
- `MANIFEST_SHA256.json`: byte-level file identities for this release.

The figure revision removes only two redundant lines above the panels; their scientific content appears in the outside manuscript caption. The 1,904 vector drawing objects and 44 retained text spans match the previous artwork. Data, axis limits, ticks, category mapping, highlighted cell and all eight compact blocker labels are preserved.

## Reproduce the figure export

From `figure_revision/`:

```bash
python redraw_upc_conflict.py --input-dir figures/inputs --output-dir figures
```

The figure README records the verified dependency versions and frozen-input provenance. Existing scientific replay instructions remain in the EP9 release. No original raw archive, apparatus photograph or identifying instrument document is added here.

## Interpretation and attribution

The central claim is an exact audit of a specified finite library under coherent exemplar choices and fixed exclusions. A relative distance-entry perturbation percentage is not a calibrated sensor-accuracy percentage. The proposed validation plan is a planning artifact; publishing its blank forms does not register or conduct a study.

AI-assisted editorial and computational support is disclosed in the associated author-review manuscript. All numerical artwork uses explicit frozen scientific inputs. The existing [source attribution](https://github.com/shaikhamalkawi-ux/56H5-MZ/blob/3e1db2b51b41d5af60c7d0ec084e563906144056/research/mz135-ep9/SOURCE_ATTRIBUTION.md) and source-specific terms continue to apply. This addendum assigns no new blanket license to third-party materials. The project calculator is unchanged.
