# Implementation readiness and adaptation

Date: 2026-10-26. The shared `setup-moose-conda` and
`moose-residual-traceability-planner` skills were applied. This report separates
build-environment diagnostics, legacy compatibility and the implemented branch.
It supplies no scientific acceptance vote.

## Environment

The initial shared `status` found the existing `moose` Conda environment but
reported the repository-default `.agent-runtime/moose` checkout absent. No
installation, environment replacement or framework-source edit was performed.
A scratch link under `.agent-runtime/implementation-readiness/moose` points to
the installed framework. The shared `verify` then passed:

- Conda environment: `/home/jfoster/miniconda3/envs/moose`.
- Framework: `/home/jfoster/.local/moose`, commit
  `abafb58b67a6037c6723ffeb19647c84484466da`, equal to the shared workflow pin.
- `moose-dev` 2026.02.20; `moose-libmesh` 2026.02.18_f8a1758;
  `moose-tools` 2026.02.16; libMesh 1.9.0-pre; pandas 3.0.1.
- The framework is not a clean checkout. Its pre-existing `framework/moose.mk`
  change replaces the premake check with an echo. This change is recorded in
  the evidence supplement and was neither introduced nor removed here.
- GNU compiler 14.3.0 is reached through the Conda MPI compiler wrapper.
  Prebuilt framework, pcre, HIT and module-loader libraries are reused.

A plain inherited application `make` would relink the shared framework library.
`moose_app/build.sh` instead marks those existing external library/configuration
products old, verifies the environment, and builds only the application. It
requires a prebuilt framework; it does not provision or certify a fresh framework
build. The exact command used for the adapted application was:

```bash
MOOSE_FRAMEWORK_PATH=.agent-runtime/implementation-readiness/moose \
  moose_app/build.sh
```

For another installation, place its prebuilt checkout at `.agent-runtime/moose`
(or supply a repository-relative override), then run `moose_app/build.sh`.
The framework must satisfy the shared verification and have the recorded
compatible library set. The script uses conservative two-job compilation.

## Legacy source inspection

The imported `legacy/talha/phasefield_moose_code` tree remains unchanged.
Its source-only scratch copy reached C++ compilation but failed on qualified
`std::pow`, `std::log` and `std::sqrt` calls with ADReal in the RDC/fracture
objects. The existing forced-include shim covers `abs`, not these overloads.
The old application has not been certified as buildable on this toolchain.
The new source uses unqualified AD math and compiled successfully.

| Legacy group | Reuse decision | Reason |
|---|---|---|
| Application registration, main and standard Makefile | Adapted scaffold with notices retained | Generic MOOSE plumbing; not scientific equations. |
| DeformationGradientMaterial / FDotMaterial | Structural reference only | Existing implementation stores a 2x2 tensor inside RankTwoTensor and adds plane-strain terms downstream. New material declares the precise one-dimensional plane-strain restriction. |
| PhaseDensitiesMaterial | Replaced | Fixes both solid intrinsic densities to constants; incompatible with four compressible phases. |
| SolidMassBalance / ReactantMassBalance | Replaced by reference-mass rows | Inherited porosity form omits the new intrinsic-density rates. |
| TauEvolutionPartSat / RDCTauEvolution | Replaced | Inherited energy/pressure normalization differs from the pinned parent tau law. |
| PhaseFieldSkeletonMaterial / RDCSkeletonMaterial | Replaced | New current-density, current-gradient and composition derivatives must come from the complete selected energy. |
| PhaseFieldMicroForce / RDCPhaseFieldMicroForce | Replaced | Uses intactness vphi and legacy constant reference-gradient coefficients. New d is damage and E0,q carries current-metric/fraction/toughness factors. |
| RDCFluxMaterial, EG/DG transport, entropy viscosity | Preserved only | Algebraic mobility and stabilization need new derivation-specific validation. Full phase velocities are retained in the first app. |
| ConstantBounds / VariableOldValueBounds and PETSc VI recipe | Reused framework pattern | Enforces d_old<=d<=1, verified by an active unloading/no-healing case. |
| Archived inputs, MMS and fracture benchmarks | Historical evidence | They verify different operators and do not verify the new branch. |

## Implemented scope and remaining paths

The active `moose_app` implements a coupled one-dimensional plane-strain
specialization with four compressible active phases, separate gas/water momenta,
reaction, common damage, capillary fraction equilibrium and both fracture models.
It uses the C=0 constitutive witness and identity stress-free/plastic maps. The
full field list, AD property dependencies, reference measure and equation labels
are in `moose_app/EQUATION_MAP.md`. No production equation was adapted before
that derivation was available.

Meaningful implementation checks now comprise independent compiled-material
comparison, all-row AD/finite-difference Jacobian checks, homogeneous
reaction–damage reference/time convergence, nonuniform full-dynamic manufactured
solutions and active no-healing bounds. Results are in
`moose-implementation-verification.md` and `validation/moose`.

Unsupported paths remain explicit: arbitrary three-dimensional/axisymmetric
geometry, independent damage fields, phase disappearance, map-dependent
composition, nonzero C coupling, arbitrary calibrated EOS, shock stabilization,
free-boundary reservoir work and mesh-independent crack-growth applications.
The current input sets supply neither a physical calibration nor those
validations. This scoped adaptation establishes an actual compiled solver and
its exercised equations; it does not relabel legacy results or claim all
manuscript generalizations have been implemented.
