# Capillary equilibrium across a crack

A 6x6 closed rigid block with a fixed seed crack (half-length 1) starting at uniform gas saturation 0.3. Only two-phase flow and the damage-dependent capillary energy act, so the fluids relax until the capillary pressure c(alpha) S_g is uniform: gas collects in the crack (S_g rises to 0.55) and the matrix gives some up. The test checks the final saturation against P/c(alpha), monotone energy decay and gas-mass conservation; one 2-rank MOOSE transient to t=400.

- **Manuscript:** `sec:capillary-band`; `fig:capillary-band`
- **Status:** complete
- **Cost:** 2 MPI ranks x ~62 min wall (flow.i 23:21 to run.log 00:23)

## Before you start

Build the application once (see [building the application](setup.html)):

```sh
moose_app/build.sh
```

Run every command from the repository root. Commands that start MOOSE use the
repository's conda wrapper, `.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run --`.

## fig:capillary-band

Capillary equilibrium across a fixed crack (c_R=0.1, c_F=0.05): (a) S_g across the crack centre at t=400 vs P/c(alpha); (b) relative spread of capillary pressure.

```sh
cd <repo>; .agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 validation/application/capillary_band_rigid.py --name CAP-band-rigid-r2 --app moose_app/four_phase_fracture-opt --dt 20 --end 400
driver runs: mpiexec -n 2 <APP> --n-threads=1 -i .agent-runtime/application/CAP-band-rigid-r2/flow.i Outputs/file_base=build/application/CAP-band-rigid-r2  (the driver calls mpiexec directly; launch it inside the conda wrapper)
cd validation/application && python3 check_capillary_band.py --case CAP-band-rigid-r2 --out build/application/capillary-band
python3 validation/application/check_capillary_band.py --case CAP-band-rigid-r2 --out build/application/capillary-band   # run from validation/application or with it on PYTHONPATH (imports plot_gas_water); needs netCDF4
```

Outputs: `build/application/capillary-band.pdf`, `build/application/capillary-band.png`, `build/application/capillary-band.json`

## Code revision used for the published result

- r10

Results are reproduced with `moose_app/` as committed. Where the published result
was computed with an earlier source tree, that difference is listed here and the
rerun on `moose_app/` is tracked in [SITE_GOAL.md](https://github.com/johntfoster/two-phase-hydraulic-fracture/blob/main/SITE_GOAL.md).

## Known gaps

- Text numbers (0.30->0.55, 0.29, 0.65%, 0.52->0.012, 9.6e-5) match build/application/capillary-band.json
- The gas_water_fracture.py template (.agent-runtime/reference-model/maintained-pressure-capillary-n8-gradient-mpi2-r1/flow.i) is git-ignored and its origin was not traced; it must be promoted
- check_capillary_band.py --out is resolved relative to the repo root (ROOT/args.out), but `import plot_gas_water` requires cwd=validation/application or PYTHONPATH
- `build/application/CAP-band-rigid-r2.e` exceeds the 5 MB example limit and is not copied.

## Inputs copied into this example

Generated inputs that the drivers write under `.agent-runtime/` are copied into
`examples/capillary-band/inputs/` so that they can be read without running the generators.
