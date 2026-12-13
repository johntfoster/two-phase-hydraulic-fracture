# Qualify a captured scalar-last water checkpoint

Use this gate after the capture, native replay and independent audits described
in [live-native-capture-time-refinement.md](live-native-capture-time-refinement.md).
It supplements the original immutable capture receipt. It does not rewrite its
unqualified status or certify the continuing source simulation.

`validation/reference_model/qualify_captured_native_checkpoint.py` requires
the capture, its native-file manifest, the successful replay and the saved-field
overlap check. For both the captured history and replay, supply complete domain,
mass, nodal damage, constrained mechanical, fluid and constraint-accounted
fluid-work receipts. Each prefix expands to `<prefix><kind>-r1.json`.

The gate verifies file bindings, the actual application library, physical
compliance, scalar-last variable order, case identity, every saved time and
every interval. Mechanical and chemical work retain their2e-6 gates; field
overlap retains5e-11. Synthetic controls reject wrong-case mass evidence,
a missing fluid interval, failed nodal forces and omitted fraction-gradient
work separately for source and replay. They test receipt qualification rather
than a new physical solution.

The first qualified state is
`physical-water-scalar-last-n24-native-capture-r1` at nondimensional time4.5.
Its complete source history has88 intervals and its replay has one interval
to4.55. All gates pass in
`validation/evidence/reference-model/physical-water-scalar-last-n24-native-capture-qualification-r1.json`.
The maximum overlapping field difference remains6.6633e-13.

The time20 capture requires its own native replay, field comparison and complete
source/replay audits before this gate can qualify it. Use its own prefixes and
a fresh receipt name. A missing or failed prerequisite stops qualification;
it does not authorize replacing state files or weakening the work gates.

After qualification, a time-refinement study may use the named copied native
state with its bound library and unchanged physics, loads and spatial mesh.
Each new trajectory needs its own native initialization and independent audits.
Retain endpoint damage-constraint work separately from physical heating.
Qualification of a starting state establishes neither time convergence at a
new upper-damage event nor the physical-opening resolution required by item9.
