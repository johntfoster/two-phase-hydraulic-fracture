# Circular exterior boundary verification

The active manuscript's `sec:active-circular-exterior` specifies a homogeneous
quarter-circle exterior around the finite-deformation interior. The exterior
uses a prescribed intact drained tangent, fixed reference geometry and zero
remote pressure/load. Its modal amplitudes are global displacement unknowns.
It adds boundary work; the interior material and phase equations are unchanged.

Use one `QuarterCircleExteriorData`, one scalar variable with order
`1+2*modes`, one `ADQuarterCircleExteriorModes` scalar kernel, and two
`ADQuarterCircleExterior` objects, one for each Cartesian quadratic displacement
component. Both boundary objects and the scalar kernel must refer to the same
data object and amplitude variable. The self stiffness is assembled once by
the scalar kernel; each boundary object contributes its own field row and
reciprocal modal moments. No dense nonlocal matrix or transported modal state
is required. The data object supplies a common G, K, radius, center, basis and
norms. Reference polar projection handles the curved Q2 boundary measure.

`circular_mesh.py` supplies a conforming single QUAD9 quarter disk with a
Cartesian core. The interface takes the output path, inner square half-width,
outer radius, core subdivision count and radial layer count. Circle geometry
is approximate between vertices and midside nodes. Check mode count, boundary
radius and geometric refinement when selecting a benchmark mesh.

Run from the repository root in the verified MOOSE environment. Build with
`bash moose_app/build.sh -j1`. Use fresh evidence names; the drivers refuse
to overwrite existing results. The `--app` override makes the checks usable
with a fresh local build instead of the recorded frozen candidate:

```sh
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 validation/reference_model/wilson_landis/verify_circular_boundary.py --name local-circular-discrete --app moose_app/four_phase_fracture-opt
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 validation/reference_model/wilson_landis/verify_circular_finite_solid.py --name local-circular-finite --app moose_app/four_phase_fracture-opt
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 validation/reference_model/wilson_landis/verify_circular_boundary_mpi.py --name local-circular-mpi2 --serial-receipt validation/evidence/reference-model/local-circular-discrete.json
```

The boundary-only driver independently assembles volume mass, boundary
coupling and modal norm matrices, solves the resulting saddle system and
compares every compiled nodal/scalar value. The volume mass matrix is an
algebraic diagnostic, not a physical or alternative solid. All four corrected
cases pass for0,2,4 nonzero modes and two meshes. Maximum solution, boundary
work and full Jacobian defects are2.54e-14,1.89e-14,1.65e-8. Removing the modal
off-diagonal coupling is a rejected negative control. See
`circular-boundary-discrete-r2.json`.

The mechanical driver uses the sole finite material under prescribed pore
pressure and damage. A tensile follower traction balances the finite Piola
and circular exterior traction for an affine reference deformation. The
actual curved mesh introduces geometric error. Four cases cover A/water and
A/B/gas/water with the same aggregate drained G/K on two meshes. Maximum affine displacement error
falls from1.8181e-4 to2.3613e-5, normalized by the target outer displacement.
Independent volume, stored-energy, modal-projection and virtual-work checks
pass; maximum relative virtual-work defect is9.48e-12. These are mechanical
patches, not phase-mass transport or growing-fracture calculations. See
`circular-finite-solid-r1.json`.

The first candidate contained an unsigned-sign error in the off-diagonal
stiffness formula. Its radial-only case passed; its first nonzero-mode solve
failed. Candidate r1, its source and outputs remain preserved. Corrected r2
uses a real correction before selecting its sign. The complete independent
matrix and work gates, not a small relative Jacobian norm alone, establish
the corrected result. This boundary was never used by an existing figure run.

The MPI driver preserves the existing fine-KGD restart reservation and waits
for actual worker capacity. Its completed two-rank replay binds both actual
rank libraries and matches all nodal/modal values within1.78e-15. The full
distributed Jacobian defect is1.47e-8. See `circular-boundary-mpi2-r1.json`.

Before using this boundary in hydraulic benchmarks, complete independent
scientific review, specify the exterior state/loading,
and verify the circular no-normal-flow boundary with centered EG transport.
The current Cartesian component constraints cannot simply become circular
normal constraints. Fixing both flux components would additionally constrain
tangential flow and must be identified as a different boundary condition.
Require complete phase/cell ledgers and combined interior/exterior work, then
mode/radius/geometry convergence. Source Figure5's uniform pressure loading
also needs the appropriate exterior load; this homogeneous map alone does
not supply it. None of these prerequisite tests establishes source-figure
agreement.


The normal-flow objects are now implemented and have passed boundary and
pure-water flow gates. Pair one `ADPhaseNoNormalFlow` per Cartesian fluid
component with a shared MONOMIAL CONSTANT reaction variable on the selected
lower-dimensional boundary block. Component0 assembles the complete constraint
row once. Use a separate reaction for each phase. Set both exterior EG mass
fluxes to zero; omit reservoir mass operators on those faces. Restrict bulk
variables, materials and ledgers to `domain`. Boundary elements occupy the
same MeshBase and do not supply bulk phase volume.

The active material prerequests its damage/displacement lower-FE Hessians in
`initialSetup` when lower elements exist. This avoids a verified late-request
failure in the pinned framework and preserves the same finite equations.
Keep the original failed candidate and library immutable. The latest verified
cohort is `.agent-runtime/normal-flow-boundary-cohort-r3`.

`verify_normal_flow_boundary.py` supplies independent fixed and active-state
saddle diagnostics; `--coupled-state --case 2 --cells 2 --ranks 2` checks the
full deformed intrinsic-velocity boundary on two ranks. Its volume/state
mass matrices are algebraic anchors. `verify_circular_water_flow.py` instead
solves actual intrinsic pure-water flow and EG mass equations. Run with a fresh
`--name`, `--cells 2`, `--cells 4` or `--cells 8`; `--jacobian` checks the full
flow matrix and `--ranks 2` enables a physical-flow MPI replay. Apply the app
library preload to solver ranks only, not to `mpiexec`.

`compare_circular_water_trace.py` binds saved outputs and source versions,
measures normal velocity under refinement and compares every physical-flow
MPI field to serial. The pressure reconstruction uses true CG1 corner degrees
of freedom rather than inactive-block midside output averages. These checks
establish the listed two-dimensional boundary and single-fluid limits.
Two-fluid/moving-solid mass and chemical work, the combined exterior balance,
source-specific loading/convergence and independent scientific acceptance
remain prerequisites for hydraulic figure use.


The fixed-reference gas–water gate now passes as well. See
[CIRCULAR_TWO_FLUID.md](CIRCULAR_TWO_FLUID.md) and
`circular-gas-water-boundary-comparison-r2.json`. It retains the parent paired
EG/EV phase ledgers with finite fluid compressibility and nonuniform initial
saturation. This closes the stationary-reference two-fluid gate; moving-solid
mass/chemical work and combined mechanical exterior work remain open.
