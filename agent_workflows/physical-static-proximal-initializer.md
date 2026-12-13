# Numerical proximal initialization of the physical-water crack

The failed fine static sweeps have a selected coupled direction with negative
energy curvature. Adding one uniform fixed-inventory constraint leaves that
direction negative. Test a numerical proximal term before another fine solve.
It supplies an initial guess for the same static equations and changes no
physical damage viscosity, material property or fluid boundary condition.

At numerical step k, hold the previous damage d_prev fixed and use the
reference-volume potential

\[
 \Psi_k^{\rm num}(\mathbf u,d)
 =\Psi(\mathbf u,d)+\frac{1}{2\Delta\tau}
      \int_{\Omega_0}(d-d_{\rm prev})^2\,dV_0.
\]

Here Psi is the existing finite material energy at prescribed zero water
pressure, with physical grain compliance. The displacement equation is
unchanged. The damage test gains the reference Q1 mass term

\[
 R_{d,k}^{\rm num}(z)=R_d(z)
   +\frac{1}{\Delta\tau}\int_{\Omega_0}(d-d_{\rm prev})z\,dV_0.
\]

Delta tau is a numerical step, not elapsed physical time. The existing
`ADFractureWeakBalance` supplies this term through its `rate_coefficient`
parameter and backward Euler. The original static force and damage terms
remain bound to `eq:active-constituent-piola` and
`eq:active-constituent-damage-force`. No new constitutive law is introduced.
The trial has the original damage bounds and fixed seed. It introduces no
physical irreversibility history during static initialization.

First use one numerical step with Delta tau=1 on the qualified 3,552-element
equilibrium, importing that same equilibrium. Require independent Q2
displacement and Q1 damage changes below 5e-10, original free-force and damage
gates, and independently reconstructed energy. Then use five numerical steps
with Delta tau=1 on the 12,384-element mesh, importing the 3,552-element state.
The nontrivial control must pass before attempting the 65,376-element target.

At every numerical step, independently assemble the proximal damage residual
and unchanged displacement residual. Check positive pore volume at volume,
facet and corner samples, seed, rigid pins and damage bounds. Require
Psi_k plus its proximal penalty to be no greater than Psi_prev+1e-12 in the
recorded energy units. Check compiled energy against the independent energy
within the original 1e-10 relative gate. These checks can reject a stationary
Newton result that does not lower energy; they do not assert global minimization.

Finally remove the rate term and restore the original steady executioner,
rows, bounds and tolerances exactly. Solve that complete static system from
the numerical initial guess. Require the original independent force, damage,
energy and domain gates. A numerical relaxation state alone never qualifies
the physical initializer, opening range or flow validation.

Use `prepare_static_proximal_initializer_r1.py` for input preparation and
bounded execution and `audit_static_proximal_initializer_r1.py` for the
independent numerical-step checks. The plan records resource limits and
input bindings before execution. Keep the production KGD and viscosity
workers unchanged. No fine attempt is authorized by a failed control.
