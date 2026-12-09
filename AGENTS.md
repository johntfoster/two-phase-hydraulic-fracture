# Four-phase compressible fracture

Read GOAL.md, VISION.md, author_style_profile.md, agent-profile.json and
.agent/shared/AGENTS.shared.md. This independent repository owns the new work.
Use tools/agentctl route to select applicable shared skills. Read
agent_workflows/context-routing.md for task-specific sources and entry points.
When the user names a task category, use it to select the route. The shared core is
an exact-pinned submodule. Preserve all source repositories unchanged.

## Scientific authority

The controlling theory is the exact multicomponent source snapshot under
references/parent-theory, identified by provenance/parent-theory.json. Read its
main.tex and defs.tex and follow all includes before deriving anything. Its
AGENTS.md is preserved as source documentation, not an instruction to edit it.
Talha's imported legacy/talha is immutable historical evidence, not the new
scientific authority. Preserve its hashes, source layout, results and licenses.

The authorized system is four intrinsically compressible single-component
phases: reactant A, product B, gas g and water w. A and B share the solid motion.
A damage phase field is an internal variable, not a fifth mass-bearing phase.
Current scope (John, Telegram 7685, 2026-10-26): retain only separate
solid-phase A and B degradation and fracture-energy contributions, with
G_cA and G_cB and one shared crack field. Remove the composition-dependent
common-solid alternative from the manuscript. Preserve historical evidence
and code branches; identify the constituent branch as the active formulation.
Derive Hamilton--d'Alembert and Coleman--Noll arguments for this formulation.
Do not transplant the old incompressibility identity or infer a mixing law
solely by analogy with plasticity. Preserve parent notation, energy and
transfer-work conventions. New damage notation is allowed where necessary.
John reinforced this on 2026-10-26 (Telegram 7677): use the controlling
parent manuscript notation throughout; introduce new symbols only for
phase-field quantities. Expand redundant helper aliases. Preserve physical
meaning and reference/current normalizations, not just the shape of a symbol.
Constitutive example coefficients without a parent symbol should be expressed
through the existing energy derivatives rather than assigned new aliases.

## Work structure

main.tex, defs.tex, sections/, all.bib: new manuscript authority.
moose_app/: active implementation, only after equation traceability is established.
validation/: analytic checks, verification matrix, independent reference solutions.
agent_workflows/: project-specific runbooks and input recipes, not duplicated shared skills.
references/pdfs/: original reference PDFs; references/notes/: durable source notes.
references/sources/: revision-pinned related source and code archives. See
references/notes/literature-routing.md for their roles and prerequisites.
provenance/: source revisions, byte manifests and migration map.
legacy/talha/: exact original tree; do not change or silently relicense it.
reviews/: immutable snapshots, independent reports and disposition matrices.
.agent-runtime/: ignored coordination/checkpoints and transient outputs.

## Review and execution

Follow the review and source-specialization routes in
agent_workflows/context-routing.md, together with the pinned
.agent/shared/skills/manuscript-acceptance-cycle.
Keep every old snapshot immutable; never delete or rewrite it. Require three
independent exact ACCEPT verdicts on one scientific snapshot, three Foster
editorial cycles, and fresh final three-reviewer acceptance. A positive vote
cannot override a demonstrated correctness defect. These are simulated AI reviews.

Build with latexmk -lualatex -outdir=build main.tex using the shared
latex-workshop-recompile skill. Inspect rendered pages. Use numbered and labeled
displays, automatic delimiters, locally defined notation and source-grounded
citations. Keep generated outputs in build/. Every implementation object must
trace to a new manuscript equation and have proportionate verification evidence.
Archived upstream runs do not verify new equations.

Keep one writer per file scope. When resuming an active task, read
.agent-runtime/goal-checkpoint.json if present and reconcile live ownership
and process state. A saved checkpoint does not start a continuation. See
agent_workflows/continuation.md for the completed project's handoff.
Use the six-section process-log commit convention enforced by the shared hooks.
Current authorization includes new manuscript and implementation work here.
Do not publish private source PDFs, private code or the new repository without
separate publication authorization. Stage the companion site locally meanwhile.

<!-- shared-research-workflow:start -->
## Shared research workflow

Read this repository's `AGENTS.md` and `.agent/shared/AGENTS.shared.md`.
Local scientific scope, source authority, author decisions and acceptance rules
remain controlling. Shared skills are canonical in `.agent/shared/skills/`;
project-specific skills remain in `agent_local/skills/`.
Route substantive work with `python3 .agent/shared/tools/agentctl route "<task>"`.
Use the four conditional collaboration checkpoints in `AGENTS.shared.md` when
resuming, applying author corrections, diagnosing numerics or repeating reviews.
After cloning and initializing the pinned submodule, run
`python3 .agent/shared/tools/sync_agent_workflows.py`; use `--check` to audit.
Installation does not authorize manuscript edits, simulations or publication.
<!-- shared-research-workflow:end -->
