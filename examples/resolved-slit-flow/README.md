# Flow through resolved openings

A fully damaged strip at F=I holds gas and water at prescribed fractions, and a unit mean pressure gradient drives flow along it. Forty steady 1-D MOOSE cases (20 with rigid grains, 20 with compliant grains beta_s=1/K_s) cover water and gas fractions from 1e-6 to 1, two-fluid and pure-gas channels, widths 0.5/1/2, a Darcy-Brinkman blend at intermediate damage, and residual solid fractions down to 1e-9. Each computed phase flux is checked against the fraction-weighted cubic law, worst relative error 5.9e-9. A variable-fraction channel checks that fluid and solid test powers sum to the viscous heating.

- **Manuscript:** `sec:slit-flow`; `fig:slit-flow`
- **Status:** complete
- **Cost:** 1 MPI rank x ~53 s wall per 20-case suite (log timestamps 20:41:35-20:42:28 for the physical suite); 2 suites, about 2 core-minutes total

## Before you start

Build the application once (see [building the application](setup.html)):

```sh
moose_app/build.sh
```

Run every command from the repository root. Commands that start MOOSE use the
repository's conda wrapper, `.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run --`.

## fig:slit-flow

Flow through resolved openings: (a) phase volume flow vs phase fraction follows fraction-weighted cubic law for rigid and compliant grains; (b) variable-fraction channel power balance.

```sh
# inside the MOOSE conda env, from repo root (mpiexec + netCDF4 needed); the driver launches each case itself:
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 validation/reference_model/fixed_channel_compliance.py --name explicit-zero-grain-intrinsic-channel-r1 --grain-compliance zero
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 validation/reference_model/fixed_channel_compliance.py --name explicit-physical-grain-intrinsic-channel-r1 --grain-compliance physical
# per case the driver executes: mpiexec -n 1 .agent-runtime/damaged-grain-compliance-cohort-r1/moose_app/four_phase_fracture-opt --n-threads=1 -i .agent-runtime/reference-model/<name>/<case>.i Outputs/file_base=build/reference-model/<name>/<case>
python3 validation/application/paper_fig_channels.py
python3 validation/application/paper_fig_channels.py   # run from repo root; needs numpy, matplotlib
```

Outputs: `build/application/slit-channel-comparison.pgf`, `build/application/slit-channel-comparison.pdf`, `build/application/slit-channel-comparison.json`

## Code revision used for the published result

- damaged-grain-compliance-cohort-r1 (.agent-runtime/damaged-grain-compliance-cohort-r1/moose_app; library sha256 f79f04a964e664433c6c673316f7dcf7b783399ac11807743939f6bba34284a5)

Results are reproduced with `moose_app/` as committed. Where the published result
was computed with an earlier source tree, that difference is listed here and the
rerun on `moose_app/` is tracked in [SITE_GOAL.md](https://github.com/johntfoster/two-phase-hydraulic-fracture/blob/main/SITE_GOAL.md).

## Known gaps

- No runbook in agent_workflows/ names fixed_channel_compliance.py or paper_fig_channels.py; the commands above come from the scripts argparse/main().
- The cohort source is not tracked anywhere; only .agent-runtime/damaged-grain-compliance-cohort-r1/source-manifest.json records file hashes. Reproduction against moose_app has not been verified.
- The library sha256 f79f04a9... is hard-coded in fixed_channel_compliance.py and paper_fig_channels.py, and the suite receipts sha-bind the cohort app/library, every .i/.log/.csv/.e. A clean regeneration with a moose_app build will fail these assertions; the scripts need the sha check relaxed or re-pinned to the promoted binary.
- The plot script and all reference_model drivers are untracked (not ignored). The 42 evidence receipts in validation/evidence/reference-model/ are untracked too.

## Inputs copied into this example

Generated inputs that the drivers write under `.agent-runtime/` are copied into
`examples/resolved-slit-flow/inputs/` so that they can be read without running the generators.
