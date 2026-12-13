# Simulated independent derivation review — C6/C7

Snapshot: `c8af4ad2ff9d07f92bb0c39ee236f31c72ab168a847119970408df2824366c9e`.
Scope: the circular intact linear exterior, prescribed exterior pressure and
remote stress, parent phase-volume aggregation and normalization, and the
impermeable face-mean fluid boundary. This is an intermediate mathematical
and implementation review, not acceptance of the full project or published
hydraulic figures.

## Integrity

I computed SHA-256 of the raw `manifest.json` and verified equality with both
the assigned identifier and `snapshot-id.txt`. All 1,066 listed payload files
were present and rehashed without mismatch. I read scientific sources only
from the immutable snapshot. All 71 available working-source include/src
files also match their copies in the frozen loaded-exterior app cohort.
Historical binding aliases are explicitly recorded separately from current
source versions; the legacy and failed diagnostics remain identifiable.

## Findings

**D1 — Parent phase weights and normalization are consistent.**
`sections/reference_equations.tex:500–542` reproduces the parent intrinsic-to-
partial stress multiplication and aggregate coefficient from
`references/parent-theory/sections/multicomponent_solids.tex`, particularly
`eq:MC_partial_cauchy_volume_fraction`, `eq:MC_phase_biot_split` and
`eq:MC_solid_biot_rollup_coefficient`. The explicit intrinsic phase weights
remain present. Conversion of the active calibration-reference-mixture G/K
data to intrinsic tangents explains their cancellation only at calibrated
masses; it does not justify an unweighted sum of intrinsic properties.
I independently called the frozen scalar-energy tangent evaluator for the
calibrated and changed-mass states. Its G/K/B values agree with the weighted
helper: calibrated (2,5,0.82), changed masses
(2.0833333333,5.2083333333,0.8041666667), with the expected finite-difference
bulk-tangent error of approximately 1.83e-8 relative.

**D2 — Modal exterior elasticity and mixed energy are consistent.**
`sections/reference_equations.tex:393–491`,
`QuarterCircleExteriorData.C::stiffness`, and the field/scalar boundary
objects implement the same symmetric restoring operator. I reran the frozen
symbolic Navier-equilibrium and traction-elimination identities: all four
radial powers satisfy equilibrium and the two decaying powers give the
stated D matrix exactly. Direct exterior strain-energy quadrature for modes
2,4,8,16 and an independent mixed-sign amplitude agrees with the boundary
quadratic within 7.3e-14 relative. L commutes with D because each coupled
nonzero pair has equal modal norm. The positive condensed energy and its
negative exterior-on-interior traction have consistent signs.

**D3 — Affine lift, geometry and prescribed-load power are consistent.**
`sections/reference_equations.tex:544–622`,
`ADQuarterCircleExterior.C::modalResiduals`, and
`QuarterCircleExteriorData.C::farDisplacement/farTraction` consistently use
linear plane-strain total stress, prescribed equivalent pressure and an
actual-Q2-point affine trace. Polar weighting belongs in the modal moment;
remote nominal traction uses the actual reference normal without that
weight. With c=L^-1 b(u-u_infinity), direct differentiation gives the stated
perturbation energy rate plus c^T D b(u_infinity_dot), minus remote-stress
work. The loaded combined auditor separately checks the positive quadratic
backward-Euler exterior defect. The nonzero ramp evidence detects omission
of either imposed-data work term. Prescribed functions introduce no new
solution derivatives; the field/amplitude cross blocks remain reciprocal.

**D4 — Relative-normal constraint and pressure work are consistent.**
`sections/reference_equations.tex:630–695` and
`moose_app/src/bcs/ADPhaseNoNormalFlow.C` use a=J F^-T N and W=J F^-1 q.
The pressure lift cancels the exterior pressure trace from the cellwise
integration identity, including a pressure trace outside the DG0 multiplier
space. Multiplying the constraint by its face-constant reaction gives zero
reaction work. Intrinsic velocity tests correctly acquire the phase fraction;
the AD state derivatives retain F, J, fraction, pressure and relative flux.
Only component zero assembles each complete scalar constraint, avoiding
component duplication. Separate gas/water multipliers and zero exterior
numerical phase flux preserve the separate ledgers. The claim is correctly
restricted to face means with natural tangential flow; pointwise closure
and general coupled stability are not inferred from the algebraic test.

## Required changes

None for this scoped scientific snapshot.

## Optional notes and limits

No optional edit is required for this verdict. Retain the existing restrictions:
intact stress-free isotropic reference exterior, prescribed spatially uniform
exterior data, fixed damage in the short coupled verification, unresolved
radius/mode/time/source-geometry controls, and no source-figure adoption.
The 4.93%/4.40% last-step changes in total nonuniform displacement moments
remain temporal sensitivity, despite excellent conservation and weak-work
residuals. These tests do not establish a general discrete EOS entropy
theorem or growing-crack Wilson–Landis equivalence.

ACCEPT
