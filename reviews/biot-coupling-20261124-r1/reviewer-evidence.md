# Evidence and exposition review

Snapshot ID: 79ac9ac19a76c0dfd3a3a96b14d86c8c5d19f682cf566d7c03ca9a83158fcf71.
I rehashed the manifest and all 57 listed payloads. All hashes matched.
The comparison source was the exact Biot manuscript at
revision 9e469c871ccf833287771e447b90761cc5c5ab03 and its constitutive
section matched SHA-256
95d84b7a27bc9d151f384e059dd4dd52a4bedb467b42b106165ba5f38d922bce.

## Findings

No required revisions.

- **BC-E01, optional.** The separable constitutive law and drag-only
  MOOSE implementation are scoped in Sections 9.2 and 9.2.2
  (verification.tex:33 and :160). Add the model description to the
  captions at verification.tex:153 and :209 if these figures or tables
  may be read outside that section.
- **BC-E02, optional.** The sentence after the reduced stress derivative
  (coupled_theory.tex, before the reference-acceleration display) could
  distinguish a local constitutive solve of solid intrinsic density
  from explicit recovery of the linear fluid EOS. The logarithmic
  mineral equation itself specifies the required local solve.

## Scientific evidence

The source mineral and distension energies, pressure equilibrium,
and exact elastic pressure-tangent formulas were checked against its
distention-mineral-volumetric-energy, verification-mineral-factors, and
poroplastic-biot-correction equations. The frozen multicomponent parent
MC_phase_pressure_specific_volume, MC_phase_legendre_transform and
MC_scalar_distension_stress_restriction provide the relevant pressure,
stress, and held-fixed conventions. Differentiation of the new
mass-specific energy with respect to intrinsic specific volume at fixed
skeleton deformation recovers the negative pressure, including the crack
energy contribution from current mineral volume. The scalar well-posedness
condition follows by differentiating the mineral residual with respect to
mineral volume. Independent symbolic reduction confirms the pressure
residual, drained reference-mixture normalization, and intact nonlinear
Biot pressure tangent.

I ran the frozen validation/check_matched_biot.py with Python 3.12.3.
It passed. The solid reference-energy derivative tests compare analytic
expressions with scalar-energy differences at fixed independent
arguments. The prescribed-pressure checks solve both mineral equations
and difference mixture stresses, exercising the spherical and phase-field
gradient contributions. The check also tests the Legendre potential's
pressure derivative and the exact intact source limit. The manuscript
limits the new evidence to local constitutive checks and attributes the
older finite-element results to the separable model. I found no
undefined-reference, box-overflow, or LaTeX warnings in the frozen build
log.

ACCEPT
