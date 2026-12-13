# Time comparison through a full-damage event

The source milestone at normalized time 0.05002 has a fully audited
step-0.005 history. The adaptive profile-range calculation takes one
0.02 step to 0.07002. A previously superseded fixed-0.005 calculation
had already accepted four steps to that same endpoint. Its original
requested endpoint was 0.15002 and its deliberate SIGTERM exit remains
nonzero. Preservation is recorded in
`provenance/KGD-profile-range-priority-supersession-20261208-r1.json`.

`close_accepted_mpi_prefix.py` verifies that preservation record, freezes
the exact four-rank checkpoint and closes a new copy with zero advances.
Only the termination time changes. Every saved Exodus variable must remain
identical to the original, including masks, fields and global quantities.
The receipt `KGD-bound-event-dt0p005-accepted-closure-r1.json` records exit
zero for that closure and separately retains the original nonzero status.
The original requested trajectory has not been relabeled as complete.

Run `audit_kgd_with_constraint_work.py` on the closed copy. Its endpoint
damage test uses the preceding accepted state as lower bound, and its
complete-history test includes all fifteen intervals. Mass, admissibility,
matrix storage and the work audit with independently assembled damage-cone
power must pass before comparison.

`compare_kgd_bound_event_steps.py` requires the six-check summaries, exact
common inherited fields, the same native source and application library,
and identical input outside the time-stepper block. It verifies one versus
four actual accepted intervals and independently rechecks every saved
variable of a closure. It retains the 0.005 relative field/scalar and 0.001
absolute sampled-damage targets. The result is
`KGD-bound-event-dt0p02-vs0p005-comparison-r1.json`.

Pressure and displacement-increment relative volume norms differ by
4.22194e-7 and 2.27644e-8. The sampled maximum absolute damage difference
is 6.63786e-7. Endpoint relative volume flux differs by 0.08124985 and
fails the unchanged target. The accumulated discrete constraint works
over this window are 7.48255e-12 and 2.14383e-13 in the common native
energy units. They are numerical endpoint-constraint contributions,
separate from physical heating; this pair establishes no convergence rate.

`diagnose_matched_interval_flux_r2.py` resolves trajectory metadata for
either closure and duration-weights the accepted fluxes over identical
intervals. It performs no state interpolation. The result
`KGD-bound-event-matched-interval-flux-r1.json` records an integrated-flux
relative norm difference of 0.03015181. The failed endpoint-flux test
remains unchanged. These data support provisional pressure/displacement
comparisons in this interval, not full KGD or flow-field validation.
