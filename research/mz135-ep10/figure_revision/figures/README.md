# UPC figure: editorial caption cleanup

This release changes the presentation of the already archived UPC figure. It removes only the two global figure-text lines that repeat its outside caption. Both panels, the 1,600 grid cells, the eight compact witness labels, all ticks, the color scale, and the marked maximum retain their original values and positions.

## Reproduce

The source is `redraw_upc_conflict.py`. Place it beside the `figures` directory or pass the input/output paths explicitly:

```bash
python redraw_upc_conflict.py --input-dir figures/inputs --output-dir figures
```

Dependencies used for the verified reconstruction:

- Python 3.12.16
- Matplotlib 3.10.8
- NumPy 2.3.5
- pandas 2.2.3
- PyMuPDF 1.26.6

The script uses the PDF backend to preserve the original tight export box, avoiding small text-metric differences from raster renderers. The 1,600-cell array is read from the existing frozen result CSV; the assignment analysis is not rerun. The eight compact-cell values use the original rational display transformation of the preserved witness rows.

## Outputs and verification

- `upc_conflict.pdf`: the cleaned, true-vector figure.
- `upc_conflict_before.pdf`: reconstructed original. It is byte-for-byte identical to the frozen EP9 asset, SHA-256 `a93054a4cfe7d275a2b348a0773d71d0c3e37220b6b1fe9412117f28a9d96a93`.
- `UPC_before_after_166mm.pdf`: color and grayscale comparison pages, each placing both variants at 166 mm width.
- `UPC_REDRAW_QA.json`: unchanged axes, cell arrays, color limits, text positions, plot size and input hashes.
- `UPC_PDF_FIDELITY_QA.json`: direct PDF check: all 1,904 native drawing objects match exactly; all 44 retained text spans have identical text, font size, origin and bounds. The PDF page size is unchanged. Only two text spans are removed.

The cleaned asset has SHA-256 `cfaea65392db662182fd01689fe88c14f26f9cd228aaddfe83bb366633380825`. Color/grayscale raster differences occur only in the removed-title band; all pixels below that band match. The final asset has no raster image objects and no Type3 fonts. The atlas's grayscale panels are raster QA previews, not the journal figure.

`inputs/PROVENANCE.json` links each frozen file to its verified EP8 archive member and/or immutable EP9 public release. `inputs/SHA256SUMS` records their exact bytes. The original 1,600-cell plotting grid's hash matches the EP8 package manifest. No private acquisition paths or identification scans are needed.

## Outside caption

Retain the exact distinction between the full-grid bottleneck in panel (a) and the ratio for a named sufficient blocker in panel (b). The removed lines can be represented in the outside caption by:

> All 1,600 scores are at most one; full feasibility requires a value above one. The outlined cell attains the maximum, approximately 0.990827.

The unchanged caption should continue to state that panel (b)'s named blocker need not minimize the ratio over all wrong vectors. Display rounding does not replace the original exact integer comparisons.

This is figure-production verification. It supplies no new experiment, statistical validation, or calibrated physical uncertainty claim.
