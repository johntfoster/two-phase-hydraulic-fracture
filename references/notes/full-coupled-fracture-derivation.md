# Coupled four-phase fracture derivation

Date: 2026-10-26. Scope: a concrete neutral, isothermal, elastic specialization
of the pinned multicomponent parent, with two explicitly identified corrections
to its capillary and intrinsic-density power accounting. This is a derivation
artifact, not an independent fidelity verdict or scientific acceptance.

The accompanying `sections/coupled_theory.tex` contains the numbered governing
equations. The parent source is `references/parent-theory/main.tex`, its macros
are in `defs.tex`, and the controlling equation contexts are
`material_mass.tex` (material_mass_2, component_spatial_mass),
`virtual_power_derivation.tex` (vp_principle, U_def, W_def, C1_def--C4_def,
el_conversion_component, el_momentum_uniform), `multicomponent_solids.tex`
(MC_solid_distension_decomposition, MC_solid_true_mass_conservation,
MC_collected_entropy_elastic_distension, MC_phase_pressure_definitions,
MC_scalar_distension_stress_restriction, MC_transfer_work_full_recovery,
MC_transfer_work_reference_normalization, MC_reaction_power_local_thermal_equilibrium,
MC_interaction_energy_conservation), `pulled_back_solid_skeleton.tex`
(reference_relative_mass_flux, relative_flux_linear_system), and the
component-potential appendix. The exact source-specialization contract and
preparatory audits identify the source corrections; they are retained unchanged.

## 1. Closed material system and independent state

The skeleton domain moves with A and B. Gas and water may move through its
interior but have zero relative normal flux on its boundary. Admissible fluid
map variations have zero relative normal component there. The common normal
motion may be prescribed or traction-loaded; tangential slip is permitted.
Pressure-only fluid traction does no work on relative tangential slip.
This specifies a closed-material variational ensemble. An open reservoir
requires additional normal material-map/source work; it is not inferred from
the mechanical traction condition.

Use r_i=bar(rho_i), rho_i=phi_i r_i, m_i=J rho_i. Set
Phi=phi_A+phi_B, phi=phi_g+phi_w, zeta=m_B/(m_A+m_B),
q=Grad_X d, z=F^(-T)q. Spatial gradient transport is
D_S z=grad(D_S d)−(grad v_S)^T z. Let c_i denote the parent rate dot(c_i),
never its accumulated material insertion. Define Z_A=−zeta/rho_S and
Z_B=(1−zeta)/rho_S. Then D_S zeta=Z_A c_A+Z_B c_B and
rho_A Z_A+rho_B Z_B=0. These two identities account for all composition
source and dilution terms.

All four fractions, all intrinsic densities and J are strictly positive.
Phase appearance/disappearance is outside this smooth branch. Scalar distension
has F=a_s^(1/3) Fbar_s, Jbar_s r_s=r_s0, a_s=J r_s/r_s0 and
a_s phi_s r_s0=m_s. Each r_s0 is an intrinsic material constant, not the
initial partial density. In particular a_s need not equal J.

## 2. Two fracture energies and total derivatives

Write psi_s=w_s(F,r_s,d,zeta)+h_s(d,z,zeta)/r_s and
psi_f=psi_f(r_f). The current material storage is
f=Σ_s rho_s w_s+Σ_s phi_s h_s+Σ_f rho_f psi_f.
Capillary storage is Q=phi gamma(S_g,S_w), with gamma_f=Q_,phi_f,
Σ_f phi_f gamma_f=Q. Total storage is f+Q.

Model I uses w_s=g_s(d) W_s(F)/r_s0+E_s(r_s)/r_s0,
h_s=G_cs[d²/(2 ell_s)+ell_s |z|²/2], with separate g_s,G_cs,ell_s
but one d. Its one microforce balance sums the A and B forces.
Independent d_A,d_B would instead require two balances and two resistances;
enforcing d_A=d_B then sums those balances and does not impose them separately.

Model II uses common g(d,zeta), G_c(zeta), ell(zeta),
w_s=g W_s/r_s0+E_s/r_s0 and common
h=G_c[d²/(2 ell)+ell |z|²/2]. Total fracture storage is Phi h, once.
No brittle crack energy is assigned to a mobile fluid. Smooth interpolation
and positivity of its parameters are constitutive choices, not consequences
of the parent's additive within-phase construction.

Let K_zeta=Σ_s rho_s w_s,zeta+Σ_s phi_s h_s,zeta,
Y=Σ_s rho_s w_s,d+Σ_s phi_s h_s,d,
xi=Σ_s phi_s h_s,z. All are derivatives before substituting zeta's mass ratio.
For Model I K_zeta=0. In Model II
h_,zeta=G_c' Gamma+G_c ell'[-d²/(2ell²)+|z|²/2],
K_zeta=g_,zeta Σ_s rho_s W_s/r_s0+Phi h_,zeta.
The composition Hessian, mechanical tangent, damage-reaction tangent and
microstress-reaction tangent are derivatives of these same expressions.
There is no independent toughness update after conversion.

Define p_s*=r_s² w_s,r|zeta−h_s, p_f=r_f² psi_f,r.
The total fixed-fraction mass potentials are
mu_s=w_s+r_s w_s,r|zeta+K_zeta Z_s and
mu_f=psi_f+p_f/r_f. The isolated h_s/r_s cancels from fixed-fraction
mass differentiation but contributes −h_s to p_s* and h_s,zeta to K_zeta.
This cancellation does not imply zero reaction-fracture coupling.

## 3. Hamilton--d'Alembert coefficient collection

Retain the parent's T, current transported mass weights M_i=rho_i0+C_i,
the positive supply +(psi_i+L_i) delta C_i/J_i, C1 (sumphi=1),
C2 (J_i=M_i/(phi_i r_i)), and C4 (sum c_i=0). C3 is redundant for
single-component phases. Add damage work
∫(b_d−R) delta d dv+∫t_d delta d da.
The common skeleton map is the only independent solid motion.

For the off-constraint action insert zeta=phi_B r_B/(phi_A r_A+phi_B r_B)
in the specific energies; hold the weights M_i fixed in independent r_i and
phi_i variations. Then H_ri=Σ_j rho_j psi_j,ri and
H_phii=Σ_j rho_j psi_j,phii. The scalar coefficients give
pi_i=r_i H_ri and lambda=H_phii−pi_i/phi_i+gamma_i,
where gamma_s=0. Explicitly,
pi_s=phi_s p_s*+rho_s K_zeta Z_s,
H_phis=r_s K_zeta Z_s, pi_f=phi_f p_f.
Thus p_s*=p_E, p_f=p_E+gamma_f, lambda=−p_E.
Only the generalized pressure multiplier pi_s/phi_s, not p_s*, includes the
composition-chain term. Calling both quantities the same pressure loses power.

The constituent-insertion coefficient is
|v_i|²/2+L_i−D_i tau−pi_i/rho_i=0.
Since mu_i=psi_i+pi_i/rho_i, choosing psi_A+L_A=mu_A gives
D_S tau=|v_S|²/2 and L_i=mu_i−psi_i+Delta_i,
Delta_i=D_i tau−|v_i|²/2. Both solid offsets vanish, while
Delta_f=u_f·(grad tau−v_S)−|u_f|²/2. The legacy tau law with
−psi_A−p/r_A is incompatible with this selected parent normalization.

The common-motion material stress is
sigma'=Σ_s rho_s w_s,F F^T−z tensor xi.
The second term follows from gradient convection; the same term arises from
holding q fixed in the material-map variation. It must be included once.
For each scalar-distension constituent psi_s=Psi_s(a_s^(1/3) Fbar_s,r_s,...),
one has psi_s,Fbar:Fbar/3=a_s psi_s,a identically, including the metric term.
The independent scalar trace restriction is therefore satisfied. No claim of
the stronger arbitrary-tensor distension restriction is made.

The moving-domain capillary correction is exactly
delta ∫_V Q dv=∫_V Σ_f gamma_f(delta_f phi_f−w_f·grad phi_f)dv
+∫_boundary Q w_S·n da.
It changes the skeleton natural traction by +Q n, not the local phase pressure
forces. With Phi=phi_A+phi_B,
T_S=sigma'−Phi p_E I+Q I, T_f=−phi_f p_f I,
T=Σ_i T_i=sigma'−p_E I.
The reversible phase forces are r_S=p_E grad Phi−grad Q,
r_f=p_f grad phi_f. They satisfy Σ r_i=0 but generally
Σ r_i·v_i=Σ_f p_f u_f·grad phi_f, which is not zero.

The coordinate equations are
rho_S a_S=div sigma'−Phi grad p_E+rho_S g+b_S+c_S(grad tau−v_S),
rho_f a_f=−phi_f grad p_f+rho_f g+b_f+c_f(grad tau−v_f).
Equivalently rho_i a_i=div T_i+r_i+rho_i g+b_i+c_i(grad tau−v_i).
Here i=S,g,w in mechanical sums, but c and chemical sums retain A and B.
Damage variation gives Y−div xi+R−b_d=0, xi·n=t_d.

## 4. Complete isothermal rate collection

For phase storage define C_i(rho_i a_i)=D_S(rho_i a_i)
+rho_i a_i div v_S+div(rho_i a_i u_i)=rho_i D_i a_i+a_i c_i;
for skeleton-carried current-volume storage C_S(Q)=D_S Q+Q div v_S.
Let d_dot=D_S d. Before pressure/fraction restrictions, direct differentiation
of total material storage gives

Σ C_i(rho_i psi_i)+C_S(Q)
=sigma':grad v_S+Σ_s(phi_s p_s*/r_s)D_S r_s
+Σ_f(phi_f p_f/r_f)D_f r_f+K_zeta D_S zeta
+Y d_dot+xi·grad d_dot+Σ psi_i c_i
+Σ_f gamma_f D_S phi_f+Q div v_S.                     (N1)

The xi part of sigma' is the −z tensor xi convective-gradient term; xi·grad
d_dot is its remaining independent rate. The two terms are not alternatives.
The exact identity
K_zeta D_S zeta=Σ_s K_zeta Z_s(phi_s D_S r_s+r_s D_S phi_s)
rewrites N1 using the primitive H derivatives. Consequently the fully
collected entropy production before constitutive closure is

theta0 Sprod=(sigma'_actual−sigma'_energy):grad v_S
+Σ_i(pi_i/r_i−H_ri)D_i r_i
+Σ_i(pi_i/phi_i+lambda−H_phii−gamma_i)D_S phi_i
+(xi_actual−xi_energy)·grad d_dot+(a_d−Y)d_dot
−Σ_i(psi_i+L_i)c_i+Σ_i H_i.                           (N2)

For solids D_i=D_S. Fluids have no cross-phase material energy in this branch,
so H_phif=0, and their density rate is D_f rather than D_S. The independent
distension/true-deformation coefficients behind the common-motion stress
vanish by the scalar identity above; true density and distension kinematics
are not discarded. All common fraction rates sum to zero, so their common
coefficient is the multiplier lambda. Damage has a constraint on its rate;
its coefficient need not vanish. Set a_d=Y+R, where a_d−div xi=b_d.

N2 follows from the following explicit extensive thermal first law, not an
assumed Helmholtz/internal-energy identification. Let e_i=psi_i+theta0 s_i,
Q_u=Q+theta0 Q_s, and retain ΣH_i=−Σ b_i·v_i. Then

Σ C_i(rho_i e_i)+C_S(Q_u)
=sigma':grad v_S+Σ_i(pi_i/r_i)D_i r_i
+Σ_i(pi_i/phi_i+lambda)D_S phi_i
+a_d d_dot+xi·grad d_dot−Σ_i L_i c_i+Σ_i H_i
+Q div v_S−div Q_heat+R_heat.                         (N3)

The parent corrections are visible: C_S(Q_u), the matching Q div v_S,
and phase-following fluid density work. Subtracting N1 from N3, using
e−psi=theta0 s and Q_u−Q=theta0 Q_s, gives N2 exactly. Cross-phase density
and fraction terms in pi are essential to this equality. A thermal extension
psi_i(theta)=psi_i(theta0)−c_vi[theta log(theta/theta0)−theta+theta0]
with c_vi>0, and temperature-independent fracture/capillary parameters, is one
consistent caloric completion. An isothermal bath removes generated heat;
isothermal does not mean insulated.

Use mass balance, p_s*=p_E, p_f=p_E+gamma_f, and sumphi=1 in N1:

Σ C_i(rho_i psi_i)+C_S(Q)
=Σ_{i=S,g,w} T_i:grad v_i−Σ_i r_i·v_i+Σ_{A,B,g,w} mu_i c_i
+Y d_dot+xi·grad d_dot.                               (N4)

Multiplying coordinate momentum by v_i and using mass balance gives the
kinetic rate

Σ C_i(rho_i |v_i|²/2)
=div Σ_i(T_i^T v_i)−Σ_i T_i:grad v_i+Σ_i r_i·v_i
+Σ_i b_i·v_i+Σ_i rho_i g·v_i
+Σ_i c_i(v_i·grad tau−|v_i|²/2).                       (N5)

The last term is Σ c_i Delta_i because Σ c_i=0. Damage microforce balance
gives Y d_dot+xi·grad d_dot=div(xi d_dot)+b_d d_dot−R d_dot.
Adding N4 and N5 yields

C_total(Helmholtz+kinetic)
=div[Σ_i T_i^T v_i+xi d_dot]+Σ rho_i g·v_i+b_d d_dot−D,
D=−Σ_i b_i·v_i−Σ_i c_i(mu_i+Delta_i)+R d_dot.          (N6)

Adding N5 to N3 instead gives the extensive total internal-plus-kinetic
first law with the same mechanical/microforce flux, minus Q_heat, and no
spurious conversion or drag source. Subtracting N6 from that first law gives
entropy production D/theta0. This proves compatibility of the variational,
constitutive and caloric power statements for the stated branch.

## 5. Dissipation and a usable constitutive family

Take b_f=−R_f u_f, b_S=−Σ_f b_f, with symmetric positive-definite R_f.
Set c_i=Σ_m nu_im r_m, Σ_i nu_im=0, and
r_m=−k_m Σ_i nu_im(mu_i+Delta_i), k_m>=0.
Then D_drag=Σ u_f·R_f u_f and D_rxn=Σ k_m[Σ nu_im(mu_i+Delta_i)]².
This is a sufficient uncoupled closure. The phases' kinetic offsets remain
inside reaction forces, even when the skeleton is instantaneously at rest.
R in eta_d d_dot+N_[0,infinity)(d_dot) gives R d_dot=eta_d d_dot².
The state upper bound d<=1 adds its normal cone; an active upper-bound
reaction has zero power along admissible evolution. No healing is allowed.

For a concrete C=0 witness let
W_s=mu_s0(tr b_iso−3)/2+K_s(log J)²/2,
E_s=Kg_s[log x_s+1/x_s−1], x_s=r_s/r_s0,
b_iso=J^(−2/3)FF^T. Use positive mu_s0,K_s,Kg_s and g_s>=kappa_s>0.
Then p_s*=Kg_s(x_s−1)−h_s and
sigma'=Σ_s phi_s x_s g_s[mu_s0 dev b_iso+K_s log J I]−z tensor xi.
This family has finite intrinsic compressibility, an objective nonnegative
elastic driving energy, and the exact scalar-distension identity. It degrades
compression as well as tension; a tensile split is a different constitutive
choice requiring a separate derivative audit. It is not a calibrated gas,
water or rock model and no global ellipticity assertion follows.
For simple compressible fluid witnesses use
psi_f=Kg_f[log(r_f/r_f0)+r_f0/r_f−1]/r_f0,
p_f=Kg_f(r_f/r_f0−1). Alternatively an ideal gas uses
psi_g=c_g² log(r_g/r_g0), p_g=c_g² r_g. Both are explicit EOS.
The active domain requires positive recovered densities. A bounded positive
capillary example is gamma=k_gamma S_g S_w, giving
gamma_g=k_gamma S_w² and gamma_w=k_gamma S_g².

The actual nondimensional validation uses g=kappa+(1−kappa)(1−d)².
Model I has kappa=(.015,.025), Gc=(.7,1.1), ell=(.18,.27).
Model II has kappa=.02+.01 zeta, Gc=.7+.55 zeta−.15 zeta²,
ell=.18+.09 zeta. Its capillary density is
Q=.3 phi+.8 phi_g phi_w/phi, so gamma_f includes the constant .3.
These are constitutive choices, not a thermodynamic theorem. The complete
parameter values and derivatives are in `validation/fracture_constitutive.py`.

## 6. Reduced energy and exact finite-element derivative map

Define E0(F,m,phi,d,q)=Σ_i m_i psi_i+JQ with r_i=m_i/(Jphi_i),
z=F^(-T)q, zeta=m_B/(m_A+m_B). This is the on-mass-constraint energy,
not the off-constraint Hamilton density used to identify pi. Direct derivatives
at the displayed fixed arguments give

E0,phi_s=−J p_s*, E0,phi_f=J(−p_f+gamma_f),
E0,m_i=mu_i, E0,d=JY, E0,q=J F^(-1)xi=Xi0,
E0,F=J[sigma'−(Σ_s phi_s p_s*+Σ_f phi_f p_f−Q)I]F^(-T). (N7)

At constrained fraction stationarity every E0,phi_i=−Jp_E and the bracket
is T=sigma'−p_EI. The envelope derivative along equilibrated fractions has
no extra term because Σ dphi_i=0. Before stationarity, replacing the bracket
by T is incorrect. This map supplies stress, microstress, density potentials,
algebraic fraction residuals and all consistent mixed tangents from one energy.
At fixed reference gradient the pressure-eliminated response is generally
tensor-valued: for C=0, x_s=(p_E+Kg_s+h_s)/Kg_s,
rho_s p_E v_s,F F^T=phi_s p_E[z tensor h_s,z/(p_E+Kg_s+h_s)].
A scalar Biot coefficient cannot replace this tensor. The primitive-state
formulation N7 avoids this pressure-path reparameterization entirely.

Reference mass weak forms, mechanical weak forms, and damage variational
inequalities are written in the accompanying manuscript section. They retain
the complete gradient of variable phase fractions, toughness, length and
metric inside Div Xi0. For closed boundaries W_f·N=0 and Xi0·N=0, with
no external loading, gravity or damage supply, N6 integrates to
d/dt ∫(E0+JΣ rho_i |v_i|²/2)dV=−∫JD dV.

## 7. Full dynamics, reductions and limitations

The full fluid momentum gives
(R_f+c_f I)u_f=−phi_f grad p_f+rho_f(g−a_f)+c_f(grad tau−v_S).
Its conversion-shifted resistance requires separate nonsingularity; drag
positivity alone does not guarantee it when c_f<0. This is an implicit
dynamic relation because a_f contains the time derivative and advection of
v_f. A Darcy approximation drops a_f and must be labeled as such.

Dropping all phase accelerations while retaining every conversion kinetic
term does not inherit N6 with kinetic energy deleted. Multiplying the
resulting quasistatic momentum equations gives instead
free-energy rate=external power−D−Σ_i c_i |v_i|²/2.
Thus a proof for the dynamic equations cannot be presented as an exact proof
for that selectively truncated model. The nonreacting quasistatic limit
c_i=0 has the usual exact free-energy decay. A fully consistent slow-motion
asymptotic reduction can discard all terms of the same velocity order, but
needs its own scaling and is not asserted here.

Other exact limits are: d=0,q=0 returns the compatible compressible elastic
parent specialization with the two stated power corrections; equal
constituent parameters make Model I and composition-independent Model II
coincide; constant composition removes K_zeta D_S zeta; no capillarity removes
Q,gamma_f but not intrinsic compressibility; the limit Kg_s→infinity at
bounded pressure and crack energy gives r_s→r_s0 and a_s→J, only then.
The finite-Kg derivation never assumes that limit. A scalar-pressure Biot
representation is recovered only when the omitted gradient chains actually
vanish or are accounted for separately.

Open-flow extension must retain outward flux
Σ_i rho_i(e_i+|v_i|²/2)u_i·n and mechanical power
T_S n·v_S+Σ_f T_f n·v_f plus microtraction power.
Specifying reservoir free energy and allowed normal map variations remains
an additional boundary model. No arbitrary open boundary is cleared by the
closed-material derivation. Phase disappearance, anisotropic distension,
thermal gradients, electrical fields, plasticity and tensile-only splitting
likewise require additional constitutive and variational work.
