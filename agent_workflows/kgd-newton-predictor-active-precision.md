# Newton starting guess for the KGD benchmark

The coupled KGD solve has accepted an audited increment of 1525.87890625 s
from normalized time 2.03308396484375. The ordinary starting guess required
45 Newton updates. This control changes the starting guess for that same
increment while retaining the fully implicit equations, damage inequality,
material, flow correction, row scaling and nonlinear stopping tolerances.

MOOSE's `SimplePredictor` uses

\[
\boldsymbol{x}_{\mathrm{guess}}=
\boldsymbol{x}_{n}+\frac{\Delta t}{\Delta t_{n}}
(\boldsymbol{x}_{n}-\boldsymbol{x}_{n-1}).
\]

The scale is one. This is a Newton initial guess for all solution variables;
it does not lag a term in the accepted residual. The raw damage guess is
between 3.63453e-6 and 1 and has no negative increment. Material reconstruction
at 25 volume, face and corner locations per bulk cell gives positive volume
ratio, mineral volume and pore fraction. This sampled domain check uses no
clipping and establishes no convergence result.

Adding a predictor registers new restart data and a vector. The actual
four-rank zero-advance readback therefore precedes the test. It passes:
all 21 solution field/scalar groups and activity masks match the qualified
source exactly. This is a fresh decode, not a copied-output comparison.

The plan is `KGD-main-Newton-predictor-control-r1-plan.json` under the evidence
directory. The advance has a declared 1800 s cap and stops at the first
failed nonlinear attempt. There is one comparison and no automatic retry.
The resource cap supplies no accepted physical state. If the advance finishes,
all six original physical gates must pass, followed by the existing 5e-11
absolute solution-field comparison gate against
`KGD-main-iteration80-accepted-step-r1`. Actual saved times and inherited
source fields must also match. A different converged solution is reported
rather than treated as an acceleration of the reference solution.

The trial shares physical cores with existing jobs. Iteration counts and
observed costs are recorded, but the trial does not supply an isolated runtime
speedup. Production adoption requires this complete result; trajectory-wide
accuracy and performance remain separate questions. No active application or
framework binary is rebuilt. This control is separate from the Lee–Wheeler
flow/mechanics splitting trials.

## Bound-window diagnostic and the next precision control

The first predictor advance completed in181.9997s with3 Newton updates,
against45 updates for the earlier ordinary guess. The hardware was shared;
this is not an isolated timing comparison. The independent physical suite
is still required. The strict5e-11 field comparison is not relabeled as passed:
damage differs by9.89813e-9, while displacements differ by about1.1e-14,
normalized pressure by2.22e-12 and the half-damage tip by8.90e-10.

`KGD-main-predictor-damage-active-window-r1.json` captures the original audit's
raw assembled forces without changing its bytecode. With its original1e-8
bound-classification window, both states pass the common damage check. At a
1e-12 window, the inactive scaled norms are5.29e-12 for the ordinary solution
and1.05e-10 for the predictor solution. Thus both are sensitive to the bound
classification. This diagnostic leaves the original gates unchanged.

The separately planned control
`KGD-main-predictor-active-precision-r1-plan.json` sets PETSc's
`snes_vi_zero_tolerance` explicitly to1e-12 on the same increment. It retains
the predictor, nonlinear residual targets and every physical threshold.
It waits for the first predictor's physical suite and owner to finish,
then has one1800s attempt. Its additional diagnostic requires the independent
inactive damage norm at a1e-12 classification window to be below1e-12.
The strict original field result remains a separate record. No production
promotion follows from the plan alone.

`KGD-predictor-bound-projection-r1.json` tests a uniform bounded ODE with a
raw third-step guess of1.1 and upper bound1. A logarithmic guard is invalid
at1.1. The bounded solve reaches the exact sequence0.2,0.5,0.8,1 without
changing accepted output. The unbounded negative control fails with
DIVERGED_FNORM_NAN. This checks framework handling of the starting guess;
it does not verify finite-deformation material admissibility or fracture flow.

## Reusing exact damage-history evidence

`verify_saved_damage_history_inherited_r1.py` first compares every field,
mask, mesh variable and saved time in the inherited prefix. It retains the
immutable original inequality records and runs the unchanged assembled audit
on every new interval. The comparison control
`KGD-main-iteration80-inherited-history-control-r1.json` reproduces all144
physical records of the complete reassembly exactly, excluding only the case
identifiers. It inherits143 intervals and freshly assembles the last one.
The initial failed child import is preserved separately.

`run_kgd_audits_inherited_history_r1.py` uses this history coverage with the
unchanged six-stage controller. The other physical stages remain fully
recomputed. Inherited and fresh coverage is explicit in the receipt; no
missing interval is accepted and no audit threshold is loosened.

## Qualified endpoint reader

The original predictor's full144-interval damage audit passed. Its mass reader
then stopped before assembling balances because the requested endpoint and
saved endpoint differ by2.3283064365e-10s, one ULP at this time. The reader's
old1e-10s guard predates the qualified clock rule. The declared simulation
clock tolerance is3.7252902985e-9s and the normalized discrepancy is2.33e-16.
This is a metadata guard failure, recorded in the original owner and log;
it is not a computed mass-balance result.

`run_clock_qualified_kgd_audit_r1.py` changes that reader guard alone. It checks
the clock tolerance against the actual deck, caps the allowance at the
qualified16-ULP rule and leaves all saved times and physical calculations
unchanged. Its actual one-ULP positive control passes; a17-ULP mismatch is
rejected. Both precise mass/work audit bodies remain unchanged. The new
clock-qualified suite reuses the completed damage checks and runs the
remaining physical stages.

The first precision queue ended before attempting a solve because its
prerequisite physical-suite receipt did not exist. That record is preserved.
The r2 precision owner waits for the clock-qualified physical suite and uses
the same previously unattempted one-factor control and1800s resource budget.
It combines exact inherited damage-history coverage with the clock-qualified
reader. The source, material, physical increment and residual thresholds are
unchanged. No complete KGD or physical-opening validation follows from these
reader and execution checks.
