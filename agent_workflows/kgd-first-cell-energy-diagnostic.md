# Loaded first-cell damage energy

The independent control in `diagnose_kgd_first_cell_energy_r1.py` separates
the unloaded Q1 interpolation floor from the measured loaded profile. It uses
a uniform semi-infinite line, identity deformation and unit mineral volume.
It does not bound the actual coupled finite-deformation fracture energy.

For nodal damage values d0 and d1, the first element contributes

    c(d0^2+d1^2)+t d0 d1,
    c=h/(3 ell)+ell/h,  t=h/(3 ell)-2 ell/h.

The minimum energy of the remaining discrete tail is alpha d1^2, with
alpha=sqrt(1+h^2/(12 ell^2)). The unconstrained first-node ratio is
r=-t/[2(c+alpha)]. The energy of the first pair followed by its optimal tail
is alpha d0^2+(c+alpha)(d1-r d0)^2. Independent finite-line tridiagonal
solutions verify the energy and first-node value for h=0.2,0.5,1 and ell=2.

At the current coarse spacing h=0.5 and ell=2, alpha=1.00260078 and r=0.77829033.
Thus unloaded interpolation alone adds about0.26%. At the late endpoint,
the measured middle-wake d0=1 and d1=0.99050140 give an idealized first-pair
plus optimal-tail energy1.23163839, compared with the unloaded minimum1.00260078.
This local strip calculation and the separately measured whole-crack
energy1.2180352 have different spatial scopes and are not expected to agree
exactly. Their comparison identifies the loaded profile as the quantity
requiring refinement; it does not prove a mesh defect or justify a correction
to nominal fracture toughness.

Continue the corrected exact-history coarse/fine comparison. Compare d1,
the tail offset, offset divided by h and the independently measured deformed
spacing at matched stages. A persistent finite-width loaded region under
refinement would require a different explanation from a width proportional
to h. Later matched stages remain necessary to resolve the late pressure gap.
Keep these diagnostics separate from physical opening and gate9.

Evidence: `validation/evidence/reference-model/KGD-first-cell-energy-diagnostic-r1.json`.
No material, solver setting, benchmark target or canonical figure was changed.
