# KGD seed deformation, quadrature and phase admissibility

The source-spacing legacy trajectory
`kgd-viscosity-corner-R40-h0p2-mpi4-t0p1` stopped at injected volume
0.05684375. Its accepted-prefix mass ledger passed. Independent reconstruction
of the finite mineral equation now distinguishes that balance check from
pointwise phase admissibility.

At the last accepted state, the minimum water fraction on volume Gauss points
is 0.0099138. The minimum on face Gauss points is 7.09398e-7. A separately
sampled corner of the first seed element has water fraction -0.000572219.
The corner is not an assembly quadrature point. The reconstructed volume
inventories agree with the compiled cell means to 1.39e-16, and principal
Lambert W mineral roots agree with the independent scalar Brent roots to
6.66e-16. These checks use the actual Q2 deformation and CG/P0 pressure.

For fully damaged material, the active mineral equation has bar J=1. In the
single-solid, single-water reduction its exact volume identity is

\[
 J\phi_w=J-\phi_{s0}.
\]

Thus the reported negative fraction follows directly from the corner value
J=0.9894338274 with phi_s0=0.99. It is not repaired by conserving a cell mean.
The face margin decreases towards zero in the final accepted steps; this
failure cannot be characterized solely as a trial overshoot far from an
otherwise comfortably admissible solution.

The same seed element is fully damaged throughout. Its interpolated Q2
deformation contains a thin compressive layer near the upper face. Three
Gauss points per direction give a mean retained compressive elastic energy
4.07141e-9. Twelve points give 5.11829e-7, about 126 times larger, while all
of those twelve-point samples retain positive porosity. Twenty-four points
give 5.12066e-7 and detect the small inadmissible region near the corner.
The scalar finite-energy reference supplies these values without solving a
new mechanical problem. The integral over the old, partly inadmissible field
diagnoses under-resolution; it does not validate that field.

The completed coarse printed-stress trajectory at h=0.5 and volume 0.1 has
positive sampled corner porosity, but its first seed element also shows a
large retained-compression quadrature discrepancy: 4.22600e-9 with three
points versus 1.59056e-7 with twenty-four. Integration accuracy therefore
requires a control even where the sampled phase fractions remain positive.

The new matched controls use the same frozen application library, finite
constitutive law, Q2 displacement, centered conservative EG pressure, source,
printed flow trace, solver and mesh. One uses three points and one uses six
points per direction. Both start from zero; the old inadmissible field is
not transferred to a higher-order rule. Independent mass and pressure-work
audits use the recorded rule. Native restarts retain that rule, and sampled
corner positivity is checked before advancing a stage. No fraction floor,
residual stiffness, constitutive correction or tolerance relaxation is used.
Six-point integration is an experimental control; agreement with a higher
rule and subsequent mesh/time studies remain necessary before claiming
quadrature convergence or source-figure agreement.

The fresh printed-stress three-point preflight completed volume 0.001 and
passed its full mass/work audit (global mass defect 5.17e-14). Its sampled
history nevertheless contains corner porosity -0.000170806 at volume
0.00025. The admissibility gate stopped continuation. The final state alone
has positive sampled corner porosity, which would conceal that earlier
violation. The six-point run failed at volume 0.0002236328125, before the
requested 0.001, and has minimum corner porosity -0.000886925 across all
accepted times. Its continuation was stopped, and the original accepted-prefix
mass/work audit subsequently passed. The three-point
minimum across all accepted times is -0.001152626. Raising Gauss order has
therefore not repaired admissibility. Both runs prescribe the same
nominal time step; adaptive cutbacks can give different accepted time grids.
Any attribution of trajectory changes to quadrature must account for those
grids, not just the nominal step. The independent saved-field integration
test above does not depend on that temporal comparison.

A fresh ELEVENTH-order Gauss--Lobatto control uses seven points per direction
and includes element corners in constitutive evaluation. It uses the same
theory and EG/Q2 spaces, with no transfer from either failed control.
Independent polynomial moments, positive weights and compiled 1D/2D
degree-12 function integrals verify the rule in
`provenance/revision-20261203/lobatto-integration-verification.json`.
The basic-line-search run stopped at volume 0.000189453125 after trial
pore-volume violations exhausted the time-step cutbacks. Its saved accepted
states have positive sampled porosity, with minimum 8.66645e-6, and their
reconstructed cell masses agree with the compiled values to 6.08e-17.
The accepted-prefix mass/work audit passes, with global mass defect
2.56e-14 and maximum cell mass-rate defect 1.05e-9. A fresh control changes only
the line search to backtracking; it transfers no failed state. It also stopped
at volume 0.000189453125, with positive sampled accepted porosity (minimum
8.66645e-6). Its accepted-prefix mass/work audit is running. The attempted
line-search change has therefore not repaired continuation. Framework material
exceptions latch a failed nonlinear solve; see
`references/notes/newton-domain-recovery.md`. This identifies a limitation of
the present trial recovery, not a proof that no admissible equilibrium exists.
Continuation still requires the mass/work audit and admissibility at every
saved accepted time. Integration convergence remains open.

The completed low-storage toughness backtracking trajectory reached volume
0.01, but has minimum sampled corner porosity -0.000514814 there. Its
continuation observer was stopped while retaining the full mass/work auditor.
That audit subsequently passed (global mass defect 7.58e-13, maximum cell
mass-rate defect 6.22e-10); it does not validate the negative corner porosity.
The other live low-storage and large-domain observers now wait for an
all-accepted-time admissibility gate before advancing. Their simulations
continue to finish their evidence; conservation alone cannot pass this gate.

An independent geometric diagnostic compares the actual Q2 seed map with the
Q1 vertex reconstruction used only in the benchmark apparent-viscosity
estimator. It checks the integrated determinant against a separate boundary
area integral and verifies affine, bowed-edge and interior-bubble analytic
controls. At the failed h=0.2 legacy endpoint, the Q2 mean J is 1.03601590,
the Q1 polygon mean is 1.03565028, and the benchmark weighted estimate is
1.03584692. The mean areas differ by only 0.0353%, yet the actual upper
symmetry-edge Q2 corner has J=0.98943383 while its Q1 reconstruction gives
1.03513347. Close agreement of mean areas therefore does not establish
local admissibility. This geometric difference alone neither measures a
flux error nor explains the inlet-pressure discrepancy. The four
`*-geometry.json` receipts preserve the sampled histories and controls.

Evidence is in the `*-admissibility.json` and `*-seed-quadrature.json`
receipts. `provenance/revision-20261203/kgd-quadrature-default-preservation.json`
records four unchanged default input families. Historical plotted results
and failed trajectories remain separately identified.
