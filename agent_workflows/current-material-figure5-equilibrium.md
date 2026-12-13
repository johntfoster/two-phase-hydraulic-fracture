# Independent equilibrium of the current mechanical fixture

Use `audit_explicit_pressurized_equilibrium.py` after a successful current
one-solid prescribed-pressure execution. This auditor supports the clamped
quarter-square opening-controlled fixture described in
`current-material-figure5.md`. It uses the recorded quadrature, actual QUAD9
reference map, Q2 motion, Q1 damage and uniform pressure field.

The independent envelope derivative in `damaged_grain_field_reference.py`
assembles the displacement weak residual and the local and gradient damage
terms. Retain the previous accepted nodal damage as the lower bound. Remove
only the essential displacement rows and fixed seed rows. The initial saved
guess supplies the first lower bound; it is not asserted to be equilibrated.
Check every subsequent saved state, the opening constraint, uniform pressure,
fixed displacement values and raw damage bounds.

The gates remain those of the existing independent mechanical/damage checks:
normalized maximum displacement residual below 1e-10, damage inequality divided
by reference toughness below 1e-4, and the common inactive damage norm below
the executed absolute nonlinear tolerance. Bound violations may not exceed
32 machine epsilons. Fixed seed and fixed displacement values must agree
exactly. These checks do not replace a fluid mass or work ledger.

Require the companion assembly qualification
`current-pressurized-equilibrium-assembly-controls-r1.json` when adopting the
new audit. It compares assembled virtual work with finite differences of the
independent scalar mineral-root energy on affine and curved reference cells,
using Gauss and Lobatto rules and three difference sizes. Its largest scaled
error is 1.41e-9 under the existing 2e-6 derivative-reference gate. Separate
controls check the signs at lower and upper damage bounds, an interior row,+a fixed seed row and a violated irreversibility bound. This qualification
binds the exact assembly source used by the field audit.

The coarse prefix `explicit-grain-figure5-coarse-prefix-r2` passes. Its
normalized displacement residual is 2.67e-12; its damage inequality divided
by reference toughness is 1.08e-15. It has zero sampled nodal bound violation,
fixed-value error and opening-constraint error. The separate mineral-volume
audit passes at all saved volume/face points and corners.

These results establish one accepted mechanical increment on a coarse finite
square. Recovering Figure 5 still requires pressure-peak histories with load,
quadrature, mesh and domain convergence, together with the published exterior
boundary treatment or a quantified controlled boundary limit. Preserve the
current single-increment evidence at its stated scope.
