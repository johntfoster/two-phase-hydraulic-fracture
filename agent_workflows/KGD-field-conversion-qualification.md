# Qualified four-rank KGD checkpoint conversion

The single-water known-step control is qualified in
`validation/evidence/reference-model/KGD-field-based-four-rank-conversion-qualified-r1.json`.
It completes an actual backward-Euler step, passes the six accepted physical
checks, and produces a four-rank checkpoint that the canonical CB app decodes
with exact fields and scalar unknowns. The native rank-count guard remains
unchanged. This establishes the recorded benchmark transfer, not gas--water
history transfer or a performance benefit.

The source is the qualified 27-state history through normalized volume
0.21274308349609375. The control initializes its penultimate state and uses
the known final state only as a Newton guess. The original tolerances give
convergence with zero Newton updates. All independent initial degrees of
freedom and all final output arrays are exact. Two initial interpolated Q1
damage values differ by one floating-point unit; their independent corner
values are exact. The original strict output-comparison failure remains
preserved alongside this assessment.

The original audit rejected the replay's metadata category before evaluating
mass or work. The explicit replay reader in `kgd_replay_metadata_r2.py`
recognizes that category after verifying its independent field assessment.
It selects a diagnostic extraction of the actual loaded initial state for
the auditor's existing initial-field comparison rows. The actual run receipt
keeps its original category and fresh Exodus initialization. No native
restart is inferred from that audit-only comparison selector.

The extraction records every array and mask against the selected qualified
source frame. The accepted mass result is
`KGD-fine-saved-state-replay-n4-r3-replay-initial-source-mass-r1.json`.
Its initial-field discrepancy is zero; normalized cell and continuous mass
rate defects are approximately 1.78e-13 and 9.60e-15. The unchanged original
mass and work arithmetic and original tolerances remain in use. Preserve
the earlier result that compared the loaded state with the unloaded
mechanical preparation, and the original raw work failure addressed by the
existing damage-constraint work accounting.

The actual canonical readback is
`KGD-fine-saved-state-replay-n4-r3-canonical-native-readback-r1.json`.
It observes all four ranks loading the CB library and recovers the solution
exactly. The ordinary predictor replaces the temporary saved-state predictor
in that input. Neither production KGD owner has been replaced.

The next control, `kgd_four_rank_overlap_r1.py`, solves normalized volume
0.212743 to 0.232743 with the ordinary predictor and canonical app. A frozen
snapshot of the two-rank job's already accepted step supplies the comparison.
Its recorded solve time is 1947.15 seconds. The four-rank test has a
2400-second wall budget, reports field differences and solve time, and
requires its own six physical checks and native readback. The two-rank
job's unfinished larger window is not declared qualified by this snapshot.
Observe `.agent-runtime/detached-launches/KGD-four-rank-overlap-r1-state.json`
and verify its process handles before acting. Do not promote a new rank
count from the zero-Newton replay or interrupt the existing production
window merely because this bounded control is running.
