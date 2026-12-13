# Requested elastic properties and preserved initialization

`ADReferenceDamageEnergy` now uses the pinned MOOSE
`MaterialBase::isPropertyActive` query to omit the drained elastic value,
stress and tangent calculation when no consumer requests energy, the solid
Piola, any Piola component or damage force. The mineral roots, fraction
gradients, phase storage and flow weights retain their previous expressions.
The full response is evaluated whenever any of those properties is needed.
This changes evaluation work, not the active constitutive law or a closure.

Stateful initialization always evaluates the full response. The framework's
`ComputeMaterialsObjectThread::subdomainChanged` explicitly lacks the consumer
warehouses needed to select active properties during initialization.
A retained first prototype omitted this safeguard. In a constant prescribed
state it initialized old energy0.016604 below the current energy; the direct
current-minus-old diagnostic catches that defect. The original9e build and
corrected e1 build both give exactly zero initial energy change and zero
accepted-step energy rate. The prototype was never used by a production
benchmark job. It remains frozen as provenance, not an active law or option.

Fifteen independent scalar-energy material probes pass. Maximum volume and
fully coupled box Jacobian defects are6.36e-8 and5.77e-8. Six paired old/new
prescribed-flow cases cover no elastic consumers, energy, damage force, a
Piola component, the full Piola tensor and the larger oblique channel. All
saved nodal, element and global outputs match exactly and the independent
cell/work reconstructions pass. The larger pair uses64.95 versus61.05s child
CPU and83.69 versus81.43s wall time. These are single observations on a loaded
host, not a general speedup estimate.

The16-cell parent centered EG/entropy-viscosity core flood passes complete
phase/cell conservation and entropy-coefficient reconstruction. Its raw
saturation L1 error is0.0537636177, as before; pressure/flow differences from
the stored baseline are within2.12e-14 and the entropy residual differs by
at most1.07e-12. This is a one-mesh replay, not a new convergence claim.
A six-step nonuniform evolving-damage two-solid/gas-water fixture is also
replayed with an identical immutable input: all saved nodal, element and
global arrays match exactly, and the actual-material independent phase/cell
ledgers pass. The original figure studies continue on their own frozen
libraries. None was relinked or migrated during this work.

The final e1 application is frozen under `.agent-runtime/active-property-cohort/`.
Verification receipts and all inputs/outputs are bound by
`provenance/revision-20261203/active-property-evaluation-verification.json`.
Only local validation diagnostics were adjusted during test setup: process
preload placement, the snapshot's standard data symlink, a direct old/current
energy difference in place of an undefined INITIAL rate at dt0, interpreted
regular output arithmetic to avoid cold-JIT preload interference, resolved
loader paths, and the framework's registered tensor auxiliary. Failed harness
attempts remain archived and are not model-verification evidence.
