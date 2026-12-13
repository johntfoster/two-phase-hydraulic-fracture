# C6/C7 boundary review R1 disposition

This is an intermediate simulated AI review. Snapshot
`c8af4ad2ff9d07f92bb0c39ee236f31c72ab168a847119970408df2824366c9e`
and all three reports remain immutable. Derivation returned ACCEPT;
numerics and exposition returned MINOR REVISION. The round fails the
project requirement for three exact ACCEPT verdicts on one snapshot.
No vote carries to the next candidate.

| Comment | Disposition and evidence |
| --- | --- |
| NUM-R1, BE-R1 executable/resource layout | Corrected in a new supplement. Resource data are included beside both nested executable cohorts. `replay_boundary_snapshot.py` stages exact app/library copies with their executable-relative resource path in a fresh directory, verifies all manifest hashes and records actual loader initialization. |
| BE-R1 live absolute mesh reference | Replay explicitly overrides `Mesh/disk/file` with the manifest-bound snapshot mesh. It executes from its separate work directory. `verify_boundary_replay.py` compares all saved nodal/elemental/CSV results and reruns the aggregate/phase/combined audits. |
| NUM-R2, BE-R1 missing dependency logs | Both `.agent-runtime/loaded-exterior-app-build-r1.log` and `...-r2.log` are included in R2, with concrete paths in the runbook. Framework/conda remain external dependencies; no portable release is claimed. |
| NUM-O1, BE-N1 advance count | Receipt generation now computes its advance count from the actual records. Old receipts and their exact producer remain preserved; new verification uses the corrected metadata. |

The first relocated algebraic stress replay succeeds. The first coupled
replay reached the AD parsed-material JIT and failed because its compiler
shell inherited application LD_PRELOAD. Its work directory, receipt and
loader log remain preserved. The corrected replay adds a small process-local
constructor which clears loader variables after application initialization,
so compiler children use their normal environment. The constructor source,
compiler command/version and binary hashes are recorded. Frozen application
and material-library bytes remain unchanged. The corrected coupled replay
exits0; its full saved-field comparison and independent balance receipt are
included in the next candidate.

Additional controls use the same unchanged finite material/EG library:
quarter-step n2 and half-step n4 ramps pass the original local/global/work
checks. The second time halving changes total nonuniform modes2.97%/2.61%;
20-to-80-cell refinement at dt0.005 changes them0.178%/0.856%. Time accuracy,
mode/radius/source loading and growing-crack comparisons remain open.
No constitutive equation, residual or stabilization was changed for this
review response.
