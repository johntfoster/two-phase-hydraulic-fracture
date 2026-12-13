# Transient equivalent-solid reduction

The additive finite constituent law must preserve the response when one
solid is relabeled as two otherwise identical solid constituents. This is
an exact specialization of the active law, not a second mechanical model.
The relevant manuscript authorities are `eq:ct-constituent-energy`,
`eq:ct-two-fracture-terms`, `eq:ct-damage-force`, the reference phase masses
and the active intrinsic shear potential.

For the verification data, the one-solid calibration has reference fraction
0.8 and reference-volume moduli G=0.6 and K=1.2. The two-solid calibration
uses fractions0.4/0.4 and G=0.3/0.3, K=0.6/0.6. Both constituents retain
intrinsic mineral modulus K_s=3, reference density1, fracture energy0.0025,
length0.5 and degradation shape1.01. The fracture energy per current solid
volume is unchanged; it is already weighted by each constituent fraction
in the mixture energy.

Halving the calibration fraction and reference-volume K halves every term
of the constituent mineral equation, preserving its pressure-connected
root. Halving G and K halves the drained energy and its tensile/compressive
parts while leaving their ratio unchanged. The two bulk contributions
therefore add to the original bulk energy. Their solid fractions add, and
the common fracture energy gives the same weighted crack force and
microstress. The fluid fractions, masses, flow coefficients and aggregate
stress are identical. This argument holds for admissible finite states;
the small startup deformation used below is a compiled transient check.

`verify_transient_solid_reduction.py` runs two pairs of fully coupled sealed
fracture fixtures: water only, and gas–water with initial gas
saturation0.1, injected gas mass share0.1 and capillary curvature0.02. All four use the same frozen9e library,
intrinsic shear, centered parent EG/entropy viscosity and quadratic
displacement. Each has16 cells and six accepted backward-Euler steps,
with dt0.005 through0.03. The finite source support has half-width1.5;
injection starts after the common physical time0.005. Reactions and phase
appearance are absent.

All nodal and element histories are compared, including pressure and
saturation enrichments, displacement, damage, fluid motion, phase masses
and accepted entropy diagnostics. The largest absolute saved-field
splitting difference is8.33e-17 for water only and3.69e-14 for gas–water.
Independent scalar energy histories coincide to printed arithmetic
precision. Actual four-phase versus single-solid scalar mineral/mass
reconstruction agrees with compiled cell inventories within3.61e-16.
Both global and complete cell phase ledgers pass: maximum global mass
defect3.55e-13 and maximum element phase-rate defect1.74e-11. Actual loaded
application-library mappings and source/output hashes are retained.

These are startup reduction checks, not mesh/time convergence, a Wilson–Landis
figure match or a large-deformation propagation test. Pressure and displacement
change, but damage remains at its initial constrained value in these short
runs. Growing-crack equivalence is not demonstrated by this fixture. Volume
quadrature points retain positive pore fraction; this scalar reconstruction
does not certify positivity between sampled points.

Evidence is `validation/evidence/reference-model/transient-equivalent-solid-reduction-r2.json`.
The first launch failed before MOOSE started because application preload
reached the wrapper shell before conda activation. Its source and receipt/log
bindings are preserved under
`.archive/20261203-previous-work/transient-solid-reduction-driver-versions/r1/`.
The corrected launch applies the preload after activation. No constitutive
object, material parameter, physical residual or tolerance was changed.

A separate damage-evolution follow-up retains the same law and calibration
but uses injection rate1 and constituent fracture energy2.5e-5 in both
representations. This verification material is explicitly different from
the earlier startup material; it is not a fit to Wilson–Landis data. The
first higher-rate case with the original fracture energy completed but
failed the intended coverage gate because damage did not change. Its
source and result remain preserved under the growing-solid reduction r1
names. No acceptance tolerance was weakened.

Four new damage-evolution cases complete with positive volume-sample pore
fraction (minimum0.199951) and Jacobian (minimum0.999123). Nodal damage stays
in[0,1] and is nondecreasing at every saved step. Maximum growth is4.54671e-5
for water-only and3.63196e-5 for gas–water. The single-solid and A/B damage
histories are exactly equal in the saved arrays; the largest difference
across all fields is6.95e-14, in the entropy diagnostic. Independent scalar
energy histories differ by at most4.34e-19, and actual-constituent cell
inventories agree with compiled masses within4.17e-16. Global phase mass
and element phase-rate defects remain below6.57e-11 and1.36e-9.
These checks activate damage evolution but do not demonstrate resolved
macroscopic crack advance, large-deformation accuracy or mesh/time convergence.

The material-aware auditor is a separate copy of the existing finite-well
reconstruction, accepting explicit reference constituent data. Its mineral
root function is unchanged. Four earlier complete saved-field audits are
reproduced with zero difference. The scope retains this fixture's unit
reference densities, common degradation shape1.01 and intrinsic flow
parameters; it does not validate arbitrary material substitutions. For the
new cases it receives the actual single-solid or split-solid calibration
and fracture energy. A negative control using the old fracture energy
instead fails the independent inventory gate by3.56e-5 against the2e-10
tolerance, confirming that the changed material data cannot be silently
omitted from the reference reconstruction.

The new evidence is `transient-growing-damage-solid-reduction-r2.json`,
`configured-finite-well-auditor-regression-r2.json` and
`growing-damage-solid-reduction-history-and-negative-control-r2.json`.
No MOOSE object, constitutive equation, existing frozen application library
or running benchmark input was changed.
