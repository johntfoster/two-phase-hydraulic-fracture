# Maintained intrinsic-velocity pressure work

The maintained app now contains the complete equivalent pressure evaluation:
`ADFracturePhasePressureGradient`, `ADFracturePressureJumpFace`,
`ADFracturePressureExteriorWork`, and the optional gradient property in
`ADFractureFluidBalance`. Select the volume, interior-face and exterior terms
together. The equations and AD/FE dependencies are recorded in
`validation/intrinsic_pressure_work_maintained_traceability.yml`.
The historical experimental map and derivation note retain their original
bytes because earlier scientific records bind them.

This port changes the finite-quadrature evaluation of reversible pressure
work. It introduces no constitutive model, phase conversion, mass flux or
stabilization. The existing relative-flux and named Wilson–Landis benchmark
pressure paths retain their original evaluation. The intrinsic relative-flux
viscous test still requires its fraction-gradient term. An input may disable
fraction-gradient evaluation only after removing every consumer; the
existing runtime guard remains active.

The frozen maintained-source build and fresh row, derivative and independent
work checks pass. The two-cell variable-pressure row difference is 2.08e-17
at the highest tested quadrature. Every state column passes its finite-
difference test. Missing-face and missing-exterior controls remain rejected.
The new library also passes fully audited 8-by-8-cell water and capillary
controls under both pressure evaluations. Field differences are 2.04e-13
and 4.11e-12, below the unchanged 5e-11 gate. These are coupled implementation
controls, not propagating-crack or opening-resolution validation.

Both controls use the explicit SI data in
`validation/reference_model/cases/vi-capillary-physical-data-r1.json`.
The capillary curvature is 100000 Pa throughout matrix and fractured material;
it is not degraded by damage. The gas case starts at saturation 0.25 with
unequal intrinsic densities. Both-phase entropy viscosity uses the same
accepted-state maximum and opposite artificial volume fluxes, each with its
own density. The nonzero artificial total-pressure mass-flux divergence
reaches 0.000343875 in the reported nondimensional units. Gas and water cell
mass-rate defects remain below 8.41e-15 and 3.18e-14. Mechanical and phase-work
audits retain their original 2e-6 gates.

The usable fresh app is
`.agent-runtime/maintained-pressure-work-source-r1/moose_app/four_phase_fracture-opt`.
Supply its path with `--app` to the existing prepared pressure-gradient
entry points. Their default historical cohort is not updated by the port.
`prepared_capillary_intrinsic_pressure_gradient.py` enforces positive
capillarity for two present fluids. `prepared_intrinsic_pressure_gradient.py`
provides the pure-water reduction. These generators use closed, clamped
controls; moving-wall replay has separate qualification requirements.

The main CB, F79, 69, 9bb and earlier frozen source-build binaries remain
unchanged. The current KGD and physical-water histories keep their recorded
libraries. No old execution, review or figure is relabeled as this fresh
build. The source-only predecessor, build and control receipts are preserved
separately; the canonical manuscript and figure bindings are unchanged.

The saved main KGD history also has a new pressure/energy diagnostic:
`KGD-main-pressure-damage-energy-r1.json`. Its endpoint inlet-to-mean pressure
difference over the first 80% of the crack is 2.05e-8 in sigma0 units, and the
selected benchmark closure's heating is 6.72e-7 of source power. The damage-
regularization energy divided by nominal Gc and half-damage contour length
is 1.214; its late incremental counterpart is 1.242. These are energy-component
and contour observables, not calibrated critical toughness. The reference-
metric/unit-mineral evaluation differs by about 4.95e-7 relatively. Keep Gc
unchanged. Matched mesh/time studies must distinguish damage representation,
diffuse-tip/wake effects and history before attributing the pressure gap.
The original physical opening and near-tip resolution gates remain outstanding.

The capillary gradient case also passes an exact-input two-rank replay and
all independent phase mass/work/domain/damage ledgers. Its maximum field
difference from the serial result is 7.49e-14 at the unchanged 5e-11 gate.
See `maintained-pressure-capillary-MPI2-field-parity-r1.json`.
