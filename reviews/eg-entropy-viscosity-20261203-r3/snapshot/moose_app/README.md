# Active reference-model fracture implementation

Only the constituent finite-deformation reference-model damage law is active.
See [GOAL.md](../GOAL.md) and [the equation map](EQUATION_MAP.md). The accepted
single-solid construction is extended constituent by constituent in
`sections/constituent_extension.tex`. Superseded sources are archived privately
in `.archive/20261203-previous-work/`; older test receipts are not verification
of this implementation.

The constituent material and coupled conservation/flow checks have passed
intermediate verification and three independent simulated reviews. Hydraulic
propagation and the full figure comparisons remain in progress. Use only
the fresh input generators under `validation/reference_model/`. Current
implementation and verification status are tracked in
`.agent-runtime/goal-checkpoint.json`.

Use enriched Galerkin pressure and saturation and quadratic displacement.
The Darcy core flood now uses the parent centered physical phase-mass flux,
pressure penalty and residual-based entropy viscosity. Its full CG/P0 diffusion
form includes the continuous-test adjoint. Cell and facet detectors use the
accepted inventory, physical flux and sources; coefficients are frozen for the
next solve. The gas artificial mass flux is shared by the total-fluid and gas
rows, so subtraction preserves the separate water balance. See
`sections/eg_discretization.tex` and `validation/evidence/reference-model/core-flood-eg-ev.json`.

The intrinsic fracture-injection deck now uses the same centered EG and
entropy-viscosity objects. Its numerical pressure weight includes the active
Brinkman principal symbol, recovering the parent Darcy weight at zero shear
and remaining finite at zero drag. Shared point-source objects retain physical
point injection and supply the same element-mean source to the sensor.
The numerical scale, mixed manufactured solutions, point-source checks and
short evolving-damage fracture mass audits are described in
[the EG verification guide](../validation/reference_model/EG_VERIFICATION.md).

`ADFractureEnrichmentFlux` remains in intermediate baseline fixtures. It averages
volume flux and selects upstream density; it is not the production parent
EG/entropy-viscosity method. Migration of those fixtures and matched legacy-flow
transport remains open. The intrinsic fracture deck rejects the unmatched
legacy numerical configuration explicitly.
The active flow is intrinsic Newtonian shear; a clearly named matched
Wilson–Landis comparison flow may be used with the same finite solid law.

Build against the verified existing MOOSE checkout:

```sh
moose_app/build.sh
```

The build never installs or rebuilds the shared framework. New material
properties, tests, run inputs and recorded equations must match the sole
active constitutive law before benchmark execution.
