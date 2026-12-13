# Physical opening study with a more compliant skeleton

This additional illustrative case uses the sole finite-deformation material
and changes the prescribed drained skeleton moduli to G=1MPa and K=2.5MPa.
The mineral modulus remains K_s=30GPa, with beta_s=1/K_s throughout damage.
The physical water viscosity remains0.001Pa s, the water bulk modulus2.2GPa,
and the reference solid fraction0.8. Other physical data are explicit in
`validation/reference_model/cases/physical-compliant-skeleton-water-r1.json`.
These inputs are illustrative rather than calibrated material data.

The purpose is to test flow through larger finite openings at physical
viscosity. The stiff-solid normal8/16 studies continue with their original
data and remain part of the verification record. This additional case does
not verify their unresolved opening range or any Wilson--Landis figure.

Use scales L=1mm, P=1MPa, T=1s and density1000kg/m3. The normalized mineral
compliance is1/30000. The initial water-only preparation uses24 quadratic
elements per direction, the existing fixed starter, no imposed pressure and
its own relaxed damage and displacement. The centered EG/EV production
recipe and scalar-last variable order are retained for subsequent loading.
The first task is preparation equilibrium and sampled pore admissibility,
followed by a short loaded history with complete independent balances.

For subsequent water loading, normalized rate0.01 corresponds to
1e-5kg/(m s), or1e-8m2/s per unit thickness. Source support is the existing
0.75mm half-width aligned with the24-cell mesh. Measure the opening and
localization independently before selecting the normal8/finer meshes.
Do not count the coarse mesh as opening-resolution evidence. Propagation,
matched-stage transverse velocity and flux profiles, conductance where
applicable, and near-tip resolution limits still require verification.
Capillary gas--water loading follows the water study with separately recorded
fluid inventories and capillary data.
