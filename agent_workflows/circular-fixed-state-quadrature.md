# Circular mechanical quadrature diagnostic

This fixed-state diagnostic evaluates the same finite material on a closed,
independently verified opening-controlled fixture. It traces to
`eq:ct-constituent-energy`, `eq:active-constituent-piola` and
`eq:active-constituent-damage-force`. It uses the explicit zero-compliance
Wilson–Landis endpoint, not a separate small-strain solid.

Run with a fresh evidence name in the verified MOOSE Python environment:

```sh
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 \
  validation/reference_model/wilson_landis/diagnose_stable_circular_quadrature_r2.py \
  circular-energy-normalized-opening-replay-r1 \
  --work-gate circular-stable-gradient-opening-work-control-r1 \
  --name FRESH_NAME
```

The driver verifies the execution and work-receipt bindings, reconstructs the
final saved displacement gradient, and evaluates energy and projected forces
with 3, 5, 6 and 8 Gauss points per direction. It reproduces the executed-rule
damage norm and checks its existing force gates before measuring sensitivity.
The initial driver failed because its shared reader exposes only modal globals;
revision 2 reads the scalar pressure directly from NetCDF. Preserve both the
original source and its bootstrap-failure receipt.

The first completed diagnostic is
`validation/evidence/reference-model/circular-stable-gradient-fixed-state-quadrature-r2.json`.
The 3-point normalized mechanical residual is 3.92e-20. At 5, 6 and 8 points,
the same saved fields give 1.94e-6, 1.71e-6 and 1.49e-6. Relative total-energy
changes are 7.72e-6, 7.95e-6 and 6.66e-6. Small total-energy changes therefore
do not establish convergence of the projected force equations.

These fields have not been re-equilibrated under the higher rules. The
diagnostic neither rejects the original solution of its recorded discrete
equations nor quantifies a pressure-peak error. It provides no new pore-domain,
propagation or physical-flow acceptance. The next comparison needs fresh
higher-rule equilibrium and loading, with corresponding independent domain,
force and work gates at unchanged tolerances. Preserve the running three-point
history and all its existing input/library bindings.
