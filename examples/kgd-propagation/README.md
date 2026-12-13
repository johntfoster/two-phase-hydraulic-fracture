# KGD propagation (toughness and viscosity regimes)

Plane-strain KGD hydraulic fracture driven by constant water injection into a nearly impermeable, low-storage porous solid, using the paper's own flow closure. Two regimes from Wilson and Landis Section 4.4: toughness-dominated (K=56) and viscosity-dominated (K=0.995, with the sub-element apparent viscosity). A quarter disk of radius 160 with a circular elastic exterior, h=0.5 band, seed crack of half-length 5 equilibrated first; crack length, inlet opening and pressure are compared with a semi-analytic self-similar KGD solution (kgd_similarity.py). Runs are in progress; manuscript results are pending.

- **Manuscript:** `sec:benchmarks`
- **Status:** running — the runs are in progress; the commands below are the ones in use.
- **Cost:** toughness: 4 MPI ranks; started 2026-12-11 ~23:11 (prepare), still running ~35 h wall later with restarts; viscosity: 4 MPI ranks; started 2026-12-12 ~19:57, still running ~14 h wall later (one reboot recover)

## Before you start

Build the application once (see [building the application](setup.html)):

```sh
moose_app/build.sh
```

Run every command from the repository root. Commands that start MOOSE use the
repository's conda wrapper, `.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run --`.

## pending:kgd-comparison

KGD toughness (K=56) and viscosity (K=0.995) runs vs self-similar solution: half-length, inlet opening, net pressure in hydraulic scaling (planned)

```sh
# toughness: generate inputs, run prepare stage and launch (driver runs MOOSE itself)
python3 validation/application/kgd_theory_closure.py --name KGD-theory-toughness-r4 --regime toughness --spacing 0.5 --radius 160 --half-width 120 --radial-cells 24 --modes 4 --porosity 0.001 --biot 0.00100625 --permeability 1e-12 --exterior-bulk drained --opening-scale 0.01 --dt 1e-5 --time-stepper adaptive --nl-abs-tol 1e-9 --mpi-ranks 4 --core-height 12 --end 3.51002 --nl-rel-tol 1e-7 --drag-exponent 8 --app .agent-runtime/claude-closure-src-r4/moose_app/four_phase_fracture-opt
# toughness: prepare stage as recorded: .agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- mpiexec -n 4 .agent-runtime/claude-closure-src-r4/moose_app/four_phase_fracture-opt --n-threads=1 -i .agent-runtime/reference-model/wilson-landis/KGD-theory-toughness-r4/prepare.i Outputs/file_base=build/reference-model/wilson-landis/KGD-theory-toughness-r4-prepare
# toughness: injection stage, current live command (recovering from checkpoint):
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- mpiexec -n 4 .agent-runtime/claude-closure-src-r4/moose_app/four_phase_fracture-opt --n-threads=1 -i .agent-runtime/reference-model/wilson-landis/KGD-theory-toughness-r4/flow.i Outputs/file_base=build/reference-model/wilson-landis/KGD-theory-toughness-r4 --recover build/reference-model/wilson-landis/KGD-theory-toughness-r4_cp/0145 'Executioner/petsc_options_value=vinewtonssls preonly lu mumps 1 0 1e-14 400 bt' Executioner/nl_rel_tol=1e-4 Executioner/nl_abs_tol=1e-9 Executioner/dtmax=500
# viscosity: generate inputs, run prepare stage and launch (driver runs MOOSE itself)
python3 validation/application/kgd_theory_closure.py --name KGD-theory-viscosity-r5 --regime viscosity --spacing 0.5 --radius 160 --half-width 120 --radial-cells 24 --modes 4 --porosity 0.001 --biot 0.00100625 --permeability 1e-12 --exterior-bulk drained --opening-scale 0.01 --dt 1e-5 --time-stepper adaptive --nl-abs-tol 1e-9 --mpi-ranks 4 --core-height 12 --end 2.51002 --nl-rel-tol 1e-6 --drag-exponent 8 --aperture-correction --element-mean-fraction --app .agent-runtime/claude-closure-src-r9/moose_app/four_phase_fracture-opt
# viscosity: prepare stage as recorded: .agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- mpiexec -n 4 .agent-runtime/claude-closure-src-r9/moose_app/four_phase_fracture-opt --n-threads=1 -i .agent-runtime/reference-model/wilson-landis/KGD-theory-viscosity-r5/prepare.i Outputs/file_base=build/reference-model/wilson-landis/KGD-theory-viscosity-r5-prepare
# viscosity: injection stage, current live command (recovering from checkpoint):
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- mpiexec -n 4 .agent-runtime/claude-closure-src-r9/moose_app/four_phase_fracture-opt --n-threads=1 -i .agent-runtime/reference-model/wilson-landis/KGD-theory-viscosity-r5/flow.i Outputs/file_base=build/reference-model/wilson-landis/KGD-theory-viscosity-r5 --recover build/reference-model/wilson-landis/KGD-theory-viscosity-r5_cp/0078
python3 validation/application/kgd_theory_compare.py --toughness KGD-theory-toughness-r4 --viscosity KGD-theory-viscosity-r5 --eta 0.01 --M 24 --out build/application/KGD-theory-comparison-r5
```

Outputs: `build/application/KGD-theory-comparison-r5.pdf`

## Code revision used for the published result

- toughness: r4; viscosity: r9

Results are reproduced with `moose_app/` as committed. Where the published result
was computed with an earlier source tree, that difference is listed here and the
rerun on `moose_app/` is tracked in [SITE_GOAL.md](https://github.com/johntfoster/two-phase-hydraulic-fracture/blob/main/SITE_GOAL.md).

## Known gaps

- Exact kgd_theory_closure.py argv was not recorded; generator command is reconstructed from the prepare receipt parameters (--dtmax unknown: receipt shows physical dtmax 5e4 but live run overrides Executioner/dtmax=500)
- Manuscript s7_kgd.tex says 'Results pending'; no figure or label exists yet; planned figure inferred from kgd_theory_compare.py and existing build/application/KGD-theory-comparison-r4.pdf (Dec 12 draft from earlier runs)
- Toughness run (r4) and viscosity run (r9) were built from trees that differ from moose_app; reproducing with moose_app may not be bitwise identical (r9 differs only in element-mean-fraction scope in ADFractureFluidBalance.C)
- Toughness run uses CLI overrides (petsc vinewtonssls/mumps, nl_rel_tol 1e-4, dtmax 500) that are not in flow.i; these must be baked into the promoted input
- flow.i files contain absolute paths to disk.msh and build/...-prepare.e
- kgd_theory_compare.py defaults point at superseded runs (lowstore-r2); must pass --toughness KGD-theory-toughness-r4 --viscosity KGD-theory-viscosity-r5
- `build/reference-model/wilson-landis/KGD-theory-toughness-r4.e` exceeds the 5 MB example limit and is not copied.
- `build/reference-model/wilson-landis/KGD-theory-viscosity-r5.e` exceeds the 5 MB example limit and is not copied.

## Inputs copied into this example

Generated inputs that the drivers write under `.agent-runtime/` are copied into
`examples/kgd-propagation/inputs/` so that they can be read without running the generators.
