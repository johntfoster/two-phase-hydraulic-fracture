# Gas–water hydraulic fracture

Application: a seed crack in a 24x24 clamped, sealed block of tight rock holding gas and water is driven by injection at its centre. Three cases: water into rock at initial gas saturation 0.6 and 0.3, and gas into rock at 0.1. The calculations show how gas content and injected phase change breakdown pressure, crack shape and fluid distribution; they use layered slit relative permeabilities, damage-dependent capillarity, the sub-element viscosity correction and lumped storage. Runs are in progress; manuscript results are pending.

- **Manuscript:** `sec:two-phase-fracture`
- **Status:** running — the runs are in progress; the commands below are the ones in use.
- **Cost:** 3 runs x 2 MPI ranks; started 2026-12-12 ~20:00, still running ~14 h wall later (one reboot recover; gas run extended to end_time 12)

## Before you start

Build the application once (see [building the application](setup.html)):

```sh
moose_app/build.sh
```

Run every command from the repository root. Commands that start MOOSE use the
repository's conda wrapper, `.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run --`.

## pending:gw-history

Gas-water fracture histories for three cases: inlet pressure, crack half-length, opening vs injected volume (planned)

```sh
# GW-water-sg0p3-r14: generate input and launch (driver runs mpiexec itself unless --write-only)
python3 validation/application/gas_water_fracture.py --name GW-water-sg0p3-r14 --sg0 0.3 --rate 0.1 --h 0.2 --h-far 2.5 --L 24 --mid 2 --h-mid 0.5 --band-x 4.5 --band-y 0.75 --source-radius 0.3 --source-ry 0.19 --lumped --snes-type vinewtonrsls --dt 0.05 --dt-prepare 0.05 --end 4 --Kg 0.002 --Kw 0.22 --mu-g 2e-15 --mu-w 1e-13 --kappa 1e-17 --pc-curv 1e-4 --crack-pc-curv 1e-8 --slit-layers --Gcs 2.1e-5 --length 0.4 --damage-viscosity 2e-7 --fraction-floor 1e-4 --saturation-tolerance 0.02 --drag-exponent 8 --aperture-cutoff 1.0001 --element-mean-fraction --np 2 --app moose_app/four_phase_fracture-opt
# GW-water-sg0p3-r14: current live command:
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- mpiexec -n 2 moose_app/four_phase_fracture-opt --n-threads=1 -i .agent-runtime/application/GW-water-sg0p3-r14/flow.i Outputs/file_base=build/application/GW-water-sg0p3-r14 --recover build/application/GW-water-sg0p3-r14_cp/0039
# GW-water-sg0p6-r14: generate input and launch (driver runs mpiexec itself unless --write-only)
python3 validation/application/gas_water_fracture.py --name GW-water-sg0p6-r14 --sg0 0.6 --rate 0.1 --h 0.2 --h-far 2.5 --L 24 --mid 2 --h-mid 0.5 --band-x 4.5 --band-y 0.75 --source-radius 0.3 --source-ry 0.19 --lumped --snes-type vinewtonrsls --dt 0.05 --dt-prepare 0.05 --end 4 --Kg 0.002 --Kw 0.22 --mu-g 2e-15 --mu-w 1e-13 --kappa 1e-17 --pc-curv 1e-4 --crack-pc-curv 1e-8 --slit-layers --Gcs 2.1e-5 --length 0.4 --damage-viscosity 2e-7 --fraction-floor 1e-4 --saturation-tolerance 0.02 --drag-exponent 8 --aperture-cutoff 1.0001 --element-mean-fraction --np 2 --app moose_app/four_phase_fracture-opt
# GW-water-sg0p6-r14: current live command:
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- mpiexec -n 2 moose_app/four_phase_fracture-opt --n-threads=1 -i .agent-runtime/application/GW-water-sg0p6-r14/flow.i Outputs/file_base=build/application/GW-water-sg0p6-r14 --recover build/application/GW-water-sg0p6-r14_cp/0051
# GW-gas-sg0p1-r14: generate input and launch (driver runs mpiexec itself unless --write-only)
python3 validation/application/gas_water_fracture.py --name GW-gas-sg0p1-r14 --sg0 0.1 --rate 0.003 --gas-fraction 1 --h 0.2 --h-far 2.5 --L 24 --mid 2 --h-mid 0.5 --band-x 4.5 --band-y 0.75 --source-radius 0.3 --source-ry 0.19 --lumped --snes-type vinewtonrsls --dt 0.05 --dt-prepare 0.05 --end 4 --Kg 0.002 --Kw 0.22 --mu-g 2e-15 --mu-w 1e-13 --kappa 1e-17 --pc-curv 1e-4 --crack-pc-curv 1e-8 --slit-layers --Gcs 2.1e-5 --length 0.4 --damage-viscosity 2e-7 --fraction-floor 1e-4 --saturation-tolerance 0.02 --drag-exponent 8 --aperture-cutoff 1.0001 --element-mean-fraction --np 2 --app moose_app/four_phase_fracture-opt
# GW-gas-sg0p1-r14: current live command:
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- mpiexec -n 2 moose_app/four_phase_fracture-opt --n-threads=1 -i .agent-runtime/application/GW-gas-sg0p1-r14/flow.i Outputs/file_base=build/application/GW-gas-sg0p1-r14 --recover build/application/GW-gas-sg0p1-r14_cp/0080 Executioner/end_time=12 Postprocessors/dt_cap/function=0.1
python3 validation/application/plot_gas_water.py --cases GW-water-sg0p6-r14 GW-water-sg0p3-r14 GW-gas-sg0p1-r14 --labels 'water into $S_{g0}=0.6$' 'water into $S_{g0}=0.3$' 'gas into $S_{g0}=0.1$' --out build/application/gas-water-fracture-r14
```

Outputs: `build/application/gas-water-fracture-r14-history.pdf`

## pending:gw-maps

Gas-water fracture field maps (saturation/pressure/damage) per case at final state (planned)

```sh
# GW-water-sg0p3-r14: generate input and launch (driver runs mpiexec itself unless --write-only)
python3 validation/application/gas_water_fracture.py --name GW-water-sg0p3-r14 --sg0 0.3 --rate 0.1 --h 0.2 --h-far 2.5 --L 24 --mid 2 --h-mid 0.5 --band-x 4.5 --band-y 0.75 --source-radius 0.3 --source-ry 0.19 --lumped --snes-type vinewtonrsls --dt 0.05 --dt-prepare 0.05 --end 4 --Kg 0.002 --Kw 0.22 --mu-g 2e-15 --mu-w 1e-13 --kappa 1e-17 --pc-curv 1e-4 --crack-pc-curv 1e-8 --slit-layers --Gcs 2.1e-5 --length 0.4 --damage-viscosity 2e-7 --fraction-floor 1e-4 --saturation-tolerance 0.02 --drag-exponent 8 --aperture-cutoff 1.0001 --element-mean-fraction --np 2 --app moose_app/four_phase_fracture-opt
# GW-water-sg0p3-r14: current live command:
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- mpiexec -n 2 moose_app/four_phase_fracture-opt --n-threads=1 -i .agent-runtime/application/GW-water-sg0p3-r14/flow.i Outputs/file_base=build/application/GW-water-sg0p3-r14 --recover build/application/GW-water-sg0p3-r14_cp/0039
# GW-water-sg0p6-r14: generate input and launch (driver runs mpiexec itself unless --write-only)
python3 validation/application/gas_water_fracture.py --name GW-water-sg0p6-r14 --sg0 0.6 --rate 0.1 --h 0.2 --h-far 2.5 --L 24 --mid 2 --h-mid 0.5 --band-x 4.5 --band-y 0.75 --source-radius 0.3 --source-ry 0.19 --lumped --snes-type vinewtonrsls --dt 0.05 --dt-prepare 0.05 --end 4 --Kg 0.002 --Kw 0.22 --mu-g 2e-15 --mu-w 1e-13 --kappa 1e-17 --pc-curv 1e-4 --crack-pc-curv 1e-8 --slit-layers --Gcs 2.1e-5 --length 0.4 --damage-viscosity 2e-7 --fraction-floor 1e-4 --saturation-tolerance 0.02 --drag-exponent 8 --aperture-cutoff 1.0001 --element-mean-fraction --np 2 --app moose_app/four_phase_fracture-opt
# GW-water-sg0p6-r14: current live command:
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- mpiexec -n 2 moose_app/four_phase_fracture-opt --n-threads=1 -i .agent-runtime/application/GW-water-sg0p6-r14/flow.i Outputs/file_base=build/application/GW-water-sg0p6-r14 --recover build/application/GW-water-sg0p6-r14_cp/0051
# GW-gas-sg0p1-r14: generate input and launch (driver runs mpiexec itself unless --write-only)
python3 validation/application/gas_water_fracture.py --name GW-gas-sg0p1-r14 --sg0 0.1 --rate 0.003 --gas-fraction 1 --h 0.2 --h-far 2.5 --L 24 --mid 2 --h-mid 0.5 --band-x 4.5 --band-y 0.75 --source-radius 0.3 --source-ry 0.19 --lumped --snes-type vinewtonrsls --dt 0.05 --dt-prepare 0.05 --end 4 --Kg 0.002 --Kw 0.22 --mu-g 2e-15 --mu-w 1e-13 --kappa 1e-17 --pc-curv 1e-4 --crack-pc-curv 1e-8 --slit-layers --Gcs 2.1e-5 --length 0.4 --damage-viscosity 2e-7 --fraction-floor 1e-4 --saturation-tolerance 0.02 --drag-exponent 8 --aperture-cutoff 1.0001 --element-mean-fraction --np 2 --app moose_app/four_phase_fracture-opt
# GW-gas-sg0p1-r14: current live command:
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- mpiexec -n 2 moose_app/four_phase_fracture-opt --n-threads=1 -i .agent-runtime/application/GW-gas-sg0p1-r14/flow.i Outputs/file_base=build/application/GW-gas-sg0p1-r14 --recover build/application/GW-gas-sg0p1-r14_cp/0080 Executioner/end_time=12 Postprocessors/dt_cap/function=0.1
python3 validation/application/plot_gas_water.py --cases GW-water-sg0p6-r14 GW-water-sg0p3-r14 GW-gas-sg0p1-r14 --labels 'water into $S_{g0}=0.6$' 'water into $S_{g0}=0.3$' 'gas into $S_{g0}=0.1$' --out build/application/gas-water-fracture-r14
```

Outputs: `build/application/gas-water-fracture-r14-maps.pdf`

## Code revision used for the published result

- r10

Results are reproduced with `moose_app/` as committed. Where the published result
was computed with an earlier source tree, that difference is listed here and the
rerun on `moose_app/` is tracked in [SITE_GOAL.md](https://github.com/johntfoster/two-phase-hydraulic-fracture/blob/main/SITE_GOAL.md).

## Known gaps

- Generator launches MOOSE directly via plain mpiexec (no conda wrapper) unless --write-only is given
- Manuscript s8_application.tex says 'Results pending'; no figure label yet; planned figures inferred from plot_gas_water.py outputs (history + maps) and earlier drafts build/application/gas-water-fracture-*.pdf (r8 runs) and gw-gas-only-*.pdf (r14 gas to t=4)
- Provenance of the template input maintained-pressure-capillary-n8-gradient-mpi2-r1/flow.i not traced
- The run in s8 text uses rate 0.1 water, 3e-3 gas mass rate; GW-gas-sg0p1-r14 needed CLI overrides end_time=12, dt_cap=0.1 not in flow.i
- plot_gas_water.py defaults to superseded r8 cases; must pass --cases GW-water-sg0p6-r14 GW-water-sg0p3-r14 GW-gas-sg0p1-r14
- plot_gas_water.py reads parameters.json from .agent-runtime/application/<case>/
- `build/application/GW-water-sg0p3-r14.e` exceeds the 5 MB example limit and is not copied.
- `build/application/GW-water-sg0p6-r14.e` exceeds the 5 MB example limit and is not copied.
- `build/application/GW-gas-sg0p1-r14.e` exceeds the 5 MB example limit and is not copied.

## Inputs copied into this example

Generated inputs that the drivers write under `.agent-runtime/` are copied into
`examples/gas-water-fracture/inputs/` so that they can be read without running the generators.
