# Pressure normalization in the fixed-opening orientation sweep

The original full-range controller stopped after64 audited cases. Its next
case, `orientation-fullrange-v1-k21-p2q1`, has opening41.94304 and a26.565°
channel. The simulation exits successfully, but independent cell balance
reaches1.2034e-10 against the required3e-11. Relative work defect is8.81e-15.
The failed case, controller, inputs, outputs and actual library mapping are
preserved. The remaining cases are not completed by that controller.

A fresh same-load attempt uses the same frozen generator, material, geometry
and library, with stricter nonlinear stopping and MUMPS iterative refinement.
Its residual stagnates near8e-11 and the solve exits with a line-search failure.
Neither result is accepted by changing the independent ledger thresholds.

For this particular fixture, a smaller pressure gradient can measure the
same conductance without changing the exact flow operator. Geometry and
damage are prescribed, skeleton velocity is zero, water density is constant,
relative permeability is one, and the selected comparison closure uses the
relative-volume-flux gradient. Its shear gradient is therefore
\(\nabla_x\mathbf q\). The drag and apparent-viscosity coefficients depend on
the prescribed damage/deformation. The reference flux is \(JF^{-1}\mathbf q\).
The centered EG penalty mobility depends on those coefficients and geometry,
with constant density. The reconstructed phase fraction can depend on pressure,
but it cancels from this stationary legacy relative-flux operator.

Collect flux, continuous/enriched pressure and the pressure gauge in
\(\mathbf z\). At fixed geometry their equations have the form

\[
\mathsf A(F,d)\mathbf z=\gamma\mathbf b,\qquad\mathbf z(\gamma)=\gamma\mathbf z(1).
\]

Here the reservoir pressure is \(p=-\gamma x\), with positive gradient
magnitude \(\gamma\). Consequently the reported conductance is
\(Q(\gamma)/\gamma\). Drag heating, viscous heating, pressure-penalty work
and reservoir power scale as \(\gamma^2\). Work balance retains its same
relative tolerance. Every actual normalized-load run must also meet the
unchanged absolute cell-mass tolerance3e-11 and opening-volume gate1e-11.
Multiplying an audited normalized field by \(1/\gamma\) does not certify its
dimensional absolute mass residual to3e-11 at unit loading; that original
failed audit remains a failure.

This argument applies to the prescribed-geometry, stationary,
incompressible-water legacy-flow comparison. It does not apply to the
general intrinsic Newtonian closure, coupled deformation, compressible
fluids, saturation-dependent coefficients or evolving damage. Normalization
measures the same flow conductance here; it is not a verification of an
unchanged thermomechanical state at two pressures.

The generator and both independent auditors now accept the recorded
`nominal_pressure_gradient`. Default unit-gradient decks and metadata are
unchanged apart from the generated file path. Three large-opening
unit-gradient auditor replays match their archived results exactly. All
old frozen cohorts remain unchanged.

The first normalized failed-case replay uses \(\gamma=10^{-6}\). Its mean
flux is0.0018807824077043, giving conductance1880.7824077043, within7.64e-11
relative difference from the original unit-gradient flow. The batched
cell-mass defect is1.21e-16 and relative work defect7.65e-11. A scalar
independent replay, an overlap with a previously accepted unit-gradient case
and a largest-aperture guard are required before continuing the sweep.
New evidence remains distinct from the64 original accepted cases and the
failed unit-load result. Source geometry/domain matching is still unresolved.

The scalar replay passes the same gates, and the largest-aperture guard
(opening671.08864) passes with cell defect5.23e-13. An accepted-case overlap
also passes mass/work and preserves flux/heating under rescaling. The stronger
full-field homogeneity check fails for the continuous/enriched pressure
components, despite flux agreement near roundoff. A matched minimum-two-Newton
control does not resolve that pressure discrepancy. The full-field1e-8 gate
is unchanged and those decimal-load trials remain failed. Conductance-only
observations do not certify the failed pressure gate. Pressure conditioning
and pressure accuracy in nearly impermeable cells remain separate concerns.

A power-of-two scale avoids decimal rounding in the homogeneous arithmetic.
With \(\gamma=2^{-20}\) and matched minimum iterations, flux, both pressure
components and heating recover the unit solution to roundoff under the same
1e-8 gate. The production candidate also scales the absolute nonlinear
tolerance by \(\gamma\), retaining the same dimensionless stopping conditions.
It therefore does not need an artificial minimum iteration count. The
failed-aperture replay then matches the original unit-load fields to roundoff,
passes the unchanged physical audits and retains the failed original audit.
The largest-aperture guard has cell defect4.97e-13 and relative work defect
2.23e-13. These are actual normalized-load residuals, not back-converted
unit-load residuals.

The first r4 failed-aperture replay lacked a captured actual library map;
it is used only as field-reference evidence. A new frozen controller repeats
that case with continuous mapping capture and requires its map, full-field,
cell/work and opening gates before advancing. That monitored replay passed,
and the controller is now finishing the remaining range. Its plan is
`orientation-binary-tail-v1-staging.json`; state is
`.agent-runtime/orientation-binary-tail-v1-study-state.json`. All64 original
accepted cases, decimal trials and failed unit-load results remain unchanged.
Full-field scaling agreement is not a pressure-accuracy theorem or proof of
source geometry matching.
