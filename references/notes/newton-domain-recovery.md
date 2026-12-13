# Material-domain trial recovery

The matched basic and backtracking Lobatto7 KGD controls both stopped at
volume 0.000189453125. Each saved accepted state has positive pore fraction
at the checked volume/face/corner samples; the minimum is 8.66645e-6.
Subsequent Newton trials violate the pore-volume domain. The completed basic
prefix passes its independent mass/work audit. The backtracking prefix audit
also passes; neither audit repairs the failed continuation.

In the pinned MOOSE checkout, revision
`abafb58b67a6037c6723ffeb19647c84484466da`,
`FEProblemBase::checkExceptionAndStopSolve` communicates a material exception,
calls `stopSolve`, sets `_fail_next_system_convergence_check=true`, then
rethrows the exception. Its source comment explicitly identifies skipped
subsequent residual evaluations and a failed convergence check. The outer
`solve` method clears that flag before a new solve. The application
`FractureProblem::computePostCheck` also communicates a failed-domain reason
to the PETSc line search when that failure flag is set. The logs show
domain-error/nonfinite-function divergence and time-step cutbacks rather
than recovery within the same nonlinear solve.

This behavior explains why selecting backtracking alone is not evidence
of domain-preserving Newton globalization. It does not prove that the
finite constitutive model lacks an admissible equilibrium. The opt-in
`FractureProblem::computeResidualSys` override now retains PETSc's
function-domain rejection but clears the framework's whole-solve failure
latch after that residual callback. It preserves Jacobian-domain failures.
The option `recover_function_domain_errors` defaults to false; the framework
source is unchanged. Physical fractions, material moduli, residual equations
and AD Jacobians are unchanged.

The numerical fixture uses the active finite material at F=I, damage 1,
water bulk modulus 1 and reference density 1. Its inventory divided by J
times water fraction gives intrinsic density 1+p. The test residual is the
reference integral of log density, whose unique uniform solution is p=0.
It is not a physical fluid mass balance. Starting at p=9 makes the full
Newton trial 9-10 log(10)=-14.02585093, outside the density domain p>-1.
Enabled backtracking rejects these trials and reaches the root. Default
backtracking and enabled basic line search fail as expected; an inadmissible
initial state remains rejected. A benign positive case has bit-identical
fields and iteration norms with the option off/on.

The nonuniform two-rank test reaches maximum nodal pressure error 3.02e-14.
A separate variational-inequality case retains fixed damage bounds and
recovers the pressure root with a nodal increment damper. These eight
controls are recorded in `domain-recovery-known-solution-vi.json`. The
default coupled EG/entropy-viscosity Jacobian test also passes, with maximum
relative difference 2.14e-8. These checks do not establish coupled fracture
continuation or admissibility between spatial samples.

The fresh four-rank Lobatto7 KGD control changes only the one problem solver
option in its scientific input. Four default input families remain
byte-preserved. Its frozen application differs from the old 90a source only
in `FractureProblem.C` and its header. The first copied cohort omitted its
installed MOOSE data mapping and failed setup with no accepted state. That
failed setup is preserved; a separate data-complete cohort passes the input
check and is running from zero. Full mass/work and all-saved-time
admissibility checks gate any continuation. Its physical result remains open.

The coupled control reduces its residual initially, then repeatedly rejects
trials close to zero pore volume while the residual remains about 0.199518.
That observation alone does not establish either tangent error or absence
of an admissible equilibrium. A separate diagnostic problem measures the
AD Jacobian action against centered residual differences for independent
displacement, flux and pressure blocks. It leaves damage and time history
fixed and deliberately terminates after reporting measurements.

Two known log-density states first verify this diagnostic against the exact
Q1 consistent mass matrix on a unit square. The action norms agree below
1e-13 and the maximum relative residual-difference error is 1.82e-9.
Every pre-existing C++ source and header remains byte-identical to the
frozen a669 cohort; only the diagnostic problem is added. A four-rank test
reads the terminal Lobatto7 backtracking run's last accepted native
checkpoint. The source run remains failed; measuring a tangent at its
accepted prefix does not authorize physical continuation. Loaded-state
results and restart-field continuity checks are reported below.

The first loaded diagnostic restored the saved fields exactly, but its
execution observation returned status 143 before the measurement report.
All original worker and controller handles are absent and no completion
sentinel was written. The cause is unestablished, so it supplies no tangent
verdict. Its files and interruption witness are preserved. A separate
replay uses the same frozen diagnostic library under a detached controller;
its completed measurements are reported below.

The separate Figure 5 Lobatto7 control tests mechanical integration with
the same finite law, mesh and loading ramp. Its purpose is distinct from
trial recovery: the old volume Gauss rule missed negative face/corner
states before the pressure peaks. Its completed prefix through load 0.25
passes the independent all-saved-time sampled domain check. Peak and
higher-rule continuation controls remain pending; see
`references/notes/figure5-admissibility.md`.

The detached replay completed eighteen unique measurements, with identical
reports from all four ranks and exactly restored nodal fields, pressure
enrichment and cell inventory. Flux-block relative errors remain below
1.24e-10. Pressure-block errors range from 5.01e-8 to 5.85e-7 and grow as
the increment decreases, motivating larger-increment controls. Displacement
errors decrease to 1.21e-5 and 8.07e-5 at increment 1e-9. They require
finer-increment and branch-sensitive assessment. These are single-direction
checks with damage fixed, rather than a proof of the full sharp-state
tangent or an explanation of the stalled Newton branch.
`kgd-loaded-jacobian-action-analysis.json` verifies every source and library
binding and distinguishes the four repeated MPI reports from eighteen
independent variable/increment measurements. Larger-pressure and
smaller-displacement increment controls use the same frozen library and
loaded state, with no change to the physical law or stabilization.

The larger-pressure-increment control completes with exact initial field
restoration and four confirmed library bindings. Using increments 1e-6,
3e-7 and 1e-7 reduces the pressure-block relative differences to at most
8.30e-9; the best water-pressure and enrichment results are 1.13e-9 and
5.62e-10. This supports cancellation as the source of the earlier growth
at very small increments in these checked directions. The smaller-displacement-increment results follow below.

The smaller-displacement-increment control also completes with zero saved-
field mismatch and four confirmed library bindings. Its shared increment
1e-9 reproduces the earlier measurements exactly. The best relative errors
are 6.99e-6 for horizontal displacement and 2.28e-5 for vertical displacement.
The horizontal error rises again at increment 3e-11. These results do not
resolve a missing derivative, a branch switch or cancellation by themselves.
The new optional row report partitions the action and difference by each
residual variable and includes scalar constraint rows. Two independent Q1
mass-matrix controls pass, and all 61 physical/solver source and header files
remain byte-identical to the frozen 989e cohort. Only the diagnostic class
adds this reporting. The loaded row check completes with 48 unique row
records. Their squared norms reconstruct each global action and difference
norm to within 7.2e-15 relative error. The vertical-displacement mechanical
row dominates the vertical-displacement difference. MPI error-message
interleaving leaves some reports fewer than four times, but all unique
records are present and repeated values agree exactly. The source-bound
analysis is `kgd-loaded-jacobian-row-analysis.json`.

Two independent material evaluation checks identify numerical defects near
zero principal strain. The spectral stress lift previously used a repeated-
eigenvalue limit when one principal strain was zero and another was nonzero.
Its signed-square branches have different derivatives. Evaluating the
divided difference whenever those branches differ removes relative tangent
errors of 0.133 in 2D and 0.095 in 3D in isolated production-material tests.
The corrected differences are at most 1.04e-4, comparable to the intact
finite-difference roundoff controls at these very small increments. Fifteen
material checks and both smooth coupled Jacobian suites pass. Repeating the
loaded row test gives exactly the original row values: this correction does
not explain the loaded-state discrepancy.

The principal-coordinate energy evaluator also subtracted the linear term
from `expm1(x)` directly. Cancellation affected both the small remainder and
its derivatives. The stable evaluation uses a Taylor remainder near zero,
with analytic `expm1(x)` first derivative and exponential second derivative.
The energy formula and the existing tiny-strain limit remain unchanged.
Independent 90-digit differentiation of 36 fixed-sign principal-strain
states reduces the maximum absolute Hessian error from 1.38e-5 to 4.61e-13;
see `provenance/revision-20261203/stable-spectral-energy-high-precision.json`.
The durable driver `validation/reference_model/verify_spectral_energy_precision.py`
reproduces the high-precision check against the actual compiled header.
The rebuilt application passes all fifteen material cases, the two known-
solution row checks, both near-identity dimensional controls and both smooth
coupled Jacobian suites. Their evidence uses the `stable-spectral` prefix;
maximum coupled defects are 2.14e-8 for intrinsic flow and 5.59e-7 for the
printed benchmark option. The loaded-row replay also completes with four
confirmed library bindings and zero restored-field mismatch. It contains
six unique column/increment measurements and 48 unique row records. The
row norms reconstruct global norms within 8.21e-15 relative error. Compared
with the original evaluator, global directional relative errors change by
less than 4.21e-13 and action norms by less than 4.57e-14 relative. Thus the
stable remainder does not explain the loaded-state difference either.
The largest checked displacement difference remains 8.07e-5, at increment
1e-9; these finite differences do not distinguish actual sign-branch
crossings from a missing derivative. No solver convergence claim follows.
See `kgd-loaded-jacobian-row-analysis-stable.json`.

For this short diagnostic, all eight workers from two long four-rank jobs
were temporarily suspended. The original waiting observer had no child and
was retired before the diagnostic launched. A dedicated allocation controller
resumed the same eight worker identities after completion; their process
states and birth times were verified. Neither simulation was restarted.
The archived pre-allocation state and controller preserve this scheduling
history separately from scientific results.

The diagnostic now optionally exports its exact normalized nodal direction
as separate variable/rank CSV files. The empty default writes no files.
An independent Q1 coordinate mass matrix reproduces the exported field's
reported action, and both existing default known-solution cases pass.
All physical and solver sources remain identical to the stable evaluator;
only the diagnostic header and implementation change. A fresh loaded replay
exports both displacement directions, with disjoint owned-node coverage of
all 13,937 nodes on four ranks and exactly restored fields. Its four shared
variable/increment measurements reproduce the stable replay within the
recorded precision.

At the 167,580 Lobatto volume samples, the ux direction crosses a signed
principal-strain or volumetric-strain branch at 11,285 points for increment
1e-9, 1,185 for 1e-10 and 98 for 1e-11. The corresponding uy counts are
22,221, 3,730 and 336. Crossings remain at damage above 0.1 even at the
smallest increment. The identically zero out-of-plane strain is omitted
because the perturbations remain in-plane. Floating-point signs near zero
also limit interpretation of these counts.

Across the same increments, combined mechanical-row error norms fall from
0.1604 to 0.002756 for ux and from 1.7867 to 0.008872 for uy: reductions of
58.20 and 201.38. The pressure-row error norms instead grow by factors
53.54 and 75.54. Thus a whole-vector finite-difference comparison combines
two different error trends. The observed crossings and mechanical decrease
are consistent with a branch-sensitive finite difference, while the growing
pressure differences are consistent with cancellation. These observations
do not prove the complete sharp-state tangent or attribute every difference
to one mechanism. They provide no basis for changing the constitutive model
to force agreement with this finite-difference check.

The source-bound branch measurements and row summary are
`kgd-loaded-strain-branch-analysis.json` and
`kgd-loaded-branch-row-diagnostic-summary.json`. The second temporary
allocation also resumes all eight original worker identities. Finer merger
and propagation controls remain independent physical verification tasks.
