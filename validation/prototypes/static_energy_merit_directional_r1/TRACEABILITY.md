# Held-history merit derivative control

This diagnostic consumes the unchanged third static energy-search adapter and
the maintained finite-deformation material. It adds no physical residual or
constitutive law. The controlling equations are the same reference energy,
Piola balance and damage weak balance listed in
`validation/prototypes/static_energy_merit_r3/TRACEABILITY.md`.

`FractureMeritDirectionalProbeProblem` replaces only the diagnostic problem
driver in a separate runtime application. On a serial two-by-two unit patch,
it holds displacement, pressure and the entire previous damage field fixed.
Before any Newton update, it adds0.02 to the interior Q1 damage degree of
freedom and evaluates the existing compiled residual and merit integral at
three centered difference sizes. Every nonlinear row and energy use the same
positive explicit scale, and automatic scaling is disabled.

Check both zero rate and rate1 at numerical timestep0.001. With a fixed old
field and unit-patch interior basis N, the penalty energy is
`c eta offset^2 integral(N^2)/(2 dt)` and its residual is
`c eta offset integral(N^2)/dt`, with `integral(N^2)=1/9`.
Compare differences between the two compiled cohorts to these independent
mass-integral values. No equilibrium update or physical time advance is
accepted; the diagnostic deliberately terminates after exporting its samples.

Passing supplies a held-history derivative consistency check for the numerical
initializer. It establishes neither static equilibrium nor physical opening
resolution. Preserve the zero-rate steady-configuration failure separately.
