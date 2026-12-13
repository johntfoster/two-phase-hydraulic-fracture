# Moving finite-solid gas–water disk

This fixture solves the active aggregate momentum, both intrinsic fluid
momenta, and the parent centered conservative EG/entropy-viscosity pressure
and saturation rows on one curved mesh. Displacement and intrinsic fluid
velocities are Q2; pressure and saturation are CG1 enriched by cell constants.
Each fluid has a separate face-constant normal reaction. Skeleton velocity
is the backward Euler displacement rate. Damage is fixed at 0.35. Reactions,
phase appearance, fluid inertia and direct gas–water drag are disabled.

The constituent data are `model.Data`, with capillary offset zero and
curvature 0.1. A and B retain different moduli, mineral moduli, densities,
fracture energies and lengths. All four fractions remain positive. The
independent scalar potential supplies the initial pressure root at identity
and uniform gas saturation 0.25. The circular exterior has radius 16 and four
nonzero even modes, with shear/bulk moduli 2/5. It represents an intact linear
exterior tangent; the interior material is the sole finite-deformation law.
An outward follower traction grows linearly to 0.001, with a 20% second
angular harmonic. This is a verification load, not a Wilson–Landis boundary.

The equation-to-object map is already established: aggregate momentum uses
`eq:ct-total-momentum` and `eq:active-constituent-piola`; the intrinsic fluid
law uses `eq:ct-flow-rate-potential` and `eq:ct-flow-viscous-stress`. The
normal field/constraint rows use `eq:active-normal-flow-field-row` and
`eq:active-normal-flow-constraint-row`. The conservative exterior uses
`eq:active-exterior-functional`, its field/modal rows and circle measure.
All integration and fluxes are in reference coordinates; fluid shear is
formed in current coordinates and pulled back. No new compiled object or
constitutive approximation is introduced by this fixture.

Run from the verified MOOSE environment with fresh names:

```sh
python3 validation/reference_model/wilson_landis/circular_moving_two_fluid.py --name moving-local --end .02
python3 validation/reference_model/wilson_landis/verify_circular_moving_work.py moving-local --name moving-local-work
python3 validation/reference_model/wilson_landis/verify_circular_moving_chemical.py moving-local --work moving-local-work --name moving-local-chemical
```

`--ranks 2` checks parallel assembly. `--jacobian` requests the full finite
difference matrix at each Newton iterate. The first iterate is at the
identity tension/compression switch; its selected generalized Hessian must
be distinguished from a classical one-sided matrix finite difference.
The later strained iterates have their own unchanged 2e-6 comparison gate.

The work auditor independently reconstructs the curved Q2 geometry, true
CG1 corner values, cell enrichments and backward Euler motion. It checks
separate global gas/water inventories, stored energy, current volume,
intrinsic reference heating, modal trace projection and aggregate weak
power. Solid energetic power comes from differences of the scalar potential.
The viscous part of aggregate power includes the full intrinsic stress
contracted with the skeleton gradient. The chemical auditor checks the
material differential identity with chemical potentials
`K_f/rho_f0 * log(1+pbar_f/K_f)`. It reports the finite-step energy defect
separately; that defect is not physical viscous heating.

The first work check incorrectly requested the absent INITIAL current-volume
postprocessor. The next reference used an incorrect exterior off-diagonal
matrix coefficient and failed the unchanged power gate. Both failed logs
and source versions are preserved. The corrected coefficient is
`G_e/R * (n+1-(n-1)/kappa_e)`, consistent with the manuscript and compiled
exterior. A saved-residual diagnostic independently confirmed the compiled
bulk power before that reference correction. No production residual,
constitutive parameter or tolerance was changed to pass the work check.

These short checks do not establish moving-cell/continuous mass rows, the
moving-state entropy detector, discrete chemical flux work or fracture
propagation. They also do not establish convergence in mesh, time, radius
or mode count. Those gates and independent scientific review remain open
before using this combined exterior in a published-figure comparison.

The serial, two-rank and Jacobian-probed runs complete at time 0.02. Maximum
separate reference-inventory error is 2.14e-14 and aggregate weak-power error
is 8.71e-14. The two-rank field difference is 8.35e-15. Omitting either the
intrinsic viscous contribution to solid power or the exterior work fails
the unchanged power gate at both accepted advances. Material differential
chemical-conjugacy errors are below 3.22e-12 locally and 1.52e-11 after volume
integration. The measured backward Euler chemical-energy defects are
1.05e-4 and 1.19e-4; they are not a physical heating claim.

The first full-matrix finite difference ratio at identity is 0.0039815 and
does not pass a classical derivative comparison. The four later strained
iterates have ratios between 4.48e-9 and 4.50e-9. Both the raw switch result
and the separate smooth-state gate are retained in
`circular-moving-gas-water-controls-r1.json`. These observations do not
establish a global classical tangent at the nonsmooth switch.
