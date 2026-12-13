# Solver observations before changing the splitting method

The frozen observation and its assessment are
`validation/evidence/reference-model/KGD-and-physical-static-solver-observation-20261211-r1.json`
and `KGD-and-static-splitting-scope-assessment-20261211-r2.json` in the same
directory. They preserve log prefixes, input decks, saved CSV rows, actual
MPI birth identities and loaded-library hashes. The observation scripts
start no solve and change no physical equation or stopping tolerance.

These are execution diagnostics, not additional physical verification.
The first observation contains the following states:

| Calculation | New converged steps in the frozen log | Last saved time | Qualification still required |
| --- | --- | --- | --- |
| Fine matched KGD | 6 | Normalized volume 0.48669328 | All physical checks and exact native readback beyond the qualified 0.47143449 prefix; requested endpoint 0.51002 remains unfinished. |
| Coarse matched KGD extension | 2 | Normalized volume 0.31274308 | Complete extension to 0.47143449, six physical checks and explicit native readback before the new mesh comparison. |
| Physical fine static preparation | 0 | Numerical time zero | Five numerical steps, their independent checks, and the original static equilibrium after all temporary terms are removed. |

The fine KGD accepted steps used 13, 12, 11, 13, 11 and 17 Newton updates.
Its next attempted increment encountered an actual LU factorization failure,
then a function-domain failure at update 24. The adaptive controller cut back
the increment and continues. Preserve this failed attempt; a pending retry is
not an accepted state. The coarse extension has completed its first two new
increments in 23 and 18 updates with residuals below the existing bound.
Its requested matched schedule and independent qualification remain open.

The physical preparation solves only ux, uy and damage. Pressure and gas
saturation are prescribed auxiliary fields, and mobile-phase mass and momentum
rows are absent. A pressure/transport operator split cannot change this solved
system. The frozen search contains 36 accepted energy-decreasing updates,
174 summed backtracking cuts and 215 residual-domain rejection messages.
The merit falls by 0.4253%, but no numerical time step has converged.
The negative pore fractions in those messages are rejected trial states.
They are not evidence of accepted negative fractions or qualified equilibrium.

All three calculations print at most one linear update because their current
linear strategy is preonly with LU. This does not establish cheap factorization,
good conditioning, or a general advantage or disadvantage of operator splitting.
The KGD factorization failure is direct evidence against dismissing the linear
algebra. Completed labeled Jacobian, residual and user-object timers are stored
separately; they do not cover all wall time and need not be exclusive. Hardware
threads are shared, so these observations support no timing comparison or speedup.

Let each live bounded attempt reach its actual terminal or qualified state.
If the physical static attempt fails, the next discriminating check should
compare energy-gradient work for the unprojected Newton direction, its actual
bound-projected direction and a verified positive-curvature direction at one
frozen state. This separates a direction problem in the Hessian from a loss
of descent caused by projection. A reversed projected direction alone does
not prove that the unprojected Hessian is indefinite. Choose another numerical
search only after this distinction, and retain the original force, damage,
energy and pore-domain gates. Flow splitting remains a separate experiment
for the coupled loaded KGD system; the earlier split records do not establish
its full convergence or cost.

All eleven goal requirements remain active. These diagnostics establish no
new KGD agreement, mesh convergence, physical opening range or capillary
fracture result. The physical studies retain mineral compliance and physical
viscosities. Matched Wilson--Landis studies retain their explicit zero damaged
grain-compliance endpoint and published flow correction in the same finite
material.
