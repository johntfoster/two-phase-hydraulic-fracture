# Two-phase flow in phase-field hydraulic fractures at finite deformation

Manuscript, MOOSE implementation and verification for a finite-deformation
phase-field model of hydraulic fracture in a compressible porous solid that holds
two compressible fluids, gas and water. The model reduces to the Wilson–Landis
theory in the small-strain limit.

**Companion website:** <https://johntfoster.github.io/two-phase-hydraulic-fracture/>.
The website presents the manuscript as an HTML preprint.
- Margin notes marked **C++** open the MOOSE source that evaluates each equation.
- Margin notes marked **RUN** open the complete recipe for each figure and table.

This is a working preprint; the KGD and gas–water results are still being computed.

| Path | Contents |
| --- | --- |
| `main.tex`, `defs.tex`, `sections/`, `all.bib` | manuscript (build: `latexmk -lualatex -outdir=build main.tex`) |
| `moose_app/` | MOOSE application; [equation map](moose_app/EQUATION_MAP.md) |
| `examples/` | one reproduction recipe per verified example; start with [SETUP.md](examples/SETUP.md) |
| `validation/` | drivers, independent reference models, checks and evidence records |
| `site/` | companion-website builder; goal and status in [SITE_GOAL.md](SITE_GOAL.md) |
| `notes/development-history.md` | approaches tried during development and why they were replaced |
| `GOAL.md`, `VISION.md` | scientific goal and scope |
| `provenance/`, `reviews/` | source provenance and immutable review records |

Clone with `--recurse-submodules`: the shared agent workflow in `.agent/shared`
is a pinned submodule.

## License

Original code is Apache-2.0 and original manuscript text is CC-BY-4.0; imported
material keeps its own license. See [LICENSES.md](LICENSES.md). Third-party
literature and unpublished collaborator material are kept out of this
repository.
