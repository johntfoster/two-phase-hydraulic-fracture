# KGD CPU-placement trial

The viscosity rank on CPU6 shares physical core6 with replay rank0 on CPU14.
Replay rank1 uses CPU15 on physical core7. A180s operational trial allowed
all four viscosity-process threads to run on either CPU14 or15. Niceness,
MPI ranks, application libraries, inputs and numerical/physical tolerances
were retained. No process was stopped or restarted.

The predeclared rule discarded the first newly completed Jacobian per job,
which could span both placements. Retention required at least one complete
new-placement timing for each job, a replay median at least10% lower, and a
viscosity median no more than10% higher. Otherwise the original mask was
restored.

The replay baseline median was46.73s. Its two complete trial observations
were39.28s and44.33s, with median41.805s and ratio0.894607. The viscosity
baseline median was109.55s. Only one mixed-placement observation completed;
no full new-placement viscosity Jacobian was available after discarding it.
The joint criterion was therefore inconclusive. The original CPU6 affinity
was restored for all four threads and verified while the target remained
live. There is no isolated speedup or scientific validation claim.

Evidence in `validation/evidence/reference-model/` is
`KGD-replay-viscosity-placement-r1-plan.json`,
`KGD-replay-viscosity-placement-r1.json` and
`KGD-replay-viscosity-placement-r1-restore.json`.
The original case timing records must be read with this temporary placement
change in mind. The original physical audits remain required when each case
closes. Do not repeat placement experiments on these active histories merely
to obtain a favorable timing. The queued line-search experiment remains
separate. The canonical manuscript and full goal are unchanged.
