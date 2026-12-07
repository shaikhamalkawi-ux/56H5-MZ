# Conditional measurement-to-distance formulation

The finite-library audit uses squared feature distances. A physical interpretation requires an externally justified error set for the actual feature and quantization pipeline. The following interface propagates that supplied set; it does not infer instrument uncertainty from the audit outcomes.

For a target feature vector and an exemplar, write

$$z=y_t-c_i,\qquad \delta y_t=G_t\theta+e_t,\qquad \delta c_i=H_i\theta+f_i.$$

If the shared parameters satisfy $|\theta_l|\le b_l$ and the residual components satisfy $|e_{t,k}|\le u_{t,k}$ and $|f_{i,k}|\le v_{i,k}$, then

$$|\delta z_k|\le h_k=u_{t,k}+v_{i,k}+\sum_l |(G_t-H_i)_{kl}|b_l.$$

An identical shared additive feature effect cancels in $G_t-H_i$. If the model is an approximation, a justified remainder must be included in the residual bounds. Significant dependencies must be retained when constructing the input set.

The distance is enclosed by

$$\underline d=\sum_k\max(0,|z_k|-h_k)^2,\qquad
\overline d=\sum_k(|z_k|+h_k)^2.$$

These are the exact extrema of the independent coordinate box for the feature difference. They remain conservative bounds for a correlated physical set enclosed by that box. The bounds handle nominally zero distances without requiring a relative error percentage.

## Endpoint certificate

Let $A^-,A^+$ be the lower and upper desired-exemplar distance vectors and let $W^-,W^+$ denote the corresponding forbidden vectors. The attainable retained-record families satisfy

$$\mathcal F(A^+,W^-)\subseteq\mathcal F(A',W')\subseteq\mathcal F(A^-,W^+).$$

Every radius that is safe and retains a subset at the adverse endpoint remains a witness for every enclosed ledger. Every intermediate witness also works at the favorable endpoint. Thus a feasible adverse endpoint proves robust feasibility, and an infeasible favorable endpoint proves robust infeasibility. Disagreement is unresolved from this enclosure: it does not establish a physically realizable failure. Equality of optimum counts certifies only the count; equality of complete endpoint families certifies all protected-subset and forced-retention answers.

For positive nominal distances a containing relative budget is

$$\varepsilon_{\rm enc}=\max_{d>0}\max\{1-\underline d/d,\overline d/d-1\}.$$

It can feed the paper's relative-box theorem only when it is below one and every nominal zero stays zero. If there are no positive distances and every zero stays zero, define this budget as zero. Otherwise use the absolute endpoint audit.

## Quantization, gains and evidence

The exact monotone nearest-even quantizer maps the endpoints of a supplied pre-round interval to enclosing grid endpoints. A stored rounded value alone requires its possible pre-round cell to be included first. The adapter does not certify the raw-feature extractor's floating-point error.

Multiplying every channel-$j$ squared distance by the same $s_j>0$, together with $r_j\mapsto s_jr_j$, preserves attainable retained sets. This is a change of the retrospective radius problem, not invariance of decisions at fixed deployed radii. Record-specific gain, frequency response, cross-axis mixing and re-quantization require separate envelopes. A percentage change of electrical sensitivity therefore cannot be substituted directly for a percentage distance-entry perturbation.

The included fixtures are constructed tests. The software reports mathematical status separately from metrology-documentation completeness, and does not authenticate calibration documents. The physical error set for the measured study remains an open evidence requirement.

## Primary references

- JCGM 100:2008, particularly §5.2 on correlated inputs: [DOI 10.59161/JCGM100-2008E](https://doi.org/10.59161/JCGM100-2008E).
- JCGM GUM-6:2020, measurement-model development: [DOI 10.59161/JCGMGUM-6-2020](https://doi.org/10.59161/JCGMGUM-6-2020).
- JCGM 102:2011, joint propagation for multiple output quantities: [DOI 10.59161/JCGM102-2011](https://doi.org/10.59161/JCGM102-2011).
- JCGM 100:2008/Amd.1:2026, nonlinearity in measurement models: [DOI 10.59161/PPDI3267](https://doi.org/10.59161/PPDI3267).

This interface composes standard interval propagation with the monotonicity already used in the study. It is not presented as a new general metrology theorem.
