# Finite-step damage work in the fluid-energy audit

The continuous damage normal cone does no work on an admissible continuous
trajectory. With a backward-Euler endpoint reaction, a node that first reaches
full damage can contribute

\[
W_c=\sum_i(\lambda_{U,i}-\lambda_{L,i})
             \frac{d_i-d_i^{\mathrm{old}}}{\Delta t}.
\]

The independent nodal audit assembles both reactions from the energetic and
viscous damage rows. The constrained mechanical residual is the raw mechanical
residual plus W_c. Prescribed seed nodes are excluded. The primal, force and
complementarity gates must pass before the constrained mechanical and fluid
audits can be accepted.

The fluid ledger retains temporal chain, chemical-test projection, pressure
transport and source-projection remainders. Add W_c to both its raw energy
balance and its reconstructed balance through the corrected mechanical row.
Equivalently, retain -W_c explicitly on the remainder side of the original
raw balance. Leave physical dissipation unchanged. An algebraic energy identity
alone cannot establish the correct reaction sign; require agreement with the
independent constrained mechanical row.

`validation/reference_model/audit_fluid_damage_constraint_work.py` applies
this accounting to completed fluid and constrained mechanical audit receipts.
It checks immutable bindings, matched times, all original phase-mass and
mechanical gates, and a separate 1e-11 reconstruction/row comparison. It never
converts a failed nodal or mechanical ledger into accepted energy evidence.

The controls in `fluid-damage-constraint-work-controls-r1.json` use a first-hit
work of 4 and physical heating of 7. Omitted and reversed work fail against the
independent mechanical row. The settled-bound control has zero endpoint work.
These are algebraic controls, not time-convergence or propagating-crack evidence.

The current early water history has no new upper-bound node. Its queued fluid
and constraint audit can verify the zero-upper-event application. Growth
through new full-damage events and native-consistent time refinement remain
required before accepting the effect in a propagating physical crack.
