# Initialization after the maintained-app handoff

The fine KGD advance through normalized volume0.09002 passes all six physical
checks. Its original owner then selected `verify_prepared_kgd_transfer.py`,
whose same-library guard rejects the archived F79 preparation and maintained
CB application pair. That rejection is preserved. The simulation and its
completed physical audits are reused without a new advance.

`verify_inherited_kgd_initial_state.py` supplies the applicable check. It requires
a previously verified initialization, an exact comparison of every inherited
field and static array, and direct comparison with the original prepared
state at the original numerical tolerances. The cross-library step additionally
requires its source-specific fresh decoded native readback. A copied history
alone does not establish decoding. The only supported differing-library pair
is the documented F79-to-CB handoff. Same-library subsequent windows retain
that established initialization through their complete exact prefixes.

For the first maintained window, the source-specific proof is
`KGD-fine-through0p07002-maintained-native-r1.json`; the initialization result is
`KGD-fine-maintained-profile-growth-t0p09002-r1-initial-transfer-r2.json`.
The supplementary complete qualification is
`KGD-fine-maintained-profile-growth-t0p09002-r1-owner-execution-r2.json`.
All reside in the reference-model evidence directory. The missing-readback
and wrong-source negative controls are recorded in
`KGD-maintained-initialization-source-guards-r1.json`.

The first queued0.11002 continuation stopped before input generation when
the original owner reported its metadata rejection. Preserve that queue's
terminal record. The r2 continuation uses the supplementary qualification,
retains the same library and rank count, and runs its input-identity and real
syntax checks before recovery. It starts with a0.005 increment, retains the
0.02 maximum, and targets20 iterations rather than80. This adaptive policy
is an efficiency experiment. It supplies no temporal convergence or speedup
claim. Require the complete inherited prefix, all six original physical
checks and the inherited initialization proof before qualifying its endpoint.
