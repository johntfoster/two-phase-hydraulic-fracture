# Fixed-size reference injection

The active intrinsic-flow refinement keeps the prescribed injection region
fixed while refining the mesh. This fixture uses the reference source `f_g`
in `eq:active-eg-volume-detector` and the source-inclusive phase residuals
in `eq:active-eg-paired-rows`. Constitutive energy, intrinsic shear,
pressure penalty and entropy viscosity retain their existing definitions.
The point-source fracture fixture and Wilson–Landis comparisons remain
separate scenarios.

For reference half-width `r`, the one-dimensional source density is
`15/(16 r) (1 - ((X-3)/r)^2)^2` inside `abs(X-3)<r`, and zero outside.
Its integral is one. The two-dimensional product therefore has unit reference
integral. Multiplying it by the prescribed phase mass rate gives a source per
reference volume. There is no additional factor of `J`. The source does not
depend on the solution, so its state derivative is zero.

The default half-width is 0.75 in the 6-by-6 reference domain. Keep it fixed
for 8,16,32-cell studies. Support edges align with mesh faces; three-point
quadrature integrates the biquartic source exactly. The source switches on
after the initial relaxation step, as in the point-source fixture. Comparisons
must retain the same switch time and prescribed mass history.

The generator accepts `--source-start-time` independently of `--dt`.
For time refinement of the current spatial study, retain start time 0.01
while changing the time step. The start time must align with the initial
time grid. Omitting the option preserves the earlier one-step relaxation.

`ADBodyForce` adds the same negative source to both pressure components.
For gas it also adds that source to both saturation components. Subtracting
the gas row from the total row preserves the water source. The same function,
evaluated by `ADGenericFunctionMaterial`, supplies
`reference_mass_source` to the accepted-state entropy detector.

`verify_finite_well_transport.py` independently integrates each cell source
using the analytic polynomial primitive and checks separate phase inventories
and complete physical, pressure-penalty and entropy fluxes. The water and
gas–water four-step smoke cases pass, with global mass defects below 3.4e-12
and cell rate defects below 8.2e-11. The independent polynomial-source
detector fixture checks the resulting residual and viscosity; it does not
establish fracture propagation convergence.

Use `run_finite_well.py` with a frozen `.agent-runtime/finite-well-cohort`.
The runner records source hashes, actual MPI library mappings and native
checkpoints. All finite-well evidence uses names beginning `finite-well-`.
Do not relabel these runs as point-source or published-figure reproductions.

`fracture_observables.py` averages pressure over the actual source measure,
including both CG and constant enrichment. For this distributed source,
actual injected volume uses the source-weighted inverse intrinsic density,
evaluated with seven-point quadrature in each coordinate. A center-cell
pressure or the inverse of mean density is not the same observable.
The independent checks are in `source-observables-verification.json`.
