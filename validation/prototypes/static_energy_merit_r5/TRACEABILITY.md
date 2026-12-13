# Displacement and damage metrics for static preparation

Use the unchanged finite material and the original force and damage equations
listed in `validation/prototypes/static_energy_merit_r4/TRACEABILITY.md`.
The fine initial Newton direction has positive energy work and negative tangent
curvature before projection. This motivates testing a positive numerical metric
on displacement as well as damage. It changes no physical constitutive law.

For numerical step tau, the merit is the reference integral
`c [Psi_ref + kappa_d (d-d_old)^2/(2 tau)
+ kappa_u |u-u_old|^2/(2 tau)]`.
The existing damage rate row supplies the first metric. Two standard framework
`CoefTimeDerivative` kernels supply the displacement metric in reference volume,
with `Coefficient = kappa_u`; their common row scale is c. The extended
`ADStaticInitializationMerit` evaluates this exact integral. The original fourth
energy line search consumes it unchanged. Initial control coefficients are
kappa_d=1 and kappa_u=G/ell^2=100 in the declared normalized units. They are
numerical coefficients, not physical viscosities or inertia.

Before a fine attempt require independent Q2 displacement and Q1 damage
finite-difference derivative and mass-integral checks, an invariant equilibrium,
nontrivial coarse accepted numerical steps with independent force, damage,
energy and domain audits, and restored original static qualification. Remove
both displacement kernels and every temporary metric before the original
physical force, damage, energy and pore-domain gates. Keep all physical and
nonlinear tolerances unchanged. Compilation alone qualifies no solver or flow.
