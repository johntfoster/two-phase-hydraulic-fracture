# Fine-mesh nonlinear controller recovery

The original fine run accepted states through normalized time 0.0472075.
Its adaptive controller reduced timesteps after successful solves because
its iteration target was 20 with a window of 4. The next attempted step,
with physical increment 156.25, reached residual 1.254977e-11 at the
40-iteration limit and was rejected. Its original failed execution,
accepted-state archive and interruption records remain preserved. A native
zero-advance replay qualified the accepted prefix before the new control.

`KGD-fine-iteration-budget80-r1` repeats that interval with the same finite
material, two-rank F79 library, mesh, source and physical increment. It
allows 80 nonlinear iterations and uses an adaptive target of 80 with a
window of 16. The absolute and relative residual tolerances remain 1e-12
and 1e-13. It converges in 42 updates at residual 9.771476e-13. All six
physical checks pass. The 11 inherited states retain all 47 saved variables
exactly, and exactly one new state is saved at normalized time 0.04736375.
Application execution takes 9202.12 seconds within the 21600-second guard.
This establishes that the earlier iteration cap prevented this step from
converging. It does not establish timestep accuracy or general solver cost.

The qualified result permits native continuation of this fine trajectory.
The next required endpoint is 0.05002. An initial increment of 0.00265625
would reach that endpoint in one step; it is 6.25% larger than the nearby
previously accepted increment of 0.0025. Such a continuation must retain
the original equations and residual tolerances, its declared resource cap,
the inherited-field check and all six physical audits. A larger increment
still requires a separate temporal-accuracy assessment. The matched
Wilson-Landis correction and zero grain-compliance endpoint remain active.
Physical-viscosity opening resolution remains a separate requirement.
