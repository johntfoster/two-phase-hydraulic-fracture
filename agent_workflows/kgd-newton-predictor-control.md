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
