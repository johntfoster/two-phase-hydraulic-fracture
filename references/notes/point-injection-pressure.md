# Point injection and pressure refinement

The completed intrinsic water runs now separate temporal and spatial
sensitivity at the same physical source start and mass-rate history. Halving
the time step from .01 to .005 at n8 changes final source pressure by
0.00406%. Refining from n8 to n16 at dt=.01 changes it by 130.79%. All three
runs pass full phase and element mass ledgers. These observations do not
establish convergence; the spatial displacement and damage responses also
change substantially.

A simple limit explains why a finite pressure at an ideal point source is
not automatically a convergent observable. Consider stationary rigid material,
one incompressible fluid, constant permeability, no shear resistance, and no
reaction. Let `Q_w` retain its meaning as actual injected water mass per time,
and let `bar rho_w` be constant intrinsic water density. The relative volume
flux satisfies

\[
 \mathbf q_w=-\frac{\kappa}{\mu_w}\nabla p_w,
 \qquad \nabla\cdot\mathbf q_w=\frac{Q_w}{\bar\rho_w}\delta_{\mathbf0}.
\]

For a radially symmetric two-dimensional reduction, integration around a
circle of radius `r` gives

\[
 q_{w,r}(r)=\frac{Q_w}{2\pi\bar\rho_w r}.
\]

With pressure prescribed at radius `R`, Darcy's law then gives

\[
 p_w(r)=p_w(R)+\frac{\mu_w Q_w}{2\pi\kappa\bar\rho_w}\ln\frac{R}{r}.
\]

Pressure diverges as `r` approaches zero. A finite-element point value is
regularized by the discrete space, whose length scale changes with the mesh.
The arithmetic containing-cell source trace restores symmetry and removes
element-number dependence; it does not introduce a fixed physical well size.

This Darcy calculation does not identify the singular structure of the full
damaged Brinkman problem, or explain its displacement and damage sensitivity.
It shows why source pressure alone cannot certify mesh convergence. Pressure
at a fixed nonzero physical distance, fixed-size-source averages, damage and
displacement observables require their own refinement evidence.

The separate finite-size-source study holds its reference half-width .75
fixed as the mesh changes. Its source-weighted pressure is a different
physical observable and its forcing is distinct from ideal point injection.
The completed n8/n16/n32 water study still has mesh sensitivity in damage
and displacement. Gas-water n8 and n16 full audits pass; n32 has completed
its physical trajectory and its independent full audit is running. These fixtures must not be relabeled as
the published Wilson–Landis inlet without a matched injection-port definition.

Evidence: `water-injection-refinements-labeled.json`,
`arithmetic-water-n8-fixed-start-time-sensitivity.json`,
`arithmetic-point-water-n8-n16-spatial-sensitivity.json` and
`finite-well-water-n8-n16-spatial-sensitivity.json` under
`validation/evidence/reference-model/`.
