# Active reference-model fracture implementation

Only the constituent finite-deformation reference-model damage law is active.
See [GOAL.md](../GOAL.md) and [the equation map](EQUATION_MAP.md). The accepted
single-solid construction is extended constituent by constituent in
`sections/constituent_extension.tex`. Superseded sources are archived privately
in `.archive/20261203-previous-work/`; older test receipts are not verification
of this implementation.

The implementation is being replaced under the active durable goal. Do not
run old input decks or use the previous executable to produce new evidence.
The implementation and fresh verification status are tracked in
`.agent-runtime/goal-checkpoint.json`.

Use enriched Galerkin pressure and saturation and quadratic displacement.
The active flow is intrinsic Newtonian shear; a clearly named matched
Wilson–Landis comparison flow may be used with the same finite solid law.

Build against the verified existing MOOSE checkout:

```sh
moose_app/build.sh
```

The build never installs or rebuilds the shared framework. New material
properties, tests, run inputs and recorded equations must match the sole
active constitutive law before benchmark execution.
