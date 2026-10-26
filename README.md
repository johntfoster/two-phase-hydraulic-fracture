# Fully compressible four-phase phase-field fracture

Active research project. Start with GOAL.md and AGENTS.md. The new derivation
specializes the multicomponent reactive-flow theory to reactant, product, gas
and water, then develops two phase-field fracture constitutive constructions.

## Source layout

- `references/parent-theory/`: exact controlling manuscript sources and macros.
- `legacy/talha/`: complete 945-file original source tree, preserved unchanged.
- `references/pdfs/`: seven source PDFs copied with hashes and original names.
- `provenance/`: immutable source revisions and import manifests.
- `.agent/shared/`: version-pinned research-agent workflows.
- `sections/`, `moose_app/`, `validation/`: new theory, implementation and checks.

The new manuscript derives both fracture constructions. The one-dimensional
plane-strain MOOSE application retains full phase dynamics; local constitutive
checks, an independent coupled homogeneous reference, manufactured-solution
refinement, Jacobian comparisons and no-healing tests are provided. See
`validation/README.md` for the scope and reproduction commands. Three independent final simulated-AI reviewers accepted the same frozen
post-editorial snapshot after three Foster cycles. See
`reviews/DELIVERY-SUMMARY.md` and `reviews/final-20261026-r1/acceptance.json`.
The PDF, source/code archive and review records were delivered privately;
`reviews/delivery-20261026.json` records receipts and verified artifact hashes.
This repository is local and uses private upstream material. Publication is not
configured. Initialize the shared dependency with `git submodule update --init`.
Use `python3 tools/agentctl route "manuscript derivation"` for workflow routing.

## Build and reproduce

Build the manuscript with `latexmk -lualatex -outdir=build main.tex`.
Install Python dependencies from `validation/requirements-local-checks.txt`.
Run the actual-energy checks with `python3 validation/check_full_constitutive.py`.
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
to restore missing files and verify all 970 source/reference hashes. The command
refuses to overwrite a changed source. Run without `--restore` for verification only.

Install tracked hooks after submodule initialization with
`python3 tools/agentctl hooks install`, then run `python3 tools/agentctl check`.
