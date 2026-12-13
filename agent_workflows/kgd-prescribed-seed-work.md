# Fine KGD prescribed seed and initial work correction

The original fine startup converged but retained three prescribed seed values
above one by at most6.66e-16. Its exact seed gate failed. Preserve that run.
The new cohort adds only a ConstantBounds lower value of one on the already
prescribed unit starter. Its final seed is exactly one; its retained initial
state still contains the original initialization roundoff. Transfer from its
own independently prepared equilibrium passes.

The original constraint-work extension assumed an exactly zero seed increment
at every saved step and stopped on that first correction. This was an auditor
assumption failure. The damage history, separate phase mass, admissibility and
raw weak-work checks had passed. Their records remain unchanged.

The revised auditor assembles the complete damage derivative r independently.
Let P_seed = sum_fixed r_i (d_i_new-d_i_old)/dt. Let D_c be minus the analogous
sum over free active constraint nodes. The raw source-minus-internal weak-work
ledger is D_c-P_seed, up to the residual. Thus its corrected defect is
raw-D_c+P_seed. The signed seed term is a numerical initialization correction,
not physical heating. No saved field is clipped or changed.

`kgd_seed_correction_work.py` allows a nonzero seed increment only on the first
step from time zero, with the explicit qualified starter bound, final damage
exactly one, and initial overshoot no greater than the existing32-epsilon
bound tolerance. Later fixed-seed increments must be exactly zero. Undershoots,
larger errors, a nonunit final seed and unqualified bounds are rejected.
`verify_kgd_constraint_work_r2.py` retains the2e-6 relative work gate and all
other constraint-work and boundary checks. Its source is frozen by evidence.

The signed-work controls use exactly represented forces and one-ulp initial
increments. Both signs close exactly; omitting or reversing the seed work
fails. The existing coarse startup's original work records are reproduced
exactly when its seed increment is zero. The actual fine seed correction power
is-4.33414e-30, compared with source power1.97848e-15; the corrected relative
work defect is5.38876e-12. All six physical checks now pass. The original
assertion failure and producer terminal records remain preserved.

Evidence:

- `validation/evidence/reference-model/KGD-seed-correction-work-controls-r1.json`
- `validation/evidence/reference-model/KGD-seed-correction-work-coarse-control-r1.json`
- `validation/evidence/reference-model/KGD-fine-seed-corrected-work-qualification-r1.json`
- `validation/evidence/reference-model/KGD-h0p2-prescribed-seed-start-r1-constraint-audits-r2-execution.json`

The first actual coarse/fine comparison is
`KGD-prescribed-seed-startup-h0p5-vs0p2-core-r2.json`, with reference spacings
0.5 and0.2, each mesh's own preparation, identical first backward-Euler load
interval and no field transfer or time interpolation. At normalized0.01002,
relative core L2 differences are20.4428percent for pressure,10.0008percent for
displacement increment and62.6060percent for relative volume flux. These
establish material mesh sensitivity, not convergence or KGD agreement.

Current fine producer: `KGD-fine-profile-range-MPI2-r3`. It uses audit summary
suffix `constraint-audits-r2-execution` and work suffix
`constraint-work-history-r2` throughout its retained history. Current growing
comparison observer: `KGD-growing-spatial-comparisons-r4`. The coarse producer
and target-profile observer remain MPI4 r2 and renders r2. Earlier fine
controllers/observers that stopped at the old auditor assumption are terminal
historical records. Do not restart them.
