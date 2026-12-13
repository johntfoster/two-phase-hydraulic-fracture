# Controlled small-opening pressure paths

The authority is `eq:ct-native-wl-scaling` and
`eq:ct-native-wl-limit-energy` in the active manuscript. The finite material
remains the sole constitutive law. A positive scale eta multiplies prescribed
pressure and its loading rate; each constituent fracture energy is multiplied
by eta squared. The elastic and mineral moduli, calibrated fractions and
masses, reference densities, regularization lengths, degradation functions,
geometry, mesh, displacement order and exterior modes remain fixed.

For these mechanical pressure-bath fixtures, solid A and water are present;
solid B and gas are fixed absent. The parent phase-volume rules supply the
exterior coefficients. They do not change with eta. The prescribed affine
exterior displacement scales with pressure, and the exterior perturbation
energy scales quadratically with displacement.

Compare displacement divided by eta and pressure divided by eta at the same
load parameter. Compare the damage profile directly. The pressure-transform
potential contains a term linear in pressure from the initial water volume;
remove that term before comparing potentials divided by eta squared. Stored
energy and its pressure-dependent source work must use the actual scaled
constituent toughness, not the baseline value in an unscaled audit.

Prepare each initial crack independently with the scaled finite material.
The exponential profile remains a solver guess. At zero pressure, the current
crack-gradient metric can produce a small finite deformation during preparation;
the small-opening limit removes this higher-order contribution. A prepared
state from a different toughness is not the same equilibrated initial data.

`prepare_scaled_circular_crack.py` changes only constituent toughness in the
existing prepared-crack input template. `pressure_case_data.py` supplies the
scaled data to the independent scalar-potential auditors. The pressure loading
driver receives the explicitly scaled pressure rate and retains the native
prepared checkpoint. Every case records eta in `opening_scale` and binds its
input and saved fields. The eta = 1 template must be byte-identical to the
existing input; the other template changes must be confined to toughness.

This study tests an asymptotic ordering, not a replacement small-strain solid.
Fixed-eta spatial and pressure-step convergence are separate requirements.
Near a bifurcation, compare a resolved pressure bracket and the full profiles;
pointwise convergence of a smooth constitutive law does not by itself locate
a discrete propagation event. Source assumptions and missing Figure 5 data
remain those recorded in `figure5-prepared-pressure-protocol.md`.
