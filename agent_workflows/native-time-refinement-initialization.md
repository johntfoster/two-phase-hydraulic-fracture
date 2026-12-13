# Initial state and independent gates for smaller time steps

The original-grid native replay passes all gates recorded in
[native-time-sequence-baseline.md](native-time-sequence-baseline.md).
The smaller-step trajectories require the same native initial state, but their
loaded fields may differ because backward Euler uses different time intervals.
Do not apply an endpoint equality gate to a timestep-refinement difference.

`verify_captured_time_grid_initial.py` uses the existing qualified field
reader to compare all initial nodal and element fields, mesh metadata and
available scalar pressure/saturation gauges with the captured native endpoint.
The absolute field gate remains5e-11. It checks every retained target time,
records extra accepted steps and reports whether the exact planned grid was
followed. A changed initial pressure gauge and a changed mesh are rejected
as controls. Its baseline fixture passes with exactly zero initial-field error.

`qualify_captured_time_grid_history.py` requires that initial gate, the qualified
original-grid baseline and every independent domain, phase-mass, nodal-force,
constrained mechanical and fluid-work interval. It reuses the full-history
bundle validator and unchanged work tolerances. Its baseline fixture is
`physical-water-scalar-last-native-time-grid-factor1-history-qualification-r1`.
It establishes trajectory checks, not convergence between trajectories.

The half-step execution is
`physical-water-scalar-last-native-time-grid-factor2-r1`. Its entry point
checks the passed original-grid qualification before using the existing
input plan. It starts at4.5 and targets4.525 and4.55 on the same native state,
with the same physical mineral compliance and water viscosity. The bounded
controller retains the12GiB process limit,2048MB MUMPS caps and6GiB
available-memory guard. The audit consumer is
`.agent-runtime/audit-water-native-time-grid-factor2-r1.py`.

Inspect actual rank-library and execution receipts, initial fields, exact target
times and all history gates before the quarter-step run. Compare the three
accepted trajectories only after all have passed their own checks. Report any
extra cuts or failures. The short4.5–4.55 control contains no new full-damage
event; it cannot close endpoint constraint-work convergence, propagating
physical-viscosity flow or either opening-resolution study in item9.
