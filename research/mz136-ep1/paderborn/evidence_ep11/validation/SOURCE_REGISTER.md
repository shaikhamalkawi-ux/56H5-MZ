# External-source admission register

Project 56H5, 8 December 2026. Sources were screened before numerical outcomes. This register documents a bounded search and decision, not an exhaustive inventory of every public mechanical dataset.

## Selected source: Paderborn Bearing DataCenter

**Decision: KEEP for one prespecified external retrospective test; physical-uncertainty calibration remains HOLD.**

The original institution describes a modular electromechanical drive rig, synchronous motor-current and bearing-housing vibration measurements, distinct coded bearing specimens, four operating settings and 20 complete recordings per specimen/setting. These properties permit separation of reference, threshold-calibration and held specimen identities. The primary experiment has one new rig and three held bearing specimens, with 20 clustered recordings per specimen. Its conclusions cannot be stated as 60 independent validation trials or a field campaign.

| Primary source | Information read and used | URL |
|---|---|---|
| Paderborn University Bearing DataCenter | Data origin, citation, dataset licence CC BY-NC 4.0 | https://mb.uni-paderborn.de/en/kat/research/bearing-datacenter |
| Original Data Sets and Download page | Six healthy and 26 damaged bearing states; four operating settings; 20 recordings of nominally four seconds per setting; bearing-specific files | https://mb.uni-paderborn.de/en/kat/research/bearing-datacenter/data-sets-and-download |
| Original operating-conditions page and source paper Table 6 | Nominal setting N15_M07_F10: 1500 rpm, 0.7 Nm, 1000 N | https://mb.uni-paderborn.de/en/kat/research/bearing-datacenter/operating-conditions |
| Original apparatus page | LEM CKSR 15-NP current transducer, PCB 336C04 vibration sensor, Kistler 5015 amplifier, dSpace acquisition hardware | https://mb.uni-paderborn.de/en/kat/research/bearing-datacenter/test-rig-and-measurement-equipment |
| Lessmeier, Kimotho, Zimmer and Sextro, PHM Europe 2016 | Section 4: current and vibration sampled synchronously at a nominal 64 kHz, acquisition filters; Tables 5–7: real-damage specimens and context/run-in descriptions; Table 10: documented specimen grouping | https://mb.uni-paderborn.de/fileadmin-mb/kat/PDF/Veroeffentlichungen/20160703_PHME16_CM_bearing.pdf |
| Original archive directory | File names and complete-archive sizes; source of the selected raw MAT members | https://groups.uni-paderborn.de/kat/BearingDataCenter/ |

The source paper's reported current-transducer accuracy is not admitted as a complete joint in-use uncertainty set. Instrument serial/calibration linkage, frequency-dependent effects and the full acquisition/processing error model are not established by those specifications. No sensor accuracy percentage is substituted for the manuscript's distance perturbation radius.

The paper was read as published metadata and scientific context; it includes historical classifier outcomes. Therefore the analysis is prespecified for this project but is not described as blinded to all publicly published information about the benchmark.

## Other candidates screened

| Candidate | Decision | Reason |
|---|---|---|
| NASA/IMS bearing runs | REMOVE from the claim of a new source | H5 already contains IMS pilot v0.2 and v0.4 records. Reusing it would not establish a previously unused apparatus for this task. |
| Ottawa, Saarland, UPC frame/jacket, Ljubljana, LUMO, Hell Bridge, ROSS | REMOVE from new-source search | Already analyzed in the inherited scientific line; ROSS is simulation. Their results remain preserved. |
| UCI hydraulic-systems rig, DOI 10.24432/C5CW21 | HOLD as an unexecuted alternative; no download or results included | Raw signals, context labels, sampling rates and CC BY 4.0 are explicit, but 2205 cycles come from one rig and do not supply distinct specimen identities in the same form. Adding another mechanical domain would broaden the manuscript unnecessarily when Paderborn supports a bearing-level split. |
| CWRU bearing data | HOLD as an unexecuted alternative | Official raw data are available, but the selected Paderborn source provides a more direct healthy/real-damage specimen split and synchronous motor-current/vibration channels. No CWRU numerical result was generated. |
| Hawk FST metadata in H5 | HOLD, not executed | Only the README was visible in the inspected admission folder; no verified small admitted raw cohort was established in this round. |

Alternative primary pages: https://archive.ics.uci.edu/dataset/447/condition+monitoring+of+hydraulic+systems and https://engineering.case.edu/bearingdatacenter/download-data-file .

## Rights and reproducibility

Attribute the data to Christian Lessmeier and coauthors, Chair of Design and Drive Technology, Paderborn University, and link the DataCenter and original 2016 paper. The dataset's CC BY-NC 4.0 restriction must remain explicit for raw data and source-derived releases. The manuscript package must not assign a blanket licence that overrides these terms. The acquisition script downloads from the original institution; any selected original MAT copies are kept byte-identical and individually hashed. A partial archive extraction is not represented as a complete original RAR download or whole-archive checksum verification.

This admission does not establish prospective diagnostic accuracy, sensor calibration, independence between repeated recordings, or generalization across all bearing types and operating contexts.

## Executed admission outcome

The 100 original selected members were acquired with source member CRC32 and length checks. R0 stopped on its N/nominal-rate duration assertion after 99 feature records. The separately retained R1 amendment uses the common native coordinate span and preceded all decision calculations. R1 admits all 100 complete records with the same sample-index AR(5), specimen split and decision rule. See `AMENDMENT_R1.json`, `R0_HOLD/`, `SOURCE_UNITS_NOTE.json` and `results_R1/SUMMARY.json`. The empty native unit fields and nonuniform HostService coordinate prevent treating the export axis as a calibrated physical clock; physical uncertainty remains outside this test.
