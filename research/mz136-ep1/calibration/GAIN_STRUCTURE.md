# Which calibration components reach the current Saarland features?

This is an analytical audit of the existing feature definitions, not a claim that a scalar gain model describes every physical sensor error. It introduces no new diagnostic result and does not fit a correction to the data.

For one axis of one record, let the recorded sequence change as

\[
x_n' = g x_n + b,\qquad g\ne0,
\]

where g and b are constant within that record. Centering gives x'_n-mean(x') = g(x_n-mean(x)). The current full-record centered features therefore obey:

| Existing feature map | Exact transformation | Required nondegeneracy |
|---|---|---|
| Centered RMS | RMS' = |g| RMS | None for the identity |
| Pearson kurtosis | K' = K | Positive centered second moment |
| Fraction of spectral energy at or below 3000 Hz | B' = B | Positive total spectral energy; unchanged sampling, frequency mask and transform |
| Spectral centroid within that band | C' = C | Positive band energy; unchanged sampling and band mask |
| Centroid divided by recorded rotational frequency | O' = O | Above conditions and unchanged positive recorded RPM |

Proof: centering removes b. The second and fourth central moments scale as g² and g⁴, respectively. The Fourier transform of the centered signal scales as g, hence every periodogram bin scales as g². The factors cancel in the normalized ratios. These are elementary homogeneity identities, not new general mathematical theorems.

For the four degree-zero maps, gain may differ between records and axes and the ideal feature values still agree. That conclusion applies only to record-constant scalar gain/offset. Time-varying response, frequency-dependent gain, additive noise, saturation, nonlinear response, cross-axis mixing or a changed sampling clock are outside the model.

For squared RMS-feature distances d_tij, a common |g_j| across all targets and exemplars on axis j gives d'_tij = g_j² d_tij before rounding. The existing retained-record family is therefore unchanged if the audit radius transforms as r'_j = g_j² r_j. The radius is free to transform in this retrospective claim. It does not follow that an already deployed fixed radius makes the same decisions, or that record-specific RMS gains cancel.

The published Saarland audit rounds features to a fixed integer grid before squaring differences. Scaling and that fixed quantizer need not commute: with nearest-integer rounding, Q(1.4)=1 and Q(2.8)=3, whereas 2Q(1.4)=2. A revised physical scaling must either transform the numerical grid consistently or propagate its rounding cells. No re-quantized record is asserted invariant here. Invariance of the ideal degree-zero features also does not certify floating-point extraction error at a rounding boundary.

The reported calibration sensitivity uncertainty is frequency dependent, so it cannot automatically be assigned to this constant-gain class. The identities identify a cancellable submodel and specify the remaining measurement-model work. A full physical error set is still required for the supplied absolute-distance adapter.

## Existing source code inspected

- `saarland_r3/verify_signals.py`: centered RMS; Pearson population kurtosis; one-sided boxcar periodogram with constant detrending; total/band energy and centroid.
- `saarland_r3/analyze.py`: five separate maps, RPM conversion for centroid order, decimal half-even quantization and squared differences.
- Original provider `functions/tab2xyz.py`: `Mod1/ai0`, `Mod1/ai1`, `Mod1/ai2` map to X/Y/Z with identity preprocessing by default. It supplies no units, sensitivity conversion or sensor serial identifier.

The mathematical committee reviewed the stated transformation conditions. No raw-record re-extraction or diagnostic re-ranking was needed to establish these identities.
