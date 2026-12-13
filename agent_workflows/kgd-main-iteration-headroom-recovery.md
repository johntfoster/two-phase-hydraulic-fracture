# Main KGD continuation with iteration headroom

The previous main four-rank profile run used an adaptive target of 40 Newton
iterations and a hard limit of 40. Its captured log contains seven attempts
stopped at that limit. The last such failed attempt took 1358.39 reported
seconds before retrying at a smaller time step. These are numerical execution
limits, separate from the physical acceptance tests.

The old MPI launcher was stopped deliberately after preserving all 144 saved
states, its exact input, log and the complete four-rank checkpoint at normalized
volume 2.03308396484375. Each worker's process birth, command and mapped library
was checked. Only that owned launcher received SIGTERM. The source retains its
nonzero exit code and uncompleted requested endpoint 2.51002. The request and
terminal preservation record are in
`provenance/KGD-main-iteration-cap-stop-request-20261210-r1.json` and
`provenance/KGD-main-iteration-cap-stop-20261210-r1.json`.

Two preliminary guards stopped before any capture or signal. Open MPI replaces
its launcher with the co-located PRTE executable; the corrected identity check
requires that exact executable and unchanged remaining arguments. CSV times
use 14 significant digits; every CSV time exactly reproduces the corresponding
NetCDF time at that representation. The earlier absolute-time comparison
exceeded that output precision. Both failed guards are archived. Neither
correction changes a physical or nonlinear acceptance threshold.

`close_accepted_mpi_prefix.py` completes a zero-advance native replay as
`KGD-main-accepted-through2p03308-r1`. Its saved history exactly reproduces all
source variables. A second replay writes a fresh FINAL-only output from the
native state. Every solution field, activity mask and scalar unknown agrees
exactly with the saved endpoint. Re-evaluated postprocessors are reported
separately. The copied history is not used as the decoded state. Native files
copied to the closed case's checkpoint directory are the unchanged verified
input checkpoint, not newly generated checkpoints from the closure.

The six independent physical checks run on the closed history before any
continuation. The resource wrapper preserves the existing audit code and
thresholds while assigning its children to a released core. Its first invocation
failed before scientific assembly because the runpy wrapper lacked the auditor
directory for sibling imports. That record is preserved. The corrected child
import path changes no audit formula.

After those gates pass, one control repeats the previously capped normalized
increment 0.00152587890625 with an 80-iteration allowance. The adaptive target
and window stay 40 and 8. The native adaptive time step is retained instead of
being reset to the original startup step. The physical inputs, published
Wilson–Landis flow correction and nonlinear tolerances stay fixed. The control
has a 3600 s cap and stops on its first failed attempt. It must preserve the
entire inherited history, add exactly one accepted state and pass all six
physical checks. No speed improvement is inferred from increasing the budget.

Only after the control passes may the owner continue toward normalized volumes
2.51002 and 3.51002 with the same iteration headroom. Each profile window has a
21600 s cap and stops on its first failed attempt. Fresh profile reports and
renders require their own completed physical audits. Time, mesh, opening-scale
convergence, complete figure agreement and physical-viscosity opening resolution
remain separate outstanding requirements.

Plan: `validation/evidence/reference-model/KGD-main-iteration80-recovery-r1-plan.json`.
Owner: `.agent-runtime/queue-KGD-main-iteration80-recovery-r1.py`.
Observer: `.agent-runtime/poll-goal-workers-r15.py`.

The closed 144-state history subsequently passes all six independent physical
checks. The fresh labeled diagnostic is inspected; target profiles 25 and 50
are available and 75 is missing. The bounded 80-iteration control has started
at the same printed time and increment as the capped attempt. Its acceptance,
physical checks and any performance benefit remain pending.


## Converged physical increment and endpoint clock correction

The repeated physical increment converged at Newton update 45, with reported
residual 1.322074e-14 and solve time 1451.65 s. The old 40-update cutoff had
rejected this increment. This establishes useful iteration headroom, not a
speedup or a completed profile window.

The application then attempted an unwanted endpoint step of 2.32831e-10 s,
one floating-point spacing at the current time. The fixed absolute clock
tolerance 1e-10 s was smaller than that spacing. The already qualified
16-ULP clock rule had not been wired into this continuation driver. This is
a workflow defect; no physical acceptance threshold is changed to repair it.
The owned launcher was stopped after preserving all 145 accepted states and
checkpoint 0144. Its nonzero exit and the unwanted step remain recorded in
`provenance/KGD-main-iteration80-microstep-stop-20261210-r1.json`.

`KGD-main-iteration80-accepted-step-r1` is an actual zero-advance native
closure. A separate FINAL-only replay exactly reproduces all solution fields,
masks and scalar unknowns. Its independent 145-state physical suite must pass
before continuation. The closed checkpoint is the unchanged decoded input
checkpoint, not a checkpoint regenerated by the history closure.

`verify_late_time_sync_floor.py` reproduces the unwanted step in a real MOOSE
ODE at the observed late-time scale. The 16-ULP rule completes exactly one
physical increment, with analytical field error below 1e-12. Its passing
receipt is `KGD-late-time-sync-floor-r1.json`. The production continuation
uses `continue_kgd_iteration_budget_r2.py`; the previous driver is retained.

New owner: `.agent-runtime/queue-KGD-main-clock-corrected-profiles-r2.py`.
It waits for the accepted increment's physical suite, checks actual input
syntax and unchanged physical sections, and continues from checkpoint 0144
toward 2.51002 and 3.51002. It does not repeat the converged increment.
Each window retains budget 80, adaptive target 40/window 8, native adaptive
time step and the original nonlinear/physical gates. The absolute clock
tolerance is max(existing, 16 ULP of the endpoint), with normalized endpoint
tolerance below 1e-12. Observer r16 replaces r15 as current owner authority.

The fine trajectory hit its declared wall cap with 16 accepted states through
normalized volume 0.09502. The failed 0.11002 window is preserved. Its
zero-advance closure `KGD-fine-maintained-accepted-through0p09502-r1` has exact
fresh native-field decoding and passes all six physical checks. A separate
bounded fine continuation uses the same iteration headroom and clock rule
on cores 2/3, with a 10800 s cap. This does not establish spatial convergence.

The fine continuation is adaptive exploration, not matched temporal refinement.
Its requested .005 cap argument does not lower the inherited .02 maximum: the
existing driver retains max(previous dtmax, requested cap). Native adaptive
dt is retained. The actual effective schedule is reported separately in
`KGD-fine-iteration80-t0p11002-r1-effective-schedule-r1.json`; temporal
convergence must use a separately controlled schedule.


The recovered 145-state history now passes all six physical checks, including
all 144 noninitial damage states and signed damage-cone work at the original
2e-6 threshold. Original unextended work failures remain separate evidence.
The new diagnostic was rendered and inspected. At normalized injected volume
2.03460984375, computed inlet pressure is 0.0779376962/sigma0 versus the
published stroke midpoint 0.0719847580 and half-width 0.00302657156. The
midpoint difference is +8.26972%, above the upper stroke edge. Stroke width
is not statistical uncertainty. Target profiles 25 and 50 are available;
75 remains missing. This establishes no temporal, spatial or full KGD
agreement. See `KGD-main-iteration80-accepted-step-r1-inspected-progress-r1.json`.

The clock-corrected successor passes input syntax and physical-section
identity checks and is advancing step 145 with physical dt 1525.88 s. It
continues the audited endpoint rather than repeating the accepted increment
or taking the previous one-ULP endpoint step. Its future accepted states
require their own independent physical audits.
