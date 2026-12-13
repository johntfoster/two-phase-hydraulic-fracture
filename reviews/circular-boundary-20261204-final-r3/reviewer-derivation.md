# Fresh final simulated derivation review — C6/C7

Snapshot: `1297c49ef07e3d1e05add4b305f2d8e92829e3517058662cb5dd5656dbd4652a`.
This is the fresh post-editorial review required by local AGENTS.md. Its scope
is the circular mechanical exterior, prescribed exterior loading, parent phase
weights and normal-fluid boundary. It does not accept whole-project completion,
later fixed/prepared-crack calculations, or Wilson–Landis propagation figures.

## Integrity and independence

The raw manifest SHA-256 equals the assigned identifier and snapshot-id.txt.
I rehashed all 1,146 payload files without missing files or mismatches. The
scientific-identity annex verifies 1,133 unchanged prior payload files, excluding
only the revised review-scope document. All 24 historical producer aliases match
their expected hashes. I independently checked the editorial invariants: all 87
scientific source hashes, structural-token counts, digit-literal multiset, PDF
hash, three page images and three build logs agree. Scientific reads and
calculations used only the frozen candidate. No other current reviewer report
was consulted, and no prior acceptance vote is used for this verdict.

## Findings

**FD1 — Parent aggregation and reference normalization are consistent.**
`sections/reference_equations.tex:500–542` retains the phase fractions in
intrinsic-to-partial effective stress and in the aggregate Biot complement.
These agree with `eq:MC_partial_cauchy_volume_fraction`, `eq:MC_phase_biot_split`
and `eq:MC_solid_biot_rollup_coefficient` in the pinned parent. At the selected
stress-free calibration state, intrinsic shear and drained bulk tangents are
G/phi_s0 and K/phi_s0. Their cancellation against calibrated fractions therefore
does not authorize an unweighted intrinsic mixture rule. Changed reference
masses use actual fractions. I repeated the frozen scalar-energy tangent checks
for three compositions and the changed-mass state. Maximum scaled disagreement
is 1.8307371e-8. The changed-mass result is G=2.08333333, K=5.20833343 and
B=0.804166667, consistent with the weighted converter within its finite-difference
error. Eq.128 is the geometric modal norm, separate from these material weights.

**FD2 — Exterior restoring operator and conservative saddle functional agree.**
`sections/reference_equations.tex:410–491`,
`QuarterCircleExteriorData.C::stiffness/norm/basis`,
`ADQuarterCircleExterior.C::coefficient/modalResiduals`, and
`ADQuarterCircleExteriorModes.C::computeQpResidual` give the same symmetric
operator. I repeated symbolic Navier equilibrium for all four radial powers and
the decaying traction elimination: both identities hold exactly. Independent
exterior volume-energy quadrature for modes2,4,8,16 and mixed amplitude agrees
with the boundary quadratic within 6.62e-14 relative. The modal norms commute
with D within each paired block. Eliminating amplitudes gives positive exterior
energy, while the exterior-on-interior traction has the negative restoring sign.
The field/scalar cross blocks are reciprocal and the negative scalar self block
is assembled once. Polar projection weight belongs only in modal integration.

**FD3 — Affine loading and source-work signs are correct.**
`sections/reference_equations.tex:544–624` and the boundary implementation use
an actual-reference-point affine trace and actual reference normal for total
nominal traction. The prescribed functions are evaluated at the reference center
through each boundary object's function interface. Direct substitution of an
independent nonzero pressure/diagonal-stress case recovers prescribed stress
within 5.43e-20 absolute. With c=L^-1 b(u-u_infinity), differentiating the positive
perturbation energy gives field power equal to perturbation-energy rate plus
c^T D b(u_infinity_dot), minus remote-stress work. Both imposed-data terms are
necessary. I independently recomputed the positive backward-Euler modal
quadratic for coarse, half-step, quarter-step and finer-mesh ramps; the maximum
absolute difference from the recorded exterior remainder is 3.31e-17. Their
combined work defects remain below 9.49e-14. Prescribed data introduce no missing
solution derivative. Coupling exterior pressure to an unknown field would need
a different AD construction, which is explicitly outside this implementation.

**FD4 — The C7 pressure lift and face-mean reaction have the stated work.**
`sections/reference_equations.tex:630–696` and
`ADPhaseNoNormalFlow.C::computeQpResidual/constraintResiduals` use
W=J F^-1 q and a=J F^-T N. The stored negative reference volume flux is negated
in the multiplier row, giving the stated positive constraint. Intrinsic-velocity
tests correctly include the phase fraction. Positive pressure-lift work cancels
the exterior term from integrating -p Div W by parts, even when the pressure
trace lies outside the constant multiplier space. The constant reaction tested
against its own constraint does zero summed face work. The complete constraint
is assembled on component zero only; state derivatives of pressure, fraction,
J, inverse deformation and relative flux remain AD quantities. Separate phase
multipliers and zero exterior numerical phase flux preserve the stated numerical
ledgers. This proves the displayed discrete work identities, not pointwise
impermeability or general coupled stability; those limits are stated explicitly.

## Required changes

None within this scoped final scientific snapshot.

## Optional notes and limits

No optional edit is needed for acceptance. Retain the declared restrictions:
selected intact linear exterior tangent, prescribed spatially uniform exterior
data, DG0 face means, unresolved radius/mode/time/source-loading accuracy, and
fixed damage in the short coupled ramps. Excellent ledger residuals do not prove
a general EOS entropy theorem, temporal accuracy or growing-crack agreement.
The three unchanged-source editorial checks preserve the reviewed mathematics;
this fresh review independently satisfies the stricter local final-review rule.

ACCEPT
