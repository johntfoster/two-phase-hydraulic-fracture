# Native preparation for circular opening continuation

Use `prepare_native_circular_opening_control.py` to prepare the current
finite material with the pressure variables needed by opening continuation.
The input template is a closed audited circular preparation. The new app
cohort adds the verified scalar-pressure exterior coupling; the material,
geometry, energy and tolerances retain the template values.

Declare variables in this order: `d ux uy pw amplitudes pressure_load`.
Displacement is quadratic and the uniform mechanical pressure field is linear.
The existing `ADUniformScalarField` kernel sets that field equal to the scalar
load. During preparation, `PrescribedNodalValue` constrains the pressure at the
control node to zero. The two exterior displacement BCs use the same scalar
load. This is a mechanical pressure constraint, not an EG transport equation.
Production pressure/saturation flow discretization remains unchanged.

The initial preparation attempt stopped before solving because an explicit
postprocessor duplicated the scalar variable's name. The failed execution and
original driver remain unchanged. MOOSE already outputs scalar values; the
current driver omits that redundant postprocessor.

`circular-opening-control-preparation-r2` completes with a bound native
checkpoint. Independent mechanics, modal equilibrium, damage KKT, energy and
all saved pore samples pass. Both the FE pressure and scalar load are exactly
zero. Motion, damage and modal values agree with the original preparation
within 1.12e-16 under the existing 5e-11 field gate.

The prepared opening at the control node is 2.423581680802801e-10 in the
fixture's units. Start native opening continuation from that value. Replacing
the pressure constraint by an opening constraint must preserve the material,
mesh and variable order. First replay the measured opening history of the
already audited known-pressure prefix and compare the recovered pressures and
fields at matched stages. Then trace the pressure maximum over the full
opening range, with independent loaded equilibrium, pore-domain and source-work
checks before mesh, modal, domain and step refinement. Native opening loading
and the pressure maximum remain unverified.

The separate zero-exterior-B control changes only the boundary verification
datum, retaining the interior solid. Function and scalar paths match exactly;
the assembled Jacobian relative error is 6.45e-9. The serial/MPI boundary
controls use 8-element, 43-node intact patches. Their inherited spacing and mesh
parameters describe the template; the actual executed geometry is bound by
`circular-scalar-pressure-control-actual-geometry-r1.json`. These patches are
separate from the opening-resolution requirement of GOAL.md item 9.
