# Fully compressible four-phase phase-field fracture

Start with [AGENTS.md](AGENTS.md), [VISION.md](VISION.md), and the
[context routing guide](agent_workflows/context-routing.md). The active
manuscript specializes the pinned multicomponent theory to compressible
reactant, product, gas, and water. It uses separate A and B degradation and
fracture-energy contributions with one shared crack field.

- [Controlling parent sources](references/parent-theory/) and [provenance](provenance/parent-theory.json).
- [Literature and related implementations](references/notes/literature-routing.md), including the Wilson–Landis journal version and Talha's two pinned revisions.
- [Manuscript](main.tex), [implementation equation map](moose_app/EQUATION_MAP.md), and [verification scope](validation/README.md).
- [Separate-solid review and delivery record](reviews/separate-solids-20261026-r3/delivery-summary.md). The two-model work in [GOAL.md](GOAL.md) is historical.

Initialize the pinned shared workflows with `git submodule update --init`.
Run `python3 tools/agentctl route "manuscript derivation"` from the repository
root. The project and private source material are local.

## Build and reproduce

Build the manuscript with `latexmk -lualatex -outdir=build main.tex`.
Install Python dependencies from `validation/requirements-local-checks.txt`.
For the currently applicable recorded checks, run
`python3 validation/summarize_constituent.py`. The full actual-energy checker
reproduces the older two-model check set.
Run the independent coupled reference with
`python3 validation/homogeneous_reference.py`; use an output path outside the
recorded evidence directory when reproducing rather than replacing old results.
MOOSE setup and compiled-test commands are documented in `moose_app/README.md`.

All numerical parameter values are illustrative. This is not a calibrated
material model, a general open-reservoir boundary formulation, or a verified
multidimensional fracture application. Original code and manuscript licenses
are included under `licenses/`; third-party source rights remain unchanged.

## Reconstructing the source evidence

The tracked Git bundle preserves Talha's complete history; the parent-source
archive preserves the exact inspected TeX. The expanded source trees are local
readable copies. After a clean clone, run `python3 tools/restore_sources.py --restore`
to restore missing files and verify the 970 files in the original import manifests.
Later reference intakes carry their own provenance records. The command
refuses to overwrite a changed source. Run without `--restore` for verification only.

Install tracked hooks after submodule initialization with
`python3 tools/agentctl hooks install`, then run `python3 tools/agentctl check`.
