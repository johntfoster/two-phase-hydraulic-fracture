# Common adaptive EG stabilization

Current implementation overlay and verification for `main.tex`:

- `EGConservativeMassBalance` and `EGSharedLiquidFluxDG` remain the common
  backward-Euler mass-inventory and centered shared-flux operators for all six
  cases. The inventories, EOS, source conversion and shared physical flux are
  unchanged from `verification/shared_eg/implementation/`.
- `EntropyViscosityAux`, `residual_type=liquid_balance`, implements
  `eq:liquid_detector_residual`, `eq:entropy_residual`, `eq:nu_ent`, `eq:nu_lin`
  and `eq:nu_h`. It reconstructs the full physical reference mass flux with a
  quadrature-weighted affine fit. RZ adds the unprojected W_r/r term. The full
  backward-Euler liquid inventory and physical/manufactured sources are retained.
- `EGFluxJumpIndicator` implements `eq:liquid_detector_jump` at internal face
  quadrature points. It is a detector, not a different numerical facet flux.
  Thread and rank reductions supply both adjoining elements with the same rate.
- `EGEntropySpread` computes the spread of reference-volume element means of
  E(S_hat) directly from the accepted raw fields, before viscosity is computed.
  This avoids the one-step lag of a separate entropy auxiliary/postprocessor.
- All cases use lambda_ent=1, lambda_lin=2, eps_E=1e-4, the same pointwise
  entropy/linear minimum followed by element averaging, and a coefficient frozen
  for the following Newton solve. No active input uses the viscosity floor or
  EGTimeLumpingCorrection. The former gas and advective detector modes remain
  explicitly selectable historical diagnostics, not the production method.

Build the preserved source snapshot in `output/continuous-tau-2026-11-04`,
then apply the `verification/shared_eg/implementation/` overlay and this overlay.
The isolated runtime applications are `.agent-runtime/adaptive-eg-2026-11-04`
(64 AD entries) and `.agent-runtime/adaptive-eg128-2026-11-04` (128 entries,
required by band/core). The common paper runner defaults to the latter.

`analytical_checks.py` verifies affine Cartesian/RZ divergence, source
cancellation and a stationary gas-compatible discontinuity detected by the
liquid facet residual. `audit_detector.py` independently rebuilds the rigid RZ
coefficient from raw EG fields and verifies the actual adaptive selector and
same-state entropy spread. It does not infer an entropy theorem or bounds.
MMS, inventory, raw-bound, deformation and constitutive checks remain separate.

New runs and failed/superseded screens are preserved in
`output/adaptive-eg-2026-11-04/`. Only `*-final` runs selected in the report are
used for the revised figures. Frozen records retain executable, application
libraries, source, inputs and hashes. Old output directories are not relabeled.

For the band/core independent fluid ledger, pass
`--viscosity-timing end_prepared` to `verification/continuous_tau/audit_inventory.py`.
The saved `mu_stab` at t_n is prepared for the next solve. Reconstruct the solve
ending at t_n with the previous accepted frame's coefficient. The auditor checks
that every accepted step has matching CSV/Exodus output before using that history.
Its default `step_saved` preserves the older TIMESTEP_BEGIN workflow. This timing
change does not change the acceptance thresholds or the numerical solution.

The retained `E_max`/`E_min` columns describe the old entropy auxiliary and are
not the production normalization. Use `raw_entropy_spread`, computed directly
by `EGEntropySpread`, to reconstruct the current coefficient. The independent
coefficient audit checks that value against the raw fields at every saved state.
