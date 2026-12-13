# Native state for scalar-last time refinement

Use the current scalar-last finite-compliance system. Preserve the older
scalar-first native files as diagnostic provenance. Reordering variables inside
an old native state is not an accepted restart transformation.

`capture_live_native_checkpoint.py` copies closed accepted output and a native
checkpoint group while checking source bytes and the live rank libraries before
and after copying. It preserves the mesh and both rank restart directories.
The capture receipt retains a null source execution status and explicitly
unqualified native restart status. The original source keeps running.

`replay_captured_native_checkpoint.py` performs a same-library, one-step diagnostic
replay from the copied state. The geometry, constitutive material, phase ledgers,
loads, scalar-last variable order and solver tolerances come from the original
deck. `verify_captured_native_replay.py` compares all nodal/element fields and
the pressure/saturation scalar gauges at initialization and the next loaded
step. The live source overlap is read twice and stored independently. The
field gate remains 5e-11. Independent domain, mass, nodal, mechanical, boundary
and fluid-work gates remain required for both the replay and its captured
source history before adopting a restart for time refinement.

The first capture is at nondimensional time 4.5 (0.045 s), with replay to 4.55
(0.0455 s). Initial fields agree exactly. The maximum loaded-overlap field
difference is 6.663297413138001e-13. Both actual replay rank libraries match the
current C3 library. Replay domain, water conservation, nodal constraints,
constrained mechanical work and fluid work pass. Maximum local water-mass
defect is 3.6594207433325124e-14; relative mechanical and fluid-work defects
are 5.404463394675106e-13 and 5.042048989388753e-13. Constraint-accounted energy
reconstruction has relative defect 4.007819562319244e-15. These checks include
no new upper-damage event.

The complete captured source history passes sampled admissibility, phase
conservation, nodal damage constraints, constrained mechanical/boundary work
and fluid-work accounting across all 88 intervals. The capture's immutable
receipt is not rewritten. The supplemental checkpoint records the complete
source/replay gate bindings. The accepted-output snapshot remains unsuitable
as a restart file; the separate copied native group supplies the tested state.
The parent source execution, event-time convergence and physical opening range
remain unverified.

Use the same sequence on an accepted state before the future growth events.
After complete qualification, keep its physical parameters and replay the
matched event times with progressively smaller steps. Retain endpoint damage
work separately from physical heating. A one-step replay control alone does
not establish event-time convergence, physical propagation or item-9 resolution.
