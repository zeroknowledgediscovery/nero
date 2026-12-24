# NERO: new paper framing

**Discussion and prospective manuscript revision, 24 December 2026.** This handoff records the proposed framing and mathematical argument. It does not change the current manuscript, experiment results, or frozen classifier.

## Central scientific question

What can the process of estimating a difficult-to-access property reveal about the intrinsic organization of a complex system, even if the true value of that property is unknown?

Entropy rate is a fundamental scalar property of a stochastic source, governing the exponential growth of its typical repertoire. Estimating it is difficult for complex sequences such as natural language. Rather than treating the variability among reconstruction-based estimates as merely inconvenient, we examine how the estimates respond to systematically varied reconstruction conditions. This response can carry information about the organization of the underlying source without requiring recovery of its true entropy rate.

**General principle:** The response of a reconstruction-based estimator to controlled perturbations of the measurement procedure can reveal aspects of the organization of a complex source, even when the quantity being estimated is itself inaccessible.

Preferred terminology: **entropy-rate perturbation signatures** (more explicit: entropy-rate reconstruction-response signatures). Avoid the phrase "beyond entropy rate" as a central pitch: the NERO feature space originates from entropy-rate reconstruction, not a separately established measure. We should neither claim that we know the true entropy rates of human and AI language nor make overlap of their scalar estimates the central premise.

Two distinct perturbations:
1. **Reconstruction perturbation:** vary the synchronization context, recurrence threshold or available history while holding the observed sequence fixed. The underlying source remains unchanged; the response reveals variation in how much predictive information is resolved.
2. **Sequence perturbation:** apply a controlled transformation to the observed text (translation or standardized full editorial rewriting), then reconstruct its predictive profile again. The underlying process may change; measure the response of the whole profile.

Conceptual antecedents: response theory and informative experiment design/system identification, where measured response to disturbance can disclose organization hidden from a static observation. See [Kubo (1957)](https://doi.org/10.1143/JPSJ.12.570) and [Forssell and Ljung (2000)](https://doi.org/10.1016/S0005-1098(99)00205-8). The distinctive idea here is variation of the *measurement procedure itself* with the source unchanged. This is a conceptual analogy, not a claim that a fluctuation-dissipation theorem applies to NERO.

## Mathematical foundation: reconstruction contrasts eliminate the unknown rate

Extend the existing lower-envelope argument in the Supplementary Theory of [tex/main2.tex](tex/main2.tex).

Let \(P\) be a stationary finite-alphabet process, \(\mathcal F_t=\sigma(X_s:s\le t)\) its full observed past, and \(h_P=H_P(X_{t+1}\mid\mathcal F_t)\) its entropy rate. Let \(Z_\theta\) be a past-measurable predictive representation indexed by reconstruction setting \(\theta\). Define

\[
R_P(\theta)=H_P(X_{t+1}\mid Z_\theta).
\]

Expectations are with respect to stationary time.

**Proposition (reconstruction-response identity).** The unresolved predictive information is

\[
B_P(\theta)=I_P(X_{t+1};\mathcal F_t\mid Z_\theta),
\]

and

\[
R_P(\theta)=h_P+B_P(\theta),\qquad B_P(\theta)\ge0.
\]

*Proof.* Since \(Z_\theta\) is measurable with respect to \(\mathcal F_t\),

\[
H_P(X_{t+1}\mid\mathcal F_t,Z_\theta)
=H_P(X_{t+1}\mid\mathcal F_t)=h_P.
\]

Subtract from \(H_P(X_{t+1}\mid Z_\theta)\) and apply the definition of conditional mutual information. Equivalently \(B_P\) is the expected KL divergence from the full-past next-symbol distribution to the reconstruction-conditioned distribution. It vanishes exactly when the representation is sufficient for one-step prediction. The identity requires neither a finite Markov order nor a finite predictive state space. Ergodicity supports inference from one long realization; it is not needed for the identity.

For two settings,

\[
\boxed{\Delta_P(\theta,\theta')=R_P(\theta')-R_P(\theta)
=B_P(\theta')-B_P(\theta).}
\]

**The unknown additive entropy rate cancels exactly.** The contrast measures the difference in unresolved predictive information between two past representations. It need not be positive for nonnested representations. If \(Z_{\theta'}\) refines \(Z_\theta\) (the latter is a measurable function of the former), then

\[
R_P(\theta)-R_P(\theta')
=I_P(X_{t+1};Z_{\theta'}\mid Z_\theta)\ge0.
\]

This refinement response quantifies the newly resolved predictive information. Changing anchor or recurrence cutoff need not define a refinement, and no general monotonicity among those settings is asserted.

### A family of contrasts

For \(d\) settings, collect \(\mathbf R_P=(R_P(\theta_1),\ldots,R_P(\theta_d))^\top\), with \(\mathbf B_P\) defined analogously. Then

\[
\mathbf R_P=h_P\mathbf1+\mathbf B_P,\qquad
C\mathbf R_P=C\mathbf B_P\quad\text{for any }C\mathbf1=0.
\]

This covers differences and centering \(C=I_d-\mathbf1\mathbf1^\top/d\). Cancellation is algebraic, not statistical independence from \(h_P\). The signature can distinguish sources having the same true rate; it need not identify all sources uniquely. Absolute estimate levels may also be informative, so retain the full profile as well as contrasts.

### History-length example

For \(R_P(k)=H_P(X_{t+1}\mid X_{t-k+1:t})\), with \(R_P(0)=H_P(X_{t+1})\), the chain rule gives

\[
R_P(k)-R_P(k+1)=I_P(X_{t+1};X_{t-k}\mid X_{t-k+1:t})\ge0.
\]

Telescoping yields

\[
\sum_{k=0}^\infty [R_P(k)-R_P(k+1)]
=H_P(X_{t+1})-h_P.
\]

Differences describe the distribution of predictive information over history lengths. NERO generalizes the idea to more complex, potentially nonnested predictive reconstructions, not merely a history-length sweep.

### Explicit equal-rate counterexample

Take \(0<p<1\), \(p\ne 1/2\). An IID Bernoulli(\(p\)) process and a stationary symmetric binary Markov chain with flip probability \(p\) have exactly the same entropy rate, \(h_2(p)\).

| Source | \(R(0)\) | \(R(1)\) | \(R(0)-R(1)\) |
|---|---:|---:|---:|
| IID Bernoulli | \(h_2(p)\) | \(h_2(p)\) | 0 |
| Symmetric Markov | 1 | \(h_2(p)\) | \(1-h_2(p)\) |

The sources have different marginal and dependence structures. The response distinguishes them despite their equal entropy rates; knowledge of that shared rate is unnecessary to calculate the contrast. This provides a rigorous example of the insufficiency of a scalar rate for characterizing reconstruction responses. The existing same-rate Markov and two parity constructions are a more relevant synthetic demonstration of dependence at different spacings.

### Finite-sample sufficient condition

Suppose, on a specified event, \(\|\widehat{\mathbf R}_P-\mathbf R_P\|_\infty\le\delta_P\). For a contrast \(c^\top\mathbf1=0\),

\[
|c^\top\widehat{\mathbf R}_P-c^\top\mathbf R_P|
\le\delta_P\|c\|_1.
\]

For two sources \(P,Q\), their empirical contrasts preserve the ordering on the joint error-control event if

\[
|c^\top(\mathbf R_P-\mathbf R_Q)|>(\delta_P+\delta_Q)\|c\|_1.
\]

With common error bound \(\delta\), this is \(2\delta\|c\|_1\). A pairwise contrast \(c=e_j-e_i\) has sufficient separation \(4\delta\). This is a conditional sufficient guarantee, not an established NERO error bound or a universally discriminative classifier.

## Relating the exact identity to empirical NERO

The population identity is exact for stationary-time-weighted conditional entropies of past-measurable representations. Actual NERO expands continuations from a synchronization word, filters by recurrence cutoff, groups estimated derivatives, and averages entropy with occurrence-based weights. Context overlap, finite search, merging and sparse plug-in estimation can produce discrepancies from ideal stationary-time counterparts. Therefore \(\widehat h_m(w)\) is an empirical reconstruction perturbation signature motivated by the identity, not an exact measurement of \(B_P(\theta)\).

An idealized extension before merging illustrates the additional weighting component: a weighted average of each context's next-symbol entropy is a mean state-emission entropy under the induced context-weighted state distribution plus the expected KL state-mixture term. Subtracting the stationary entropy rate adds a state-occupancy weighting discrepancy. The exact stationary-time contrast proposition is the clean theorem; implementation-level statements must account for the extra terms.

- Do not claim every empirical estimate upper bounds the true rate, or the observed minimum is necessarily correct.
- Do not assert that fixed anchors guarantee predictive sufficiency.
- Do not identify an individual empirical estimate directly with intrinsic human complexity.
- The full-profile classifier incorporates levels, contrasts and support/zero features; it is not a contrast-only implementation.
- Known-rate controls establish estimator effectiveness on simpler systems: 464/500 estimates within 0.05 bits/symbol at one million symbols with adaptive up-to-10-symbol anchors. They do not establish true rates for complex prose.

## Controlled transformation and rewriting response

For a transformation resulting in a source \(P'\), where such a population description is meaningful,

\[
\mathbf R_{P'}-\mathbf R_P=(h_{P'}-h_P)\mathbf1+(\mathbf B_{P'}-\mathbf B_P).
\]

Unlike a change of reconstruction on the same source, this response can contain a genuine change in entropy rate as well as changes in unresolved predictive information. A meaning-preserving rewrite need not preserve its entropy rate. Centering both profiles eliminates an unknown constant rate shift:

\[
C(\mathbf R_{P'}-\mathbf R_P)=C(\mathbf B_{P'}-\mathbf B_P).
\]

The current frozen two-stage classifier uses original score/routing, raw signed and absolute per-letter response features, changes in Q02 and classifier log-odds. It is **not** purely centered; do not claim its empirical performance proves separation attributable solely to unresolved predictive information. Contrast-only ablation or centered transformation response is a mathematically motivated follow-up experiment, distinct from the frozen analysis. Preserve the existing frozen configuration.

## Narrative of the integrated manuscript

This is an information-theoretic paper about the organization of complex symbolic sources, with human and machine-generated language as the compelling application. The classifier is an operational demonstration, not the sole scientific objective.

1. **Measurement problem:** establish the meaning of entropy rate through typical repertoires and explain the difficulty of estimating the rate of complex symbolic sequences from finite observations.
2. **Reconstruction and perturbation principle:** introduce NERO and controlled reconstruction conditions, the existing lower-envelope result and the new response identity. Known-rate synthetic systems validate the measurement approach.
3. **Static reconstruction signature:** show corpus-level scalar estimates and the systematic variability of the full profiles. On the matched 7,604 documents, scalar Q02 AUC 0.8190, raw profile 0.9993, full profile 0.9996, Binoculars 0.9680. Predictive information is demonstrably present in the reconstructed estimates without knowledge of true population rates.
4. **Transformation:** translation offers paired observations across changed linguistic realizations; report the observed results without claiming that translation preserves per-character rate.
5. **Intervention:** culminate with the controlled rewriting experiment. The full-profile editing response recovers discriminative information on deliberately human-like prose. Original frozen NERO AUC 0.8694, GPTZero 5.0b continuous AUC 0.9219, unified NERO response AUC 0.9600. The frozen primary threshold detects 35/40 AI texts with 1/40 false flags among humans; secondary 33/40 with 0/40. The paired AUC difference versus GPTZero has an interval including zero; the explored comparison cohort is distinct from a truly prospective evaluation of the frozen candidate.

The standalone long-form section is [tex/humanized_long_form](tex/humanized_long_form/README.md): NMI-style PGFPlots, full mathematical methods, 80 individual scores, exact recorded model/API provenance and complete generation protocol. The main manuscript ([tex/main2.tex](tex/main2.tex)) is unchanged at this stage. Avoid references to unrelated earlier runs, discarded short-text evidence and the earlier three-feature candidate as a competing main method. Retain relevant fitting, calibration, validation and provenance details.

## Pitch and working title

**Hook:** When a property is difficult to estimate in a complex system, the way its estimates respond to controlled changes in reconstruction can illuminate that system's underlying statistical organization even if the true property value is inaccessible.

**Pitch:** We develop a reconstruction-based approach to entropy-rate estimation and demonstrate that perturbing reconstruction conditions yields informative signatures of complex sequences. Known-rate synthetic systems validate the approach and establish the distinction between a scalar rate and reconstruction response. For human and machine-generated language, the resulting entropy-rate signatures are highly discriminative, and their response to controlled rewriting provides additional information on deliberately human-like generated prose.

**Preferred working title:** *Entropy-rate perturbation signatures reveal the organization of human and machine-generated language.*

Alternative: *Entropy-rate reconstruction and perturbation signatures of human and machine-generated language.*

## Next steps

Review the proposed framing before changing the live manuscript. If adopted, align abstract, introduction, supplementary theory, Results and Discussion. Insert the standalone long-form experiment as the culminating Results section with necessary Methods and Supplementary tables. Preserve the existing data, actual model provenance, explicit estimator formulas, and frozen candidate. No new model fitting, API calls or deployment changes are requested by this handoff.
