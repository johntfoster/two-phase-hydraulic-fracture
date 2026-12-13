# Finite-deformation fracture with capillary two-phase flow

Read GOAL.md, VISION.md, author_style_profile.md, agent-profile.json and
.agent/shared/AGENTS.shared.md. This independent repository owns the new work.
Use tools/agentctl route to select applicable shared skills. Read
agent_workflows/context-routing.md for task-specific sources and entry points.
When the user names a task category, use it to select the route. The shared core is
an exact-pinned submodule. Preserve all source repositories unchanged.

## Scientific authority

The user's 4 December 2026 scope amendment selects one solid constituent,
gas and water. The active paper concerns capillary two-phase flow, finite
deformation and phase-field fracture. Remove chemical production, conversion,
reaction kinetics and their exposition from the active manuscript. The earlier
A/B extension remains archived provenance, not the active paper's scope.
The sole active law remains the revised finite-deformation
pressure-coupling damage theory, starting from the accepted reference-model
extension identified in GOAL.md. Establish the single-solid, two-fluid
specialization explicitly before adapting the active implementation interface.
Old constitutive branches, separable
examples and direct small-strain benchmark solids are not active alternatives.
Preserve their archived source, licensing, immutable reviews and provenance;
obsolete generated runs and sync-conflict products may be removed as authorized.

The exact multicomponent source under references/parent-theory supplies mixture
balances and notation. Its provenance is recorded
in provenance/parent-theory.json. Read its main.tex and defs.tex and follow all
includes before changing those balances. Its AGENTS.md is historical source
documentation. Talha's legacy tree and all source repositories remain unchanged.

There is one intrinsically compressible solid constituent s and two pore
fluids, gas g and water w. Two-phase flow refers to these two fluid phases;
the mixture has three mass-carrying constituents. Use one solid motion and
one internal damage field. Use exactly the pressure-coupling reference
notation and its normalizations for the solid law.
Use enriched Galerkin pressure and saturation and quadratic displacement.
The active formulation has no reactions or phase conversion. Initial
verification excludes phase appearance. Every new
implementation object must trace to the new active manuscript equations.
Prioritize complete KGD profiles and computational recovery of all Wilson--Landis
figures in the stated small-strain limit. Include verified analytical checks,
matrix core floods, flow limits, conservation and gas--water fracture results
in the paper with quantitative discrepancies and their assumptions.
GOAL.md item 9 is a separate outstanding gate: test physical-viscosity flow
in a propagating single-fluid crack and then a capillary gas--water crack.
Measure opening, actual deformed normal element spacing and flow localization
separately from damage-band width. Compare approximately eight elements across
the measured opening with finer resolution. Retain the published correction
for matched Wilson--Landis benchmarks. Follow
validation/reference_model/wilson_landis/OPENING_RESOLUTION.md.
GOAL.md item 10 adds finite grain compliance throughout damage to the same
pressure-coupling energy. Use the physical mineral compliance for the opening
studies and its explicit zero endpoint for matched Wilson--Landis figures.
Follow agent_workflows/damaged-grain-compliance.md at the next checkpoint.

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
site/, examples/, SITE_GOAL.md: companion website (HTML preprint with margin
code inspection) and per-figure reproduction recipes; a separate durable goal.
Use agent_local/skills/paper-website-update for every site change.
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

Completion item 11 in GOAL.md governs both mobile phases. Use the larger of
the two accepted-state viscosity estimates, one enriched saturation and
opposite phase artificial volume fluxes. Weight each by its intrinsic
density in the mass rows. Rebuild the figures and verify each reduction.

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
