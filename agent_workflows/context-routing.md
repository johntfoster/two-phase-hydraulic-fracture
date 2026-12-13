# Research context routing

Start at [AGENTS.md](../AGENTS.md) and [VISION.md](../VISION.md) for active
scope and [author_style_profile.md](../author_style_profile.md) for prose.
[GOAL.md](../GOAL.md) records the completed original project and its successor
revision. Use the user's stated task category to select context. From the root,
run `python3 tools/agentctl route "<task category>"`. The router returns the
first matching rule. For a request with distinct tasks, route each separately.

| Task category | Start here |
| --- | --- |
| New derivation or source fidelity | Read the pinned parent's [main.tex](../references/parent-theory/main.tex), [defs.tex](../references/parent-theory/defs.tex), and every include. Confirm the revision and file hashes in [parent provenance](../provenance/parent-theory.json). Then read the [active model contract](../references/notes/active-model-contract.md), GOAL.md and the constituent energy included by main.tex. Earlier specialization contracts are historical. |
| Manuscript or notation | Follow [main.tex](../main.tex) into the active sections and use [defs.tex](../defs.tex) and [all.bib](../all.bib). Adopt the reference notation and normalizations for one solid, gas and water. The [two-phase refocus](two-phase-refocus.md) supersedes the earlier A/B scientific scope. |
| Reference intake or citation | Start at [literature routing](../references/notes/literature-routing.md). Keep original PDFs in `references/pdfs/`, versioned related source in `references/sources/`, and notes in `references/notes/`. Record provenance and verify claims in the source. |
| MOOSE implementation or residual traceability | Start with the [equation map](../moose_app/EQUATION_MAP.md) and the [app runbook](../moose_app/README.md). Establish the active equation and its reference measures before changing objects. Use only the active reference-model damage law described in GOAL.md; do not select historical model branches. |
| Verification or benchmark design | Use the [verification runbook](../validation/README.md) and [matrix](../validation/verification-matrix.md). Route numerical comparisons to independent references and keep new runs and evidence separate from recorded results. |
| Scientific acceptance or editorial review | Use the pinned [acceptance workflow](../.agent/shared/skills/manuscript-acceptance-cycle/SKILL.md) with the stricter threshold, fresh final review, and snapshot preservation rules in AGENTS.md. The [review archive index](../reviews/README.md) leads with the accepted separate-solid revision and links earlier rounds. |
| Resume ongoing work | Use [continuation.md](continuation.md) to reconcile owners and state. |
| Companion site or release | The repository is public at github.com/johntfoster/two-phase-hydraulic-fracture and the site deploys from `main` through `pages.yml`. Pushing needs the author's authorization for that session; a release needs separate authorization. |

The companion accounting note under `notes/` explains the capillary and
thermal corrections. Use the active manuscript and audit dispositions when
applying them.

The exact parent snapshot controls mixture theory and notation. The active
manuscript controls the one-solid/two-fluid specialization, including its documented
accounting corrections. Earlier derivations, the common-solid implementation
branch, Talha's code, and old review snapshots provide comparison material in
their recorded scope. The [Wilson–Landis notes](../references/notes/wilson-landis-2016-hydraulic-fracture.md)
and [Talha notes](../references/notes/talha-phase-field-fracture.md) identify
revision-specific transport and benchmark candidates.

On a clean checkout, initialize the pinned shared workflow via
`git submodule update --init` and run `python3 tools/agentctl check`.
Use [restore_sources.py](../tools/restore_sources.py) to verify or reconstruct
the original source imports. Later intakes have separate provenance manifests.
For local PDF retrieval, use the pinned script from the repository root:

```sh
python3 .agent/shared/skills/latex-research-ingest/scripts/research_store.py ingest . references/pdfs/*.pdf
python3 .agent/shared/skills/latex-research-ingest/scripts/research_store.py retrieve . "crack flow"
```

Keep generated retrieval files in `.agent-runtime/research/` and manuscript
build output in `build/`. Use `latexmk -lualatex -outdir=build main.tex` from
the root for manuscript builds.

Use `python3 .agent/shared/tools/research_project.py check` for the manifest
and pin, `agentctl check` for the local workflow installation, and the source
manifests for provenance checks. Before relying
on a historical review, check the snapshot manifest against the local files
and consult the recorded delivery if the expanded snapshot is incomplete.

For completion item 11, use the [both-phase entropy-viscosity handoff](both-phase-entropy-viscosity.md).

## Companion website

Read `SITE_GOAL.md`, then follow the shared `preprint-companion-site` skill
together with `agent_local/skills/paper-website-update` (this paper's
conventions). The tools live in `.agent/shared/tools/preprint_site/`.
Site work touches only `site/`, `examples/`, `SITE_GOAL.md` and `.github/workflows/pages.yml`;
tool changes go to the shared core and arrive here by pin.
