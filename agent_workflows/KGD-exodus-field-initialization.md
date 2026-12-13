# KGD field initialization at a different MPI rank count

This experiment concerns the qualified single-water KGD reduction. It retains
the finite material, zero fully damaged grain compliance and the named
Wilson--Landis flux-gradient option with the published apparent-viscosity
correction. It does not qualify capillary gas--water transport or physical
intrinsic-shear propagation.

The pinned native checkpoint reader requires its original MPI rank count.
That guard remains unchanged. The new controls initialize a fresh problem
from the qualified Exodus fields, using MOOSE's standard variable-copying
interface. The source is the 27-state qualified history through normalized
volume 0.21274308349609375.

The preparation tool is
`validation/reference_model/wilson_landis/prepare_kgd_exodus_initialization_r4.py`.
It copies nodal and elemental variables from the selected saved state.
The saved domain, lower-dimensional boundary elements, node identifiers and
element identifiers come from the same Exodus mesh. The physical material,
kernels, facet rows, boundary conditions and original solution-variable
definitions are retained.

The exterior variable has nine scalar coefficients. In
[libMesh f8a1758](https://github.com/libMesh/libmesh/blob/f8a1758/src/mesh/exodusII_io.C),
`copy_scalar_solution` reads the supplied global name and sets the first
scalar degree of freedom. The saved exterior coefficients instead have the
names `amplitudes_0` through `amplitudes_8`. The experiment therefore uses
`ScalarComponentIC` for all nine saved values and the saved pressure gauge.
The original source and license are retained under
`.agent-runtime/libmesh-scalar-copy-source-f8a1758-r1/`.

MOOSE requires `allow_initial_conditions_with_restart = true` when scalar
initial conditions accompany its Exodus-copy mechanism. Only these two
scalar initial-condition objects are supplied. No nodal or elemental initial
condition overrides the copied field values. No native checkpoint is read,
and no native rank-count check is disabled.

The [control plan](../validation/evidence/reference-model/KGD-fine-exodus-initialization-r4-plan.json)
runs first at two MPI ranks and then at four. Both require zero advances,
the same output variable inventory, exact geometric and boundary arrays,
exact nodal and elemental field values, and exact solution scalar values.
The embedded `info_records` contain the new input text and are excluded from
the equality comparison. Recomputed global postprocessor roundoff is
reported separately. A failed control stops the sequence. The execution
entry point is
`validation/reference_model/wilson_landis/run_kgd_exodus_zero_control_r1.py`.

The queue waits for the current static solver's actual process handles and
application ranks to exit before using its CPUs. These controls do not alter
the existing KGD owners or claim a new accepted physical state.

Field copying does not restore the native timestepper or the older predictor
history. Stateful material initialization and the first subsequent advance
still require an actual matched-step control. Before any four-rank
continuation is promoted, compare that advance against a qualified source,
run all six physical audits and decode its newly written native checkpoint.
Record any trajectory differences explicitly. Neither a syntax check nor
zero-advance field equality establishes that qualification. A later
gas--water transfer would also require its accepted-state entropy-viscosity
history and phase-mass evidence.
