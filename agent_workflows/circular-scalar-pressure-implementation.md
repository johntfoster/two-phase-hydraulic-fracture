# Scalar pressure in the circular exterior

`ADQuarterCircleExterior` accepts optional `remote_pressure_scalar`, a coupled
scalar variable with one degree of freedom. Set it on both displacement
boundary objects when pressure is a solved load parameter. It replaces the
exterior pressure function for the affine far displacement. Prescribed total
stress retains its existing function input. Without this option the existing
prescribed-pressure path applies.

The modal rows use the AD scalar value times the unit-pressure far
displacement, plus the existing stress-driven particular displacement. This
retains the analytical pressure column derived in
`circular-opening-control-pressure-coupling.md`. The field traction row and
modal self stiffness retain their existing equations. Spatial pressure
couplings and scalar loads with multiple degrees of freedom are rejected.

The implementation is built separately in
`.agent-runtime/circular-scalar-pressure-cohort-r1`. All original f79 app
files remain byte-identical. The build's first postcheck included generated
unity includes in its source list and reported a change. The compiler
succeeded; the separate build audit confirms that only the generated BC unity
include changed during compilation, with physical and boundary source intact.
Both records are retained.

`verify_circular_scalar_pressure_control.py` holds damage at zero on a small
circular mesh. It compares the original executable, the new default function
path and the new scalar-pressure path at the same known pressure. Actual MPI
rank and library observations bind each execution. In serial and MPI2 the
function path matches the original exactly. The scalar path's largest field
and modal difference from the original is 2.82e-23. PETSc's finite-difference
assembled Jacobian check gives relative error 6.45e-9, below 1e-6. These are
boundary implementation controls, not crack-resolution studies.

The next gate is a fresh opening-control preparation with the eventual FE
pressure and scalar load variables declared from the start. Keep all spatial
variables before the scalar variables. During preparation, the uniform-field
constraint and a zero-pressure nodal constraint must retain the unloaded
equilibrium. Native loading then replaces the pressure constraint by the
opening constraint, starting from the measured prepared opening. Require
initial transfer, raw bounds, pore samples, mechanical/modal equilibrium,
damage KKT and pressure/exterior source work before a full peak run. The B=0
limit and crack-level known-pressure parity remain additional controls.
