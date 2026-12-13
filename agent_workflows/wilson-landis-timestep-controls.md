# Wilson--Landis time-step controls

The matched figures use the current finite material with explicit `beta_s=0`
and the published apparent-viscosity correction. Changing the time-step
controller does not change that constitutive or flow specialization.

The original adaptive input has an iteration target of8 and a window of2.
The pinned MOOSE controller grows the step only below6 nonlinear iterations,
subject also to its linear-iteration condition. Recent coarse-mesh solves
take6--8 iterations, holding the comparison step near0.000460051. Holding
that step would require more than7500 further steps to reach comparison
time3.5. This observation concerns step selection, not time accuracy.

`validation/reference_model/wilson_landis/circular_iteration_target_control.py`
sets the existing controller's iteration target explicitly. Target12 grows
the step below10 iterations and shrinks it above14, retaining the window,
growth/cutback factors, maximum step and nonlinear tolerances. It requires
the independent equilibrium and admissibility receipts for the reused
preparation. It accepts prepared starts; native continuation needs its own
qualified history workflow.

The input control `circular-iteration-target-input-controls-r1.json` verifies
that target8 reproduces the executing coarse input after runtime-path
normalization. Target12 changes only `TimeStepper/optimal_iterations` and
passes MOOSE input checking. `--input-only` renders the input without a solve.

The full-range target12 case is
`circular-explicit-grain-full-toughness-h0p5-R160-eta0p01-target12-r1`.
It retains final comparison time3.5, maximum comparison step0.01,
nonlinear absolute tolerance1e-12 and relative tolerance1e-11. The former
coarse target8 run is intentionally stopped with its inputs and saved prefix
preserved. Its administrative exit1 is not a solver-failure result.
The fine h0.2 run retains its recorded target8 controller.

Independent phase-mass, domain and work audits remain required. Compare
the full histories with a smaller maximum step before interpreting mesh
differences or published-curve agreement. An iteration target is not a
temporal error estimator. These matched figures do not verify the physical
grain-compliance and physical-viscosity opening studies in GOAL items9--10.

The target12 coarse attempt was intentionally stopped during step24 after
its nonlinear residual plateaued near 2.075e-12, above the unchanged 1e-12
absolute tolerance. Accurate reported direct linear residuals do not identify
the cause. Its last completed native step23 and terminal outputs are preserved.
A separate step24 recovery diagnostic uses the same frozen material, equations,
loads, adaptive controls and nonlinear tolerances. It adds per-variable residual
reporting and an absolute timestep limit of24. Recovery reached the same
reported time3924.84, dt662.474 and initial norm1.938919e-2. This is a diagnostic
of the incomplete coarse history, not a completed figure comparison. Continue
full-range loading only after diagnosing the plateau and qualifying any proposed
numerical change. Preserve the finer full-range run, which remains independent.
