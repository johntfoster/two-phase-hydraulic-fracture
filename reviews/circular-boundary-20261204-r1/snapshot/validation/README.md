# Verification of the sole active reference-model damage law

Only `reference_model/` supplies active verification drivers. Previous inputs,
material witnesses and receipts are preserved privately under
`.archive/20261203-previous-work/retired-validation/`. They do not verify this
implementation. Published comparison data is retained separately under
`references/data/wilson-landis-published-curves/`.

The current compiled material suite tests two-solid/two-fluid states,
compression, intact and fully damaged states, repeated stretches, finite
rotation, three-dimensional deformation, nonuniform damage/pressure/saturation,
and both equivalent-two-solid and single-solid/single-fluid reductions.

```sh
python3 validation/reference_model/verify_material.py
python3 validation/reference_model/reduction/proof.py
python3 validation/reference_model/reduction/check.py
```

The local energy gradient/Hessian check is compiled independently:

```sh
g++ -std=c++17 -O2 -I moose_app/include/utils validation/reference_model/check_local_hessian.cpp -o build/reference-model-local-hessian
build/reference-model-local-hessian
```

Fresh compiled evidence is in `validation/evidence/reference-model/`.
The core-flood, channel and propagation checks are tracked in GOAL.md and the
current runtime checkpoint; material-point success is not PDE verification.

The single-solid/water KGD and merger auditor also has a batched entry
point, `reference_model/wilson_landis/verify_kgd_transport_batched.py`.
It covers the retained relative-flux benchmark operators. Intrinsic-velocity
gas/water cases retain their separate weighted fracture auditor.
It retains the scalar auditor's complete mass, face-flux, work, energy and
heating calculations and its independent tolerances:2e-10 for reconstructed
cell inventory,2e-8 for global mass and3e-8 for cell mass-rate balance.
Mineral roots use the principal Lambert-W expression on the positive-tangent
branch; the scalar Brent reference remains unchanged.

`verify_batched_transport_auditor.py` checks400 constitutive states and
eight saved-data comparisons, including compressible water, printed and
legacy shear, low porosity, and Lobatto quadrature. The evidence is
`batched-kgd-auditor-regression-r3.json`. Some compared fields belong to
accepted prefixes of failed runs; passing an audit does not change their
execution status or establish admissibility. Initial trial driver failures
were historical receipt-name/schema mismatches and remain preserved.
The coarse two-state timing case takes12.90s with scalar loops and0.25s
with batching on this host; this is a case-specific measurement.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 validation/reference_model/wilson_landis/verify_batched_transport_auditor.py
```

Use a new `--evidence-name` for repeated regression runs. Individual audits
take a case name, `--power` and an optional fresh evidence name. Existing
frozen controllers retain their original auditors. For a live run, audit
only an immutable saved-field snapshot with explicit live status; such an
audit is not a terminal execution receipt.

The fixed-opening orientation auditor also has a batched entry point,
`reference_model/wilson_landis/verify_orientation_batched.py`. It retains the
scalar auditor's three-point volume/face quadrature, complete cell and
reservoir fluxes, pressure-penalty work, drag and viscous heating, and the
same acceptance tolerances. The scalar auditor and live frozen controllers
remain unchanged. `batched-orientation-auditor-regression-r2.json` compares
12 complete, receipt-bound saved-field audits across both stress trace
conventions, all three angles, penalty variations, small/large openings,
node-centered openings and relaxed displacement fields. The largest relative
physical-integral difference is3.34e-12; batched reconstruction takes0.61–1.13s
per recorded case on this host. This is a numerical reconstruction regression,
not new figure agreement or a solver performance claim. The initial driver
failure concerned a missing optional historical receipt field; its source and
log remain archived.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 validation/reference_model/wilson_landis/verify_orientation_batched.py CASE --evidence-name FRESH_NAME
```

The compiled coupled and flow checks run from the repository root:

```sh
python3 validation/reference_model/verify_storage_history.py
python3 validation/reference_model/verify_volume_jacobian.py
python3 validation/reference_model/verify_entropy_detector.py
python3 validation/reference_model/verify_core_flood.py
python3 validation/reference_model/plot_core_flood.py
python3 validation/reference_model/fixed_channel.py
python3 validation/reference_model/verify_pressure_fraction_face.py
python3 validation/reference_model/closed_box.py --jacobian
python3 validation/reference_model/verify_damage_history.py
python3 validation/reference_model/verify_oblique_channel.py
```

The default coupled box uses continuous intrinsic fluid velocity and the
reversible pressure-fraction face term. `--relative-flux` selects the smooth,
homogeneous-fraction q-form check. The constant-pressure interface fixture has
an explicit missing-term negative control. Its artificial heating is evidence
of the discretization defect when that term is omitted, not physical heating.
Damage viscosity is a current-volume coefficient; its reference residual uses
`rate_weight = fracture_J`. Quasistatic damage uses zero viscosity and the same
irreversibility bounds.

Fresh Wilson–Landis counterparts live in `reference_model/wilson_landis/`.
`fixed_strip.py` prescribes the mechanical opening to test the matched flow
closure independently. `pressurized_crack.py` uses the new finite material and
an analytic stationary-crack exterior displacement on a finite quarter square;
this boundary differs from the published circular DtN treatment. Preliminary
run receipts identify that difference and do not establish figure agreement.

The production Darcy core flood uses the parent's centered shared mass flux,
pressure penalty and full enriched Galerkin entropy-viscosity form. It retains
the new constituent law, with rigid incompressible limits for this test.
`core-flood-eg-ev.json` records 16/32/64-cell convergence, raw bounds, numerical
boundary and interior phase ledgers, and independent reconstruction of the
complete-inventory/facet entropy coefficient at every accepted state. The saved
coefficient at the previous accepted state is used for each step's ledger.
Raw saturation ranges are approximately [0.02919, 0.91019] on all three meshes.
They remain in [0,1], but exceed the initial/injected interval [0.1,0.9];
no discrete maximum principle is claimed. The earliest undershoot occurs at
times proportional to the mesh size.
The separate affine-source and stationary-jump sensor fixtures are numerical
operator checks. Labeled results are in
`build/reference-model/core-flood-eg-ev.pdf`.

The earlier `core-flood.json` used uniform vanishing diffusion and is baseline
evidence only. The unused baseline face operator and physical-only outlet
condition have been archived and removed from the active registry. The
intrinsic fracture-injection deck now uses the derived principal-symbol
Brinkman pressure scale and accepted-state transport response, with shared
point injection and complete detector sources. See
[the EG verification guide](reference_model/EG_VERIFICATION.md) for scope,
reproduction commands and remaining work.

The migrated homogeneous box writes `closed-box-eg-*` receipts. Its condensed
intrinsic and relative-flux variants preserve the independent homogeneous mass
and power limits with the parent EG operators. The explicit reservoir Figure4
sequence now uses `consolidation-eg-explicit-*` inputs and fresh run-bound
receipts. `wilson_landis/plot_consolidation.py` writes a distinct labeled EG
comparison, preserving the earlier baseline plots.

The KGD inputs in `reference_model/wilson_landis/kgd.py` retain the finite
solid law, quadratic displacement and centered EG pressure. The material
calibration stays inside its strict admissible range.
`verify_kgd_calibration.py` checks pressure storage and the undrained bulk
modulus independently. Small storage alone is insufficient: the term
`B0**2 / storage` can substantially stiffen the undrained matrix. Hydraulic
preflights therefore record both drained and undrained properties, and phase
volume remains an explicit admissibility constraint. The rendered
Figures 5 and 6 captions specify `sqrt(Gc/(E ell0)) = .001`, so the squared
ratio is `1e-6`. Earlier runs retain their actual recorded parameters and are
preserved as separate parameter-family diagnostics. See
`provenance/revision-20261203/wilson-landis-toughness-caption-correction.json`.

`kgd_reference.py` checks the inviscid LEFM volume, toughness and energy-release
relations and writes a labeled analytic/published-curve comparison. It contains
no new MOOSE propagation curve. `verify_kgd_transport.py CASE` independently
reconstructs the constitutive water inventory and physical/pressure-penalty
face fluxes on the graded quarter mesh, including accepted prefixes of failed
runs with their actual exit codes and end times.

The positive-porosity KGD preflight `kgd-viscosity-phi0p01-B0p02-R40`
completed eight steps to time 0.001 and passed the independent graded-mesh
water ledger. Its initial porosity is 0.01, intact Biot coefficient is 0.02,
and undrained plane-strain modulus is 1.01109 times the selected drained
plane-strain modulus. These are recorded calibration differences, not a
claim of a matched infinite-domain propagation result. Longer loading uses
native checkpoints and preserves the source checkpoint bytes.

The Figure 5 mesh and length series record pressure peaks followed by
pressure decline and damage growth. Independent all-saved-time checks now
find negative face/corner pore fractions before those peaks, while volume
Gauss samples remain positive. Their apparent LEFM agreement is retained as
a numerical diagnostic, not physically admissible verification.
`wilson_landis/diagnose_pressurized_admissibility.py CASE` reconstructs the
actual finite mineral law and compares roots with the scalar Brent reference.
It verifies no fluid mass balance in this prescribed-pressure fixture.
`analyze_pressurized_crack.py` binds these checks and identifies a peak only
when a subsequent pressure decline accompanies damage growth. Its saved-field
continuation checks all imported displacement, damage and pressure values;
this continuation applies to the quasistatic prescribed-pressure fixture,
not to fluid mass-history restarts.
The optional quadrature rule/type and loading end time in
`pressurized_crack.py` support a fresh endpoint-inclusive integration control;
five default input families are byte-preserved. Restarted mechanical cases
must retain their quadrature rule. See `references/notes/figure5-admissibility.md`.

`verify_domain_recovery.py` exercises the app's opt-in residual-domain
recovery against a known log-density root using the active material. Eight
recorded controls cover serial and two-rank recovery, fixed-damage VI,
unchanged benign iterations and expected failures. The test equation is
not a physical phase mass balance. Actual rank-library maps are recorded;
the parsed AD fixture uses a library search path so its JIT subprocess
does not inherit an application preload. The fresh coupled KGD control
retains its own frozen library and all conservation/admissibility gates.

`wilson_landis/analyze_kgd.py CASE` checks all checkpoint nodal and elemental
fields, joins accepted pressure/opening histories, and plots the actual EG
inlet pressure separately from axis and cell-mean pressures. The pointwise
aperture case has reached injected volume 0.1. Its pressure discrepancy remains
substantial; the labeled initial-transient counterpart is not a completed
Figure 6 reproduction. Crack extents use explicitly listed damage thresholds.

`wilson_landis/verify_kgd_transport.py CASE --power` adds an independent
stored-energy, physical-heating and numerical-pressure-work diagnostic.
Backward Euler energy defects are reported, not assumed zero. The source-style
corner-aperture comparison retains full quadratic physical deformation.
`kgd-corner-h0p25-mass-power.json` verifies its eight-step fine preflight:
element mass-rate defect 7.12e-10 and global mass defect 7.94e-14.

Prescribed diffuse-surface consolidation is independently checked through
1600 cells and 320 steps. `diffuse-consolidation-refinement.json` separates spatial
and temporal changes; `diffuse-consolidation-sensitivity.json` records drag
exponent and permeability/viscosity sensitivity at fixed Darcy mobility.
This fixture holds damage fixed and replaces the reservoir region by boundary
data. It does not verify the source's evolving diffuse surface in full.

The fixed-support intrinsic-flow water fracture now has completed 8-, 16-
and 32-cell meshes at dt=0.01 through time 3.2. Each passes the independent
phase and cell mass ledgers. `finite-well-water-three-mesh-adjacent-changes.json`
and its labeled PDF quantify adjacent changes: final source pressure
+23.63% then +2.30%, with final damage increase +8.17% on the last refinement.
Displacement is nonmonotonic across these meshes. These measurements do not
establish asymptotic convergence or a converged gas effect. The matched
32-cell gas-water case completed. Its complete saved EG saturation lies in
[0.09562670,0.10062954], and compiled global phase inventory defects are
below7e-13. `verify_saved_phase_bounds.py CASE --evidence-name NAME` produces
this narrower check without replacing the independent constitutive and full
element-flux audit. The original scalar audit remains live; the separately
regressed batched full audit now passes. See
`references/notes/finite-well-refinement.md`.

`verify_finite_well_transport_batched.py` reconstructs the same finite-well
inventories and full physical/pressure/entropy phase ledgers in cell batches.
Its constituent mineral roots are checked against360 independent scalar
Brent evaluations, including distinct solids, capillarity, suction, absent
solids, altered masses and incompressible fluid limits. Five complete saved
water/gas-water audits on n8,n16 and water n32 reproduce their completed
scalar audit measurements within8.89e-16 absolute difference. The original
scalar verifier remains unchanged and retains its own evidence names.
See `batched-finite-well-auditor-regression-r1.json` before using the batch
audit. Constitutive, global and element mass thresholds remain2e-10,
2e-9 and3e-8, respectively.

`compare_gas_three_meshes.py` binds the six completed water/gas-water cases
on n8,n16,n32 to full phase/cell audits and equal injected reference volume.
Its labeled PDF reports unconverged mesh sensitivities. At n32, gas lowers
source pressure3.04% and maximum damage growth4.54%; the gas-water damage
growth changes10.66% on the last spatial refinement. This finite-grid gas
effect is smaller than the remaining damage sensitivity to the mesh.

`run_finite_well_fixed_start.py` keeps the source switch at an explicitly
recorded physical time while refining dt. `verify_fixed_start_time_audit.py`
checks two full n16 baseline ledgers and a four-step coupled gas-water witness.
Its negative control rejects the extra gas mass5e-6 introduced by mistakenly
using the refined dt as the source start. A frozen
`run_finite_well_time_study.py` runs n16 gas-water and water with dt0.005,
source start0.01 and the same application library as their dt0.01 baselines.
Full phase/cell audits precede each matched-source comparison. These temporal
trajectories are live or queued and have no completed refinement verdict yet.

`diagnose_finite_well_admissibility.py CASE... --evidence-name NAME` checks
every saved state at nine volume, twelve one-sided face and four corner
samples per cell. It retains the separate constituent mineral laws and
checks selected reconstructed pore fractions against scalar Brent solves
at every sampling point and saved time. Compiled cell inventories provide
an additional volume-quadrature check. This is a physical-admissibility
diagnostic, separate from conservation and convergence. Its sampled margins
do not certify values between spatial samples. The earlier selected-time
scalar diagnostic is preserved unchanged.

The Figure11 localization study preserves six earlier default input/mesh
files byte for byte and compares two equal-opening discrete geometry
patterns using the same frozen finite-law application. The aligned pair
passes actual library, cell mass, work and saved-opening checks; its flows
differ0.30817%. The oblique pairs remain live or queued. Changes combine
opening localization, prescribed damage support and discrete boundary
placement. The note `references/notes/figure11-localization-geometry.md`
records those qualifications and the unresolved source geometry. The v1
flow completed but failed its loader-monitor gate; its result and source
remain preserved, and only the corrected v2 cases count as verified runs.

The transient equivalent-solid check has four fresh runs: one solid versus
calibrated identical A/B solids, for water-only and gas–water families. All
saved nodal/element fields, complete phase/cell ledgers and actual-data scalar
constituent inventories are compared. The maximum field difference is3.69e-14
and maximum cell phase-rate defect1.74e-11. See
`transient-equivalent-solid-reduction-r2.json` and
`references/notes/transient-equivalent-solid-reduction.md`. The fixture has
moving displacement and pressure but no damage growth; it is not a growing-
crack or convergence check. Frozen application libraries were unchanged.

The additional damage-evolution reduction uses
`verify_growing_damage_solid_reduction.py`, with four separately named
runs and explicitly lower fracture energy. It activates monotone damage
changes of3.63e-5–4.55e-5; the single-solid/A-B damage histories match exactly.
The material-aware `verify_configured_finite_well_transport.py` receives the
actual constituent data and reproduces the earlier four complete ledgers
with zero difference. Its fixture scope retains unit reference densities,
common shape1.01 and the original flow parameters. A wrong-toughness
negative control is rejected by the inventory gate. Evidence:
`transient-growing-damage-solid-reduction-r2.json` and
`growing-damage-solid-reduction-history-and-negative-control-r2.json`.
This verifies active damage coupling in a coarse short transient, not
resolved propagation or mesh/time convergence.
