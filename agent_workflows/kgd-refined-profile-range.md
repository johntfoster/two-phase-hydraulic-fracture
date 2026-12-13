# Refined KGD propagation sequence

The h0.2 mesh uses its own equilibrated initial fields. Its monitored first
increment ends at normalized time 0.01002. The coarse h0.5 control at this
load agrees with the original startup history within the existing endpoint
targets; see
`validation/evidence/reference-model/KGD-coarse-large-first-increment-vs-original-startup-r2.json`.
This comparison verifies the startup choice on the coarse mesh. It does not
establish temporal accuracy during growth or agreement between the meshes.

The fine propagation controller is
`.agent-runtime/queue-KGD-fine-profile-range-MPI2-r1.py`, with its process
identity and source hash in
`.agent-runtime/detached-launches/KGD-fine-profile-range-MPI2-r1-launch.json`.
It waits for the monitored startup campaign to finish successfully, including
both histories' six physical checks and the common-core mesh diagnostic.
The current startup producer's process identity is checked while waiting.
A missing producer without a terminal record, a failed startup or a failed
audit stops the sequence for inspection.

After that handoff, the controller uses the same two ranks on cores 2 and 3.
`continue_kgd_constraint_profile_range.py` copies an immutable native source
checkpoint and retains the finite material, EG rows, nonlinear tolerances,
damage bounds, explicit zero damaged-grain compliance and published
Wilson--Landis flow correction. The first continuation begins with normalized
step 0.01, capped at 0.02. Subsequent windows retain the adaptive step history.
The existing iteration-based timestep controller targets 20 iterations,
uses a window of 4, grows by 1.25 and cuts by 0.5.

The requested endpoints are 0.05002, 0.15002, 0.31002, 0.51002, 1.31002,
2.51002 and 3.51002. Each completed window must pass damage, complete-history
damage, phase mass, admissibility, constraint-accounted work and storage
checks before the next starts. Profile extraction records whether the
half-lengths 25, 50 and 75 have been attained. These are provisional growth
histories: the failed coarse temporal flux gate remains outstanding.

The startup mesh diagnostic integrates both fields on their actual common
rectangular core partition. Later adaptive histories require explicitly
matched stages or saved endpoint times for spatial comparisons; they must
not be compared by saved-frame index. Complete profile comparisons, temporal
and spatial convergence, boundary and small-opening limits, and physical
opening resolution remain separate requirements. Physical-viscosity studies
use the physical mineral compliance and the intrinsic shear closure.
