# Pressure-controlled propagation and constrained stability

The Figure 5 pressure path uses the active finite constituent potential and
the circular exterior in `sections/reference_equations.tex`. The pressure is
uniform and prescribed, with matching exterior pressure and zero remote total
stress. This note specifies the stability quantity needed when interpreting
the prepared-crack runs. It adds no mechanical constitutive law.

Let z contain the displacement and damage degrees of freedom. At prescribed
pressure p, eliminate the exterior amplitudes using their stationary rows.
The reduced potential is

\[
\mathcal P(z;p)=\int_{\Omega_0} H(\mathbf F,\alpha,\nabla_X\alpha;p)\,dV_0
+\frac12\mathbf c^T\mathbf L\mathbf D\mathbf c.
\]

The eliminated amplitudes satisfy

\[
\mathbf c=\mathbf L^{-1}
\left(\mathbf b(\mathbf u)-\mathbf b(\mathbf u_\infty(p))\right).
\]

Here H is the active pressure-transform potential after local intrinsic-volume
equilibrium. The exterior matrices and moments are those in
`eq:active-exterior-modal-norm`, `eq:active-exterior-moments` and
`eq:active-exterior-energy`, with the affine subtraction prescribed by
`eq:active-exterior-particular-displacement`. The material coefficients follow
the parent's phase-volume aggregation. This expression assumes the verified
prescribed-pressure exterior state; it does not replace a pressure transport
equation or extend the exterior to an unknown hydraulic field.

At a saved pressure, a perturbation used to test stability holds p and the
entire affine background fixed. Its modal increment is therefore

\[
\delta\mathbf c=\mathbf L^{-1}\mathbf b(\delta\mathbf u).
\]

The difference between modal amplitudes at successive pressure steps also
contains the change in the prescribed affine background. Using that difference
as the fixed-pressure modal perturbation would omit a boundary contribution.

The damage interval at the current increment is [alpha_old, 1]. A feasible
damage direction is nonnegative at a lower-bound node, nonpositive at an
upper-bound node and zero on the prescribed seed. A node with alpha_old = 1
has a singleton interval and permits only zero damage direction. Displacement
directions satisfy the homogeneous symmetry constraints.

Equilibrium requires nonnegative first variation in every feasible direction.
Only directions whose first variation vanishes belong to the critical cone.
For a twice differentiable potential, a necessary local-minimum condition is

\[
\delta^2\mathcal P(z;p)[\delta z,\delta z]\geq0
\quad\text{for every direction in the critical cone}.
\]

A converged negative curvature in that cone disproves local stability. Positive
curvature along one selected direction does not establish stability in all
directions. At a constitutive spectral switch, a classical Hessian must not be
assumed without checking the appropriate directional limit. These are standard
consequences of the constrained Taylor expansion, not a claim that the published
authors used a particular eigenvalue algorithm.

The derivative with respect to prescribed pressure also includes the exterior.
For incompressible water, the material envelope derivative is minus its current
volume V_w. With fixed exterior moduli and zero remote total stress,

\[
-\partial_p\mathcal P=V_w+\mathbf c^T\mathbf D\,
\mathbf b(\partial_p\mathbf u_\infty).
\]

Thus the water-volume slope alone is not a complete fixed-pressure stability
test. Even the total load-conjugate slope includes explicit pressure dependence
from mineral storage and from the quadratic affine exterior contribution.
The existing pressure-source audit retains these separate material and exterior
terms; its signed finite-step remainder is not a stability certificate.

For the numerical Figure 5 study, retain every accepted pressure and profile,
record the full constrained residual, and distinguish diffuse profile adjustment
from a rapid extension event. Refine pressure increments around any observed
event and independently test local stability where practicable. A minimum-time-
step failure, a Newton iteration limit or movement of one selected damage
contour cannot by itself define the published propagation pressure. The source
passage does not specify its numerical instability detector, so the implemented
criterion and the resulting bracket must accompany a quantitative comparison.
