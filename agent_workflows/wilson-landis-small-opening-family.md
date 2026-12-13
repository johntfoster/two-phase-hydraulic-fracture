# Finite-material small-opening comparisons

The current family uses the sole finite-deformation material with explicit
`beta_s=0`, one incompressible water phase and the named Wilson--Landis flow
specialization, including its printed trace and published apparent-viscosity
correction. The controlling equations are `eq:ct-native-wl-scaling`,
`eq:wl-hydraulic-time-fields` and `eq:wl-hydraulic-data`.

The eta=0.1 toughness case supplements the existing eta=0.01 runs. At fixed
comparison data, G, K, K_s, reference porosity, phase viscosity, mesh and exterior
tangent remain fixed. Fracture energy scales as eta squared; pressure and
cutoff stretch minus one scale as eta; source rate as eta to the fourth power;
permeability as eta cubed; and time as eta to minus three. Compare displacement
and pressure divided by eta and flux divided by eta to the fourth power at
matched comparison times. Each eta requires its own equilibrated initial
state because the fracture-energy contribution to mineral pressure changes.

The eta=0.1 preparation is
`WL-toughness-h0p5-R160-eta0p1-preparation-r1-prepare`. Its independent input
scaling and equilibrium checks pass. The preparation-specific sampled-domain
check is `WL-toughness-eta0p1-preparation-admissibility-r2`. The preserved r1
audit log records an interface error: the loading reader requested fluid
velocity fields absent from a solid equilibrium output. No application rerun
or constitutive change was needed to use the correct preparation reader.

The gated full-range case is
`WL-toughness-h0p5-R160-eta0p1-energy-scale-r2`, with comparison endpoint3.5.
`circular_energy_scaled_iteration_control.py` applies the previously qualified
positive damage-row factor `max(old_scale,1e-5/Gc)` and iteration target12.
Physical objects and nonlinear tolerances remain unchanged. Independent
saved-state damage, phase-mass, domain and combined work checks are required
before accepting the loading trajectory. Iteration targets do not control
time-discretization error.

This coarse family uses core spacing0.5, radius160, a120-by-4 Cartesian core,
24 radial layers and four nonzero exterior modes. The source spacing0.2,
transverse-tail resolution, radius/mode effects, temporal accuracy and complete
KGD profiles remain separate gates. A preparation or input check is not a
source-figure comparison. These zero-compliance matched studies do not satisfy
GOAL items9--10, whose physical propagation cases require beta_s=1/K_s and
physical phase viscosities without the benchmark aperture correction.
