# Larger startup timestep qualification

The first fixed-step comparison uses 1e-3 against two steps of 5e-4 and ends
at comparison time 0.00102. Its field differences are well below the
predeclared 0.5 percent target. The next comparison uses one step of 1e-2
against two steps of 5e-3, ending at 0.01002. Both begin at the same audited
native state at 2e-5. The larger step remains within the original dtmax.

Use the unchanged `replay_verified_startup_timestep_r2.py`. The two input
controls are `KGD-startup-dt1e-2-input-control-r1` and
`KGD-startup-dt5e-3-input-control-r1`. The material, library, mesh, source,
boundary operators, row scaling, nonlinear tolerances and backward-Euler
scheme remain fixed. After normalizing only the ConstantDT value, the two
inputs must agree exactly. No Jacobian-lag option is used.

The queue `.agent-runtime/queue-KGD-startup-time-ladder-r1.py` waits for
the CPU4 Jacobian-cost controller to finish. That controller first waits
for the revised material-path startup and its audits. Resource release is
separate from scientific acceptance; each timestep history requires its
own six original physical checks. The queue then invokes
`compare_startup_timesteps_from_decks.py` with the unchanged 0.5 percent
field/probe and 0.001 absolute damage targets. Preserve any failed result.

The planned cases are `KGD-startup-fixed-dt1e-2-one-step-r1` and
`KGD-startup-fixed-dt5e-3-two-step-r1`. Their comparison is
`KGD-startup-time-ladder-comparison-r1.json`. A passing result would qualify
the tested startup interval and provide a later native state for an
independently audited adaptive continuation. It would not establish a
temporal order, propagation accuracy or full KGD agreement. Current
production continuations remain unchanged while this test is pending.
