# Reversed Newton directions in physical static preparation

This numerical experiment uses the same finite material, physical mineral
compliance, Q2 displacement and Q1 damage as the preceding initializer.
Pressure is zero and gas is absent during preparation. It changes only the
line search in an isolated application. It does not verify transport or a
physical crack opening.

The previous fine trial reached its 60-iteration limit with exit 1 and no
numerical step accepted. Its 60 accepted search updates reduced the numerical
merit by 0.5213%. They did not establish a numerical root or the original
static equilibrium. Preserve that terminal execution and its rejected pore
domain trials.

When a projected Newton increment has nonnegative energy-gradient work, the
fourth search reverses its sign and tests the actual projected increment
again. It retains the existing Armijo decrease, nonincrease and domain checks.
After eight reversed-direction halvings, it uses the existing positive
diagonal gradient direction. Material equations, bounds, common row scaling,
temporary damage penalty and stopping tolerances remain unchanged. The
temporary term must be removed before original static qualification.

The independent coarse controls establish the following limited results:

- The fresh invariant and five numerical steps pass independent force,
  damage, energy and pore-domain checks. An explicit direction-flip control
  exercises 13 reversed Newton updates, all satisfying the original work
  and energy tests.
- After restoring the original application and removing the temporary term,
  the force, damage, energy and domain gates pass. Stored energy decreases
  through the transition.
- The separate strict reference field comparison fails its existing
  5e-11 bound. The maximum damage difference is 5.387e-10 in a tail whose
  reference damage is 8.432e-9. Displacement and energy agree to roundoff;
  where reference damage exceeds 0.001, the maximum damage difference is
  3.331e-16. Preserve the failed field comparison. These observations do not
  prove a unique equilibrium or justify changing its bound.

The new fine trial starts from exactly the old initial fields. All physical
input sections, solver tolerances and bounds are unchanged. Its direction-flip
control is disabled. The frozen search-prefix record verifies two naturally
reversed Newton updates and their negative actual gradient work and merit
decrease. Neither a numerical step nor an original static equilibrium had
been accepted at that observation. The prefix is not a performance comparison.

The guarded controller first required an actual terminal old execution, zero
accepted numerical steps, release of its MPI ranks, a fresh three-rank
invariant and adequate memory. It now requires all five numerical steps,
independent row, energy and domain audits, and original static qualification
after removing temporary terms. Failure stops the controller for inspection.
No physical flow should inherit an unqualified static state.

Evidence is linked in the reversed-Newton entry of
[the verification matrix](../validation/verification-matrix.md). The object
and equation map remains
[the fourth prototype traceability record](../validation/prototypes/static_energy_merit_r4/TRACEABILITY.md).
The current execution controller is
`.agent-runtime/queue-moving-water-normal8-energy-globalized-r4.py`.
Its plan, source and binary hashes remain bound to the execution records.
Physical opening studies retain beta_s = 1/K_s and physical viscosities;
matched Wilson--Landis runs retain the explicit zero damaged-grain endpoint
and published flow correction within the same finite material.
