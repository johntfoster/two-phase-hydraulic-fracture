# Active verification matrix

Every numerical receipt below belongs to the new reference-model law. Archived
runs provide historical evidence only. Final benchmark and review gates remain
open.

| Requirement | Active driver / evidence in `evidence/reference-model/` | Status |
| --- | --- | --- |
| Exact intact finite reference and Wilson–Landis constitutive limit | `reference_model/reduction/` | Replayed successfully after migration |
| Local elastic gradient and Hessian | `reference_model/check_local_hessian.cpp` | Passed; defects below 4e-10 |
| Compiled stress, crack forces, volumes, masses and calibration scaling | `reference_model/verify_material.py`; `compiled-material.json` | Fifteen cases passed; 3D, rotations, full damage and nonuniform fields included |
| Equivalent solids and absent fixed phases | Compiled material suite | Equal-material and calibration-rescaling defects zero |
| Volume FE Jacobian with EG pressure/saturation | `reference_model/verify_volume_jacobian.py`; `volume-jacobian.json` | Relative Frobenius defect below 6.4e-8 |
| Separate backward Euler material mass history | `reference_model/verify_storage_history.py`; `storage-history.json` | Passed; prescribed material history, not a coupled PDE test |
| Buckley–Leverett convergence and elemental mass | `reference_model/verify_core_flood.py`; `core-flood.json` | 16/32/64 cells passed; saturation L1 errors 0.05383/0.03158/0.01808; elemental mass-rate defects below 3.2e-15 |
| Intrinsic Poiseuille fraction sweep and pure fluids | `reference_model/fixed_channel.py`; `fixed-channels.json` | Ten cases passed; includes both pure fluids and finite-damage Brinkman blend |
| Variable-fraction aggregate work/heating | Same fixed-channel suite | Moving-solid and both phase work identities passed; defects below 2e-14 |
| Constant-pressure discontinuous-fraction patch | `reference_model/verify_pressure_fraction_face.py`; `pressure-fraction-face.json` | Zero flow with face term; missing-term negative control gives predicted artificial heating 0.050625 |
| Coupled moving-solid two-fluid box | `reference_model/closed_box.py --jacobian`; `closed-box-velocity.json` | Mass conservation, independent 0D reference, aggregate viscous energy balance and full Jacobian passed |
| Damage evolution and irreversibility | `reference_model/verify_damage_history.py`; `damage-history.json` | Passed against independent scalar minimization; growth and irreversible unloading |
| Oblique/bent channel geometry | `reference_model/verify_oblique_channel.py`; `oblique-channels.json` | Both fluids passed aligned/oblique nonorthogonal-mesh patches; propagating geometry remains separate |
| Wilson–Landis Figures 1–11 with the new finite solid law | Fresh matched benchmark inputs | Pending |
| Scientific review and three editorial cycles | GOAL.md acceptance gates | Pending; first multiphase round required one traceability-label correction |
