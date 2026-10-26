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

No new theory, code verification or manuscript acceptance is claimed yet.
This repository is local and uses private upstream material. Publication is not
configured. Initialize the shared dependency with `git submodule update --init`.
Use `python3 tools/agentctl route "manuscript derivation"` for workflow routing.

## Reconstructing the source evidence

The tracked Git bundle preserves Talha's complete history; the parent-source
archive preserves the exact inspected TeX. The expanded source trees are local
readable copies. After a clean clone, run `python3 tools/restore_sources.py --restore`
to restore missing files and verify all 970 source/reference hashes. The command
refuses to overwrite a changed source. Run without `--restore` for verification only.

Install tracked hooks after submodule initialization with
`python3 tools/agentctl hooks install`, then run `python3 tools/agentctl check`.
