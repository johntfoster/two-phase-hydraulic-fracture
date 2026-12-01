# Durable objective — fully compressible four-phase phase-field fracture

Requested by John on 2026-10-26 in Telegram message 7655.
Status: COMPLETE — final scientific/editorial/re-review gates passed; private artifacts delivered and hashes verified on 2026-10-26.
Local goal ID: four-phase-compressible-fracture-2026-10-26.
Native /goal ID: unavailable; OpenClaw Codex runtime does not support native
Goal start/resume. This document is a durable research charter, not native Goal
state. The completed scheduled continuation is disabled; its receipt is recorded in the runtime checkpoint.

For new work, use the active scope in [VISION.md](VISION.md) and
[AGENTS.md](AGENTS.md), and start from the
[context routing guide](agent_workflows/context-routing.md). The two-model scope
and checklist below record the original completed objective.

## Scope

Create a clean independent project under reactive_transport. Preserve all Talha
information at its exact Git revision, reorganize useful code and references into
the established research layout, and preserve a source-to-destination map. Do not
change upstream repositories. Derive from the actual multicomponent_reactive_flow
source, not the legacy three-phase incompressible theory or merely a citation.

Four single-component compressible phases: reactant A, product B, gas g, water w.
Damage is an internal field rather than a fifth phase. Keep intrinsic and partial
densities, compressible solid kinematics, phase volumes, phase velocities,
capillarity, reaction transfer and reference measures explicit.

Model I: phase-resolved Helmholtz energies depending on damage and its gradient,
with constituent-specific degradation functions and fracture toughnesses, then
derive the mixture microforce and thermodynamic restrictions. Primary reading is
a shared physical crack field with constituent-specific energetic contributions;
state the distinct independent-damage-field extension explicitly so the two are
not confused. Fluid damage dependence, if any, must have a justified constitutive
meaning; do not automatically assign brittle fracture energy to mobile fluids.

Model II: one solid degradation function and one solid fracture energy depending
on evolving solid composition, using the parent multicomponent-solid/plasticity
construction as the derivational template. Derive all composition, reaction,
stress, density and damage-gradient cross derivatives. Distinguish derived
mixture restrictions from optional arithmetic or other constitutive interpolation.

Both models require Hamilton--d'Alembert development, the full Coleman--Noll
collection, microforce balance/boundary terms, irreversible evolution, strong and
weak forms, and equation-to-code traceability. Include limiting cases and
reproducible checks. Preserve the selected parent functional and transfer-work
conventions; document and resolve inconsistencies instead of silently replacing it.

## Acceptance gates

- [x] Complete, hash-verified upstream preservation and useful reorganization.
- [x] Pinned shared workflows, author style, local authority and build/run routing.
- [x] Equation-level parent-to-specialization contract and independent fidelity audit.
- [x] Complete two-model derivation with compressible four-phase balances and closures.
- [x] Reorganized/adapted code with equation map; verify claimed implementation paths.
- [x] Analytic/symbolic checks, thermodynamic accounting, finite-deformation derivative
      checks, limiting cases, and appropriate implementation verification. Report
      convergence and physical-validation scope honestly; no relabeled old results.
- [x] Reproducible manuscript build, source supplement and rendered-page inspection.
- [x] Three independent exact ACCEPT verdicts on one immutable scientific snapshot.
- [x] Three separate Foster engineering/prose/narrative editorial cycles with invariant proofs.
- [x] Fresh final three-reviewer round: all three exact ACCEPT on one post-editorial snapshot.
- [x] Deliver final PDF, source/code package and review/evidence summary; record receipts
      and verify delivered digest. Only then complete the goal and retire its watcher.

Reviews are simulated AI peer review, not journal acceptance. Resolve substantive
correctness findings regardless of acceptance counts. Each final reviewer must
read the exact parent source contexts and check fidelity, not only internal algebra.

## Continuation

Read .agent-runtime/goal-checkpoint.json, provenance manifests and current task
artifacts. Reconcile writer/reviewer ownership before doing any work. Never count
a spawned audit, missing report, checkpoint or inherited test result as a passed
gate. Keep public publication separate from local delivery: no new public remote
or live Pages site is authorized by this folder-creation request.

## Completion record — 2026-10-26

Final snapshot: c2a61dd3eb195abb62c93161cf079028088f35066a4b87820cf570df71a7bf19.
All three final independent reviewers returned exact ACCEPT. Three sequential
Foster cycles have structural/numerical invariance proofs. See
reviews/final-20261026-r1/acceptance.json and reviews/DELIVERY-SUMMARY.md.
Private Telegram artifacts received success IDs 7667, 7668, 7669, 7670;
all four artifact digests were checked after sending against the frozen/current
payloads. Receipts: reviews/delivery-20261026.json. No public publication.
The verified PDE implementation is 1D; no calibrated multidimensional cracking
claim is made. Other research goals are unchanged.

Continuation 6c5172e3-0031-4889-a35a-e338cec9a6dc is disabled; enabled=false was independently queried after retirement.

## Subsequent scope simplification — 26 October 2026

Telegram 7685 narrows subsequent manuscript work to separate solid A and B
fracture energies with G_cA and G_cB and one shared damage field. Gas and water
remain separate mobile phases. This supersedes the two-model scope for the
current manuscript; the original completed goal, its review snapshots and its
numerical records remain historical and unchanged. The follow-up revision has
its own review/delivery record under reviews/separate-solids-20261026-* and does
not reactivate the completed continuation job.
