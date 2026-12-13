# Four-phase compressible fracture

Read GOAL.md, VISION.md, author_style_profile.md, agent-profile.json and
.agent/shared/AGENTS.shared.md. This independent repository owns the new work.
Use tools/agentctl route to select applicable shared skills. Read
agent_workflows/context-routing.md for task-specific sources and entry points.
When the user names a task category, use it to select the route. The shared core is
an exact-pinned submodule. Preserve all source repositories unchanged.

## Scientific authority

The user's 3 December 2026 instruction supersedes the previous constitutive
selection. The sole active law is the revised finite-deformation
pressure-coupling damage theory, starting from the accepted reference-model
extension identified in GOAL.md. Extend it to the four phases explicitly in
the manuscript before implementation. Old constitutive branches, separable
examples and direct small-strain benchmark solids are not active alternatives.
Preserve their archived source, licensing, immutable reviews and provenance;
obsolete generated runs and sync-conflict products may be removed as authorized.

The exact multicomponent source under references/parent-theory supplies mixture
balances, notation and transfer-work conventions. Its provenance is recorded
in provenance/parent-theory.json. Read its main.tex and defs.tex and follow all
includes before changing those balances. Its AGENTS.md is historical source
documentation. Talha's legacy tree and all source repositories remain unchanged.

There are four intrinsically compressible single-component phases A, B, gas
and water. A and B share solid motion and one internal damage field. Retain
separate A/B fracture energies and constituent material data. Use exactly the
pressure-coupling reference notation and its normalizations in the single-solid
specialization, with explicit constituent selection in the multiphase law.
Use enriched Galerkin pressure and saturation and quadratic displacement.
Initial verification excludes reactions and phase appearance. Every new
implementation object must trace to the new active manuscript equations.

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

## Required flow discretization

Use the parent four-phase centered conservative EG formulation with
entropy-viscosity stabilization for pressure and saturation, together with
quadratic displacement. The parent numerical source is pinned in
`references/sources/four-phase-eg-entropy-viscosity-20261203/` and
`provenance/four-phase-eg-entropy-viscosity-20261203.json`. Preserve its source
repository unchanged. Port the cell/facet residual detector, same-state
entropy normalization, accepted-state frozen viscosity, centered shared mass
flux, pressure penalty and paired diffusion terms. Adapt the phase ledgers
explicitly to the two mobile fluids; do not import the parent's trapped-gas
physical closure or old mechanical law. Independent upwind transport is a
retired experiment, not the production stabilization. Reverify the core flood
with this method before using fracture-transport results.
