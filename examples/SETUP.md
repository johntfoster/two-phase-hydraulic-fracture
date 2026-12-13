# Building the application

Every example uses the MOOSE application in `moose_app/`. Build it once, then follow
the page of the example you want to reproduce.

## 1. Clone with the shared workflow submodule

```sh
git clone --recurse-submodules https://github.com/johntfoster/two-phase-hydraulic-fracture.git
cd two-phase-hydraulic-fracture
```

All later commands run from the repository root.

## 2. Create the MOOSE conda environment and framework

The repository's wrapper installs a local Miniforge if needed, creates the `moose`
conda environment, checks out the pinned MOOSE framework under `.agent-runtime/moose`
and builds it. Building the framework takes most of an hour.

```sh
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh setup
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh verify
```

To reuse an existing MOOSE checkout, link it at `.agent-runtime/moose` instead.

## 3. Build the application

```sh
moose_app/build.sh
```

This produces `moose_app/four_phase_fracture-opt`. The build links against the
prebuilt framework and never rebuilds it.

## 4. Python for checks and figures

The drivers, checks and plotting scripts need Python 3.10 or later with NumPy, SciPy,
SymPy, Matplotlib and netCDF4 (for reading Exodus output). The `moose` conda
environment provides them; run Python through the wrapper so that the drivers find
`mpiexec` and the same libraries as the application:

```sh
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 <script> ...
```

## Running MOOSE directly

```sh
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- \
  mpiexec -n 2 moose_app/four_phase_fracture-opt --n-threads=1 -i <input>.i
```

Most drivers write their MOOSE inputs under `.agent-runtime/` and their results
under `build/`; both directories are ignored by Git. Each example page lists the
exact driver arguments used for the manuscript and a copy of the generated inputs.
