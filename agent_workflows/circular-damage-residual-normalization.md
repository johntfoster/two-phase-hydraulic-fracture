# Circular-crack damage residual normalization

The circular mechanical verification uses the active finite-deformation
material with explicit zero fully damaged grain compliance. Pressure is
spatially uniform and controlled by a scalar load; the fixture solves no
fluid mass transport. Its opening constraint and pressure-dependent exterior
column are documented in `circular-opening-control-pressure-coupling.md`.

The first native opening replay, `circular-opening-known-pressure-replay-r1`,
failed the existing absolute field comparison tolerance of 5e-11. The damage
difference was 1.4086283132985766e-7. Displacement, pressure and exterior modal
differences were smaller. Preserve that failed comparison as accuracy
evidence; its successful work checks do not establish field parity.

The fresh family uses a damage residual multiplier of 1/Gc in the fixture's
reference units, replacing the previous opening-scale multiplier. For
Gc=9.375e-11, the multiplier is 10666666666.666666. This positive constant
leaves the stationary equations unchanged and changes their numerical
weight in the nonlinear solve. The material, mesh, physical loads, nonlinear
tolerances and field-comparison tolerance remain fixed. It increases the
accuracy required of the damage force under the absolute nonlinear tolerance;
it also changes nonlinear merit and iteration costs.

`circular-energy-normalized-preparation-r2` supplies a new native equilibrium
for both paths. The prescribed-pressure history and its opening-controlled
replay have two loaded states, at times 1.01 and 1.02, after preparation at
time 1. Their largest field or exterior modal difference is
1.2399890142456016e-13. Native transfer, opening constraint, raw damage bounds,
sampled pore admissibility, equilibrium and independent work checks pass.
The work reader uses the actual recorded damage multiplier when reporting
the scaled inactive damage residual.

The pressure path takes 43 and 36 Newton iterations; the opening replay takes
27 and 18. These results establish the two-step comparison at the recorded
tolerances. They do not establish a pressure peak, load-step convergence,
mesh convergence, complete Wilson–Landis recovery or physical-viscosity flow.
The consolidated receipt is
`validation/evidence/reference-model/circular-energy-normalized-opening-continuation-gate-r1.json`.

For longer opening histories, use `load_adaptive_circular_opening_r2.py`.
It places `dtmax` under `Executioner` and disables abbreviated wrapper options
so that the underlying driver's `--dt` remains distinct from `--dtmax`.
The first adaptive attempt stopped during input validation before a solve;
retain its input, log and execution receipt. Audit completed longer histories
for native continuity, opening constraint, raw damage bounds, pore domain and
work before interpreting pressure maxima. Measure damage growth and require
load, mesh, quadrature and exterior convergence for a figure comparison.

Physical opening studies remain separate: use beta_s=1/K_s and physical phase
viscosities, then satisfy GOAL.md items 9 and 10. The zero-compliance
mechanical fixture supplies no evidence for their propagating flow range.
