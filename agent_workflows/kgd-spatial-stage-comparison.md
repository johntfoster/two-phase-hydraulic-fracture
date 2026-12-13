# KGD comparisons at saved stages

`compare_kgd_spatial_stages.py` compares two fully audited histories at
explicitly requested saved physical times. Use normalized times with
`--times`. The initial state is always included separately. Histories may
contain different intervening adaptive steps. A requested time must select
exactly one saved state in each history within the reported roundoff
tolerance. The reader rejects absent or ambiguous stages and performs no
time interpolation.

For each history, first run `verify_prepared_kgd_transfer.py` with a fresh
evidence name. This verifies the retained initial state against that mesh's
own preparation, including exterior modes, zero pressure and zero flux.
Supply those evidence names through `--coarse-initial-transfer` and
`--fine-initial-transfer`. The reader requires the two independent
preparations, identical physical coefficients and compiled library, and
identical kernel, face, scalar, boundary, bounds, material and variable
sections. It checks the six physical audits for both complete histories.

The common partition of the actual rectangular core grids preserves each
cell's EG pressure contribution. The reported quantities are displacement,
displacement increment from the independently prepared equilibrium, total
EG pressure, relative volume flux and damage. Three-point tensor Gaussian
quadrature is used on every subcell. The independent polynomial and shifted
pressure-jump control for this integration remains
`KGD-common-core-nonmatching-polynomial-EG-controls-r1.json`.

The stage-selection controls are
`KGD-adaptive-saved-stage-selector-controls-r1.json`. The full reader's
same-history control is
`KGD-adaptive-spatial-stage-reader-same-field-r1.json`, using the audited
coarse growth history at normalized times 0, 0.05002 and 0.15002.

For the first growth comparisons, use the complete coarse history through
0.15002 and each completed fine endpoint 0.05002 or 0.15002. Later shared
endpoints are 0.31002 and 0.51002. Record the two actual adaptive histories
alongside the discrepancies. Matching physical time does not match crack
length, and different temporal histories prevent attribution of the full
difference to the mesh alone. These diagnostics therefore supply neither
an isolated spatial convergence rate nor a passed temporal accuracy gate.
Matched crack-length profiles and the approximately eight/finer deformed
opening study remain separate comparisons.

For the prescribed-seed startup cohort, use
`compare_kgd_spatial_stages_r2.py`. It permits exactly one numerical input
difference: a constant lower bound of one on the starter boundary already
prescribed to have damage one. The global old-value lower bound and unit
upper bound must match exactly. All other compared equation sections remain
byte-identical. Each history must independently pass the unchanged exact
seed and full physical audits before comparison. This input equivalence
does not qualify a failed history.

`KGD-prescribed-seed-input-equivalence-controls-r1.json` binds the actual
original and revised fine decks and rejects nine mutations, including a
different seed value, variable, boundary, global bound or material section.
`KGD-prescribed-seed-spatial-reader-same-field-r1.json` verifies exact zero
differences for the revised reader at the saved coarse stages 0, 0.05002 and
0.15002. The original reader and all earlier evidence remain unchanged.
