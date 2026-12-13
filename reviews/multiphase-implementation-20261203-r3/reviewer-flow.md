# Independent simulated AI review — flow and numerical evidence

Scope: the current constituent implementation and completed coupled verification. This is an intermediate review, not final acceptance of GOAL.md or of the unfinished hydraulic-fracture benchmark suite. I read the frozen snapshot, its instructions and scientific scope, and the supplied prior-round disposition; I did not inspect other reviewers' reports or votes.

## Snapshot and evidence integrity

The SHA-256 of `manifest.json` is `ab916bf55ecf55940fbbcd2de4dddefa513782952a01f40542ef8ce140947bc7`, exactly the supplied identifier. I independently rehashed all 167 listed files: no missing files or mismatches. All nine receipt hashes and both binary hashes in `validation/evidence/reference-model/coupled-replay.json` match the snapshot. The five source bindings in `compiled-material.json` and all seventeen Python source bindings in `core-flood.json` also match. The frozen core-flood and closed-box input hashes match their receipts.

The executable digest is `a815e4140d07af7416dd337c999b6f4a87221372373f153bedfc8c4b0c9b2c1c`; the application-library digest is `b191eed8928a70857972c2c958a419c31ccab6c1d2c3407025a47e37bdf45760`. The current replay therefore addresses the earlier concern about receipts predating a rebuilt material. I checked the replay driver and its explicit before/after binary checks rather than relying on its descriptive scope string.

## Mathematical and implementation audit

**FE-R3-01 — intrinsic velocity and relative flux: satisfactory.** Locations: `sections/crack_flow.tex`, Eqs. `ct-flow-rate-potential` through `ct-flow-reference-weak`; `moose_app/src/materials/ADFractureFluidBalance.C:157–266`; `moose_app/EQUATION_MAP.md`. For the intrinsic closure, writing `q=phi*(v-vs)` gives `grad(v)=grad(vs)+grad(q)/phi-q tensor grad(phi)/phi^2`. The implementation reconstructs this gradient in q form. Transforming a fluid test by `delta(v)=delta(q)/phi` gives the additional local term `-J*T*grad(phi)/phi`, with `T=sigma_visc/phi`; this term is present. The velocity form retains both `-J*phi*p*F^-T` and `-J*p*grad(phi)`. Pressure, drag and reference mass-flux normalizations are consistent. The manuscript explicitly restricts the intrinsic q form to smooth positive fractions or the zero-shear Darcy reduction and uses continuous intrinsic velocity for discontinuous reconstructed fractions. It does not silently treat a continuous q divided by an EG fraction as an H1 velocity.

**FE-R3-02 — aggregate work and heating: satisfactory.** Locations: `ADFractureFluidBalance.C:238–266`; `moose_app/src/kernels/ADFractureMixtureMomentum.C:42–56`; `sections/crack_flow.tex`, Eqs. `ct-flow-viscous-power` and `ct-flow-viscous-dissipation`. The aggregate row receives `J*sigma_visc*F^-T`, including the fluid fraction. Intrinsic heating is `phi*T:D`, which is nonnegative. The moving-skeleton fixture includes the corresponding aggregate viscous work. The separately named Wilson–Landis option uses its own flux-gradient shear and is not substituted for the active intrinsic closure. These checks concern isothermal mechanical dissipation; they do not establish a solved thermal transport equation.

**FE-R3-03 — face work and conservation: satisfactory.** Locations: `sections/reference_equations.tex:325–362`; `moose_app/src/dgkernels/ADFracturePressureFractionFace.C:26–35`; `ADFractureEnrichmentFlux.C:26–35`; `moose_app/src/bcs/ADFractureOpenMassFlux.C:27–30`. The pressure-fraction correction has the stated minus sign. Its two half contributions add on continuous velocity DOFs; using a test jump here would incorrectly cancel it. With a common conforming cofactor normal, the remaining interface pressure force is the average-fraction central gradient. The mass flux is a common outward reference volume flux times upwind intrinsic density, with opposite signs on neighboring cells; the open-boundary sign agrees with the volume coefficient. Separate backward Euler masses are reconstructed before differencing, rather than replacing their rates by fixed storage coefficients. The core-flood audit includes the equal-and-opposite saturation jump flux in the phase budgets.

**FE-R3-04 — independent references and claim boundaries: satisfactory.** Locations: `validation/reference_model/buckley_leverett.py`, `verify_core_flood.py`, `fixed_channel.py`, `closed_box.py`, `verify_damage_history.py`; `sections/verification.tex`; `validation/verification-matrix.md`. The Buckley–Leverett reference solves the tangent-shock condition and fan inversion independently of the FE residual. Its pressure quadrature follows the total mobility. The channel references follow the intrinsic phase-fraction-weighted Poiseuille law and the finite-drag Brinkman solution. The box solves fixed phase masses independently and differentiates the constrained stored energy for its power comparison. Damage uses scalar minimization with the current-volume viscosity factor, agreeing with `rate_weight=fracture_J` in `ADFractureWeakBalance`. The manuscript reports the completed checks and keeps propagation and Figures 1–11 pending.

## Independent execution

I copied frozen sources and binaries to `/tmp/r3-flow-review-l3jdhi0t`, restored execution/write permissions only on that copy, and supplied the existing pinned MOOSE environment and framework data directory. The executable has a build-tree RPATH; its resolved application library was separately hashed and was byte-identical to the frozen library before and after replay. No snapshot file was changed.

The following replay checks passed:

- `fixed_channel.py`: all ten cases, including dilute/pure fluids, aperture scaling, finite-damage drag/shear blend, and variable-fraction moving-skeleton work. The latter defects were approximately `1.18e-15` for gas and `1.90e-14` for water.
- `verify_pressure_fraction_face.py`: corrected patch has zero flow; omitted-face control gives total artificial heating `0.050625`. Independently, the jump load has magnitude `0.3*0.5=0.15`, the longitudinal deviatoric stiffness of each two-half-domain problem is `(4/3)*2*mu`, and summing `0.15^2/((4/3)*2*mu)` for viscosities `0.2` and `1` gives `0.050625`.
- `closed_box.py --jacobian`: fixed-mass reconstruction, aggregate power/heating and the full assembled Jacobian checks passed.
- `verify_damage_history.py`: growth, irreversible unloading and current-volume viscosity passed against scalar minimization.
- `verify_oblique_channel.py`: both fluids passed all four aligned/oblique mesh patches.
- `verify_core_flood.py`: all 16/32/64-cell runs passed and reproduced the frozen saturation L1 errors exactly (`0.05382678415943785`, `0.03157785034013054`, `0.018084075190801165`). Maximum elemental mass-rate defects were `8.19e-16`, `1.75e-15`, and `3.14e-15`, respectively. Breakthrough converged toward the independent reference `0.7193080754055566`.

## Required changes

None established within this intermediate review scope.

## Optional future coverage

**FE-R3-O01 — general deformed 3D interface patch.** Locations: `validation/reference_model/verify_pressure_fraction_face.py`, `verify_oblique_channel.py`, and `closed_box.py`. The present interface patch uses identity deformation, the oblique tests change mesh geometry, and the coupled box uses homogeneous planar deformation. A future manufactured patch with non-diagonal 3D deformation, discontinuous reconstructed fractions, and a nonconstant pressure trace would exercise their combined cofactor/face coupling. This is additional coverage, not a demonstrated defect or a condition for the present intermediate acceptance.

The remaining hydraulic-propagation comparisons, editorial cycles and fresh final review remain open under GOAL.md. This verdict applies only to the frozen intermediate implementation and completed constituent/coupled verification reviewed here.

ACCEPT
