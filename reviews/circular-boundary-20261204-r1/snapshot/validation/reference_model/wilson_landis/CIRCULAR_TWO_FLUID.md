# Curved-boundary gas–water verification

The test uses the sole finite material with fixed absent A/B solids,
identity deformation and two present fluids. It solves each intrinsic
velocity, CG1/P0 pressure and saturation, separate backward Euler phase
masses, and the parent centered EG/entropy-viscosity rows. Each fluid has
its own face-constant normal reaction. No exterior numerical phase mass
flux is applied, and tangential traction remains natural.

Reference intrinsic densities are one. The default gas/water bulk moduli are 1/10, viscosities 0.2/1, and capillary
curvature 0.1 in the recorded code units. Initial gas saturation is the CG1
interpolation of 0.25+0.02(1-r²/256)². The body force per phase volume is
0.01(-y,x)/16. There are no reactions, phase appearance or gas–water drag.
These are short verification cases, not Wilson–Landis fracture comparisons.

From the verified MOOSE environment, use fresh evidence names:

```sh
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 validation/reference_model/wilson_landis/circular_two_fluid.py --name local-curved-gas-water --app moose_app/four_phase_fracture-opt
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 validation/reference_model/wilson_landis/verify_circular_two_fluid.py local-curved-gas-water --name local-curved-gas-water-audit --require-negative-controls
```

`--cells 4` refines the mesh, `--dt .005` refines time, `--ranks 2` enables
MPI, and `--end .02 --jacobian` tests the coupled transient matrix before
and after a nonzero entropy viscosity has been prepared. The separate
`--incompressible --amplitude 0` case checks the uniform-fraction limit.
Initial scalar integrals are requested explicitly. Bulk integration and
all detector objects are restricted to the volume block of the single mesh.
Apply a library preload only to solver ranks, not to the MPI launcher.

The independent auditor reconstructs curved geometry, true CG1 corner
degrees of freedom, P0 enrichments, phase densities, storage and both fluid
fluxes. It checks every cell and continuous mass row, phase inventories,
gauge sources, normal-volume-flux moments, intrinsic heating and momentum
work. Interior faces are evaluated from both sides. The gas artificial
flux is included in both total and gas rows; subtracting them leaves the
water equation. The continuous-row adjoint is included.

The entropy check uses a weighted affine fit of the complete physical gas
mass flux, the cell and facet residuals, same-state raw entropy spread, and
the directional first-order viscosity cap. Each solve uses the viscosity
saved at the preceding accepted time. The detector differences reconstructed
phase inventories. Its arithmetic must remain distinct from the stable
product increment used to verify the PDE storage row. The original uniform
check confused these two operations and failed; the corrected reference
passes the unchanged 2e-7 gate on exactly the same saved simulation states.
Those earlier failures and their source versions remain preserved.

Chemical work uses the finite fluid EOS chemical potential
K_f log(1+p_f/K_f), with its incompressible p_f limit. Stored energy contains
both fluid compressibilities and the capillary energy. The backward Euler
energy defect is measured as endpoint mass-chemical power minus the
stored-energy rate. Numerical pressure and entropy-diffusion work are
reported separately; signed numerical work is not physical viscous heating.
Exact weak momentum work is checked independently of this finite-step
chemical-energy diagnostic.

The recorded six cases pass separate mass/work and entropy checks. The
largest cell mass residual is 1.45e-13; global inventory errors are below
2.85e-14. The full transient Jacobian error is below 5.55e-9. Two-rank field
errors are below 2.15e-13 after scaling. The uniform-fraction limit recovers
the independent pure-water field within 1.31e-15, with the expected inverse
viscosity scaling for each intrinsic fluid velocity. Four negative controls
reject missing frozen-state, continuous-adjoint, fraction-face and boundary
pressure work terms.

The latest immutable runner is `.agent-runtime/circular-two-fluid-cohort-r3`;
the compiled app remains `.agent-runtime/normal-flow-boundary-cohort-r3`.
See `circular-gas-water-boundary-comparison-r2.json` and the corresponding
standalone PDF under `build/reference-model/wilson-landis/`. Weak normal-flux
convergence is measured explicitly. Moving-solid phase/chemical work,
combined circular exterior work, further source-specific accuracy checks and
independent scientific acceptance remain open before fracture-figure use.
