# Research context routing

Start at [AGENTS.md](../AGENTS.md) and [VISION.md](../VISION.md) for active
scope and [author_style_profile.md](../author_style_profile.md) for prose.
[GOAL.md](../GOAL.md) records the completed original project and its successor
revision. Use the user's stated task category to select context. From the root,
run `python3 tools/agentctl route "<task category>"`. The router returns the
first matching rule. For a request with distinct tasks, route each separately.

| Task category | Start here |
| --- | --- |
| New derivation or source fidelity | Read the pinned parent's [main.tex](../references/parent-theory/main.tex), [defs.tex](../references/parent-theory/defs.tex), and every include. Confirm the revision and file hashes in [parent provenance](../provenance/parent-theory.json). Then read the [specialization contract](../references/notes/source-specialization-contract.md), [constituent scope](../references/notes/constituent-scope-contract.md), and applicable audit dispositions. |
| Manuscript or notation | Follow [main.tex](../main.tex) into the active sections and use [defs.tex](../defs.tex) and [all.bib](../all.bib). Adopt parent notation and normalizations. Use the active treatment of separate A and B fracture energies and one damage field. |
| Reference intake or citation | Start at [literature routing](../references/notes/literature-routing.md). Keep original PDFs in `references/pdfs/`, versioned related source in `references/sources/`, and notes in `references/notes/`. Record provenance and verify claims in the source. |
| MOOSE implementation or residual traceability | Start with the [equation map](../moose_app/EQUATION_MAP.md) and the [app runbook](../moose_app/README.md). Establish the active equation and its reference measures before changing objects. Use `model = 1` for the active formulation. |
| Verification or benchmark design | Use the [verification runbook](../validation/README.md) and [matrix](../validation/verification-matrix.md). Route numerical comparisons to independent references and keep new runs and evidence separate from recorded results. |
| Scientific acceptance or editorial review | Use the pinned [acceptance workflow](../.agent/shared/skills/manuscript-acceptance-cycle/SKILL.md) with the stricter threshold, fresh final review, and snapshot preservation rules in AGENTS.md. The [review archive index](../reviews/README.md) leads with the accepted separate-solid revision and links earlier rounds. |
| Resume ongoing work | Use [continuation.md](continuation.md) to reconcile owners and state. |
| Companion site or release | Scope is local preparation. The project metadata has no repository URL or deployment target. Publication requires separate authorization. |

The companion accounting note under `notes/` explains the capillary and
thermal corrections. Use the active manuscript and audit dispositions when
applying them.

The exact parent snapshot controls mixture theory and notation. The active
manuscript controls the four-phase specialization, including its documented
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

The shared project and site audit expects a GitHub URL. This project has a
null repository URL by design. Use `agentctl check` for the local workflow
installation and the source manifests for provenance checks. Before relying
on a historical review, check the snapshot manifest against the local files
and consult the recorded delivery if the expanded snapshot is incomplete.
