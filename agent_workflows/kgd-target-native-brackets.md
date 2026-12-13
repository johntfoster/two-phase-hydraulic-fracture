# Native brackets for KGD profile targets

The current profile reader selects the first saved state whose seed-connected
reference d=0.5 crossing reaches25,50 or75. Its actual crossing generally
exceeds the requested value. The plotted reference-height displacement traces
remain offset traces; neither the crossing convention nor these snapshots
identifies physical crack surfaces or the source's unspecified sampling height.

Native checkpoint output rotates older states. Preserve the state immediately
below each target so a later controlled solve can refine the selected length.
`preserve_kgd_target_bracket.py` reads actual Q1 edge endpoints on the symmetry
line, finds the first crossing of each requested length, and copies the lower
state's mesh and all rank restart groups. It also copies the accepted Exodus
history, CSV, deck and input-control record with before/after byte hashes.
The archived field may include an upper bracket or later states; the
`selected_state_index` and checkpoint step identify the lower state explicitly.
The source solution and producer remain unchanged.

The manually preserved first toughness bracket is
`validation/evidence/reference-model/KGD-target25-lower-bracket-snapshot-r1.json`:
normalized volume0.42017625, reference d=0.5 half-length24.81728491,
native step0037 with four ranks. Its complete archived field ends at that
lower state. No replay or physical qualification follows from the snapshot.

The low-priority observer `KGD-profile-target-native-brackets-r1` watches the
existing toughness MPI4 r2 and viscosity profiles r1 producers. It preserves
remaining target brackets for both regimes as they become available. It
starts no simulation. Its process has nice10 so the numerical runs take
priority. Its state and launch handle are under `.agent-runtime/detached-launches/`.
The current disk check leaves more than176GiB available. Fine-grid brackets
must also be preserved before that producer reaches its first target; the
present observer covers the coarse toughness and viscosity trajectories.

Before any target-refined history is used:

1. Require all six physical audits on the completed source history.
2. Compare every archived nodal, cell and scalar field and activity mask with
   the corresponding completed-source prefix, without interpolation.
3. Check the selected restart by a zero-advance same-library, same-rank replay.
4. Preserve all old states and require the full physical suite on each new
   target-refinement history. Report the actual d=0.5 length and its mismatch
   from the requested target. Continue to distinguish length matching,
   source-profile discrepancies, timestep/mesh convergence and physical
   opening resolution.

The snapshots are restart infrastructure. They do not qualify a partial
history, complete a KGD comparison or discharge the physical-viscosity
approximately eight/finer current-opening gate.
