# Extending the matched loading history

The corrected coarse replay through normalized volume0.09002 and its queued
energy and damage-width comparisons remain the current experiment. Do not
alter their running inputs or bound scripts. A later comparison must retain
the fine mesh's actual accepted times and the coarse mesh's accepted state.

The pinned MOOSE `TimeSequenceStepperBase::setupSequence` restores its saved
sequence during recovery. Its sequence-update branch runs only when the
application is not recovering. With `use_last_t_for_end_time=true`, it then
sets the executioner's endpoint to the restored sequence's last entry.
Consequently, changing the input sequence and endpoint while passing
`--recover` does not establish an extended history. The optional native
checkpoint path in `run_kgd_matched_mesh_history_r1.py` is not evidence that
this extension works. No such extension has been promoted.

The source also contains a separate restart branch that checks the unchanged
prefix and permits later sequence entries to change. This identifies a
candidate continuation method; source inspection does not verify its physical
state, output history or nonlinear convergence.

After the current replay and its six physical audits pass, qualify that
candidate on one already solved interval using the same library and MPI rank
count. Require a zero-advance readback of the checkpoint, exact inherited
field and mask comparisons, the prescribed endpoint and time-step history,
and an independently audited overlap with the original solved interval.
Retain all physical settings and tolerances. Check displacement, damage,
pressure, enriched cell fields, phase fluxes, exterior modes and constraint
variables. Report any difference rather than claiming exact recovery from a
successful executable exit.

Only after that control passes may a fresh owner append the fine mesh's
qualified later accepted times. Preserve the original records and native
checkpoint. If a combined output history is needed for the full ledgers,
verify the inherited prefix exactly and identify the new intervals explicitly.
Repeat the six mass, work, admissibility, damage and storage checks before
using the extension in a mesh comparison. Require exact accepted times and
stop on the first failed nonlinear attempt; do not introduce extra cutbacks.

The source-inspection evidence is
`validation/evidence/reference-model/KGD-matched-history-extension-source-r1.json`.
It verifies the recovery restriction, not a restart experiment or KGD agreement.
