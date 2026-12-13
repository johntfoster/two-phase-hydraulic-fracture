# Active reference-model fracture implementation

The active material has one compressible solid and gas/water, with the sole
finite-deformation reference-model damage law. See [GOAL.md](../GOAL.md) and
[the equation map](EQUATION_MAP.md). Each solid parameter has one value;
`reference_density` has three entries in solid/gas/water order. Solid reference
mass is fixed by the reference fraction and intrinsic density. The material
rejects multi-solid inputs and variable solid-mass couplings. The singular
solid properties include `fracture_solid_reference_mass`,
`fracture_solid_fraction` and `fracture_mineral_volume`.

The new interface passes ten compiled material cases, a volume FE Jacobian,
full reconstructed gas/water storage history and a 16/32/64-cell EG core flood.
Fresh coupled capillary compression boxes, twenty intrinsic fixed-opening
cases and a two-step single-water KGD input preflight also pass scoped checks.
The preflight uses a finite square exterior and does not reproduce the source
figures. Their exact evidence and exclusions are recorded in
`provenance/one-solid-coupled-capillary-slits-and-source-allocation-20261204-r1.json`.
See [current verification commands](../validation/README.md). These checks do
not complete coupled capillary fracture or hydraulic propagation. Earlier
receipts below retain their original interface and scientific scope; their
recorded fields are not silently relabeled as fresh one-solid verification.
Frozen jobs remain bound to their original libraries. Current status is in
`.agent-runtime/goal-checkpoint.json`.

The5December item10 material extension requires explicit `beta_s`, in inverse
pressure units. Use `1/K_s` for physical damaged grains and `0` for matched
Wilson–Landis comparisons. The same energy interpolates these choices. The
separate `damaged-grain-compliance-cohort-r1` executable passes16 compiled
material-value and force probes against an independent unrelaxed scalar energy,
including full damage, suction and nonuniform/3D fields. Pressure/storage AD
tangents, exact transient increments and coupled mass/work/flow checks remain
outstanding. Existing cohorts and evidence above retain implicit zero fully
damaged compliance; their physical-viscosity runs cannot close amended item9.
New applications must state the compliance, and old regressions must explicitly
select zero before migration. No old mapped binary is rebuilt.

Use enriched Galerkin pressure and saturation and quadratic displacement.
The Darcy core flood now uses the parent centered physical phase-mass flux,
pressure penalty and residual-based entropy viscosity. Its full CG/P0 diffusion
form includes the continuous-test adjoint. Cell and facet detectors use the
accepted inventory, physical flux and sources; coefficients are frozen for the
next solve. The gas artificial mass flux is shared by the total-fluid and gas
rows, so subtraction preserves the separate water balance. See
`sections/eg_discretization.tex` and `validation/evidence/reference-model/one-solid-core-flood-eg-ev-r1.json`.

The intrinsic fracture-injection deck now uses the same centered EG and
entropy-viscosity objects. Its numerical pressure weight includes the active
Brinkman principal symbol, recovering the parent Darcy weight at zero shear
and remaining finite at zero drag. Shared point-source objects retain physical
point injection and supply the same weighted cell-mean source to the sensor.
At shared points the default arithmetic trace averages all containing volume-
cell traces. Auxiliary lower-dimensional boundary elements are excluded from
the count. A completed old-library boundary-source dilution witness and fresh
serial/two-rank/relocated checks are recorded in the coupled verification proof.
Set `point_trace = legacy_single_owner` only when reproducing the
earlier minimum-identifier source convention. The mass and prescribed-volume
Dirac kernels share the weights with the entropy detector. Independent 2D/3D
MPI tests and same-point coupled symmetry checks are bound in
`provenance/revision-20261203/arithmetic-point-trace-verification.json`.
The numerical scale, mixed manufactured solutions, point-source checks and
short evolving-damage fracture mass audits are described in
[the EG verification guide](../validation/reference_model/EG_VERIFICATION.md).

The optional `FractureJacobianProbeProblem` measures first-state Jacobian
actions against centered residual differences and deliberately terminates.
Production inputs do not select it. Its known-solution verification uses an
independent Q1 mass matrix; measurements at loaded crack states serve to
diagnose tangents, without establishing physical convergence. See
`validation/reference_model/verify_jacobian_action_probe.py` and the equation map.

All active mass PDE generators use the parent centered phase flux and reservoir
pressure penalty. The unused baseline density-upwind mass kernel and
physical-only outlet BC have been archived and removed from the registry.
The named Wilson–Landis shear benchmark remains available with a separate
pressure weight built from its actual flow coefficients and apparent viscosity.
Its coupled transport deck currently admits one active fluid.
For the named flux-gradient benchmark only, set
`wilson_landis_trace_form = printed_one_third` on `ADFractureFluidBalance`
and pass `fracture_flow_bulk_coefficient_w` (or the gas counterpart) as
`bulk_coefficient` on `ReferenceEGLegacyFluxTransport` to reproduce the
one-third trace subtraction printed in Wilson–Landis Eq. (2.60).
The default `legacy_deviatoric` preserves existing comparisons. The added
volumetric rate, stress, heating and pressure weight are derived in
`sections/eg_discretization.tex`; compiled checks are bound in
`provenance/revision-20261203/printed-trace-build-verification.json`.
The active flow is intrinsic Newtonian shear; a clearly named matched
Wilson–Landis comparison flow may be used with the same finite solid law.

The optional legacy aperture estimate in `ADQ1ApparentViscosityStretch`
accepts quadratic displacement when `use_vertex_reconstruction = true`.
Equation `eq:legacy-corner-aperture` reconstructs the source bilinear geometry
from the four displaced vertices for apparent viscosity alone. Physical
deformation, stress, storage and crack energy retain all quadratic displacement
degrees of freedom. `corner-aperture.json` checks the geometry, rotations,
interior variations and coupled Jacobian. The KGD generator selects this
option with `--aperture-estimator corner`; its default remains the pointwise
normal-stretch estimate. Restart validation forbids switching estimates.
The option is compiled in the current main app. Earlier benchmark receipts
retain their exact isolated-library bindings.

`ADReferenceEGPointVolumeInjection` prescribes current phase volume per unit
time. Its shared source object supplies the mass-rate scale at the reference
intrinsic density; the kernel multiplies by the current/reference density
ratio and retains the density AD tangent. The source is traced to
`eq:active-eg-volume-source-tangent`. Constant-density equivalence and a
compressible closed-box inventory/Jacobian check are recorded in
`volume-point-source.json`, its roundoff-cohort replay and the fresh main-app
replay `volume-point-source-main.json`. Initial use is the
single-water merging benchmark. Gas–water calculations retain prescribed mass
sources; a volume-controlled multiphase entropy detector still needs the same
converted accepted-state source.

Damage admissibility permits interpolation roundoff of 32 machine epsilons
at its bounds. The constitutive expressions evaluate the raw field, including
its derivatives. Saturation, pore-volume and positive-J checks retain their
existing bounds. The witness and local derivative checks are recorded in
`provenance/revision-20261203/damage-interpolation-roundoff.json`.
The current main app contains the volume source and roundoff guard. Fresh
main-app material, volume-source and EG transport Jacobian checks are recorded
in `compiled-material-main-volume-source.json`, `volume-point-source-main.json`
and `eg-transport-jacobian-main-volume-source.json`. Long-running MPI jobs use
their frozen cohort libraries; preserve those libraries while jobs map them.

Build against the verified existing MOOSE checkout:

```sh
moose_app/build.sh
```

The build never installs or rebuilds the shared framework. New material
properties, tests, run inputs and recorded equations must match the sole
active constitutive law before benchmark execution.

The material uses MOOSE active-property requests to skip unconsumed drained
elastic work in prescribed-flow states. Stateful initialization retains the
full response. This introduces no physical option and preserves the sole
finite law. The verified e1 library and targeted material/Jacobian/history,
flow, EG/EV core and evolving-damage replay evidence are described in
`references/notes/material-active-properties.md`. Older live studies retain
their frozen libraries; the new source does not retroactively change their
execution bindings.
