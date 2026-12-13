# Simulated independent derivation review — C6/C7, R2

Snapshot: `336a354846b4e0cb2d5ab7c3c59571e3769113abd308bd7b83428923bc2c3fdc`.
This review covers the circular intact exterior, prescribed affine pressure and
remote stress, explicit parent phase-volume aggregation, and relative-normal
phase-flow boundary. It is an intermediate boundary review, not acceptance of
the entire project or a Wilson–Landis fracture comparison.

## Integrity and method

The raw manifest SHA-256 equals the assigned identifier and `snapshot-id.txt`.
I independently rehashed all 1,134 listed files: zero missing files or hash
mismatches. All 24 historical aliases resolve to files with their declared
hashes. Scientific sources and evidence were read only from this frozen
snapshot; no other review report was read. No snapshot file was edited.
Independent calculations used bytecode-disabled imports from the snapshot.

## Mathematical findings

**D2-1 — Parent phase weights and material normalization are consistent.**
At `sections/reference_equations.tex:500–542`, the intrinsic-to-partial stress
and aggregate Biot expressions follow the pinned parent's
`eq:MC_partial_cauchy_volume_fraction`, `eq:MC_phase_biot_split` and
`eq:MC_solid_biot_rollup_coefficient`. The explicit solid phase weights remain
present; reducing component sums inside the single-component A/B phases does
not remove those weights. The intrinsic conversion divides the active
reference-mixture-normalized G/K data by calibration phase fraction. Bare
sums therefore arise only at calibrated masses, while changed reference
masses retain actual volume weights. I independently recalculated all four
scalar-energy tangent families, including changed masses. Maximum scaled
G/K/B discrepancy is 1.8307370681e-8. No extra homogenization law is introduced.

**D2-2 — The conservative exterior map has the stated restoring sign.**
At `sections/reference_equations.tex:412–491`, the coupled mode pairs have
equal L entries, so LD is symmetric and elimination of the stationary modal
row gives positive energy. The C++ `QuarterCircleExteriorData::stiffness`,
`ADQuarterCircleExterior` field/moment assembly and
`ADQuarterCircleExteriorModes::computeQpResidual` match the displayed mixed
functional, including both reciprocal cross blocks. For G=2,K=5,R=16 and
four nonzero modes, an independent numerical calculation gives exact LD
symmetry and minimum eigenvalue1.8416232797. The geometric mode norm in
Eq.(128) is separate from the material mixture weights.

**D2-3 — The affine lift and prescribed-source work are consistent.**
At `sections/reference_equations.tex:544–624`, symbolic substitution of the
in-plane mean/difference strains into 2G epsilon + lambda tr(epsilon) I - Bp I
recovers both prescribed total normal stresses exactly. The code evaluates
affine displacement at actual reference quadrature positions and remote
nominal traction with the actual normal; only modal moments use the polar
projection weight. The scalar amplitudes represent the decaying perturbation.
Differentiating c=L^-1 b(u-u_infinity) gives precisely the perturbation energy
rate plus c^T D b(u_infinity_dot), minus remote-stress work. Prescribed
functions introduce no unknown-state derivatives. Independent modal CSV
calculations give positive quadratic backward-Euler defects in the primary
and supplementary ramps; perturbation energies remain positive. The complete
combined auditor retains both prescribed-load terms separately from heating.

**D2-4 — C7 preserves the separate relative-normal phase constraints and work.**
At `sections/reference_equations.tex:627–696`, W=JF^-1 q and a=JF^-T N give
W dot N=a dot q. Thus the pressure lift cancels the boundary term from the
cellwise pressure integration identity without requiring the pressure trace
to lie in the DG0 multiplier space. Testing the multiplier row with its
face-constant reaction gives zero reaction work. Intrinsic velocity tests
correctly receive the phase fraction. In `ADPhaseNoNormalFlow.C`, the full
constraint is assembled only on component zero, separate phase multipliers
remain distinct, and F/J/fraction/pressure/relative-flux derivatives remain
AD quantities. The boundary is accurately limited to exact face means and
natural tangential flow, with pointwise normal-flux convergence measured
separately. No added physical dissipation or direct gas-water drag is implied.

## Reproducibility response and evidence limits

The revised payload includes framework resources beside both nested app
cohorts and includes both promised app build/dependency logs. The concrete
`replay_boundary_snapshot.py` stages exact manifest-bound executable/library
bytes, overrides the original absolute mesh path, and supplies the correct
resource layout outside the snapshot. Its process-local loader constructor
clears inherited preload variables before parsed-material JIT starts compiler
children; the failed initial JIT replay and corrected successful replay are
both preserved. The corrected frozen coupled replay's saved fields agree
exactly with the original. Its independent combined energy defect is
6.90498006e-14 and chemical projection defect2.573809e-12. These supplied
results support resolution of the prior supplement defect without changing
the equations or material library.

The supplementary time sequence reduces total nonuniform-mode changes from
4.93%/4.40% to2.97%/2.61%; the shared-time-step20-to80-cell changes are
0.178%/0.856%. These remain fixed-damage sensitivity controls. No temporal
accuracy, radius/mode/source-geometry convergence, growing-crack equivalence,
unconditional discrete entropy theorem, or Wilson–Landis figure agreement is
inferred. Those limitations remain explicit in the candidate.

## Required changes

None within this intermediate derivation scope.

## Optional notes

None requiring a source change. Preserve the stated boundary approximation,
reference-state selection and unresolved hydraulic adoption gates.

ACCEPT
