# Proposed validation protocol for the 56H5 finite-library audit

**Status: PROPOSED — NOT REGISTERED — NOT EXECUTED.**

This document is a planning artifact. It is not a study registration, a completed experiment, a calibration certificate, or part of the reported MZ135 results. Publishing this draft or its blank templates does not constitute registration or execution. No new measurements, scientific calculations, sample-size determination, or performance results were produced in preparing it.

**Draft date:** 7 December 2026.  
**Associated method:** finite-library feasibility, retention and conditional distance-uncertainty audit.  
**Study identifier, responsible investigators, selected source, planned independent units, decision criteria and freeze record:** REQUIRED; not yet determined.

## 1. Purpose and three separate validation questions

A future study should distinguish the following claims. A result in one track does not complete either of the other tracks.

| Track | Question | Required evidence | Scope of the resulting claim |
|---|---|---|---|
| A. Calculation on new measurements | Does the frozen implementation correctly reconstruct the declared ledger and its certificates from newly admitted measured data? | Identified measured inputs; frozen feature and ledger definitions; input and output hashes; direct certificate checks and a separately specified computational reconstruction | Correct computation for the admitted finite inputs, subject to the documented extraction and input checks |
| B. Frozen operational rule | How does a rule specified before evaluation behave on new physical test units and declared operating conditions? | A frozen fitting, threshold-setting and decision procedure; independent test-unit assignments; ground-truth procedure; complete operating decisions and their physical-unit denominators | Operating performance of that procedure on the evaluated units; population claims additionally require the prespecified sampling and statistical justification |
| C. Measurement model and uncertainty | Is the uncertainty set supplied to the audit justified for the actual sensor, acquisition and processing chain in its stated use conditions? | Measurement and calibration records linked to the acquisitions; units and conversions; an explicit joint error model; propagation through the actual feature construction; prespecified checks of applicability and, where claimed, coverage | A physical interpretation of conditional certificates within the justified model and domain |

The mathematical propositions concern their stated finite inputs and assumptions. Track A is an implementation and input-validation exercise; repeated empirical agreement does not prove a universal mathematical proposition. Track B assesses a deployed decision procedure, whereas the retrospective audit uses adjudicated labels to explain attainability after evaluation. Track C supplies the bridge needed to interpret a distance perturbation as a physical uncertainty claim. A valid finite-ledger calculation can remain useful when Track C is unresolved, provided its physical interpretation remains explicitly conditional.

## 2. Decisions required before acquisition or evaluation

Complete `PROSPECTIVE_FREEZE_REGISTER.csv` before admitting outcome-bearing data. Each required field needs a value, its decision source, a responsible role or named investigator, a decision date, and a freeze-artifact reference. A source can be a documented design decision, a measurement requirement, an official dataset record, an instrument record, or a justified statistical analysis plan; it must be identifiable.

No sample count, performance target, tolerance, confidence level, exclusion threshold or acceptance criterion is supplied by this draft. Those choices must follow the intended claim and available resources and must be fixed with a recorded justification before the relevant study stage begins. An unresolved field remains `REQUIRED`. Do not replace it with an arbitrary convenient value or treat it as satisfied.

The study team must choose and record:

- Whether the study uses newly acquired measurements or previously acquired data that have remained untouched by the project. Report the actual design; a later frozen analysis of archival measurements is not a prospective acquisition campaign.
- Whether the target is a new apparatus, new specimens on an existing apparatus, a new operating context for familiar specimens, or a combination. These are distinct forms of external evidence.
- Which of Tracks A, B and C are intended to support a conclusion, their planned outputs, and the interpretation of success, failure, unresolved results and computational holds for each track.
- The target population and unit of inference, the intended conditions and fault states, the planned number of independent units, and a design justification appropriate to the intended conclusion.
- Who may inspect source metadata, reference/calibration records and test outputs at each stage. Record any prior exposure to the selected units, signals, features, labels or diagnostic outcomes.

If an investigator has already used a candidate test unit in earlier project development, do not designate it as an untouched confirmatory test unit. A different operating condition from that unit may support a specifically declared context-transfer study; it cannot be relabelled as an unseen specimen.

## 3. Physical units, dependence and split assignment

Use `PROSPECTIVE_UNIT_ASSIGNMENT_TEMPLATE.csv` to specify each planned acquisition group and its physical-unit assignment before inspecting diagnostic outputs. This header-only template contains no enrolled units.

Define the physical specimen and apparatus identifiers, their relationship, and the dependence cluster relevant to the intended inference. Distinct specimens on one apparatus may share mounting, environmental or acquisition influences; specimen identifiers alone do not establish independence. Justify the chosen independent unit or clustering structure.

Assign all records, windows, segments, repeated runs and damage stages from a physical specimen to the same reference/development or test side when claiming generalization to new specimens. All derived objects inherit their source assignment. No adjacent-window split, random segment split, stage split or derived-feature split may move information across that boundary. If a different grouped design is scientifically intended, justify and freeze it and limit the claim to that design.

The procedure for splitting fit and threshold-calibration data within the reference side must also be specified in advance, including any dependence between those records. Test data must not be used to fit, select or retune normalization, feature selection, references, thresholds or early-stopping order. A recordwise transformation already fixed in the feature definition, such as demeaning that record, remains part of applying the frozen procedure.

Record conditions such as operating speed, load, temperature, mounting and excitation without treating repeated conditions as independent specimens. Record any causal confounding, including a condition or damage state represented by only one specimen. Determine the source of diagnostic ground truth and its adjudication procedure independently of the proposed diagnostic score.

## 4. Freeze the operational contract

For Track B, freeze the complete procedure rather than only a method name. The freeze must identify:

- The target conditions, represented-label group, exclusion-only group and desired outputs, including rejection, ambiguity and unresolved status.
- The admitted raw channels, orientation conventions, timing/synchronization requirements, record duration and source-selection rules.
- The preprocessing, feature map, window/band definitions, rounding or quantization conventions, missing-data handling and input-admission checks.
- The reference construction, coherence across channels, fitting inputs, threshold-calibration inputs and deterministic tie handling.
- The decision function, numerical parameters or parameter-selection procedure, channel order, stopping rule and computational limits.
- The ground-truth procedure, evaluation endpoints, physical-unit denominators, analysis of dependence, and treatment of unavailable or invalid observations.
- The software version, configuration, dependencies and input/output schema, with immutable hashes or a versioned archive reference.

Choose one transfer design before evaluation:

1. **Frozen numerical-rule transfer:** the already specified reference objects, transformations and numerical decision bounds are carried unchanged into the declared test domain.
2. **Frozen source-specific fitting procedure:** new reference and threshold-calibration data are admitted on the reference side, and the previously specified procedure constructs the local rule before test access.

The second design can test the transfer of a procedure. It does not demonstrate that a numerical calibration or fixed reference library transferred between apparatuses. Additional variants, if planned, must have a prespecified role and comparison policy; test outcomes cannot select a variant and simultaneously serve as independent validation of that selection.

## 5. Document the actual measurement chain

Track C requires an evidence inventory tied to the specific recordings, not only a sensor model or an unlinked manufacturer specification. Record applicability, evidence source and unresolved items for each relevant entry below. Marking an item not applicable requires a reason; an unknown influence is not silently assigned zero.

| Part of the chain | Information to collect and link to the acquisition |
|---|---|
| Sensor and mounting | Model and instrument identity; orientation; mounting method, location and torque where relevant; coupling and cross-axis effects; measurement range and operating limits |
| Calibration and corrections | Certificate/reference identifiers and dates; traceability information; sensitivity or calibration function; associated uncertainty and its stated meaning; correction policy; frequency and environmental validity; pre/post-study checks where required by the design |
| Dynamic response | Relevant amplitude and phase response, bandwidth, frequency-dependent sensitivity, transverse response, offsets, nonlinearity and saturation/clipping behavior |
| Acquisition hardware | Input-module identity and settings; gain/range; input units and scaling; ADC resolution; analog/digital filtering and anti-aliasing; grounding and signal conditioning |
| Time base and synchronization | Sampling-rate source and accuracy; clock drift/jitter where relevant; interchannel and input-response timing; record identifiers that establish actual pairing |
| Operating and environmental conditions | Speed, load, excitation, temperature and its measurement, warm-up, mounting changes, supply conditions and acquisition dates; deviations from the declared domain |
| Raw-data conversion | Native file units and calibration scaling; transformations to reported units; orientation/order mappings; missing-value handling; provenance of each conversion |
| Processing | Demeaning, filtering, windowing, integration/differentiation, spectral or regression computation, numerical conditioning and feature quantization, including relevant approximation or rounding bounds |
| Shared influences | Which parameters are common to targets, exemplars, axes, records or sessions; which vary between them; the evidence for correlation or dependence and its treatment in the error model |

A discrete sensitivity table must not be converted into a continuous error envelope without a justified model. A standard or expanded uncertainty is not automatically a deterministic hard bound. The plan must specify whether its set represents deterministic containment, a probabilistic region with a stated coverage interpretation, or another explicitly defined object. Marginal coverage statements cannot be silently treated as simultaneous coverage for all channels, records or distance entries.

Propagate shared influences through the target-minus-exemplar relation before replacing them with independent component bounds. Any claimed cancellation must follow from the actual common influence and its coefficients. A common scale that preserves a freely rescaled radius family does not establish invariance of a deployed rule with fixed numerical radii. Record-dependent gain, frequency response, cross-axis mixing and feature quantization require the appropriate propagation.

Freeze the plan for checking model applicability and any coverage claim. Measured residuals or successful classifications alone do not prove that every physically admissible error lies in an asserted deterministic set. The scope and evidence for that set must remain visible in the final report.

## 6. Execution order and access boundaries

1. **Complete the plan.** Resolve the required fields, unit assignments, chain evidence requirements, outcome criteria and independent verification procedure. Record prior access and known limitations.
2. **Create the freeze record.** Archive the protocol, unit/source selection, configurations and verification plan with hashes and an immutable timestamped reference. Obtain the project’s required scientific sign-off. If formal registration is intended, complete it and record its actual identifier; a repository commit alone must not be described as registry registration.
3. **Build the rule on the authorized reference side.** Apply the frozen procedure and preserve every intermediate artifact needed to reconstruct it. Freeze the resulting operating configuration before opening the test outcomes.
4. **Acquire or admit the locked test units.** Apply only the predefined input-admission rules. Maintain raw inputs and a record of every expected, acquired, missing, excluded or invalid unit/record. Preserve the reason and timing of each exclusion.
5. **Evaluate the frozen operating rule once for the confirmatory analysis.** Save all decisions before examining repairs. Report the prespecified endpoints with physical-unit denominators and the planned handling of dependence and missingness.
6. **Perform the declared retrospective certificate audit.** After outcomes are available, form the ledger under the frozen audit contract. Preserve all desired and forbidden options, including forbidden options attached to nonretained records. Check returned witnesses against the exact admitted inputs and perform the separately specified computational reconstruction.
7. **Evaluate the measurement-model status separately.** Supply only the error set justified by the recorded chain and propagation. Report the nominal calculation, conditional endpoint verdicts and metrological evidence status as distinct outputs.
8. **Release the complete interpretation.** Preserve favorable, adverse, unresolved and excluded outcomes; distinguish planned analyses from subsequent exploratory work. Any reporting restriction for sensitive instrument information should retain an auditable evidence reference without exposing restricted identifiers publicly.

A computational limit, missing calibration linkage or invalid input must receive its designated hold/unresolved/admission status. It must not be converted to a feasible verdict, a correct diagnostic decision or a successful physical validation.

## 7. Outcomes and reporting

The exact numerical decision criteria and statistical analysis are required freeze fields. The final report should retain the following evidence categories even when the result is adverse.

| Track | Minimum reporting content | Essential separation |
|---|---|---|
| A | Source/extraction identifiers; admitted ledger and labels; exact witness checks; computational reconstruction outcome; discrepancies and computational holds | Agreement on derived features versus raw-source extraction parity; independent implementation versus a repeat run of the same code |
| B | All expected and evaluated physical units; all operating outcomes; record-level details nested within units; ambiguities, rejections, missed faults and unavailable observations; prescribed uncertainty/statistical summaries where justified | Reference-side fit versus test-side evaluation; new context versus new specimen/apparatus; chosen procedure versus variants selected after outcomes |
| C | Acquisition-linked calibration/model evidence; intended domain; joint error assumptions; propagation; applicability/coverage assessment; unresolved chain elements; conditional certificate outcome | Sensor sensitivity versus uncertainty; uncertainty versus hard tolerance; arithmetic perturbation stability versus established physical robustness |

Do not pool unit counts, dependent records and directed target occurrences into one effective sample size. Report the reason for any comparison between sources with different bandwidths, fault mechanisms, features or operating conditions; their finite ceilings are not directly comparable accuracy percentages.

If an endpoint enclosure leaves the physical verdict unresolved, preserve that result. Different endpoint verdicts do not demonstrate that both endpoints are physically realizable or that a field failure occurs. If metrological evidence remains incomplete, retain the finite arithmetic result and describe the unmet physical premise explicitly.

## 8. Changes after failure or outcome access

Any change to the feature map, reference bank, threshold procedure, numerical bounds, channel order, stopping rule, admission rule or selected population after access to test outcomes starts a new development stage. Version it, record why it changed, and retain the failed original result.

Previously opened test data may support exploratory diagnosis and method development. They cannot be recycled as an untouched confirmatory test of the repair. A new frozen test panel or a separately justified validation design is required for the next confirmatory claim. The archived retrospective audit may help explain the original failure, but its label-informed witnesses must not be presented as operating parameters learned without test information.

## 9. Files, freeze status and completion

The companion templates are intentionally uncompleted:

- `PROSPECTIVE_FREEZE_REGISTER.csv`: required decisions with empty value, source, responsibility, decision-date and freeze-reference fields; every row begins at `REQUIRED`.
- `PROSPECTIVE_UNIT_ASSIGNMENT_TEMPLATE.csv`: header-only table for the planned physical units, source groups and assignments. It contains no observations or diagnostic outcomes.

Use actual study-specific values when completing a future plan. Keep the blank originals and archive each subsequent version. A completed form is documentation; it is not itself evidence that an instrument has been calibrated, a model is valid, or a study has been executed.

Before any confirmatory outcomes are inspected, resolve every relevant required field. The study team may mark a field not applicable only with a reason and a traceable decision source. Retain that rationale in the freeze. Completion of this draft’s fields must not be reported as completion of any of the three validation tracks.

## 10. Methodological sources

The protocol’s distinction between a measurement model and the subsequent diagnostic calculation follows the measurement-model framework in [JCGM GUM-6:2020](https://www.bipm.org/en/doi/10.59161/JCGMGUM-6-2020). The terminology of metrological calibration follows [VIM 2.39](https://jcgm.bipm.org/vim/en/2.39.html). The treatment of correlations and coverage should use the applicable [JCGM uncertainty guidance](https://www.bipm.org/en/committees/jc/jcgm/publications), with the selected documents and versions recorded in the freeze.

These references support terminology and measurement-model practice. They do not validate the existing MZ135 outcomes or supply missing instrument evidence, study-specific error bounds, sample sizes or acceptance criteria.
