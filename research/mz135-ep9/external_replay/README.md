# External measured-evidence replay

This compact companion reconstructs central finite-library results from frozen derived features for the Saarland and Ottawa bearing datasets. It includes the inputs, an independently implemented standard-library Python replay, expected outputs, and input provenance. It performs no model selection, raw-signal extraction, or new physical experiment.

## Run

Use Python 3.10 or newer from this directory:

```bash
python replay.py --out replay_output
```

No third-party Python package is required. The script checks all packaged file hashes before calculation and raises an assertion if a reproduced result differs from the archived expected result. Output goes to the specified directory.

## Reproduced results

| Feature | Saarland joint ceiling / 72 directed target occurrences | Feasible reciprocal speed pairs / 18 |
|---|---:|---:|
| Centered RMS | 4 | 3 |
| Pearson kurtosis | 12 | 7 |
| Centroid through 3 kHz | 4 | 4 |
| Centroid / recorded rotation frequency | 2 | 4 |
| Energy fraction through 3 kHz | 14 | 6 |

The script reconstructs the base-grid features and distances, checks every one of the 90 reciprocal-map verdicts, and exhaustively evaluates 253,265 useful three-coordinate radius triples for the five all-bearing ceilings. Every wrong-reference vector remains excluded, including the wrong vectors associated with unretained targets. The complete useful grid provides an exact upper bound as well as an attaining radius witness.

For the Ottawa nominal-context pilot, all 56 query-method exact scores and ranks are recomputed. The full AR(5) rank rule at level 0.10 alerts on **0/6 held healthy records, 0/4 developing-fault records and 0/4 faulty records**. The two fault stages belong to the same four held bearings. Reference-bearing identities and held-bearing identities are disjoint. The nine-reference nonrandom rank has resolution 1/10; 0.05 is recorded as unresolved by this rank resolution. The other three fixed comparisons are preserved in `expected/OTTAWA_ALERT_RECONSTRUCTION.csv`.

## Interpretation

These are calculations on fixed retrospective ledgers. The Saarland panel has three physical bearings and 24 original triaxial recordings. Its 72 directed target occurrences reuse those recordings across reference contexts. The Ottawa transfer uses a different source apparatus but retains its own nine-bearing reference bank. Neither panel estimates a population diagnostic accuracy or a physical false-alarm bound. The Saarland cross-speed results are same-bearing comparisons. The negative Ottawa result is retained without selecting a replacement score on the held outcomes.

The supplied decimal or integer feature values are frozen inputs. `PROVENANCE.json` records their exact parent-archive and member hashes. Original raw signals are available from the source repositories cited in `SOURCES_AND_RIGHTS.md`; they are not redistributed here. The compact replay does not establish raw-signal extraction parity, metrological calibration, or an error envelope for the sensors.

## Files

- `inputs/saarland_features.csv`: 72 rows of scalar derived features, with 24 recording identities represented by bearing, speed and state.
- `inputs/ottawa_features.csv`: 23 rows of integer AR(5) and centered-RMS features with fixed reference/held roles.
- `replay.py`: independent exact reconstruction; no original analysis code is imported.
- `expected/`: five central ceilings, 90 reciprocal verdicts, 56 Ottawa ranks and all 12 method/stage summaries.
- `PROVENANCE.json`: source versions, input hashes and disclosed transformations.
- `SOURCES_AND_RIGHTS.md`: source attribution and source licence records.
- `MANIFEST_SHA256.json`: complete payload hashes, excluding the manifest itself.

An exact checksum verifies byte integrity. It does not by itself establish physical accuracy or publisher authentication of a downloaded raw archive.
