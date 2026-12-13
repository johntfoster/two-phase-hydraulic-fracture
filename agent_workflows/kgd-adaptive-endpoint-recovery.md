# KGD adaptive steps after endpoint clipping

The original profile controller used IterationAdaptiveDT with target20,
window4, growth1.25 and cutback0.5. Its shrink threshold is24 nonlinear
iterations. The audited toughness history through normalized time0.31002
ended with a clipped physical step78.125 and28 iterations. Recovering that
adaptive state with reset_dt=false produced a converged step39.0625, again
with28 iterations, then a step19.5313. Those converged iterations trigger
further cutback under the original controller. This is an observed numerical
controller problem, not evidence that the physical solution requires those
tiny steps. It does not explain all previous computational cost.

`continue_kgd_constraint_profile_range_r2.py` exposes the iteration target and
window. Its defaults generate a byte-identical input to the original driver.
The replacement coarse campaign resets each new window to normalized
step0.01, with target40/window8 and cap0.02. The shrink threshold becomes48.
Failure cutback remains active. The equations, finite material, pressure and
flux rows, damage bounds, source, apparent-viscosity correction and nonlinear
stopping tolerance remain unchanged. Every new history still requires all
six physical audits. These are exploratory adaptive histories; the separate
fixed-step comparisons retain authority for timestep convergence.

Input qualification and observed shrink evidence:
`validation/evidence/reference-model/KGD-timestep-controller-input-qualification-r1.json`.
That record verifies only the generated input and diagnosed controller
behavior. It establishes neither a speedup nor solution convergence.

The interrupted original0.51002 window retains its nonzero execution receipt.
Its accepted prefix, input, output, log and checkpoint files were copied to
`.archive/KGD-timestep-controller-feedback-20261208-r1/retired-prefix/`.
The verified process handoff is recorded in
`provenance/KGD-timestep-controller-supersession-20261208-r1.json`.
The source0.31002 audited history and native checkpoint remain unchanged.
Do not classify the interrupted prefix as a failed physical audit or as a
completed0.51002 solution.

The current producer is `KGD-constraint-profile-range-MPI4-r2`; it starts at
0.31002 and retains endpoints0.51002,1.31002,2.51002 and3.51002. Its target
profile observer is `KGD-target-profile-renders-r2`. The fine-mesh producer
remains `KGD-fine-profile-range-MPI2-r2`, gated on the prescribed-seed startup.
`KGD-growing-spatial-comparisons-r3` uses the original coarse0.15002/0.31002
histories and the replacement coarse histories thereafter. Earlier observer
and controller records remain historical and must not be restarted.

Next checks: verify the actual reset step in the live log; require all six
physical gates at the next completed endpoint; inspect attained25/50/75
profiles; record measured cost and retained time-sensitivity limitations.
