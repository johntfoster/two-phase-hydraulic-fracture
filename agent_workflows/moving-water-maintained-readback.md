# Maintained-app readback of the moving-water endpoint

The completed physical-water history through1s has a zero-advance field
transfer check from the frozen69d1c7f library to the maintained7b03500 library.
The old execution and its phase-mass, damage, domain and work records retain
their original scope. Neither source library was rebuilt or changed.

`replay_moving_water_maintained_readback_r1.py` verifies the closed history
and its qualified chain, copies the final native checkpoint into an immutable
source archive, and requests start_time=end_time=1. It uses the original
physical material, physical grain compliance beta_s=1/K_s, one water phase,
mesh, boundary conditions, and pressure-work selection. The maintained app
is observed directly in the rank's mapped libraries. The serial check has
a300s wall cap, one thread and low priority on CPU0. It completed in41.9s
with exit0 and no new time interval.

All checked nodal and bulk-cell fields match exactly. A separate full saved
variable inventory comparison includes all output blocks and globals. All
physical saved values, active masks and static mesh/name data match exactly.
The13 time-dependent arrays include8 physical global quantities. Only the
linear and nonlinear solver counters change, each from3 to0, as expected
for an initial-state-only execution. File-generation QA/info strings are
metadata and are excluded from the static byte-value comparison.

This verifies saved field readback, not the internal material history or a
new physical advance. The next transfer requirement is to replay the last
existing interval from the original preceding checkpoint, compare both
endpoint fields at the unchanged5e-11 gate, and pass the original phase
mass, damage, pore-domain and mechanical/fluid-work ledgers. Preserve the
old history even if the overlap fails. Changing the pressure-work input
selection would require its own matched control.

Physical-viscosity propagation, opening resolution and capillary gas--water
propagation remain outstanding. The original moving-water tip motion is
still unresolved relative to its cell width. This readback supplies no
new opening range or Wilson--Landis agreement claim. The KGD mesh and profile
owners continue independently, and the canonical paper is unchanged.

Evidence:

- `validation/evidence/reference-model/localwell-moving-water-maintained-zero-readback-r1.json`
- `validation/evidence/reference-model/localwell-moving-water-maintained-zero-readback-r1-verification.json`
- `validation/evidence/reference-model/localwell-moving-water-maintained-zero-readback-r1-inventory.json`
