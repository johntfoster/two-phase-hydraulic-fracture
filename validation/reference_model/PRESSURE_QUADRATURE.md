# Constant-pressure cancellation and quadrature

The controlling equations are `eq:ct-flow-brinkman`, the reversible pressure
traction/fraction forces and their existing centered fraction facet. No
pressure term or constitutive law is changed by these diagnostics. The paper
reports the results in `sections/two_phase_pressure_quadrature_checks.tex`.

For an identity map and a homogeneous intrinsic-velocity test eta, uniform
pressure contributes -p*int(phi*eta'+phi'*eta). This vanishes analytically.
The compiled fixed-state test uses phi=.4+.1*sin(2*pi*x), pressure1,
viscosity1, permeability.3, g_D=.4 and g_S=.6 on the unit interval. Quadratic
normal velocity has zero values at both ends. All other fields are prescribed.
Independent scalar finite-element assembly includes the normal deviatoric
viscosity coefficient4/3 and the phi-squared Darcy drag. It reproduces the
compiled velocities within4.4e-16. Three-, four- and five-point Gauss rules
and4/8/16/32-cell meshes expose the integration error. Nonzero velocities
are errors relative to the exact stationary state, not accepted physical flow.

A separate compiled check gives cellwise constant fractions.3 and.6 on the
two halves of the interval, using a monomial auxiliary field so the material
has distinct traces at their interface. The existing fraction facet balances
constant pressure exactly at the solver tolerance. Removing only that facet
gives maximum velocity0.1949909. Both source inputs and the negative result
are preserved. This verifies the need for the reversible facet contribution.

## Unchanged saved-state diagnostic

`diagnose_saved_constant_pressure.py` holds an actual completed fracture's
fractions and deformation fixed and assembles the phase-pressure contribution
with the momentum pressure replaced by one. The constitutive pressure used
to reconstruct that state is unchanged. A constant multiplier then gives
the reference-mean-pressure contribution to work on the actual relative
phase velocity. For homogeneous boundary tests this force vanishes with
exact integration, including fraction jumps. No new coupled state is solved.

The batch reconstruction uses the previously verified implicit fraction
gradient and exact affine-reference Hessians. Selected scalar reconstructions
agree within2.81e-13. A separate exact polynomial control has finite affine
deformation, piecewise-affine fractions and nonzero jumps. Free-row pressure
forces are below1.54e-15; omitting the facet gives0.0044. The empty-neighbor
guard changes none of the actual saved-state diagnostic records.

At the accepted physical fine first-injection state, the constant reference-
mean pressure contribution to work is3.60296e-13 with3 points per direction,
-4.89472e-17 with4 and8.74974e-19 with5. These are nondimensional diagnostic
values. The raw exterior relative-velocity maximum1.15e-24 is also recorded.
The result identifies integration sensitivity; it does not establish that
the same change has negligible effect on a coupled opening or pressure curve.

The pinned framework's `FEProblemBase::createQRules` defaults both volume
and face order to the requested order when separate orders are unspecified.
Thus the recipe's SEVENTH setting selects four-point volume and face Gauss
rules. A fresh same-library mechanical equilibrium and fluid inventory are
required for each coupled quadrature case. Existing FIFTH histories remain
separate baselines. Variable-residual Debug logging changes only output and
does not change preparation input bytes or solver tolerances.

All tests here isolate the active intrinsic-velocity pressure form. They do
not replace EG pressure/saturation transport, validate the entire hydraulic
history, establish physical crack walls or complete GOAL item9. The named
Wilson--Landis flow comparison retains its published correction and existing
evidence.
