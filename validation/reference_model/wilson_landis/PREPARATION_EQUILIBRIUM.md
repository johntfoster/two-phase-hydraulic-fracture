# Independent circular preparation equilibrium

`verify_circular_preparation_equilibrium.py` audits a completed zero-pressure
one-solid circular KGD preparation. It reads the actual QUAD9 reference maps,
Q2 displacement, Q1 damage and scalar modal amplitudes from the bound Exodus
file. Three-point volume and face rules match the preparation deck. No new
constitutive branch, field projection or residual tolerance is introduced.

The independent scalar-potential envelope derivative assembles displacement
and both local and gradient damage rows. Boundary assembly includes the
conservative circular exterior traction and its modal self stiffness, with
the polar circle measure and the same explicit zero remote state. Symmetry
constraints and the fixed starter are removed from free equilibrium rows.
Damage satisfies the 0/1 preparation bounds; loading irreversibility begins
from this equilibrated state. This is stationary equilibrium, not a proof of
global minimality or subsequent propagation.

The original eta=.01 preparation passes. Maximum displacement and modal
residuals divided by eta are4.77e-14 and7.10e-25. The damage KKT defect divided
by reference-mixture fracture energy Gc is3.37e-15. Omitting either local
or gradient damage contribution gives0.0981, above the unchanged1e-4 gate.
Independent and compiled reference energy differ by2.71e-15 relative.
The actual preparation uses row scaling100 for displacement/modal rows and
10000 for damage. Its printed absolute solver tolerance alone is therefore
not a measure of unscaled damage equilibrium. There is no demonstrated
preparation accuracy defect in this case.

Reproduce with a fresh audit name inside the verified MOOSE environment:

```sh
python3 validation/reference_model/wilson_landis/verify_circular_preparation_equilibrium.py circular-kgd-hydraulic-eta0p01-two-step-r1-prepare --name fresh-circular-preparation-audit
```

These data qualify the initial state used by the short circular regression
and its ongoing long trajectory. They do not establish full Wilson--Landis
figure recovery, MPI field equivalence, physical-aperture resolution or a
matched large-domain propagation result. The published apparent-viscosity
correction is retained in the loading branch.
