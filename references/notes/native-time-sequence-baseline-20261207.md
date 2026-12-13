# Qualified native replay with a target-time sequence

`physical-water-scalar-last-native-time-grid-factor1-r1` completes the
qualified copied state4.5 to4.55 with `TimeSequenceStepper`, using the original
accepted interval. The two actual MPI rank libraries match the frozen C3
material. The physical mineral compliance, viscosities, centered EG/entropy
viscosity, quadratic displacement, mesh, loads and solver tolerances remain
those of the source. The generated deck changes the stepper representation;
the original, half and quarter grids have separate passed input checks.

The native initial fields agree exactly with the copied source endpoint. The
overlapping loaded state differs from the original running trajectory by at
most6.12184e-13, below the unchanged5e-11 field gate. This includes the scalar
gauge fields that exist in the water reduction.

All independent saved-history gates pass: sampled admissibility, water mass,
nodal damage forces, constrained mechanical and boundary work, fluid work and
constraint-accounted reconstruction. Maximum cell mass-rate defect is
2.53776e-14. Relative mechanical work defect is5.73848e-13, chemical mass-work
defect4.92278e-13 and constraint-accounted reconstruction defect3.93910e-15.
No new upper-damage nodes occur. Endpoint constraint work remains separate from
physical heating.

The execution receipt, field comparison, complete source/replay gates and
eight negative receipt controls are bound by
`physical-water-scalar-last-native-time-grid-factor1-qualification-r1.json`.
The audit pipeline terminates successfully. The original native capture and
its earlier replay remain immutable; this is supplemental qualification of
the stepper change.

This check permits subsequent smaller-step controls from the same qualified
state. It establishes neither event-time convergence nor a resolved physical
opening. Half and quarter loading still require exact native initialization,
their own independent history audits and comparisons at retained target times.
The future growth-event campaign must use its qualified time20 native state
and actual events in the current scalar-last trajectory. Items9/10, complete
Wilson–Landis figure recovery and the final manuscript reviews remain open.
