# Two-phase flow in intact rock

Two-phase transport in intact (undamaged) porous material. A 1D core is flooded by gas and compared with the Buckley-Leverett entropy solution on 16, 32 and 64 cells (with a smooth-pulse convergence check), and a closed core relaxes a cosine saturation perturbation by capillary diffusion, compared against the analytic diffusion solution for rigid grains and an independent finite-volume reference for compliant grains (K_s=25). A closed compression box with two compressible fluids (no figure) checks mass, energy and Jacobian consistency.

- **Manuscript:** `sec:matrix-flow`; `tab:matrix-flow`, `fig:matrix-flow`
- **Status:** complete
- **Cost:** As fig:matrix-flow plus three rigid capillary runs (1 rank, <1 min each).

## Before you start

Build the application once (see [building the application](setup.html)):

```sh
moose_app/build.sh
```

Run every command from the repository root. Commands that start MOOSE use the
repository's conda wrapper, `.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run --`.

## tab:matrix-flow

Two-phase flow in intact material under joint mesh/time refinement: displacement front (S_g L1, pressure max, breakthrough), capillary redistribution rigid and compliant mineral (S_g L1, p_w L2) at 16/32/64 cells.

```sh
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 validation/reference_model/verify_continuous_core_flood.py --name continuous-core-flood-r1 --app moose_app/four_phase_fracture-opt   # writes .agent-runtime/reference-model/continuous-core-flood-r1/*.i, runs flood+pulse at 16/32/64 cells serially (app -i deck --n-threads=1 Outputs/file_base=build/reference-model/continuous-core-flood-r1[-pulse]-N), writes validation/evidence/reference-model/continuous-core-flood-r1.json
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 validation/reference_model/capillary_matrix_redistribution.py --name physical-grain-capillary-redistribution-n16-r1 --cells 16 --app .agent-runtime/damaged-grain-compliance-cohort-r1/moose_app/four_phase_fracture-opt   # internally mpiexec -n 1 ... -i .agent-runtime/reference-model/physical-grain-capillary-redistribution-n16-r1/flow.i
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 validation/reference_model/capillary_matrix_redistribution.py --name physical-grain-capillary-redistribution-n32-r1 --cells 32 --app .agent-runtime/damaged-grain-compliance-cohort-r1/moose_app/four_phase_fracture-opt   # internally mpiexec -n 1 ... -i .agent-runtime/reference-model/physical-grain-capillary-redistribution-n32-r1/flow.i
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 validation/reference_model/capillary_matrix_redistribution.py --name physical-grain-capillary-redistribution-n64-r1 --cells 64 --app .agent-runtime/damaged-grain-compliance-cohort-r1/moose_app/four_phase_fracture-opt   # internally mpiexec -n 1 ... -i .agent-runtime/reference-model/physical-grain-capillary-redistribution-n64-r1/flow.i
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 validation/reference_model/finite_grain_capillary_matrix.py --name finite-grain-capillary-matrix-n16-r1 --cells 16 --app .agent-runtime/damaged-grain-compliance-cohort-r1/moose_app/four_phase_fracture-opt   # dt=0.2/N to t=0.2; internally: mpiexec -n 1 <app> --n-threads=1 -i .agent-runtime/reference-model/finite-grain-capillary-matrix-n16-r1/flow.i Outputs/file_base=build/reference-model/finite-grain-capillary-matrix-n16-r1
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 validation/reference_model/finite_grain_capillary_matrix.py --name finite-grain-capillary-matrix-n32-r1 --cells 32 --app .agent-runtime/damaged-grain-compliance-cohort-r1/moose_app/four_phase_fracture-opt   # dt=0.2/N to t=0.2; internally: mpiexec -n 1 <app> --n-threads=1 -i .agent-runtime/reference-model/finite-grain-capillary-matrix-n32-r1/flow.i Outputs/file_base=build/reference-model/finite-grain-capillary-matrix-n32-r1
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 validation/reference_model/finite_grain_capillary_matrix.py --name finite-grain-capillary-matrix-n64-r1 --cells 64 --app .agent-runtime/damaged-grain-compliance-cohort-r1/moose_app/four_phase_fracture-opt   # dt=0.2/N to t=0.2; internally: mpiexec -n 1 <app> --n-threads=1 -i .agent-runtime/reference-model/finite-grain-capillary-matrix-n64-r1/flow.i Outputs/file_base=build/reference-model/finite-grain-capillary-matrix-n64-r1
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 validation/reference_model/audit_capillary_matrix_redistribution_r2.py physical-grain-capillary-redistribution-n16-r1 --name physical-grain-capillary-redistribution-n16-audit-r2
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 validation/reference_model/audit_capillary_matrix_redistribution_r2.py physical-grain-capillary-redistribution-n32-r1 --name physical-grain-capillary-redistribution-n32-audit-r2
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 validation/reference_model/audit_capillary_matrix_redistribution_r2.py physical-grain-capillary-redistribution-n64-r1 --name physical-grain-capillary-redistribution-n64-audit-r2
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 validation/reference_model/finite_grain_capillary_reference.py --name finite-grain-capillary-reference-r1   # independent 128/256/512-cell FV reference -> build/reference-model/finite-grain-capillary-reference-r1.npz
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 validation/reference_model/verify_finite_grain_capillary_reference_time.py --reference validation/evidence/reference-model/finite-grain-capillary-reference-r1.json --name finite-grain-capillary-reference-time-r1
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 validation/reference_model/audit_finite_grain_capillary_matrix.py finite-grain-capillary-matrix-n16-r1 --reference validation/evidence/reference-model/finite-grain-capillary-reference-r1.json --name finite-grain-capillary-matrix-n16-audit-r1
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 validation/reference_model/audit_capillary_matrix_material.py finite-grain-capillary-matrix-n16-r1 --name finite-grain-capillary-matrix-n16-material-r1
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 validation/reference_model/audit_finite_grain_capillary_matrix.py finite-grain-capillary-matrix-n32-r1 --reference validation/evidence/reference-model/finite-grain-capillary-reference-r1.json --name finite-grain-capillary-matrix-n32-audit-r1
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 validation/reference_model/audit_capillary_matrix_material.py finite-grain-capillary-matrix-n32-r1 --name finite-grain-capillary-matrix-n32-material-r1
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 validation/reference_model/audit_finite_grain_capillary_matrix.py finite-grain-capillary-matrix-n64-r1 --reference validation/evidence/reference-model/finite-grain-capillary-reference-r1.json --name finite-grain-capillary-matrix-n64-audit-r1
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 validation/reference_model/audit_capillary_matrix_material.py finite-grain-capillary-matrix-n64-r1 --name finite-grain-capillary-matrix-n64-material-r1
```

Outputs: `(hand-entered LaTeX table in sections/s7_verification.tex)`

## fig:matrix-flow

Two-phase flow in intact material: Buckley-Leverett displacement on 16/32/64 cells (top) and capillary redistribution with compliant mineral at t=0.2 (bottom).

```sh
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 validation/reference_model/verify_continuous_core_flood.py --name continuous-core-flood-r2 --app .agent-runtime/core-flood-head-09e8e77/moose_app/four_phase_fracture-opt   # writes .agent-runtime/reference-model/continuous-core-flood-r2/*.i, runs flood+pulse at 16/32/64 cells serially (app -i deck --n-threads=1 Outputs/file_base=build/reference-model/continuous-core-flood-r2[-pulse]-N), writes validation/evidence/reference-model/continuous-core-flood-r2.json
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 validation/reference_model/finite_grain_capillary_matrix.py --name finite-grain-capillary-matrix-n16-r1 --cells 16 --app .agent-runtime/damaged-grain-compliance-cohort-r1/moose_app/four_phase_fracture-opt   # dt=0.2/N to t=0.2; internally: mpiexec -n 1 <app> --n-threads=1 -i .agent-runtime/reference-model/finite-grain-capillary-matrix-n16-r1/flow.i Outputs/file_base=build/reference-model/finite-grain-capillary-matrix-n16-r1
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 validation/reference_model/finite_grain_capillary_matrix.py --name finite-grain-capillary-matrix-n32-r1 --cells 32 --app .agent-runtime/damaged-grain-compliance-cohort-r1/moose_app/four_phase_fracture-opt   # dt=0.2/N to t=0.2; internally: mpiexec -n 1 <app> --n-threads=1 -i .agent-runtime/reference-model/finite-grain-capillary-matrix-n32-r1/flow.i Outputs/file_base=build/reference-model/finite-grain-capillary-matrix-n32-r1
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 validation/reference_model/finite_grain_capillary_matrix.py --name finite-grain-capillary-matrix-n64-r1 --cells 64 --app .agent-runtime/damaged-grain-compliance-cohort-r1/moose_app/four_phase_fracture-opt   # dt=0.2/N to t=0.2; internally: mpiexec -n 1 <app> --n-threads=1 -i .agent-runtime/reference-model/finite-grain-capillary-matrix-n64-r1/flow.i Outputs/file_base=build/reference-model/finite-grain-capillary-matrix-n64-r1
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 validation/reference_model/plot_explicit_grain_core_flood.py --name continuous-core-flood-r2 --smooth-evidence validation/evidence/reference-model/continuous-core-flood-r2.json   (cwd=repo root; needs validation/reference_model on PYTHONPATH, e.g. PYTHONPATH=validation/reference_model; refuses to overwrite: delete the PDF and validation/evidence/reference-model/continuous-core-flood-r2-cell-traces-figure.json first)
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 validation/application/paper_fig_capillary.py --name capillary-finite-grain   (cwd=repo root; writes build/application/capillary-finite-grain.{pdf,json})
```

Outputs: `build/reference-model/continuous-core-flood-r2-cell-traces.pdf`, `build/application/capillary-finite-grain.pgf`, `build/application/capillary-finite-grain.pdf`

## Code revision used for the published result

- core flood: continuous-core-flood-r2 was run on moose_app as committed at 09e8e77 (.agent-runtime/core-flood-head-09e8e77/moose_app, lib sha256 1f4bb29a...); it reproduces every r1 record (2026-12-07 build, lib 408407bf...) bit for bit, so the table values are unchanged. capillary-finite-grain: damaged-grain-compliance-cohort-r1 (.agent-runtime/damaged-grain-compliance-cohort-r1/moose_app, lib sha256 f79f04a9...). Source differs from moose_app: ADFractureWeakBalance, ADFractureFluidBalance, ADReferenc

Results are reproduced with `moose_app/` as committed. Where the published result
was computed with an earlier source tree, that difference is listed here and the
rerun on `moose_app/` is tracked in [SITE_GOAL.md](https://github.com/johntfoster/two-phase-hydraulic-fracture/blob/main/SITE_GOAL.md).

## Known gaps

- All scripts in validation/reference_model and validation/application are untracked (not ignored); all evidence JSON under validation/evidence/reference-model is untracked.
- Capillary runs used the frozen damaged-grain-compliance-cohort-r1 tree, whose ADFractureWeakBalance/ADFractureFluidBalance/ADReferenceDamageEnergy/ReferenceEGBrinkmanTransport sources differ from moose_app; equivalence with moose_app on these decks not demonstrated.
- Caption says panel (d) includes the smooth pulse, but the existing PDF (sha 86a63767) has no pulse curve; plot was run without --smooth-evidence, and no separate smooth-pulse receipt matching the script's expectations was identified (core-flood-penalty-and-smooth-pulse-r1.json is from an older library).
- Compression-box paragraph (2.7e-15 field, 3.5e-15 mass, 6.8e-13 power, 5.9e-8 Jacobian) is a separate evidence chain with no figure/table: validation/evidence/reference-model/explicit-compliance-capillary-box-summary-r1.json (summarize_compliant_closed_boxes.py) binding eight explicit-{physical,zero}-capillary-box-{velocity,relative}-{independent,condensed}-r1 runs from validation/reference_model/closed_box_compliance.py (runbook agent_workflows/compliant-capillary-box.md) on the damaged-grain-compliance-cohort-r1 app, field audit verify_compliant_closed_fields.py; decks in .agent-runtime/reference-model/explicit-*-capillary-box-*-r1.i.
- Core-flood library 408407bf... no longer exists; rerunning with current moose_app gives a different binary (receipt app/library hashes will not match; plot script asserts bindings of build/*.e/.csv and scripts only, so a fresh rerun under new names is required).
- Plot scripts refuse to overwrite existing outputs and hash-check bindings with absolute paths; a public reproduction needs a relaxed/relative-path variant.
- Same binary/tracking gaps as fig:matrix-flow.
- Table values are typed by hand; no script emits the LaTeX table. Values checked against evidence: displacement 16-cell 6.81e-2/3.94e-2/0.6902 = continuous-core-flood-r1.json records[0]; rigid 4.56e-4/5.08e-5 = physical-grain-capillary-redistribution-n16-audit-r2; compliant 4.53e-4/5.10e-5 = finite-grain-capillary-matrix-n16-audit-r1.
- Text-only numbers in the same subsection (smooth-pulse L2 orders 2.06/2.63 come from continuous-core-flood-r1.json smooth_L2_orders; mass defects/energy ledger from the audits).

## Inputs copied into this example

Generated inputs that the drivers write under `.agent-runtime/` are copied into
`examples/matrix-flow/inputs/` so that they can be read without running the generators.
