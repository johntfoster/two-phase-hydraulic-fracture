# Frozen static search-direction diagnostic

Use the same finite-deformation material, static displacement/damage rows,
physical grain compliance and temporary numerical merit as the fourth search.
Their manuscript equation traceability is retained in
`validation/prototypes/static_energy_merit_r4/TRACEABILITY.md`.

At the initial Newton state, compare the supplied Newton direction, its
reverse and the positive diagonal metric gradient direction. Record raw
energy-gradient work and assembled tangent curvature. Separately project each
trial at four lengths, evaluate its actual work, curvature and existing merit,
and restore the initial residual and merit before deliberate termination.
A positive diagonal metric does not establish positive physical curvature.
No update is accepted. This is a diagnostic of the original initial state,
not a reconstruction of the unsaved terminal Newton state or an equilibrium.
