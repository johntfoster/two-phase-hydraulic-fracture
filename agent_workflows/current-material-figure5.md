# Current-material prescribed-pressure crack control

`validation/reference_model/wilson_landis/pressurized_explicit_grain.py`
ports the mechanical Figure 5 fixture to the current one-solid material.
It retains the original geometry, opening constraint, quadrature, load steps
and nonlinear tolerances. The input transformation removes the unused solid
entries, uses solid/gas/water reference-density order and sets explicit
`beta_s=0`. Reversing these transformations must recover the original input
exactly. The historical generator and its evidence remain unchanged.

The material and its derivatives trace to
`eq:ct-damaged-grain-compliance`, `eq:active-constituent-piola` and
`eq:active-constituent-damage-force`. Aggregate mechanical equilibrium uses
`eq:ct-total-momentum`. Displacement is quadratic. Pressure is prescribed
uniformly through the opening-control constraint; this mechanical fixture
solves no fluid mass balance or fluid velocity. It does not replace centered
EG pressure/saturation transport in the hydraulic benchmarks.

The driver uses the frozen finite-compliance executable and records actual
MPI ranks and loaded libraries. Its port manifest binds the generator,
formatter, integration rule, new driver and input. It has no restart option;
initial data belong to the fresh fixture.

The first setup attempt stopped before MPI launch because its manifest
looked for the integration-rule source in the wrong directory. Its source
and generated input are preserved by
`explicit-grain-figure5-coarse-prefix-r1-bootstrap-failure.json`.
The corrected `explicit-grain-figure5-coarse-prefix-r2` completes one loading
step at scale 0.01, half-length 5, spacing 1 and square extent 16. These coarse
controls establish execution of the current interface, not mesh convergence
or a source pressure peak.

`verify_explicit_pressurized_domain.py` requires successful execution,
explicit zero compliance, one-solid metadata and intact source bindings.
It then applies the independent zero-compliance mineral-volume oracle at
every saved state's executed volume/face points and separate corners. The
oracle's unused second-solid values are zero; its retained scalar mineral
equation is the same zero-compliance specialization. The new wrapper records
the current execution binding separately from the historical oracle's output.
The coarse prefix has minimum sampled pore fraction 0.0009999483925591246;
the maximum independent scalar-root difference is 1.23e-15 or less.

Before accepting pressure peaks, establish independent mechanical equilibrium
and damage KKT checks, load-step and quadrature convergence, and mesh and
domain convergence. The square clamped boundary of an opening-controlled
fixture differs from the published circular exterior boundary. The current
prefix does not close Figure 5, establish propagation, or satisfy GOAL.md
item 9. Physical-compliance opening studies retain their separate execution
and audit sequence.
