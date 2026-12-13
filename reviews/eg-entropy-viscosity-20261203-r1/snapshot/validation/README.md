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
evidence only. Other intermediate coupled/fracture fixtures still use the old
face operator. The intrinsic fracture-injection deck now uses the derived principal-symbol
Brinkman pressure scale and accepted-state transport response, with shared
point injection and complete detector sources. See
[the EG verification guide](reference_model/EG_VERIFICATION.md) for scope,
reproduction commands and remaining work.
