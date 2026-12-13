# Nested preparation for the moving physical-water case

The qualified physical-water history uses a traction-free solid exterior with
three rigid-motion pins and zero fluid velocity relative to that exterior.
The earlier localwell normal-refinement preparations used a clamped exterior.
Their solved displacement fields cannot supply the moving case's equilibrium
qualification. The other `physical-water-normal8/16` preparation family also
has different physical material data and is not a refinement of this localwell
case.

The new hierarchy retains the existing nested reference meshes, physical
material, seed, rigid pins, zero-pressure static state, quadrature and solver
tolerances. It uses the maintained7b03500 application. Every consuming static
material, momentum, damage and problem source is checked byte-for-byte against
the qualified predecessor. Fluid boundary/source changes are not part of these
static solves. Each mesh needs its own independent free-exterior equilibrium
and domain checks before its fields initialize a subsequent stage.

The first level has3,552 elements. Its execution is
`moving-water-normal14-traction-free-preparation-r3-prepare.json`, with
`moving-water-normal14-traction-free-preparation-r3-equilibrium-r1.json` and
`moving-water-normal14-traction-free-preparation-r3-domain-r1.json` under
`validation/evidence/reference-model/`. It converged in eight nonlinear
updates. The independent force residual divided byG is2.61062e-15, the
damage KKT residual divided by reference effectiveGc is1.93479e-14, and the
relative energy discrepancy is1.99540e-14. Existing gates remain unchanged.

The r1 and r2 input checks failed before a nonlinear solve. The first used a
relative mesh path that MOOSE resolved against the input directory. The second
retained the source field's block0 as the target block, although the imported
mesh uses the named `domain` block. Their inputs, scripts, logs and failure
receipts are preserved. The r3 input uses an absolute mesh path, the original
source block for field lookup, the target's named block, and the explicit
starter-node generator from the mesh-import control. These are file/label
adaptations of the same physical domain and seed.

The next level has12,384 elements. Its driver is
`validation/reference_model/prepare_moving_water_normal106_r1.py`; its immutable
preflight is `moving-water-normal106-traction-free-preparation-r1-input-r1.json`.
It uses the qualified level14 field as its initial guess, now looking up the
source's named `domain` block. Execution has one MPI rank, one thread, CPU1,
a1,800s wall limit and an8GiB address-space limit. Inspect the live handle in
`.agent-runtime/goal-checkpoint.json` and the actual process before recovery.
Require fresh equilibrium and domain evidence after execution. A capped or
failed solve remains unqualified.

These are preparation levels, not achieved counts across a current opening.
The exact existing65,376-element candidate and its finer counterpart remain
to be prepared and loaded with the moving-case conditions. Measure current
opening, normal element chords, tip growth, velocity/flux profiles and
localization independently. Neither static success nor a preliminary pressure
transmission trend completes GOAL.md item9. Keep physical water viscosity and
finite grain compliance; keep the published viscosity correction and explicit
zero compliance confined to the matched Wilson--Landis comparison branch.
