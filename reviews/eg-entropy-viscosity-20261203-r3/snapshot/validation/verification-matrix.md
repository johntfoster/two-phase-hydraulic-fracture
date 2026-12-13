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
| Buckley–Leverett convergence and elemental mass | `reference_model/verify_core_flood.py`; `core-flood-eg-ev.json` | Parent centered EG/entropy-viscosity passed at 16/32/64 cells: saturation L1 errors 0.05376/0.03028/0.01701; accumulated phase-mass defects below 3.7e-14 and elemental rates below 1e-11. Raw saturation bounds passed; independent viscosity reconstruction below 2.1e-15 |
| Entropy detector and accepted-state coefficient | `reference_model/verify_entropy_detector.py`; `entropy-detector.json`; core-flood audit | Exact affine source cancellation, nonzero unresolved residual and stationary saturation-jump signals passed; full inventory/facet coefficient independently reconstructed |
| Intrinsic Brinkman numerical pressure and transport scale | `reference_model/verify_brinkman_transport.py`; `brinkman-transport.json` | Nine operator cases passed: independent Fourier-rate Hessian and saturation-response differentiation; Darcy/open/dilute limits, deformation and rotation |
| Q2-velocity/EG-pressure mixed PDE | `reference_model/verify_brinkman_eg_mms.py`; `brinkman-eg-mms.json` | 4/8/16 meshes converge in Darcy, Brinkman and Stokes limits; independent element mass and aggregate power include numerical pressure work |
| Shared physical point injection and entropy source | `reference_model/verify_point_mass_source.py`; `point-mass-source.json` | Interior/face/vertex sources conserve mass and reproduce detector source on one and two MPI ranks; omitted-source negative control retained |
| Fully coupled EG/EV transport Jacobian | `reference_model/verify_eg_transport_jacobian.py`; `eg-transport-jacobian.json` | Smooth finite-strain, fixed-damage case passed; maximum defect 2.14e-8, nonzero pressure/saturation jumps and viscosity |
| Evolving-damage intrinsic fracture transport | `reference_model/fracture_injection.py`; `reference_model/verify_fracture_transport.py`; `fracture-eg-ev-mass.json` | Water-only and gas–water 20-step smoke cases passed; independently reconstructed actual masses and complete element numerical phase ledgers. Longer loading and propagation remain open |
| Intrinsic Poiseuille fraction sweep and pure fluids | `reference_model/fixed_channel.py`; `fixed-channels.json` | Ten cases passed; includes both pure fluids and finite-damage Brinkman blend |
| Variable-fraction aggregate work/heating | Same fixed-channel suite | Moving-solid and both phase work identities passed; defects below 2e-14 |
| Constant-pressure discontinuous-fraction patch | `reference_model/verify_pressure_fraction_face.py`; `pressure-fraction-face.json` | Zero flow with face term; missing-term negative control gives predicted artificial heating 0.050625 |
| Coupled moving-solid two-fluid box | `reference_model/closed_box.py --jacobian`; `closed-box-velocity.json` | Mass conservation, independent 0D reference, aggregate viscous energy balance and full Jacobian passed |
| Damage evolution and irreversibility | `reference_model/verify_damage_history.py`; `damage-history.json` | Passed against independent scalar minimization; growth and irreversible unloading |
| Oblique/bent channel geometry | `reference_model/verify_oblique_channel.py`; `oblique-channels.json` | Both fluids passed aligned/oblique nonorthogonal-mesh patches; propagating geometry remains separate |
| Wilson–Landis Figures 1–11 with the new finite solid law | Fresh matched benchmark inputs | Pending |
| Scientific review and three editorial cycles | GOAL.md acceptance gates | Pending; first multiphase round required one traceability-label correction |
