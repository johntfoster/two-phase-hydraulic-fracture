# Energy globalization for static preparation

This numerical prototype is restricted to the zero-pressure, gas-absent static
preparation with Q2 displacement and Q1 damage. It consumes the existing finite
material; it introduces no alternative solid or flow law. The maintained physical
application and every running library remain unchanged.

For a numerical damage step of size tau, define the reference integral

`M = c integral [Psi_ref + eta (d-d_old)^2/(2 tau)] dV0`.

Here Psi_ref is the existing `fracture_reference_energy`, eta is the temporary
reference-volume rate coefficient, and c is one common positive scaling factor.
The temporary term is exactly the term used by the existing proximal initializer.
It is removed before the original coupled static qualification and physical flow.

| Object | Family and authority | Consumed quantities and configuration | Discrete and derivative expectations | Verification |
| --- | --- | --- | --- | --- |
| `ADStaticInitializationMerit` | Material adapter; `eq:ct-constituent-energy`, `eq:ct-fracture-density`; numerical term documented in `agent_workflows/physical-static-proximal-initializer.md` | Existing AD reference energy, current and old damage, numerical timestep and rate coefficient | Reference integral, Q1 damage; retain AD dependence in the diagnostic property; no physical residual is added | Independently reconstructed stored energy plus reference damage-increment norm, including zero-rate endpoint |
| `StaticEnergyLineSearch` | General user object installing a PETSc shell line search; `eq:active-constituent-piola`, `eq:active-constituent-damage-force`, `eq:ct-damage-weak` | Existing residual and Newton direction, uniformly scaled merit integral, variable bounds and Jacobian diagonal | Q2 displacement/Q1 damage; automatic row scaling disabled, all variable scales equal c, hence the residual is the gradient of M on free degrees of freedom | Finite-difference directional work, bound projection, rejected-domain control, invariant equilibrium, nontrivial coarse preparation and restored original static qualification |

The search first tests the projected Newton direction. If its actual projected
increment has nonnegative gradient work, it uses a positive diagonal metric and
the same gradient. Every accepted trial must satisfy the Armijo decrease test
and nonincrease of M within its floating-point evaluation allowance. A failed
search restores the starting state and reports failure. It does not manufacture
convergence or alter the physical acceptance gates.

PETSc 3.24.4 supplies the public shell line-search, vector, bounds and residual
interfaces. Its [backtracking source](https://gitlab.com/petsc/petsc/-/blob/v3.24.4/src/snes/linesearch/impls/bt/linesearchbt.c)
was inspected for API and update-sign conventions. This prototype evaluates the
actual increment `W-X` explicitly when forming gradient work.

Build and test only in a separate runtime application copied from the qualified
maintained source. Before a fine trial, require the invariant and nontrivial
coarse controls, independent energy/residual/domain checks, and recovery of the
original static equilibrium after removing numerical terms and restoring the
original solver. The existing plain staggered controls do not establish these
requirements. This prototype establishes no physical opening range.

At the initial state, before a numerical step exists, the merit adapter reports
the stored energy alone. The numerical penalty is evaluated only for positive
step counters and positive timestep sizes. The first prototype rejected the
framework's zero-timestep initial evaluation; that failed control is preserved.

The third prototype uses the existing VI projection callback, retrieved with
`SNESLineSearchGetVIFunctions`. The second invariant stopped because
`SNESVIGetVariableBounds` requires explicitly supplied vectors, while the
framework supplies a bounds-computation callback. The original constraint
projection is retained; no bound is reconstructed or relaxed.

## Fourth numerical search

The residual, reference energy, temporary damage penalty, common scaling,
physical grain compliance and VI bounds are unchanged. When the projected
Newton increment has nonnegative gradient work, this search first reverses
that direction. It recomputes projected work and applies the same Armijo and
domain checks. After at most eight halvings of a reversed trial it returns
to the existing positive-diagonal gradient fallback. Every accepted trial
still has negative actual gradient work and nonincreasing merit.

The reversal is a numerical direction choice, not a new stress or damage law.
The optional input-direction flip is restricted to an explicit numerical
control. Original static equilibrium, energy and domain checks remain required
after removing the temporary term. A build or direction control does not
verify a fine equilibrium or physical opening.
