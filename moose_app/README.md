# Active reference-model fracture implementation

The active material has one compressible solid and gas/water, with the sole
finite-deformation reference-model damage law. See [GOAL.md](../GOAL.md) and
[the equation map](EQUATION_MAP.md). Each solid parameter has one value;
`reference_density` has three entries in solid/gas/water order. Solid reference
mass is fixed by the reference fraction and intrinsic density. The material
rejects multi-solid inputs and variable solid-mass couplings. The singular
solid properties include `fracture_solid_reference_mass`,
`fracture_solid_fraction` and `fracture_mineral_volume`.

Earlier one-solid interface checks include ten compiled material cases, a volume FE Jacobian,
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

The 5 December item 10 extension requires explicit `beta_s`, in inverse
pressure units. Use `1/K_s` for physical damaged grains and `0` for the
constitutive choice in matched Wilson–Landis comparisons. Both endpoints
belong to the same energy. Frozen source-equivalent cohorts verify material
values and forces, pressure/storage/deformation/damage tangents, transient
increments, confined-cell storage, and short water and capillary gas–water
mass, work and sampled-domain checks. Current paired controls and their
rendered manuscript table are bound in
`provenance/scalar-last-paired-compliance-paper-20261207-r1.json`.
Refined physical-opening propagation and the complete source figures remain
outstanding. Pre-amendment receipts retain their original zero-compliance
scope. New inputs state the compliance explicitly; mapped cohort binaries
remain unchanged.

For automatic residual scaling, declare every spatial variable before all
SCALAR constraints. The pinned framework applies the factors in this order.
The fresh generator `prepared_scalar_last_compliant_fracture.py` preserves the
physical rows while enforcing that ordering. It supports one-water and
capillary gas–water direct controls. The solid/fluid VI split is verified on
small water cases on one and two ranks; its refined memory test and capillary
extension have separate qualification records. See
[the scalar-order runbook](../agent_workflows/scalar-variable-order.md).
After rebuilding the working app, a fresh water control can be generated with:

```sh
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 \
  validation/reference_model/prepared_scalar_last_compliant_fracture.py \
  --app moose_app/four_phase_fracture-opt --grain-compliance physical \
  --mpi-ranks 2 --name water-current-check --cells 24 --quadrature-order SEVENTH \
  --well-half-width .75 --rate .01 --dt .05 --end .1
```

For the capillary control, choose a fresh name and add `--gas .25` and
`--physical-data-json validation/reference_model/cases/vi-capillary-physical-data-r1.json`.
These are short prepared-state pressure/storage controls. Apply the independent
transfer, separate mass, work and sampled-domain checks in the verification
guide before using their results.

Use enriched Galerkin pressure and saturation and quadratic displacement.
The parent centered physical phase-mass flux, pressure penalty and residual-based
entropy viscosity apply to both mobile phases. The full CG/P0 diffusion form
includes the continuous-test adjoint. Cell and facet detectors use the accepted
inventory, physical flux and sources. The larger gas/water viscosity estimate
is frozen for the next solve. Artificial phase volume fluxes are equal and
opposite; each phase mass row weights its flux by that phase's intrinsic density.
Their sum enters the total-fluid pressure row and generally remains nonzero
for unequal densities. See `sections/eg_discretization.tex`.
The unit-density core-flood variant adds a separate conservative trace constraint;
its zero raw saturation jumps do not verify fracture trace continuity. Its six
flood/pulse histories are recorded in
`validation/evidence/reference-model/continuous-core-flood-r1.json`.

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

The maintained material also exposes `compute_fraction_gradients`, defaulting
to `true`. A benchmark with no consumer of either phase-fraction gradient may
set it to `false` to skip the associated gradient and Hessian work. The material
rejects this setting if either gradient is requested, including face and
neighbor evaluation. Retain the calculation for intrinsic shear and reversible
terms that consume it. Fresh maintained-app checks compare 16 material states
at zero and physical damaged-grain compliance against the independent reference,
reproduce all retained outputs exactly with the unused calculation disabled,
and reject either requested gradient. Evidence is
`validation/evidence/reference-model/canonical-gradient-elision-material-r1.json`
and `canonical-gradient-elision-dependencies-r1.json` in the same directory.
The earlier frozen-app coarse and fine KGD overlaps provide separate trajectory
evidence. Running trajectories keep their original applications and inputs;
the maintained-app material checks do not establish a new KGD trajectory,
general speedup or opening-resolution result.


The maintained source includes the equivalent intrinsic-velocity pressure
volume gradient, interior pressure jump and exterior pressure-work operators.
The frozen current-source app is
`.agent-runtime/maintained-pressure-work-source-r1/moose_app/four_phase_fracture-opt`.
Supply this path explicitly with `--app` to the existing prepared pressure
entry points; their historical default cohort paths are unchanged. The fresh
build passes compiled row/AD/work checks, small water and capillary mass/work
controls, and capillary serial/two-rank field parity. See
[the pressure-work runbook](../agent_workflows/maintained-intrinsic-pressure-work.md).
The original working executable/library remains available to its recorded
KGD consumers; no mapped binary was rebuilt. Full propagation and opening
resolution are separate outstanding gates.
