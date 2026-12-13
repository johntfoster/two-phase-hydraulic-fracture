# Verification of the one-solid finite-deformation model

The active material has one conserved solid and separate gas and water masses.
Use one value for each solid datum and reference densities in solid/gas/water
order. The MOOSE material rejects multi-solid data and variable solid-mass
couplings. The constitutive law, capillary work and intrinsic Newtonian flow
closure follow the active manuscript. Pressure and saturation use centered
conservative EG with accepted-state entropy viscosity; displacement is quadratic.

Run inside the verified MOOSE environment. Select a fresh `--name` for every
execution; these drivers preserve existing inputs and receipts:

```sh
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 validation/reference_model/verify_one_solid_material.py --name one-solid-material-check
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 validation/reference_model/verify_one_solid_jacobian.py --name one-solid-jacobian-check
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 validation/reference_model/verify_one_solid_storage.py --name one-solid-storage-check
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 validation/reference_model/verify_core_flood.py --name one-solid-flood-check --cells 16 32 64
python3 validation/reference_model/plot_one_solid_core_flood.py --name one-solid-flood-check
```

Current receipts in `validation/evidence/reference-model/` are
`one-solid-compiled-material-r1.json`, `one-solid-volume-jacobian-r1.json`,
`one-solid-storage-history-r1.json`, `one-solid-retired-variable-mass-r1.json`
and `one-solid-core-flood-eg-ev-r1.json`. The material checks compare compiled
finite states with an independent scalar-energy reference, including capillary
and density changes. The Jacobian fixture checks volume FE blocks with local
mass constraints; it is not transport evidence. The prescribed storage history
checks reconstructed gas/water backward-Euler differences and fixed solid mass.
The core flood solves conservative two-fluid transport and independently audits
both phase ledgers, pressure penalties and the accepted-state entropy detector.
Its mesh/time convergence and raw undershoots are reported in the paper.

The exact and numerical constitutive limit checks are:

```sh
python3 validation/reference_model/reduction/proof.py
python3 validation/reference_model/reduction/check.py
```

The analytic-field work check is
`reference_model/reduction/verify_two_fluid_power.py`; it verifies variable
fractions, aggregate heating and missing-term controls, not a PDE solve.
Its fixed output refuses overwriting: run it in a fresh writable copy of the
scientific snapshot for reproduction.

The two-slot layout of the independent historical scalar reference is reduced
with its second slot identically absent by `generate_one_solid_probe.py`.
It is not a second active MOOSE constituent. Earlier multi-solid drivers and
receipts retain their original interfaces and scope. Preserve their sources,
licensing and immutable reviews. Their old README is archived under
`.archive/20261204-one-solid-interface-docs/`; they require a demonstrated
reduction or a fresh one-solid port before adoption. Frozen jobs keep their
original binaries and inputs. Do not rebuild a mapped library or restart a live
job based only on a stale status file.

The prepared pressure-bath work diagnostic is
`reference_model/wilson_landis/diagnose_prepared_pressure_power.py`. It uses the
analytic envelope derivative checked by `verify_pressure_potential_direction.py`
and records step-refined scalar-potential differences. The original finite-
difference failure remains preserved. Accepted-prefix work is not completion
of a failed run and supplies no phase-transport or critical-pressure result.

Fresh one-solid coupled checks and independent audits are recorded in
`provenance/one-solid-coupled-capillary-slits-and-source-allocation-20261204-r1.json`.
The homogeneous capillary compression box passes in intrinsic-velocity and
relative-flux form, including every saved field, both phase masses, weak work
and Jacobians. Twenty fixed-opening cases pass phase-fraction and width sweeps,
both pure-fluid limits and variable-fraction weak work. These checks are in
the paper. Reproduce with fresh names:

```sh
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 validation/reference_model/closed_box.py --name capillary-box-check --jacobian
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 validation/reference_model/closed_box.py --name capillary-box-relative-check --relative-flux --condense-solid-velocity --jacobian
python3 validation/reference_model/verify_one_solid_closed_fields.py --name capillary-box-fields-check capillary-box-check capillary-box-relative-check
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 validation/reference_model/fixed_channel.py --name intrinsic-slits-check
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 validation/reference_model/verify_point_source_bulk_dimension.py --name bulk-point-source-check --ranks 2
```

The point-source regression excludes auxiliary boundary faces from the
containing-volume-cell count. Completed old-library controls demonstrate
boundary-source dilution; serial, two-rank and relocated-cohort replays pass
after the correction. The first old-library attempt failed framework-data
bootstrap and is explicitly excluded as defect evidence. The production trace
remains the arithmetic volume-cell trace.

The one-solid KGD input port completes a two-step finite-square preflight.
Independent cell mass and endpoint weak work pass. Its signed material
backward-Euler remainder is measured separately from physical dissipation and
numerical pressure work. This is not propagation, a circular-exterior check
or a Wilson--Landis figure reproduction. The published correction is retained.

Next gates are source-matched circular KGD propagation and complete histories,
spatial capillary matrix transport, oblique/bent openings and objective current-
opening measurement controls. Storage-precision and restart ports also remain.
GOAL item 9 remains outstanding for single-fluid and capillary gas--water
propagation. Follow `reference_model/wilson_landis/OPENING_RESOLUTION.md` for
independent opening, actual deformed spacing/localization and transverse flow
comparisons at about eight versus finer current elements. Keep the published
apparent-viscosity correction in matched Wilson--Landis benchmarks.

The independent opening/current-cell geometry controls are
`reference_model/wilson_landis/verify_opening_geometry.py --name FRESH_NAME`.
They pass affine/rotation, localized opening, curved-Q2 and refinement controls,
including rejection of misleading reference counts. Saved-field diagnostics
are available through `measure_saved_quarter_opening.py`; see the item-9
protocol for assumptions and pending localization/flow measurements.

The one-solid circular KGD adapter is
`reference_model/wilson_landis/circular_kgd.py`. It first equilibrates the
finite material at zero prescribed pressure on a damaged line, then transfers
the actual Q2 displacement and Q1 damage fields and initializes the fluid
inventory. It composes the existing circular mechanical exterior with the
face-mean normal-flux constraint. The drained/undrained exterior modulus is
an explicit input; neither choice alone proves a source match. The comparison
retains the printed trace and published apparent-viscosity correction.

```sh
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 validation/reference_model/wilson_landis/circular_kgd.py --name circular-kgd-check --nl-abs-tol 1e-12 --nl-rel-tol 1e-11
python3 validation/reference_model/wilson_landis/verify_circular_kgd_mass.py circular-kgd-check --name circular-kgd-mass-check
python3 validation/reference_model/wilson_landis/verify_circular_kgd_work.py circular-kgd-check --mass circular-kgd-mass-check --name circular-kgd-work-check
```

`one-solid-circular-kgd-mass-r3.json` and
`one-solid-circular-kgd-endpoint-work-r2.json` pass two accepted advances on
456 bulk elements. Every CG/P0 mass row, actual preparation transfer, modal
projection and combined endpoint work pass. The earlier work failure remains
preserved; changing only the two nonlinear tolerances passes the unchanged
2e-6 relative gate. Signed material/exterior backward-Euler remainders are
reported separately. Compare Q1 damage at its degrees of freedom and through
bulk interpolation; raw non-DOF midside output changes at lower-dimensional
boundary nodes are also recorded. These checks establish no energy-stability
theorem, propagation convergence, source-figure reproduction or item-9 range.

The circular driver also supports gradual startup with
`--dt 1e-5 --time-stepper adaptive --dtmax .001`. This selects the framework's
`IterationAdaptiveDT`, with growth factor 1.2 and iteration-based cutback,
without changing the loading history or physical equations. The distinct
constant-large-step and gradual-start runs retain their frozen sources;
consult the live checkpoint before continuing either.

For a completed compatible case, `--restart-from CASE` restores the native
material and variable histories. It verifies mesh/material/flow/exterior and
timestepper compatibility, hashes the checkpoint pieces and verifies that
the parent checkpoint stays unchanged. The short native continuation agrees
exactly with an uninterrupted three-step solve in all saved fields, including
pressure enrichment and boundary reaction. Both trajectories pass independent
CG/P0 mass and combined work. Changed radius, material, mode count and
timestepper are rejected before application launch. Evidence is
`one-solid-circular-kgd-native-field-replay-r1.json` and
`one-solid-circular-kgd-native-guards-r1.json`.

`verify_circular_kgd_admissibility.py CASE --name FRESH_NAME` reconstructs
volume, face and corner samples from the actual Q2/Q1 fields without clipping.
The fresh three-step reference passes all 25 samples per element/state.
This supplements solver-point admissibility; it is not a global polynomial
positivity proof. Longer propagation histories require their own checks.

The fixed-viscosity hydraulic small-opening family is derived in
`sections/wl_hydraulic_scaling.tex`. Use `--opening-scale ETA` on the circular
driver. Its `--dt`, `--end` and `--dtmax` then denote comparison times;
physical times are multiplied by eta^-3. Injection, permeability, fracture
energy and cutoff opening scale by eta^4, eta^3, eta^2 and eta, respectively.
The finite material and full published apparent-viscosity function remain.
The six-scale two-step checks pass normalized mass/work gates and sampled
admissibility. Their table and labeled figure are now in the manuscript.
Use the corrected auditors in the r2 hydraulic cohort or current source;
the first candidate cohort retains an archived auditor coordinate-shadowing
bug and its failed receipts. Its MOOSE inputs and solution fields are unchanged.

```sh
python3 validation/reference_model/wilson_landis/verify_hydraulic_scaling.py --name hydraulic-scaling-check
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 validation/reference_model/wilson_landis/circular_kgd.py --name hydraulic-half-check --opening-scale .5 --nl-abs-tol 1e-12 --nl-rel-tol 1e-11
python3 validation/reference_model/wilson_landis/verify_circular_kgd_mass.py hydraulic-half-check --name hydraulic-half-mass-check
python3 validation/reference_model/wilson_landis/verify_circular_kgd_work.py hydraulic-half-check --mass hydraulic-half-mass-check --name hydraulic-half-work-check
```

Both earlier eta=1 long startup attempts terminated unsuccessfully and their
accepted histories fail corner pore admissibility. The diagnostic option
`--accepted-prefix-of-failed-run` on the admissibility auditor preserves the
actual failed execution code and labels the accepted-state scope explicitly.
It cannot turn a failed execution into a completed one. A longer eta=.01
calculation is tracked separately; it does not yet supply a propagation or
item-9 pass. The new hydraulic derivation/results still need scoped scientific
review and the eventual whole-project acceptance cycle.
