# Fine-grid trial residuals before backtracking

The single-step-length observation left open why the larger Newton steps
were rejected. A second read-only probe records the outputs of
`SNESVIComputeInactiveSetFnorm` at function return during one actual fine-grid
backtracking iteration. It changes no target data or option, launches no
second MOOSE solve, and detaches at the following SNES monitor entry.

Before monitor iteration25, the reported reduced residual was1.306709e-6.
Three successive trial norms were2.530626544e-5,2.039931643e-6 and
1.293637093e-6. All three norm calls returned successfully from
`SNESLineSearchApply_BT`. The accepted line-search length was0.01 and the
configured damping was1. The final trial agrees with the reported monitor
norm. Individual trial lengths were not directly measured.

The two larger trials increased the residual; backtracking accepted the
one-percent step. This difficulty occurs at residuals near1e-6, before the
1e-12 final stopping threshold is reached. The observation does not establish
whether active-set changes, tangent behavior or another nonlinear feature
causes the poor larger-step directions. It is not a convergence result or
evidence that the bounded increment must fail.

The probe is `observe_live_kgd_trial_norms_r1.py` under
`validation/reference_model/wilson_landis/`. Matching PETSc3.24.4 numerical
sources and their URLs are recorded in its runtime source intake. The
backtracking source projects trial fields onto the bounds and uses the
inactive-set norm. These norms must not be confused with raw damage reactions.
Debugger overhead perturbs timing and remains part of the job's wall cost.

Evidence is `KGD-fine-live-trial-norms-r1.json` and
`KGD-fine-trial-norm-disposition-r1.json` in
`validation/evidence/reference-model/`. Preserve the current bounded attempt
and its original physical audits. After its terminal outcome, use the trace
to design a discriminating active-set or direction check before another
solver trial. No acceptance tolerance or physical equation changes here.
