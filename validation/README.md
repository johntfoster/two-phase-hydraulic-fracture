# Verification of the one-solid finite-deformation model

> **Cleanup, 13 December 2026.** Runs, runbooks and scripts from retired code paths and from the opening-resolution, matched Wilson–Landis KGD, grain-compliance and figure-recovery studies were removed from the working tree. Entries below that cite them are kept as history; the files remain in git history at commit `09e8e77`, and `notes/development-history.md` summarizes what each study tried and why it was replaced. Current reproduction recipes are in `examples/`.

The active material has one conserved solid and separate gas and water masses.
Use one value for each solid datum and reference densities in solid/gas/water
order. The MOOSE material rejects multi-solid data and variable solid-mass
couplings. The constitutive law, capillary work and intrinsic Newtonian flow
closure follow the active manuscript. Pressure and saturation use centered
conservative EG with a shared accepted-state entropy viscosity on the two
phase balances. Displacement is quadratic. The gas and water detectors and
the signed density weight of the total row are specified in the
[both-phase handoff](../agent_workflows/both-phase-entropy-viscosity.md).

The current unit-density core evidence is
[`continuous-core-flood-r1.json`](evidence/reference-model/continuous-core-flood-r1.json).
Its separate zero-mean multiplier imposes exact saturation trace continuity
and supplies opposite conservative cell fluxes. All six flood/pulse histories
on 16, 32 and 64 cells have zero raw gas and water face differences at every
saved state. Both phase ledgers include the multiplier flux. This is a
core-specific constrained variant of the parent EG formulation; fracture
runs retain the unconstrained parent method. The constrained smooth-pulse
orders are 2.06 and 2.63. Continuity does not guarantee a monotone profile:
the 64-cell flood retains a maximum within-cell increase of 0.000548 at
half time. Use `reference_model/verify_continuous_core_flood.py` with a fresh
`--name` and explicit `--app` to reproduce the six histories.

Keep the pressure face penalty at 4. Saturation entropy-diffusion sensitivity
uses 4, 100 and 1000 on all paired gas/total face rows and enrichment tests.
In the unconstrained 16-cell flood the half-time raw jumps are 0.022454,
0.001056 and 0.0001143; the common startup maximum is 0.090524 because
accepted initial entropy viscosity is zero. The
[finite-penalty evidence](evidence/reference-model/lee-wheeler-core-flood-finite-penalties-r1.json)
is separate from the exact constraint. Effects of 100 and 1000 on fracture
mass, work and convergence remain unverified. Active fracture baseline
penalties remain 4/4.

Physical gas--water fracture studies retain capillary pressure in matrix,
transition and fully damaged material. The
[compiled activation checks](evidence/reference-model/intrinsic-capillary-matrix-and-full-damage-r1.json)
verify the nonzero pressure gap at all three damage levels. The
[intrinsic-pressure work evaluation](../agent_workflows/intrinsic-pressure-work-evaluation.md)
records the separately qualified coupled evaluation and its original mass/work
gates. Propagating physical-viscosity flow and approximately eight/finer
measured-current-opening comparisons remain outstanding; follow
[`OPENING_RESOLUTION.md`](reference_model/wilson_landis/OPENING_RESOLUTION.md).

The completed illustrative compliant-skeleton water loading history and its
current-normal sections are summarized in
[`pressure-work-compliant-skeleton-low-permeability-n24-t1-r1-loading-and-current-sections-summary-r1.json`](evidence/reference-model/pressure-work-compliant-skeleton-low-permeability-n24-t1-r1-loading-and-current-sections-summary-r1.json).
Its phase mass and active constraint-accounted work pass, but the tip does not
advance and the candidate openings are much smaller than the deformed elements.
Keep this pressure-loading verification distinct from resolved fracture flow.
Both target8 and target16 static preparations now pass their independent
equilibrium and sampled admissibility gates. Refined loaded solves remain
unaccepted; the [saved linear-system diagnostics](saved_linear_system_traceability.yml)
support investigation of the actual mixed operator without another factorization
during MOOSE assembly. A deliberately unconverged export does not verify loading.

The current explicit-compliance entry points are
`reference_model/verify_explicit_grain_core_flood.py` for the intact matrix
flood, `reference_model/prepared_enrichment_jump_fracture.py` for physical
water/gas-water cracks and
`reference_model/wilson_landis/circular_explicit_grain_mpi.py` for matched
Wilson--Landis loading. Use the separately built finite-compliance app recorded
in the current checkpoint. Physical studies use beta_s=1/K_s; matched
Wilson--Landis studies use explicit beta_s=0 in that same material. The latter
retain the published viscosity correction. The unconstrained both-phase flood and smooth-pulse controls are recorded in
`two-phase-EV-core-flood-r1.json` and `two-phase-EV-pulse-density-r1.json`.
The first explicit-compliance matrix
flood, `explicit-physical-grain-P0-core-flood-r1.json`, used gas-only entropy
diffusion. The preparation,
short-flow and propagation sequence is in
`agent_workflows/compliant-crack-comparisons.md`.

For the rigid core flood, `reference_model/core_flood_penalty_input.py`
sets the saturation jump penalty on all four entropy-diffusion face rows.
The pressure and reservoir penalties are 4. The `flood` case uses the
manuscript core-flood data. The `pulse` case transports a smooth gas-saturation pulse
to $t=1/16$ with $\Delta t=4h^2$ for comparison with characteristics.
Generate a fresh input and run it with the same explicit-compliance executable
used for the baseline. With that executable in `FRACTURE_APP`, the commands
below run the unconstrained 64-cell baseline pulse in the activated MOOSE
environment. This input omits the core-specific exact trace constraint.

```sh
python3 validation/reference_model/core_flood_penalty_input.py --case pulse --cells 64 --entropy-penalty 4 --output build/reference-model/pulse64-penalty4.i
"$FRACTURE_APP" --n-threads=1 -i build/reference-model/pulse64-penalty4.i Outputs/file_base=build/reference-model/pulse64-penalty4
python3 validation/reference_model/check_core_flood_penalty.py build/reference-model/pulse64-penalty4 --case pulse --entropy-penalty 4
```

The checker integrates the error in the full interpolated saturation and
reconstructs the outlet fluxes, the local and global phase balances, and the
frozen entropy viscosity. The historical gas-only penalty comparison is recorded in
`evidence/reference-model/core-flood-saturation-penalty-refinement-r1.json`.

The earlier commands and receipts below document their original cohorts.
They require their original input/library bindings or an explicit-compliance
port before reuse with the current app. They do not establish acceptance of
new physical-compliance propagation.

Run inside the verified MOOSE environment. Select a fresh `--name` for every
execution; these drivers preserve existing inputs and receipts:

```sh
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 validation/reference_model/verify_one_solid_material.py --name one-solid-material-check
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 validation/reference_model/verify_one_solid_jacobian.py --name one-solid-jacobian-check
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 validation/reference_model/verify_one_solid_storage.py --name one-solid-storage-check
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 validation/reference_model/verify_core_flood.py --name one-solid-flood-check --cells 16 32 64
python3 validation/reference_model/plot_one_solid_core_flood.py --name one-solid-flood-check
```

Receipts for the original one-solid cohort in `validation/evidence/reference-model/` are
`one-solid-compiled-material-r1.json`, `one-solid-volume-jacobian-r1.json`,
`one-solid-storage-history-r1.json`, `one-solid-retired-variable-mass-r1.json`
and `one-solid-core-flood-eg-ev-r1.json`. The material checks compare compiled
finite states with an independent scalar-energy reference, including capillary
and density changes. The Jacobian fixture checks volume FE blocks with local
mass constraints; it is not transport evidence. The prescribed storage history
checks reconstructed gas/water backward-Euler differences and fixed solid mass.
The core flood solves conservative two-fluid transport and independently audits
both phase ledgers, pressure penalties and the accepted-state entropy detector.
Its mesh/time convergence and raw undershoots are retained as a gas-only stabilization reference.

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


## One-solid intrinsic fracture adapter

`fracture_injection.py` now supplies one solid material datum and s/g/w
reference densities. It retains intrinsic phase velocities, Q2 displacement,
centered EG pressure/saturation, the parent accepted-state entropy detector,
separate phase sources and reversible pressure-fraction face terms. Phase
viscosities are explicit fixed inputs (`--gas-viscosity`, `--water-viscosity`);
the current startup tests use fixed verification units and establish no physical
aperture range. Old two-solid driver/auditor bytes are archived.

`one-solid-intrinsic-fracture-water-six-step-r1` and
`one-solid-intrinsic-fracture-capillary-six-step-r1` both complete six steps.
The latter has initial gas saturation .1 and capillary curvature .2.
`one-solid-intrinsic-fracture-six-step-phase-ledgers-r1.json` reconstructs all
saved inventories and full centered physical/pressure/entropy cell ledgers;
volume/face/corner admissibility diagnostics pass in all seven saved states.
Maximum cell mass-rate defect is 7.85e-11. Combined mechanical/fluid endpoint
work remains to be audited for these input ports.

`measure_intrinsic_fracture_section.py` samples actual current Q2 maps and
reconstructs both EG parts, intrinsic/relative velocities, volume/mass fluxes,
normal velocity gradients and physical intrinsic shear heating. An independent
current-coordinate inverse-map finite-difference check controls the gradients.
The sampling extent is prescribed, not measured opening. Section quadrature
8/16 gives matching flux/heating integrals, but weighted-sample localization
widths change by up to 10.8%; those widths are not converged. Do not turn the
two-cell carrying sets into physical-resolution claims.
Proof: `provenance/one-solid-intrinsic-fracture-port-and-profiles-20261204-r1.json`.

A longer single-water case uses the readonly driver under
`.agent-runtime/intrinsic-fracture-one-solid-driver-r1/` and the existing207
application library. Follow the checkpoint's actual PID/birth/library before
observing, auditing or continuing it. No live run is qualified by this paragraph.


## Cumulative localization and intrinsic mechanical work

The weighted-node width discrepancy above is retained historical evidence.
The current `section_profiles.cumulative_localization` integrates positive and
negative density separately on each current cell chord, and solves the
positive 5%/95% cumulative positions. It retains compression and aggregates
repeated chords of one cell before selecting cells carrying 90%. Analytic
uniform, signed, Poiseuille-gradient, jump, zero and repeated-cell controls
pass (`cumulative-localization-controls-r1.json`). The intrinsic section adapter
uses this method by default; `--localization-method sampled` preserves the
older diagnostic.

In the saved capillary startup fields, tolerance 1e-9 versus 1e-11 gives identical
cumulative positions at both sections for both phases and all three densities.
This controls numerical integration on a fixed mesh; physical sides, opening
strain and spatial convergence remain unverified.

`verify_intrinsic_fracture_mechanical_work.py` independently tests mixture
momentum with solid velocity, phase momentum with velocity relative to the
solid, and damage with its backward-Euler rate. The material envelope derivative
holds the current effective pressure fixed. The audit includes damage
dissipation, Darcy heating, intrinsic shear heating and the original pressure
volume/fraction-face work. Fourth-order scalar-root differences at two steps
control the fraction gradients. Integration by parts is retained as a separate
quadrature-aliasing diagnostic. Both six-step cases pass the unchanged 2e-6
relative gate: water 1.11e-7 and capillary gas--water 9.22e-8. Omitting shear
heating fails by about 0.95. Newly active upper damage bounds are excluded.
This is mechanical weak work; compressible-fluid free energy and chemical
source work remain separate, pending audits.
Proof: `provenance/cumulative-localization-and-intrinsic-mechanical-work-20261204-r1.json`.


## Reconciliation after interruption: 5 December

The original 800-step intrinsic water run completed and passes all saved phase
ledgers and volume/face/corner sampling. Its three seed-connected damage
thresholds show no reference-tip advance: current tip motion is advection.
It is not a propagation verification. The higher-rate prepared coarse run
exited 1 and already has negative reconstructed corner pore fractions at
time 0.87; it is excluded from physical verification. A same-physics 16-cell
refinement is running to test that mesh sensitivity, not to presume eight
current elements across an accepted aperture. Opening-patch diagnostics and
these limitations are bound in
`provenance/intact-patch-opening-and-straight-tip-measurements-20261204-r1.json`.

Prepared fields require explicit SECOND-order solution import. Earlier
first-order imports are excluded by transfer/stationarity checks. Water
stationarity passes. Capillary stationarity passes with SEVENTH-order
quadrature (four points per axis), while the three-point comparison retains
a failed residual-velocity gate. The independent auditors now select the
recorded quadrature; the four-point capillary phase ledgers and all saved
admissibility samples pass. The auditor capsule is readonly under
`.agent-runtime/intrinsic-fracture-auditors-quad-aware-r1/`.

Mechanical work directions now come from FE nodal increments before
interpolation. An analytic hydrostatic control detects loss of sub-ulp
increments when two formed deformation gradients are subtracted. The loaded
water replay passes. This change does not resolve the preserved near-rest
relative-work failures; no work gate has been relaxed. See
`provenance/quadrature-aware-audits-and-FE-work-precision-20261205-r1.json` and
`provenance/prepared-intrinsic-transfer-and-stationarity-20261204-r1.json`.

The two interrupted circular histories have no completion receipts and their
workers are absent. Their outputs remain preserved with unknown application
exit status. A fresh circular history uses the separately verified 1e-11
nonlinear absolute tolerance; its unchanged phase, work and admissibility
gates passed the two-step control. Check the current checkpoint for live
handles and full-history audits before adopting any propagation result.

Prepared startup now enforces exact prescribed boundary displacement before
old-state initialization. The new water and capillary cases pass strict
transfer, phase conservation, sampled admissibility and mechanical work;
their source-free work is zero. The old interpolated-boundary negative control
remains failed. See
`provenance/essential-boundary-and-published-Darcy-controls-20261205-r1.json`.
The fluid free-energy/source-work ledger and propagating-opening gate remain
outstanding.

`prepared_intrinsic_fracture.py --well-half-width .75` selects the existing
fixed-size normalized reference mass source, with support aligned to cell
faces. The default zero retains the point inlet. Keep the half-width fixed
across reference refinements to distinguish source support from mesh effects.
The readonly driver capsule is
`.agent-runtime/prepared-intrinsic-finite-source-driver-r1/`.
This source control uses verification units and establishes no physical
viscosity/opening range. Follow `reference_model/wilson_landis/OPENING_RESOLUTION.md`
for item 9; actual propagation, side identification and current-opening
8/16/32 refinement are separate requirements.

`verify_intrinsic_fluid_energy_ledger.py` audits sealed intrinsic-flow cases
against a separately passed mechanical-work receipt. It reconstructs stored
energy and the EG chemical-mass test, exact inlet mass-potential work, source
and test projections, temporal chain remainder and all centered/stabilization
facet terms. The six-step water/capillary proof is
`provenance/exact-source-fluid-energy-ledger-20261205-r1.json`; this is a
balance audit, not an energy-decay theorem.

Use `prepared_intrinsic_fracture.py --dt .005 --source-start-time .01` for
the first time refinement of the default case. The source switch stays at
0.01 and the final injected mass stays fixed. Strict transfer now checks all
source-free saved states. Both half-step cases pass mass, sampled
admissibility and mechanical work. Water and capillary temporal energy
remainders decrease under halving. See
`provenance/fixed-source-time-refinement-20261205-r2.json` and the current
checkpoint before starting duplicate audits.

`transverse_mesh.py` provides graded normal QUAD9 geometry and actual
reference-map derivatives for the opening-resolution sequence. MOOSE
mesh-only import and manufactured source/current-chord checks pass.
The mass/admissibility/opening adapters preserve their existing uniform
results while using each rectangle's actual geometry. Mechanical work,
energy, straight-tip lookup and prepared-field transfer still need their
rectangular-map ports. Do not use the old uniform-grid checks to verify a
graded coupled run. Follow the prerequisites in
`reference_model/wilson_landis/OPENING_RESOLUTION.md`.

Same-material mechanical preparation now supports mesh continuation through
normal levels 8, 16, 32 and an intermediate level 48. Independent assembly
of the static displacement residual and damage KKT conditions passes the
unchanged absolute 1e-10 gate, with reference energy agreeing within 1e-12.
Volume/facet/corner pore samples pass. These checks establish stationary
preparations, not stability or a continuous positivity certificate. The
level-64 solve initialized directly from level 32 failed its line search;
that failed execution is preserved. Level 48 converged from level 32 without
changing the material parameters or convergence tolerances.

At reference station 3.5, the four static primary opening candidates are
0.00857, 0.00991, 0.01099 and 0.01166. The effective counts based on actual
deformed chords are only 0.088, 0.193, 0.389 and 0.566. Physical side
identification remains unaccepted, and these are zero-pressure preparations,
not propagating flow. They do not establish the item-9 opening range.
Proofs: `provenance/mesh-continuation-static-equilibrium-20261205-r1.json`
and `provenance/mesh-continuation-intermediate48-20261205-r1.json`.

The graded32 six-step water history passes strict transfer, all saved-state
pore/J/damage/saturation/density samples, phase-cell ledgers and aggregate
mechanical weak work. Maximum water cell mass-rate defect is 8.70e-14 and
maximum relative mechanical-work defect is 2.65e-10 against 2e-6. The new
`measure_intrinsic_flow_profiles.py` reconstructs intrinsic phase velocities,
solid-relative phase fluxes, EOS densities, shear heating and current normal
velocity gradients on exact inverse-map section points. Affine-deformation,
EG-enrichment and quadratic-shear controls for water and gas-water give a
maximum absolute discrepancy of 5.56e-17 against 1e-12. Section quadrature
orders 8 and 16 are compared. Candidate-opening and full sampling-window
integrals remain separate, with interface traces retained.

The labeled diagnostic figure is
`build/reference-model/graded32-water-six-step-profile-figure-r1-section1.pdf`.
At reference x=3.5 and time0.06 the full-window relative water flux is
-1.5746e-5, while the fluid intrinsic velocity is positive. At a near-center
sample the solid velocity is 0.02258 and water velocity is 0.02066, consistent
with the negative relative flux. The section intersects the reference inlet
support. Physical sides, developed slit conditions, propagation and physical
viscosity resolution remain unverified. Conditional cubic-law values are
reported as diagnostics only. Proof:
`provenance/graded32-flow-profiles-and-mechanical-work-20261205-r1.json`.

Normal126 converged static equilibrium passes the terminal-state sampled
admissibility gates, with final minimum pore fraction0.18639, and independent
weak equilibrium/KKT checks. Its projected initial solver guess has minimum
corner pore fraction -0.15756 and fails the unchanged all-state audit. Both
verdicts are retained. `verify_static_preparation_endpoint.py` checks only the
converged static state; it requires the bound equilibrium receipt and the
explicit declaration that the guess is not a loading history. This exception
in sampling scope applies only to static preparation. All saved coupled
loading states must remain admissible. Proof:
`provenance/static126-endpoint-and-initial-guess-exclusion-20261205-r1.json`.

The graded32 six-step water fluid-energy audit passes with maximum relative
chemical-mass residual 6.17e-13 and maximum compiled mean-energy discrepancy
7.59e-19. Temporal and projection remainders are retained; this is accounting,
not energy stability. The verified balance results and explicit unresolved
aperture measurement now appear in the active manuscript's graded deforming
mesh subsection and table. The 42-page PDF builds cleanly, and rendered
pages18-19 were inspected. Proofs:
`provenance/graded32-fluid-energy-20261205-r1.json` and
`provenance/graded-mesh-verification-manuscript-20261205-r1.json`.

Static168 independently passes equilibrium and its converged endpoint's
sampled admissibility. The projected initial guess fails pore positivity;
its all-state failure remains preserved. Final minimum pore fraction is
0.18674. The primary static opening candidate is 0.01372 with 1.356 effective
current elements and unaccepted sides. These results do not establish flow
resolution. Proof:
`provenance/static168-endpoint-and-initial-guess-exclusion-20261205-r1.json`.

The fine uniform 200-step fixed-inlet history passes aggregate mechanical weak
work with maximum relative defect 5.63e-8 against 2e-6. Its fluid-energy ledger
is running from frozen actual-rectangle auditor sources. The graded level-84 six-step
water completes and passes strict transfer, all saved sampled admissibility
and phase mass; maximum water cell mass-rate defect is 7.37e-12. At reference
station3.5 its final candidate opening is 0.01440 with 1.016 effective current
elements, while the outside-source station3.875 has candidate0.00914 with
0.940 effective current elements. Physical sides remain unaccepted, and
mechanical work/propagation resolution are not adopted from these measurements.
Proof: `provenance/fine200-work-and-graded84-mass-20261205-r1.json`.

The nonmatching static transfer from level168 to level252 fails the mineral pore domain before
an equilibrium is reached. Independent volume-point reconstruction finds a
witness with source J=0.99560 and transferred J=0.63591 at the same reference
point. This isolates an initial-gradient transfer defect rather than a
negative-pore equilibrium of the source field. The first nested-central336
wrapper terminated with code143, leaving only the initial saved state; its
application exit is unknown and that prefix is excluded. The fresh336 retry
completed, with independent audits pending. The measured static reference/
current-spacing summary remains below the eight-element target and cannot
supply a propagating resolution limit. Proof:
`provenance/static-transfer252-and-interrupted336-20261205-r1.json`.

Static336 retry passes independent equilibrium and all saved volume/facet/
corner samples. The nested initial-transfer minimum-J witness agrees with
the source to 2.1e-15 at the same point. Its primary opening candidate is
0.01368 with 2.653 effective current elements. Local nested subdivision of
parent rows within reference distance0.05 from the crack preserves all parent
and source-support edges. Restricting the unchanged parent Q2 current map
predicts7.64/15.14/30.13 effective current elements on6496/7600/9808-cell meshes.
These are geometry predictions, not new coupled or propagating measurements.
The first target preparation converged and is under independent audit. Proof:
`provenance/nested-current-opening-targets-20261205-r1.json`.

The independent mechanical-work audit now uses the analytic implicit mineral
root gradient, including F gradients and the damage Hessian. Twenty-seven
complex-step controls agree within 1.09e-17, with affine-reference polynomial
Hessian errors below 1.26e-12. Water and capillary work replays pass the
unchanged 2e-6 relative gate; work differences from the prior scalar audit
are below 1.45e-18. The old graded84 failure remains a negative control.
Exact fixed-seed damage initialization makes the source-free seed increment
and weak-work residual exactly zero. Only that IC block changes the previous
flow input bytes. Proofs:
`provenance/exact-seed-and-analytic-fraction-gradient-20261205-r1.json` and
`provenance/analytic-work-replays-and-seed-negative-control-20261205-r1.json`.

Re-equilibrated nested static preparations pass all saved admissibility
samples and independent equilibrium at 7.973 and 16.024 effective current
elements. Their opening candidates are0.01367262 and0.01367151; physical
sides remain unaccepted. Proof:
`provenance/nested-static8-and16-measurements-20261205-r1.json`.

Coupled starts on those two meshes stop during INITIAL evaluation at raw
quadrature damage1+9.99e-15, above the unchanged material roundoff guard.
Passive probes show bounded nodal damage for both reader-order layouts and
no own-side Q1/AD-material overshoot. A neighbor face physical-to-reference
inverse-map error is a hypothesis to test. No constitutive tolerance was
relaxed and no damage or pore fraction was clipped. Probe JIT/preload and
property-name bootstrap failures are preserved separately from the successful
passive probe. Proof:
`provenance/nested-initialization-and-reader-probes-20261205-r1.json`.

The fine200-step fixed-inlet fluid-energy ledger passes at maximum relative
chemical-mass residual6.82e-9. Strict seeded-damage and displacement IC data
also pass. These results are now in the manuscript, which builds to42 pages;
rendered page18 was inspected. This remains balance verification rather than
resolved propagation. Proof:
`provenance/fine200-energy-and-manuscript-20261205-r1.json`.

The graded-core KGD profile reader is
`reference_model/wilson_landis/extract_graded_circular_kgd_profiles.py`.
It requires bound passing mass, work and admissibility receipts for the same
case and field bytes. Unlike nominal-spacing lookup, it reads the actual
rectangular core edges. Exact-field, actual graded-mesh and unchanged-uniform
controls are recorded in the verification matrix. It reports unavailable
length targets and retains fixed-reference-height traces as such; physical
side identification remains a separate opening measurement.
