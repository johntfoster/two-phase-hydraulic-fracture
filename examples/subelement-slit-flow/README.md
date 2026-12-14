# Flow through sub-element openings

A 1-D strip 200 l0 wide containing one fully damaged element of width h whose prescribed normal displacement opens by w, driven by a unit mean pressure gradient. The integrated flow is compared with the slit value w^3/12 for h/l0 = 0.5, 0.25, 0.125 and 1e-3 <= w <= 10, with and without the apparent-viscosity correction, then repeated with a gas-water mixture and with the layered two-phase slit multiplier (water on the walls, gas in the core) against the two-layer Poiseuille relative permeabilities for equal and 50:1 viscosity ratios. Each case is a small steady MOOSE run generated in Python.

- **Manuscript:** `sec:slit-flow`; `fig:slit-subelement`, `fig:slit-layers`
- **Status:** complete
- **Cost:** 54 serial 1-D steady runs, 2 concurrent workers; under ~1 min total (all decks/logs/CSVs share the 07:52 timestamp)

## Before you start

Build the application once (see [building the application](setup.html)):

```sh
moose_app/build.sh
```

Run every command from the repository root. Commands that start MOOSE use the
repository's conda wrapper, `.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run --`.

## fig:slit-subelement

Flow through an opening inside one element, Q/(w^3/12): (a) intrinsic closure without correction; (b) with apparent viscosity; colors = element width h/l0 = 0.5, 0.25, 0.125.

```sh
cd <repo>; .agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 validation/application/slit_aperture_check.py --app moose_app/four_phase_fracture-opt --drag-exponent 8 --out build/application/slit-aperture-check-n8.json
per case the driver runs: <APP> --n-threads=1 -i .agent-runtime/application/slit-aperture/<case>.i Outputs/file_base=build/application/slit-aperture/<case>  (serial, no mpiexec)
python3 validation/application/plot_slit_aperture.py
python3 validation/application/plot_slit_aperture.py   # cwd any; reads build/application/slit-aperture-check-n8.json (hard-coded)
```

Outputs: `build/application/slit-aperture-check.pdf`, `build/application/slit-aperture-check.pgf`

## fig:slit-layers

Crack relative permeabilities from layered slit flow: two-layer Poiseuille curves vs computed phase flows at w=1; (a) equal viscosities, (b) mu_g/mu_w=0.02.

```sh
cd <repo>; .agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 validation/application/slit_aperture_check.py --app moose_app/four_phase_fracture-opt --slit-layers --sgs 0.1 0.3 0.5 0.7 0.9 --hs 0.25 --apertures 0.01 0.1 1 10 --mu-g 1 --out build/application/slit-layers-mug1.json
cd <repo>; .agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 validation/application/slit_aperture_check.py --app moose_app/four_phase_fracture-opt --slit-layers --sgs 0.1 0.3 0.5 0.7 0.9 --hs 0.25 --apertures 0.01 0.1 1 10 --mu-g 0.02 --out build/application/slit-layers-mug0.02.json
python3 validation/application/plot_slit_layers.py
python3 validation/application/plot_slit_layers.py   # reads build/application/slit-layers-mug{1,0.02}.json
```

Outputs: `build/application/slit-layers.pdf`, `build/application/slit-layers.pgf`

## Code revision used for the published result

- r6 (inferred)
- r7 (inferred)

Results are reproduced with `moose_app/` as committed. Where the published result
was computed with an earlier source tree, that difference is listed here and the
rerun on `moose_app/` is tracked in [SITE_GOAL.md](https://github.com/johntfoster/two-phase-hydraulic-fracture/blob/main/SITE_GOAL.md).

## Known gaps

- --app not recorded; r7 inferred from timestamps and the slit_layer parameter
- Exact argv not recorded; --sgs/--hs/--apertures reconstructed from the 40 cases in each JSON (S_g 0.1..0.9, h=0.25, w=0.01,0.1,1,10, raw+corrected)
- Output JSON name (-n8) is set by --out, not by the script default; the plot script hard-codes slit-aperture-check-n8.json
- Run binary (r7) differs from moose_app in ADFractureFluidBalance/ADFractureWeakBalance
- Run binary differs from moose_app (r6); moose_app must be rebuilt (its binary is from 2026-12-09, older than its source) and the 54 cases rerun to confirm numbers
- slit_aperture_check.py does not record --app in its JSON; binary revision r6 is inferred from timestamps

## Inputs copied into this example

Generated inputs that the drivers write under `.agent-runtime/` are copied into
`examples/subelement-slit-flow/inputs/` so that they can be read without running the generators.
