# Bounded fine-grid backtracking control

The qualified fine increment from normalized time0.10002 to0.10502 took
31 Newton updates. Earlier live probes observed accepted backtracking
lengths0.1 and0.01, with larger trial residuals. The PETSc3.24.4 source
uses cubic interpolation by default; order1 uses simple backtracking.
This motivates one controlled change of numerical method. A changing active
set or a poor Newton direction could still make either method slow.

The new control uses the same immutable17-state source, CB library, two MPI
ranks, SimplePredictor, hash-table matrix assembly, finite material,
Wilson--Landis flow specialization and stopping tolerances. It changes only
`-snes_linesearch_order` to1. The prepared deck passes MOOSE syntax checking
and becomes byte-identical to the qualified baseline input after removing
that option and its value. This is input preflight, not a completed solve.

The experiment repeats that one existing increment for a solver comparison;
it is not a duplicate production trajectory. Its limits are80 Newton
updates and7200s for the nonlinear execution, with a stop at the first failed
nonlinear solve and no automatic retry. If it completes, require the exact
inherited prefix, all six original physical audits, actual native endpoint
readback and the established5e-11 physical/scalar field comparison with the
qualified baseline. Keep a failed parity result even if the independent
physical checks pass. Record iteration counts and residual/Jacobian work.
The earlier wall timing includes debugger overhead and shared hardware;
this pair cannot establish an isolated runtime speedup.

The actual owner waits for the current coarse-profile owner to terminate
and for application ranks to release CPUs12 and13. It then uses those cores.
No current simulation is interrupted and no control MOOSE rank starts while
the coarse-profile owner is active. The current fine trajectory is unchanged.
A completed control alone does not trigger production promotion or establish
KGD agreement.

The plan is
`validation/evidence/reference-model/KGD-fine-linear-backtracking-one-step-r1-plan.json`.
The live owner handle is
`.agent-runtime/detached-launches/KGD-fine-linear-backtracking-one-step-r1-handle.json`.
Use `.agent-runtime/poll-goal-workers-r30.py` for the current eight-owner
inventory; r29 lacks this new waiting control. The observer itself launches
no work. The full goal and canonical paper are unchanged.
