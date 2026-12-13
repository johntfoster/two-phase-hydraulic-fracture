# Qualified native readback for target refinement

The preserved lower target25 bracket is accepted data from the coarse
history at normalized volume0.42017625. Its source window ends at0.51002.
Before using that checkpoint for a target-refined advance, require a completed
physical source, exact archived-history identity and exact native readback.
The first two steps are distinct from the native checkpoint check.

`verify_kgd_bracket_prefix.py` requires the source's six physical audits and
compares every archived Exodus variable, geometry, connectivity, scalar and
activity mask against the completed source prefix, without interpolation.
Its actual-data controls compare47variables and reject eight changes to
geometry, time, continuous/enriched pressure, a boundary multiplier, a
scalar amplitude and a mask. Evidence:
`validation/evidence/reference-model/KGD-native-bracket-prefix-reader-controls-r1.json`.

`replay_kgd_bracket_native.py` requires that prefix certificate. It copies
the selected native mesh and rank restart groups into its own archive,
verifies their bytes and uses the same application library and rank count.
The input changes only the diagnostic end time, mesh renumbering flag and
final-output/postprocessor schedule. Physical equation sections are unchanged.
A newly named FINAL-only Exodus output records the restored state without
advancing time. Every original nodal, cell and scalar solution coefficient
and activity mask must match exactly. Recomputed postprocessors are reported
separately. The source and checkpoint input hashes must remain unchanged.
A new time step or the declared300-second readback limit terminates this
readback job; it does not terminate the original simulation.

The input passed the MOOSE parser in
`validation/evidence/reference-model/KGD-bracket-native-replay-input-r1.json`.
That is an input check, not native-replay or physical acceptance.

`KGD-target25-prefix-native-qualification-r1` is the low-priority guarded
producer. It waits for
`KGD-constraint-profile-range-mpi4-t0p51002-r2-constraint-audits-r1-execution.json`,
then runs the prefix check and native readback. Its four readback ranks use
cores0,1,4,7 at inherited nice10; the existing numerical runs retain priority.
It starts no new physical time advance. No target-refined trajectory is
claimed or automatically accepted by this producer.

The resulting evidence names are `KGD-target25-archived-prefix-r1.json` and
`KGD-target25-native-readback-r1.json`. Require their actual passing results
before constructing a new target-length solve. That solve must independently
pass the full physical suite and record its actual damage-contour length.
Neither restart verification nor length matching establishes source-profile
agreement, time/mesh convergence or the physical-viscosity opening range.
