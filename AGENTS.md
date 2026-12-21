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
The active manuscript is main.tex with sections s0-s9 and appendices a1-a4.
Include verified analytical checks, matrix core floods, flow limits,
conservation, KGD and gas--water fracture results in the paper, with
quantitative discrepancies and their assumptions.
KGD benchmarks use the paper's own flow closure (author ruling, 11 December
2026; register C-KGD-CLOSURE-20261211): fraction-weighted intrinsic Newtonian
shear, (1-alpha)^8 drag and alpha^2 shear weights, and the low-storage
calibration. Compare them with the analytic and self-similar KGD solutions.
A documented sub-element apparent-viscosity correction is acceptable in the
viscosity regime. The Wilson--Landis flux-gradient closure, with zero fully
damaged grain compliance, is used only to reproduce their fixed-geometry
figures, such as consolidation (C-WL-FLOW, C-WL-LIMIT-20261210).
GOAL.md item 9 (resolved physical-viscosity flow in a propagating crack)
remains open. Its earlier eight-element measurements were removed on
13 December at the author's request. The manuscript currently treats openings
narrower than an element with the verified sub-element correction. Ask the
author whether that replaces item 9 before starting new resolution runs;
validation/reference_model/wilson_landis/OPENING_RESOLUTION.md records the
original protocol.
GOAL.md item 10, finite grain compliance throughout damage, is in the active
energy. Physical studies use beta_s = 1/K_s; matched Wilson--Landis figures
use the explicit zero endpoint. Its verification records were removed on
13 December and must be re-run on the committed moose_app; follow
agent_workflows/damaged-grain-compliance.md.
Runs, runbooks and records from retired code paths were removed on
13 December. They are summarized in notes/development-history.md and remain
in git history at 09e8e77; they are not current evidence.

## Work structure

main.tex, defs.tex, sections/, all.bib: new manuscript authority.
moose_app/: active implementation, only after equation traceability is established.
validation/: analytic checks, verification matrix, independent reference solutions.
agent_workflows/: project-specific runbooks and input recipes, not duplicated shared skills.
references/pdfs/: original reference PDFs (local only, never published); references/notes/: durable source notes.
references/sources/: revision-pinned related source and code archives. See
references/notes/literature-routing.md for their roles and prerequisites.
provenance/: source revisions, byte manifests and migration map.
legacy/talha/: exact original tree; do not change or silently relicense it.
reviews/: immutable snapshots, independent reports and disposition matrices.
site/, examples/, SITE_GOAL.md: companion website (HTML preprint with margin
code inspection) and per-figure reproduction recipes; a separate durable goal.
Use agent_local/skills/paper-website-update for every site change.
.agent-runtime/: ignored coordination/checkpoints and transient outputs.

## Figures

All plots are made with matplotlib and exported to PGF through the shared
matplotlib-pgf-figures skill (`.agent/shared/tools/figures/texfig.py`). They
are set in the manuscript's Latin Modern by LuaLaTeX at their printed width,
with a transparent background, and included unscaled with
`\import{build/<area>/}{<name>.pgf}`; `main.tex` loads `pgf` and `import`.
The defaults of `texfig` match this paper (11 pt, 469.755 pt text width), so
there is no `figure-style.json`. The core-flood panel of `fig:matrix-flow`
(`continuous-core-flood-r1-cell-traces.pdf`) is the one remaining
`\includegraphics`: its script is converted, but its receipt binds a library
hash that the 9 December rebuild replaced, so it is redrawn only when that
flood is rerun on the committed `moose_app/`. Run `texfig.py --audit` after
figure work.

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
The repository is public at https://github.com/johntfoster/two-phase-hydraulic-fracture
and its companion site deploys from main. Push only with the author's
authorization for that session. Never publish references/pdfs/, unpublished
collaborator source or drafts, or review-snapshot copies of them; .gitignore
excludes them, and they were removed from history before the first push.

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
project-specific skills remain in `agent_local/skills/`. OpenCode loads both in
place through `opencode.json`; no copies are made.
Route substantive work with `python3 .agent/shared/tools/agentctl route "<task>"`.
Use the four conditional collaboration checkpoints in `AGENTS.shared.md` when
resuming, applying author corrections, diagnosing numerics or repeating reviews.
After cloning and initializing the pinned submodule, run
`python3 .agent/shared/tools/sync_agent_workflows.py`; use `--check` to audit.
Installation does not authorize manuscript edits, simulations or publication.
<!-- shared-research-workflow:end -->

## Compute: use Slurm

All heavy research compute goes through Slurm; read `~/projects/research/COMPUTE.md` in full
before running anything. Heavy means more than 2 cores, more than ~2 GB, or longer than ~5 min
(MOOSE runs, sweeps, convergence studies, MPI, large Python, `make -j` builds). Submit it with
`sbatch` or `srun` and always give `-J`, `-c`/`-n`, `--mem` (past `sacct` MaxRSS + 25%), `-t` and
`-o` (with `%j`). Never use `nohup`, `&`, `setsid`, `systemd-run`, `tmux` or chain/poll-launch
scripts: use job arrays with `%N` for sweeps and `--dependency` for chains. Never size work to
`nproc`; Krige keeps 2 cores and 28 GB reserved for the harnesses. Krige builds are arm64.
Do not submit jobs until a "compute resumed" notice follows the Krige UID maintenance.
