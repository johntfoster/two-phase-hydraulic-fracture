# Comparison of the KGD rectangular cores

`compare_kgd_spatial_core.py` compares matched accepted states only after
both histories pass the six physical checks. The inputs must use the same
material, loading, exterior model, time grid and solver tolerances. The
finer calculation must use its own equilibrated fields and exterior-mode
values, with a passed initial-transfer check. The finer input plan binds
the coarse source configuration without transferring its solution.

The comparison domain is the actual affine rectangular reference core,
currently [0,120] by [0,4]. Curved exterior cells are excluded. Both actual
core layouts are validated by `RectangularCore`. The integration partition
contains every horizontal and vertical edge from either mesh, with edge
coordinates rounded to twelve decimal places. Three-point Gaussian
quadrature in each direction integrates the squared differences of Q2
fields exactly on each common subcell. Pressure and damage retain their
Q1 values, and pressure retains its cellwise constant EG enrichment. This
partition prevents a finer-grid jump from being missed by quadrature on
the coarse cells alone.

Report the total displacement difference, the loading-induced displacement
increment relative to each mesh's own initial equilibrium, total EG
pressure, relative volume flux and damage. Retain the initial-state
differences separately. These are reference-core norms, not whole-domain
convergence measures. Two meshes and the early hydraulic control do not
establish a spatial rate, propagating KGD agreement or physical opening
resolution. Profiles through a propagating opening remain a separate gate.

The prescribed-field control
`KGD-common-core-nonmatching-polynomial-EG-controls-r1.json` uses distinct
grids, a common exactly represented quadratic displacement, and unit cell
pressure jumps at x=0.5 and x=0.4. It verifies the exact squared pressure
error integral 0.1, finer pressure norm squared 0.6 and polynomial norm
squared 83/36. The same-history control
`KGD-spatial-core-reader-same-field-r1.json` returns exactly zero field
differences at all three saved times. These controls qualify numerical
reading and integration; they do not verify hydraulic physics.

The comparison controller is
`.agent-runtime/detached-launches/KGD-spatial-core-comparison-r1-state.json`.
It observes the existing finer hydraulic producer and waits for its
terminal receipt and full audit suite. A failed producer or audit stops
the comparison; the controller starts no replacement solve. Its intended
output is `KGD-h0p5-vs0p2-short-core-comparison-r1.json`.
