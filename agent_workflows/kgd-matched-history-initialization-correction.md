# Prepared-state consistency in the matched mesh replay

The first coarse replay completed15 saved states through normalized0.09002
at exactly the fine history's accepted times. Mass, admissibility and every
damage-history interval passed. The constraint-accounted work defects passed
on all14 intervals, but the combined boundary check failed. The normalized
initial modal-projection defect was3.884233526e-8 against2e-10. Every solved
noninitial state passed that projection check; their maximum was8.131516294e-18.
The original replay and its failed receipts remain immutable and unqualified.

The input generator replaced the fine mesh's prepared displacement/damage
source with the coarse prepared source while retaining the fine source's
nine initial exterior modal coefficients. Those algebraic coefficients must
belong to the same prepared state as displacement. This was an input
initialization error, not a failed mass balance or a reason to relax a gate.

`prepare_kgd_matched_mesh_history_r2.py` under
`validation/reference_model/wilson_landis/` selects the coarse prepared modal
IC block as well. Comparing actual r1 and r2 decks verifies that only those
nine values change. The original field reconstruction predicts a corrected
initial projection defect of1.256280555e-21.

Before the fresh replay, a separate MOOSE initialization with zero time
advances passed on both verified CB-library ranks. Its initial nodal and
cell fields and mesh arrays match r1 exactly. The own-prepared modal values
match the corrected input, and independent reconstruction measures a
normalized projection defect of1.240770919e-21 at the unchanged2e-10 gate.
No saved result was edited. This test qualifies the initialization only.

The fresh replay is `KGD-coarse-fine-history-through0p09002-r2`, owned by
`.agent-runtime/queue-KGD-coarse-fine-history-r2.py`. It retains the exact
time sequence, MPI2 on CPUs14/15,14400s execution budget and first failed
nonlinear-attempt stop. The original six physical checks, including signed
damage-constraint work, must pass. Conditional comparison and wake owners
are `KGD-matched-mesh-comparison-r2` and
`KGD-matched-mesh-damage-wakes-r2`. Their r1 predecessors stopped on the failed
prerequisite and remain preserved. No old failure is promoted.

The relevant reference-model evidence is:

- `KGD-coarse-fine-history-modal-projection-diagnostic-r1.json`;
- `KGD-coarse-fine-history-initialization-correction-r1.json`;
- `KGD-coarse-fine-corrected-initial-state-r1-verification.json`;
- `KGD-coarse-fine-history-r2-plan.json`.

The corrected replay has not yet established mesh convergence or agreement
with Wilson--Landis. Physical-viscosity opening resolution remains separate.
