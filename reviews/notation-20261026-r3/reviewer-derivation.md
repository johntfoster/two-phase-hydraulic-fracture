# Independent derivation review — round 3

Date: 2026-10-26. Simulated AI peer review.

## Snapshot and integrity

Reviewed immutable `reviews/notation-20261026-r3/snapshot`, identifier
`0cc935d6554ee12f3a68cf6c191908cff5afafa844e2b10ad7d7efd517eb12d9`.
The manifest's SHA-256 equals that identifier. Independently rehashed
**127/127 payloads**: no missing files or mismatches. The 18 parent-provenance
records match both candidate and repository parent copies, **36/36 checks**.
All **81** scientific/code/figure payloads under `moose_app/`, `validation/`,
and `figures/`, excluding equation-map documentation, remain byte-identical to
the originally accepted final snapshot. No PDE rerun is claimed.

## Targeted change assessment

The r2-to-r3 governing-section diff contains only normalization clarification,
replacement of the skeletal coefficient by an explicit reference derivative,
and equivalent display rearrangement. The verification section and equation-map
documentation give the corresponding parameter interpretation. The code and
data are unchanged.

The volumetric coefficient is now
`bar rho_s0 * (partial^2 psi_s / partial(log J)^2)|_0`,
with the isochoric deformation held fixed. This avoids conflating the
coefficient in a mass-specific energy with the parent's coefficient in a
transformed energy/stress representation. The distinction is important because
phase weighting and density normalization intervene between them.

The new representation is self-consistent. Put
`F = exp(epsilon/3) I`, varying `epsilon=log J` at fixed isochoric deformation
and other independent constitutive arguments. At the stated reference state:

- the isochoric elastic invariant is identically three;
- the density-energy contribution is fixed;
- fracture storage vanishes at zero damage and gradient;
- `g_s(0)=1`, now stated explicitly;
- only the quadratic volumetric term contributes to the second derivative.

Consequently the reference specific-energy second derivative, multiplied by
`bar rho_s0`, is exactly the coefficient appearing in that quadratic term.
The prescribed values `(2.6,1.8)` reproduce the previous constitutive energy
and stress without a density or phase-fraction multiplier being added or lost.
This derivative is an off-constraint constitutive partial, not a fixed-mass
loading path; that agrees with the manuscript's independent state convention.

The shear coefficient is unchanged. Taking
`F=I+epsilon e_1 tensor e_2` at the same reference state gives `J=1` and
`tr(F F^T)-3=epsilon^2`. Thus
`bar rho_s0 * (partial^2 psi_s/partial F_12^2)|_0`
equals the original shear coefficient, retaining `(1.4,0.9)`.
Both evaluated reference derivatives are material constants when differentiating
the current constitutive energy, not current-state functions.

The parent intrinsic grain/fluid moduli evaluated at reference density remain
distinct from the current tangents. Their EOS coefficients and numerical values
are unchanged. The explicit normalization is already satisfied by the displayed
degradation functions in both models; it does not change the verification law.

## Governing-theory consistency

The reviewed r2 cross-phase composition derivatives, primitive multiplier and
pressure restrictions, neutral mass potentials, transfer-work recovery,
conservative energy/entropy accounting, and strong/weak forms are unchanged in
r3. The explicit composition derivatives still implement the ratio chain rule;
homogeneity cancels common dilution but not conversion power. The capillary
domain correction and phase-following intrinsic fluid-density correction remain
explicit. The stress expression replaces the same coefficient as the energy,
so its derivative correspondence is preserved.

No mathematical or parent-notation defect requiring correction was found.
The current candidate resolves the modulus-normalization ambiguity without
introducing a new modulus symbol or changing the verified numerical model.

ACCEPT
