# Timestep controls from a qualified captured water state

Use `validation/reference_model/prepare_captured_water_time_refinement.py`
after [captured-native-qualification.md](captured-native-qualification.md).
This replaces the scalar-first event-input recipe for current production work.
Keep that earlier recipe and its inputs as diagnostic provenance.

Supply the native qualification receipt, an immutable accepted-output snapshot
from the same source trajectory, an accepted focus time and an accepted final
time. The source input and application library must match. The accepted snapshot
supplies only target times; it never supplies restarted state or material history.
The separately qualified native files supply the starting state.

The planner retains the accepted time sequence before the focus time. After
that time it generates original, half and quarter intervals, retaining every
accepted target time exactly. It changes only the time sequence and a
proportionally smaller cutback floor in the restarted deck. Physics, spatial
mesh, loading, variable order, scaling, solver and convergence tolerances remain
unchanged. It launches no solve. It rejects repeated, reversed or nonfinite
times and a focus at the final target. Nonuniform accepted intervals, including
previous cutbacks, are subdivided individually.

The first input controls start at the qualified time4.5 and stop at4.55:
`physical-water-scalar-last-native-time-grid-controls-r1.json`. They exercise
one, two and four intervals. This short interval has no new upper-bound event
and cannot verify event-time convergence. The original source continues
independently. The generated decks are separate files under `.agent-runtime/`.

For the growth-event campaign, first qualify the time20 native capture and
identify the new trajectory's actual upper-damage events from complete nodal
audits. Choose a focus preceding those events and a final accepted time beyond
them. Do not import the older scalar-first event times as evidence of event
timing in the current trajectory. Check each deck with MOOSE before execution.

Every executed trajectory requires the same initial native fields and its own
complete domain, mass, nodal-force, constrained mechanical and fluid-work
audits. Compare pressure, damage, opening and phase inventories at retained
target times. Report accumulated endpoint damage-constraint work and its
refinement dependence separately from physical heating. Retain any line-search
rejections, extra time-step cuts, inadmissible states or failed force/work gates.
Timestep-control preparation and parser success are numerical infrastructure;
they do not establish propagation, energy convergence or item9 flow resolution.

The queued time20 sequence is
`.agent-runtime/qualify-time20-native-water-r1.py`. It waits on the original
capture observer by PID and process birth time. It consumes a complete native
receipt, runs the same bounded two-rank diagnostic replay, checks initial and
overlapping fields, audits both complete histories and invokes the qualification
gate. Each stage has separate logs and receipts. Missing prerequisites or a
failed stage stop the sequence for inspection; no source simulation is restarted
and no event-refinement trajectory is launched automatically. The replay
retains the existing12GiB address-space limit per process, local2048MB MUMPS
factor caps and6GiB available-memory guard. It also requires2GiB free disk
before starting. Resource and field/work results must be inspected at completion.
