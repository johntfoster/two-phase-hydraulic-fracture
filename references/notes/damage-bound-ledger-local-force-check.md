# Local force checks and projected nonlinear convergence

The full nodal ledger is stored in
`physical-water-growth-all-state-damage-normal-cone-ledger-r1.json` under
`validation/evidence/reference-model/`. Its compressed arrays retain the
energetic and viscous nodal rows separately, damage, previous damage,
prescribed nodes, both reactions and the normal-cone equation residual.
All200 intervals satisfy the recorded primal and complementarity checks.
The additional relative force check fails at two intervals.

The force normalization is the largest nonprescribed nodal sum of the
absolute energetic and viscous contributions. Its2e-6 relative gate tests a
different quantity from the aggregate2e-6 work gate and from the scaled SNES
inactive-set norm. The bound-distance tolerance in this ledger is1e-12.

At saved index45, node809 has current and previous damage both0 and an
independent damage residual of-2.14499e-13. Its energetic and viscous parts
are-2.38292e-13 and2.37925e-14. The relative equation defect is5.58380e-5.
At saved index168, node1847 increases from0.0001845060897130231 to
0.00018450707608619603. Its positive residual is2.81859e-12 and its relative
equation defect is3.09263e-6. Node indices here are zero-based Exodus point
indices. Preserve these failed local-force checks.

The original application's log reports final inactive-set nonlinear norms
of1.90836e-14 and5.03362e-15 at these two accepted steps. The reported damage
variable residual norms are2.14444e-10 and3.62546e-9. Active constraints can
carry nonzero raw residuals, so these norms are not interchangeable.

The installed PETSc release is3.24.4. The pinned local source under
`.agent-runtime/petsc-3.24.4-vi-source/`, with hashes recorded in its
`source.json`, initializes `vizerotolerance` to1e-8 in `snes.c`. Its `vi.c`
uses this bound-distance tolerance and the residual sign when computing the
inactive-set norm. The damage increment at index168 is9.86373e-10, inside
that default distance. This explains why a tighter bound-distance audit can
test a different active classification. It does not explain the independent
wrong-sign residual at index45 by itself.

Compare the independently assembled row with a compiled saved-state residual
and its scaling before selecting a tighter VI or nonlinear control. Do not
equate the new relative force gate with the existing solver tolerance, infer
a constitutive defect from the gate alone, or discard the failed result.
`audit_constrained_mechanical_work.py` requires a passing nodal ledger before
combining reaction work with the essential-boundary lift. That combined audit
has therefore not been run on this history. Complete fluid work and event
time-step refinement remain outstanding.
