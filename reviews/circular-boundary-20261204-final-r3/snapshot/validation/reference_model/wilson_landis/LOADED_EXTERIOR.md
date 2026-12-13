# Prescribed exterior pressure and stress

The active authority is `sec:active-circular-exterior`, especially the
parent phase-volume aggregation, intrinsic/reference normalization, loaded
boundary functional, relative modal moments and prescribed-load power
identity. The interior always uses `ADReferenceDamageEnergy`. The exterior
is its selected intact linear reference tangent. Pressure and diagonal
remote total nominal stress are prescribed functions of time, evaluated at
the reference center. Spatially varying exterior transport and a
solution-dependent exterior pressure are outside this implementation.

`QuarterCircleExteriorData` supplies the affine strain from aggregate
G/K/B. `exterior_phase_properties.py` obtains those coefficients from the
parent's explicit phase-volume weights, converting the finite material's
calibration reference-mixture G/K to intrinsic phase tangents. Current
reference masses and calibration fractions retain distinct roles.
`ADQuarterCircleExterior` uses the actual reference point for the affine
trace and actual reference normal for remote nominal traction. The decaying
modal amplitudes describe displacement relative to the affine trace.
Prescribed function objects are local to each boundary object's thread.
The original zero-load case remains the default.

The immutable app is `.agent-runtime/loaded-exterior-cohort-r1`, library
`b2bddf3b31902d868ddffbee0fd128187505707cca8469e7e2f35d7a88c26a38`.
Use the repository's verified MOOSE environment and fresh evidence names.
Framework/conda versions are recorded in the two app build logs. The copied
app has a separate `share/moose/data` resource path; its initial missing-data
failure is preserved. No frozen source or library was changed to install it.

```sh
python3 validation/reference_model/wilson_landis/verify_loaded_finite_patch.py --name LOCAL_PATCH_SERIES
python3 validation/reference_model/wilson_landis/circular_prescribed_exterior.py --name LOCAL_COUPLED_RAMP --end .02
python3 validation/reference_model/wilson_landis/verify_prescribed_exterior_work.py LOCAL_COUPLED_RAMP --name LOCAL_AGGREGATE_WORK
python3 validation/reference_model/wilson_landis/verify_prescribed_exterior_balance.py LOCAL_COUPLED_RAMP --aggregate LOCAL_AGGREGATE_WORK --name LOCAL_COMBINED_BALANCE
```

The pressure series has A/water and distinct A/B/gas/water material sets,
three prescribed pressures, two curved meshes, and a two-rank replay. It
solves finite aggregate equilibrium with fixed intact damage and prescribed
pressure. It does not solve a fluid mass equation. An independent scalar
pressure-transform potential supplies virtual work. A five-point directional
difference avoids cancellation in the small net boundary work; fluid stored
energy uses the equivalent stable finite-EOS expression. The work gate is
2e-6 relative, energy 2e-9 relative and volume 2e-12 relative.

The finite mean dilation differs from its own linear reference by
0.3934%/0.1964%/0.09809% for A/water as pressure decreases
0.004/0.002/0.001. The A/B case gives 0.4295%/0.2142%/0.1070%.
These material sets have different Biot coefficients. Their curves are
separate reductions, not an identical-material splitting test. At pressure
0.002, refining 20 to 80 cells reduces the maximum displacement error against
the nonlinear ideal-circle solution from 2.46e-6 to 3.56e-7 for A/water and
2.69e-6 to 3.89e-7 for A/B. The two-rank maximum field difference is 8.16e-17.
The first pressure preflight finished its simulation but the driver looked
for a truncated filename containing a decimal point; that log and source
are archived. The corrected driver uses decimal-free case labels.

The coupled ramp retains finite A/B data, both compressible fluids,
separate intrinsic velocities, CG1/P0 EG pressure/saturation, frozen parent
entropy viscosity, fixed damage 0.35 and zero face-mean relative normal
flux. Exterior equivalent pressure grows to 0.001 and total nominal stresses
to 0.0003/-0.0001 at time 0.02. Direct follower traction is zero. These are
prescribed exterior verification data, distinct from unknown interior pore
pressures. Reactions, phase appearance, inertia and gas-water drag are absent.

Serial, two-rank and half-step runs pass all cell/continuous phase ledgers,
the independent complete entropy detector, normal and relative phase work,
and the combined finite-step energy ledger. The new power ledger retains
both affine-background motion and remote-stress work. Its exterior backward
Euler defect is checked independently against the positive quadratic form
in the change of perturbation amplitudes. Omitting either prescribed-load
work term fails the original 2e-8 absolute energy gate. The phase audit also
rejects all four previous omitted freeze/adjoint/fraction-face/lift controls.
Physical intrinsic/Darcy heating, signed numerical chemical work and
backward Euler material/exterior defects remain separate.

The primary comparison is `loaded-exterior-finite-and-coupled-checks-r3`.
Its receipt reports both total displacement moments and decaying perturbation
coefficients. These differ by the affine-field moments. At the last time
halving, total nonuniform radial/tangential displacement amplitudes change
4.93%/4.40%, whereas perturbation coefficients change about 8.1%.
This distinction is required for interpreting temporal sensitivity.
The coupled MPI maximum scaled field difference is 7.73e-16. The maximum
combined energy defect is 9.49e-14. Small conservation/work residuals do not
establish time accuracy, source loading or fracture propagation agreement.

Remaining hydraulic adoption gates are radius/mode/time and crack-geometry
controls, source-specific remote pressure/stress/material selection, damage
evolution and independent scientific acceptance. The published Figure5
passage states uniform pressure and a circular map but does not report all
of these exterior material/loading data. Neither these patches nor the
short ramps reproduce a Wilson-Landis propagation figure.

## Frozen supplement replay

`replay_boundary_snapshot.py` verifies the complete snapshot manifest, copies
its exact executable/library into a fresh work directory, supplies the correct
executable-relative resource path, and overrides the original absolute mesh
path with the manifest-listed mesh. Outputs remain outside the snapshot.
The dynamic loader log verifies initialization of the copied frozen library.
A small process-local loader constructor clears preload variables before
parsed-material JIT starts child compiler processes. Its source, compiler,
command and hashes are recorded; application and material-library bytes remain
identical to the frozen files. The initial replay without this constructor
failed in JIT because the compiler shell inherited the application preload;
that failed receipt and log remain preserved.

For a review snapshot `ROUND/snapshot`, run these commands from the repository
root in the verified MOOSE environment, using fresh names and work directories:

```sh
python3 validation/reference_model/wilson_landis/replay_boundary_snapshot.py --snapshot ROUND/snapshot --input .agent-runtime/reference-model/wilson-landis/circular-prescribed-exterior-n2-r1/flow.i --mesh .agent-runtime/reference-model/wilson-landis/circular-prescribed-exterior-n2-r1/disk.msh --work .agent-runtime/LOCAL_FROZEN_REPLAY
python3 validation/reference_model/wilson_landis/verify_boundary_replay.py --snapshot ROUND/snapshot --work .agent-runtime/LOCAL_FROZEN_REPLAY --source-case circular-prescribed-exterior-n2-r1 --name LOCAL_REPLAY_AUDIT
```

The second command compares saved nodal, elemental and CSV fields to the
frozen original and reruns the independent aggregate, phase, entropy-detector
and combined power audits. It stages new outputs under `build/` with new
receipts. External framework and conda dependencies remain required. Their
versions and compilation record are included as
`.agent-runtime/loaded-exterior-app-build-r1.log` and
`.agent-runtime/loaded-exterior-app-build-r2.log`. The generic root-app
`replay_frozen.py` serves earlier supplements; this nested-cohort supplement
uses the concrete commands above.

The corrected R1-snapshot coupled replay is recorded as
`circular-prescribed-exterior-frozen-replay-r1`: all saved fields agree exactly
with the frozen original, and the independent combined work defect is
6.91e-14. The initial JIT failure is preserved separately.

Supplemental accuracy controls are recorded in
`circular-prescribed-exterior-further-refinement-r2`. On the 20-cell mesh,
the next halving from dt0.005 to0.0025 changes total nonuniform radial and
tangential moments by2.97% and2.61%, compared with4.93% and4.40% on the
preceding halving. At dt0.005, refining20 to80 cells changes those moments
by0.178% and0.856%. Both new runs pass the original ledger gates. These
short fixed-damage tests show sensitivity; temporal accuracy and hydraulic
source-figure adoption remain open.
