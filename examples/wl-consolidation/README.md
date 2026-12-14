# Wilson–Landis consolidation

The one-dimensional consolidation problem of Wilson and Landis (2016, Sec. 4.2): a 200-long layer loaded through a fluid reservoir at one face, fixed and impermeable at the other. Settlement and far-face pressure from the finite material at small load are compared with the classical Biot series solution under joint mesh/time refinement (100/40, 200/80, 400/160) and with digitized curves from the original paper. Each run is a short serial MOOSE transient.

- **Manuscript:** `sec:consolidation`; `tab:consolidation`, `fig:consolidation`
- **Status:** complete
- **Cost:** 1 core; 3 cases + field audits 440 s total wall (2026-12-06 17:35-17:42)

## Before you start

Build the application once (see [building the application](setup.html)):

```sh
moose_app/build.sh
```

Run every command from the repository root. Commands that start MOOSE use the
repository's conda wrapper, `.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run --`.

## tab:consolidation

Maximum normalized settlement/pressure errors vs linear series solution for 100/40, 200/80, 400/160 cells/steps.

```sh
cd <repo>; .agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 .agent-runtime/run-explicit-consolidation-refinements-r1.py   # or, per (N,M) in (100,40),(200,80),(400,160):
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 validation/reference_model/wilson_landis/consolidation_explicit_grain.py --name explicit-grain-WL-consolidation-nN-tM-r1 --cells N --steps M --app <APP>
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 validation/reference_model/wilson_landis/verify_explicit_consolidation_fields.py explicit-grain-WL-consolidation-nN-tM-r1 --name explicit-grain-WL-consolidation-nN-tM-r1-fields
recorded MOOSE call: mpiexec -n 1 .agent-runtime/damaged-grain-compliance-cohort-r1/moose_app/four_phase_fracture-opt --n-threads=1 -i .agent-runtime/reference-model/<case>/flow.i Outputs/file_base=build/reference-model/<case>
python3 validation/application/paper_fig_consolidation.py --name wl-consolidation --cases explicit-grain-WL-consolidation-n100-t40-r1 explicit-grain-WL-consolidation-n200-t80-r1 explicit-grain-WL-consolidation-n400-t160-r1
```

Outputs: `(hand-typed in sections/s7_verification.tex)`

## fig:consolidation

Consolidation of a layer loaded through a reservoir surface: (a) settlement, (b) far-face pressure; present (solid), series (dashed), Wilson-Landis digitized (dotted).

```sh
cd <repo>; .agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 .agent-runtime/run-explicit-consolidation-refinements-r1.py   # or, per (N,M) in (100,40),(200,80),(400,160):
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 validation/reference_model/wilson_landis/consolidation_explicit_grain.py --name explicit-grain-WL-consolidation-nN-tM-r1 --cells N --steps M --app <APP>
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 validation/reference_model/wilson_landis/verify_explicit_consolidation_fields.py explicit-grain-WL-consolidation-nN-tM-r1 --name explicit-grain-WL-consolidation-nN-tM-r1-fields
recorded MOOSE call: mpiexec -n 1 .agent-runtime/damaged-grain-compliance-cohort-r1/moose_app/four_phase_fracture-opt --n-threads=1 -i .agent-runtime/reference-model/<case>/flow.i Outputs/file_base=build/reference-model/<case>
python3 validation/application/paper_fig_consolidation.py --name wl-consolidation --cases explicit-grain-WL-consolidation-n100-t40-r1 explicit-grain-WL-consolidation-n200-t80-r1 explicit-grain-WL-consolidation-n400-t160-r1
python3 validation/application/paper_fig_consolidation.py --name wl-consolidation --cases explicit-grain-WL-consolidation-n100-t40-r1 explicit-grain-WL-consolidation-n200-t80-r1 explicit-grain-WL-consolidation-n400-t160-r1   # cwd=repo root
```

Outputs: `build/application/wl-consolidation.pdf`, `build/application/wl-consolidation.pgf`, `build/application/wl-consolidation.json`

## Code revision used for the published result

- damaged-grain-compliance-cohort-r1

Results are reproduced with `moose_app/` as committed. Where the published result
was computed with an earlier source tree, that difference is listed here and the
rerun on `moose_app/` is tracked in [SITE_GOAL.md](https://github.com/johntfoster/two-phase-hydraulic-fracture/blob/main/SITE_GOAL.md).

## Known gaps

- Generator scripts refuse to overwrite existing runtime dirs/receipts (exist_ok=False / assert not exists)
- Run binary is the damaged-grain-compliance-cohort-r1 tree (48 src/include differences from moose_app); never rerun on moose_app/r10
- Table values are typed by hand; they equal maximum_settlement_series_error / maximum_pressure_series_error in the three -series.json receipts (verified: 1.12e-2/3.55e-2, 5.86e-3/1.86e-2, 2.97e-3/9.42e-3). No script writes the table.
- Text: digitized-curve differences 1.7e-3/2.8e-3 match wl-consolidation.json (n400); 1.2e-13 cell balance from -fields.json
- consolidation_explicit_grain.py default --app points at the cohort tree; pass --app explicitly for moose_app
- paper_fig_consolidation.py asserts sha256 of every bound file (including the cohort binary and library) -> a rebuild from moose_app fails these asserts until re-pinned
- `build/reference-model/explicit-grain-WL-consolidation-n400-t160-r1.e` exceeds the 5 MB example limit and is not copied.

## Inputs copied into this example

Generated inputs that the drivers write under `.agent-runtime/` are copied into
`examples/wl-consolidation/inputs/` so that they can be read without running the generators.
