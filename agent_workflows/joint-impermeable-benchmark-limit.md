# Joint material and small-opening benchmark limit

An impermeable elastic KGD reference requires vanishing intact storage and
pressure coupling as well as small opening. The approximate calculations must
retain positive pore volume. This parameter family performs both limits using
the existing finite energy. Each calculation has constant material parameters;
the parameter eta labels different calculations, not physical time.

The authority is the single-fluid specialization in
`sections/coupled_theory.tex`, particularly
`eq:ct-reference-damaged-tangents`, together with the hydraulic ordering in
`sections/wl_hydraulic_scaling.tex`. Use one incompressible fluid, zero gas
mass, zero capillary energy and explicit beta_s=0 for this benchmark.

Let the initial porosity be varphi_0 and the intact fixed-deformation storage
coefficient be S_p. The same reference material gives

\[
B_0=1-K/K_s,\qquad S_p=(B_0-\varphi_0)/K_s.
\]

Choose positive constants c_phi and c_S and set

\[
\varphi_0(\eta)=c_\phi\sqrt{\eta},\qquad S_p(\eta)=c_S\eta.
\]

Keep G and K fixed. With the discriminant positive, the stable small-root
formula for the required material data is

\[
B_0=\varphi_0+\frac{2KS_p}{1-\varphi_0+\sqrt{(1-\varphi_0)^2-4KS_p}},\qquad K_s=\frac K{1-B_0}.
\]

This satisfies S_p=(B_0-varphi_0)(1-B_0)/K exactly, with
0<varphi_0<B_0<1. Consequently the original positive mineral-volume penalty
coefficient is retained at every finite eta. The initial solid fraction is
phi_s0=1-varphi_0. Scale G_cs so that the reference-mixture fracture energy
G_c=phi_s0 G_cs remains eta squared times its comparison value.

Write chi=g_m(1-d)=d squared times (3-2d). For bounded normalized deformation
gradient H, pressure p_hat and reference damage gradient, set
F=I+eta H and p=eta p_hat. The existing mineral equation gives

\[
J\phi_w-\varphi_0=\eta[\chi+B_0(1-\chi)]\operatorname{tr}H+\eta S_p(1-\chi)\widehat p+O(\eta^2).
\]

Thus the normalized water-volume increment tends to chi tr(H), with a leading
error of order square-root eta. The intact matrix contribution vanishes in
this limit. Because J phi_w=varphi_0+O(eta) and varphi_0 is proportional to
square-root eta, pore volume remains positive for sufficiently small eta on
families with a uniform bound on these normalized fields. This argument does
not establish such a bound for a propagating numerical crack or simultaneous
mesh refinement. Saved-state admissibility remains mandatory.

For the reference pressure potential Pi=W'-Jp, remove the constant initial
fluid background by adding varphi_0 p. The centered limit is

\[
\frac{\Pi_\eta+\varphi_0p_\eta}{\eta^2}\longrightarrow g_d\Omega^+(\operatorname{sym}H)+\Omega^-(\operatorname{sym}H)+\widehat G_c\gamma(d,\nabla d)-\chi\widehat p\operatorname{tr}H.
\]

Here gamma=(d squared/ell_s+ell_s times the squared reference damage-gradient
norm)/2. The background is constant during each run and therefore contributes
no fluid mass rate or displacement/damage force. The matrix pressure-storage
term in the centered energy is higher order because S_p tends to zero.

The named Wilson--Landis flow specialization retains the existing scaling
of time, injection, permeability, cutoff and published apparent viscosity.
The matrix storage rate is then higher order than eta to the fourth power.
The zero-porosity part of the skeleton-velocity contribution to the legacy
flux-gradient shear also vanishes. This is an additional material limit;
the existing fixed-material hydraulic checks continue to establish their
original finite-storage small-strain reduction.

`validation/reference_model/wilson_landis/check_joint_impermeable_limit.py`
evaluates the exact finite pressure potential and mineral root at 70 decimal
digits. For c_phi=0.01 and c_S=0.001, it checks 32 prescribed states at each
of seven eta values from 1e-2 to 1e-8. The last measured volume and centered
energy orders are 0.500006 and 0.501935, respectively. All sampled pore
fractions are positive. The evidence is
`validation/evidence/reference-model/KGD-joint-material-small-opening-constitutive-limit-r1.json`.
This is a constitutive calculation; compiled material checks, coupled
propagation and mesh convergence of this joint family remain outstanding.

The current preserved-porosity startup trial uses varphi_0=0.001,
B_0=0.00100625 and actual S_p=9.98993749998e-6 at eta=0.01. It is close to
the illustrative family member but uses its recorded fixed data. Its results
must not be presented as a computational verification of the joint family.
Physical opening studies retain their own mineral compliance, physical
viscosities and separate measured-opening resolution gate.
