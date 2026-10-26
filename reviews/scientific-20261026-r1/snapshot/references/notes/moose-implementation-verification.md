# Compiled implementation verification

Date: 2026-10-26. Scope: the full-dynamic one-dimensional plane-strain C=0
constitutive specialization, with four positive active phases and either
shared-field fracture Model I or Model II. This is computational verification
with illustrative nondimensional parameters, not physical validation or an
independent acceptance review.

## What is compiled

`FourPhaseEnergy1D` provides E0, P, mass potentials, fraction-equilibrium
residuals, damage force and current-metric microstress as AD properties.
`FourPhaseRow1D` assembles all 18 coupled rows listed in the equation map.
The fluid accelerations and relative-flow conversion terms are retained. The
aggregate acceleration row includes sum J c_i v_i, so it agrees with the
conservative total-momentum form. Reaction kinetics includes the fluid kinetic
phase offsets; the skeleton transfer law is tau_t=|v_S|²/2.

Every scalar modulus and intrinsic reference density is positive and checked.
A nonpositive J, phase mass or fraction raises an exception instead of silently
clipping the state. Damage irreversibility is implemented by the physical
input's VI bounds, not by a history-field substitution. The kernel's equality
form supplies the active-set driving force. Arbitrary new inputs must retain
those bounds when claiming irreversible damage.

## Observed checks

The canonical machine-readable results are `validation/moose/compiled-evidence.json`
and `material-bounds-evidence.json`. Raw logs/CSVs, source and executable hashes,
framework details and commands are packaged under `validation/moose/evidence`.

1. **Independent material values.** At F=diag(1.35,1,1), nonzero reference
   damage gradient and two damage states at quadrature points, the compiled
   E0, P11, E0,d, E0,q, four mass potentials and four fraction residuals agree
   with the independently implemented NumPy analytic derivatives. Largest
   absolute defects were 4.75e-15 (I) and 4.11e-15 (II). These include the
   composition-dependent toughness, length and degradation derivatives.
2. **Full residual Jacobian.** PETSc finite differences test the complete
   assembled 18-field nonlinear Jacobian at nonuniform finite-strain states
   with nonzero velocities, relative velocities, reaction and damage gradient.
   Relative Frobenius defects are at most 1.28e-8 across both models and
   Newton iterates. This checks derivatives of the assembled residual; it does
   not establish the continuum model by itself.
3. **Homogeneous coupled trajectory.** Both models reproduce the independent
   backward-Euler reference at 20, 40 and 80 steps to maximum extent/damage
   discrepancy 4.30e-15. Total mass discrepancy is below 4.36e-14. Against
   high-accuracy DOP853, observed time orders are 1.107 and 1.059 (I), and
   1.122 and 1.067 (II). The finite stretch is 1.35; reaction, evolving
   composition, damage, capillarity and all four compressible EOS remain
   active. All actual phase velocities vanish in this exact homogeneous
   reduction; inertia was not removed from the implementation.
4. **Nonuniform dynamic manufactured solution.** Exact spatially varying
   fields are substituted into independently differentiated symbolic continuum
   equations, including E0,F and E0,q, to generate forcing. On 4, 8 and 16
   first-order elements at fixed dt=0.001, t_end=0.01, displacement orders are
   2.000 for both models and damage orders are 1.994–1.999. Gas/water
   pressures approach second order (about 1.81 then 1.93); solid-mass orders
   are about 1.79 then 1.93. Gas/water mass errors decrease to about 4e-8 and
   5e-8 but show orders about 0.64 and 0.73 on the last refinement, consistent
   with a fixed-time-step error floor. No universal second-order claim is
   made. Every reported observable and order is retained in the JSON result.
5. **Active no-healing test.** Starting at d=0.3 with zero skeletal strain,
   fracture energy makes the unconstrained equality favor healing. The VI
   lower old-damage bound keeps d=0.3 through unloading for both models.
   The upper bound d<=1 is configured but its active state is not separately
   exercised by this test.

The manufactured solution tests the coupled forced continuum operators,
including nonzero dynamic transport and kinetic conversion offsets. Its
source generator differentiates one symbolic stored-energy expression; it does
not call the production C++ material or kernel. The independent homogeneous
reference and separate NumPy material comparison supply distinct checks.
The MMS has exact Dirichlet boundary values and prescribed forcing, so it does
not verify open-boundary work, unconstrained free traction or a physical
crack-growth experiment.

## Reproduction and limitations

Use `moose_app/build.sh` and the commands in `moose_app/README.md`. Raw runtime
output belongs under `.agent-runtime`; the evidence pack copies only the
successful canonical runs and records their checksums. The installed framework
revision matches the pinned workflow, but its pre-existing premake-check
modification is disclosed in the evidence. A fresh framework build and arbitrary
platform portability have not been tested.

There is no generalized three-dimensional solver, phase-appearance algorithm,
EG/DG shock stabilization, calibrated fracture problem or reservoir-boundary
implementation in this delivery. The full manuscript theory is broader than
this explicitly verified application branch. Legacy MMS, legacy fracture
examples and their archived outputs contribute no passed check here.
