# Native replay with an accepted target-time sequence

The three timestep-control decks pass the two-rank MOOSE input checker in
`physical-water-scalar-last-native-time-grid-input-check-r1`. Before executing
smaller steps, test the original-grid deck as an actual native replay.
This checks restart behavior when the constant stepper is replaced by
`TimeSequenceStepper`. Syntax checking alone does not establish that behavior.

`execute_captured_water_time_grid.py` requires the bound input plan, its passed
parser receipt, the qualified captured state and the same application library.
It copies the selected deck unchanged to a separately named execution, records
the actual copied native-file hashes and observes both MPI rank libraries.
The input plan supplies the physical parameters; the execution receives its
own field and work verification.

The baseline is `physical-water-scalar-last-native-time-grid-factor1-r1`,
starting from the qualified copied native state at4.5 and ending at4.55.
The bounded controller is `.agent-runtime/run-water-native-time-grid-factor1-r1.py`.
It preserves the existing12GiB process address-space limit,2048MB local MUMPS
factor caps and6GiB available-memory floor. Source simulations remain separate.

The independent consumer is
`.agent-runtime/audit-water-native-time-grid-factor1-r1.py`. It requires an
actual successful execution receipt with verified rank libraries. It then
compares native initial fields and the overlapping loaded endpoint to the
still-running original source, including scalar pressure/saturation gauges.
The field gate is5e-11. Complete sampled-domain, phase-mass, nodal-force,
constrained mechanical, fluid and constraint-accounted work checks follow.
The existing native qualification gate binds the full prerequisite sequence.
Failed results remain available for inspection.

No half-step or quarter-step loading is launched by this consumer. Their
initial-state equality, independent history audits and comparison at retained
target times are subsequent checks. The4.5–4.55 interval has no new upper-bound
damage event. Even a passed baseline does not establish timestep convergence
of endpoint constraint work or the propagating-opening resolution of item9.
