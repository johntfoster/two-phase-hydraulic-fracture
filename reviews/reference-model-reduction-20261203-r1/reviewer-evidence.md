# Independent simulated scientific review — verification and source fidelity

Snapshot: `1f39e6e455324cadc5657fa2117d109b52551be0d6669cea0bfa07d4c47a58dd`.
Scope: the reference-model damage extension and its constitutive Wilson–Landis small-strain limit, not the unchanged propagation benchmarks or a MOOSE implementation of the new energy.

## Integrity and reproduction

The SHA-256 digest of `manifest.json` equals both the declared digest above and `snapshot-id.txt`. All 44 payloads were rehashed; no missing file or mismatch was found. Sources were read from the immutable snapshot. The two new verification scripts were copied to `.agent-runtime/evidence-review-r1/` and executed there; no snapshot source or generated record was modified.

`proof.py` passed all ten symbolic checks. `check.py` passed intact reference-energy correspondence, the drained compression split, logarithmic mineral stationarity, limiting energy/stress/fluid-content/damage/microstress comparisons, frame indifference and the scalar-distension check.

The maxima reproduced the manuscript table, before rounding:

| Quantity | eta=0.01 | eta=0.001 | eta=0.0001 |
| --- | ---: | ---: | ---: |
| Energy | 0.05164940156 | 0.005193163637 | 0.0005196004641 |
| Stress | 0.1464796210 | 0.01452299621 | 0.001450588331 |
| Fluid content | 0.005896224045 | 0.0005891566942 | 0.00005891101971 |
| Damage | 0.09685035710 | 0.009740048833 | 0.0009745544671 |
| Microstress | 0.00002816148890 | 0.000002788730429 | 0.0000002790226287 |

These errors decrease approximately linearly with eta and agree with `sections/reference_equations.tex:322–326` and the frozen numerical receipt. The numeric script uses mineral root finding before finite differences, rather than inserting the target Wilson–Landis potential into those derivatives.

## Source and equation correspondence

The pinned `reference-source/finite_deformation_biot.tex` pressure relation, pressure transforms, volumetric energy and complete neo-Hookean/logarithmic energy agree with the revised `sections/coupled_theory.tex:634–669`. The material symbols and their reference-mixture normalization are preserved there: G, K, K_s, phi_s0, bar J, W_s, W', W'', B. Suppression of the elastic superscript is explicitly justified by absence of plasticity.

The extension's storage penalty in `sections/coupled_theory.tex:741–748` expands at zero damage into precisely the source's matched logarithmic volumetric energy when the drained K*(ln J)^2/2 contribution is included. Its partial derivative in bar J produces the displayed logarithmic mineral equation. The source Biot expression is recovered at zero damage. The parameter conversion `(phi_s0-K/K_s)/K_s = (B_0-varphi_0)*(1-B_0)/K` correctly reproduces Wilson–Landis Eq. (2.53), and the leading content and coupling match their Eqs. (2.57)–(2.58), inspected in the preserved source extraction.

The finite split differs intentionally from the reference's undegraded shear response only when damage is present, sums to the exact reference drained energy, and has the standard signed spectral energies as its leading quadratic terms. The numerical constituent evaluates the same split using the eigenvalues of log U; its expm1-based evaluation of the isochoric energy is algebraically equivalent to the source's neo-Hookean term while avoiding cancellation.

The fracture metric and current-solid-volume weighting are included in the finite numeric potential. The eta-squared toughness scaling and restriction to a constitutive small-opening limit are stated in both manuscript and README. The fully damaged intrinsic-volume constraint and finite-compressibility limitation are disclosed. The work does not claim spatial propagation verification or matching of the distinct active intrinsic Newtonian flow closure. New numerical evidence uses `reference-model-reduction/`, and the older `finite-constituent-reduction/` evidence is explicitly distinguished.

## Required changes

None identified within this review scope.

## Optional observations

V-O1 — `validation/moose/wilson_landis/reference_model_reduction/check.py:144–153`: the finite compression fixture is hydrostatic. An additional nonhydrostatic deformation with all principal stretches below one would strengthen the numerical illustration of the already-valid general spectral partition argument. This is not necessary to establish the stated limiting correspondence.

V-O2 — `validation/moose/wilson_landis/reference_model_reduction/proof.py:39–44`: the symbolic split-limit check is an algebraic partition identity after assigning the leading spectral coefficients, rather than a matrix-log Taylor calculation. The manuscript's explicit small-strain expansion and the independently evaluated finite-deformation numerical tests supply that additional reasoning; the receipt should continue to be described as checking identities rather than as a standalone complete proof of matrix differentiation.

ACCEPT
