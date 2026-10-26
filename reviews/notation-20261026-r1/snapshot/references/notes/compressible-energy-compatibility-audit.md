# Constructive compressible-energy compatibility audit

Date: 2026-10-26. Scope: a bounded constructive audit of PS-04 and the
phase-volume/current-metric fracture extension. This is not a manuscript review,
a source-fidelity clearance, or an acceptance vote. Only this report was written.
The preparatory `parent-source-audit.md` was available and read. No candidate
manuscript or other constructive auditor's report was used.

The applicable route is manuscript derivation auditing, including the
`independent-peer-review-cycle/references/source-specialization-audit.md`
constructive-repair and reference-energy rules. The retained parent is the exact
snapshot in `references/parent-theory`, revision
`b0610a4f520de54bd164d345e6654a8b206ba376`. No source modification or alternate
parent theory is proposed.

## 1. Source contract and derivative convention

All paths in this section are relative to `references/parent-theory`.
`main.tex` and `defs.tex` were read, and the actual main-source includes identify
`sections/multicomponent_solids.tex` (MC below) as the constitutive authority.
The following exact contexts control this audit:

- MC:229–391, `MC_solid_distension_decomposition`,
  `MC_solid_true_mass_conservation`, `MC_solid_distension_mass_relation`, and
  `MC_solid_distension_evolution`: common F, separate true deformation and
  intrinsic density, reaction-dependent distension.
- MC:395–495, `MC_state_sets`, `MC_solid_density_rate`, and
  `MC_solid_general_free_energy`: specific Helmholtz energy and its held-fixed
  state convention.
- MC:1723–1815, `MC_collected_entropy_elastic_distension`: coefficients of
  elastic deformation, distension, and volume-fraction rates.
- MC:2305–2400, `MC_phase_pressure_definitions`,
  `MC_solid_stress_definition`, `MC_distension_force_definition`: reversible
  constitutive restrictions before scalar specialization.
- MC:2440–2459, `MC_volume_fraction_restrictions`: in the neutral specialization
  the solid thermodynamic pressures equal equivalent pore pressure.
- MC:4583–4920, `MC_phase_pressure_specific_volume`,
  `MC_phase_legendre_transform`, `MC_phase_specific_volume_deformation_chain_rule`,
  `MC_phase_pk_stresses`, `MC_phase_biot_coefficient`: distinction between
  fixed-density derivatives and fixed-pressure response.
- MC:5856–5943, `MC_scalar_distension_solid_stress`,
  `MC_scalar_distension_stress_restriction`,
  `MC_scalar_double_prime_distension_trace`: the actual scalar compatibility
  condition, not the stronger unrestricted tensor-distension condition.
- MC:5985–6052, `MC_component_transformed_volumetric_energy` and its trace
  formulas: the parent supplies a logarithmic volumetric example, but those
  displays alone do not specify an intrinsic-density EOS or its normalization.
- `sections/correspondence_to_other_theories.tex`:828–857 explicitly adds
  reciprocity/storage assumptions before the familiar Biot storage tangent.

All 18 files listed by `provenance/parent-theory.json` were rehashed after
writing this report: 18 matched and zero mismatched. The four principal
inspected file digests are:

```
main.tex c3851aeb803b6171213975cdf5370c7a06fe74d53f91fa1b04bfeb14becbc2fc
defs.tex eb99bfa85b9d27aa952c0c9b5a380a0dc8d4f99c44ba4e83a3cc2b42ae707130
sections/multicomponent_solids.tex c98ca183efbbac67ea25ccc273e9847f4eb78528ec32ebe8f60a2d761d79fb6f
sections/correspondence_to_other_theories.tex 16e98406f572c9c968a60d769cb059e7a3c9103932ce090974aa92d748be90c4
```

We specialize to three spatial dimensions, isothermal neutral elasticity,
identity plastic and stress-free factors, and scalar distension. Each solid
s=A,B has its own a_s and intrinsic density r_s=bar-rho_s; its intrinsic
reference density r_s0 is a strictly positive material constant. Initial
*partial* density may be zero without making r_s0 zero. Active-phase formulas
below are used where phi_s>0. The shared deformation satisfies

\[
 F=a_s^{1/3}\bar F_s,\quad J=a_s\bar J_s,\quad
 \bar J_s r_s=r_{s0},\quad
 m_s=J\phi_s r_s=a_s\phi_s r_{s0}. \tag{C1}
\]

Here m_s is current mass per reference mixture volume, including accumulated
reaction. No fixed-initial-mass replacement is made. Constitutive derivatives
first use the parent's extended state arguments (bar F_s,a_s,r_s); afterward
we evaluate on C1. Replacing r_s by r_s0 a_s/J *before* taking those partials
would be a constrained derivative and would change the identified pressure and
single-prime stress. In a pressure-controlled representation, intrinsic density
is instead eliminated by its EOS, as declared below. These operations must not
be interchanged.

## 2. General solution of the scalar compatibility condition

For brevity suppress s. The parent restrictions reduce to

\[
 p=r^2\psi_{,r},\qquad
 \sigma'=\rho\psi_{,\bar F}\bar F^T,\qquad
 \tfrac13\operatorname{tr}\sigma'=\rho a\psi_{,a},
 \qquad \rho=\phi r. \tag{C2}
\]

Thus the required energy identity is

\[
 \tfrac13\psi_{,\bar F}:\bar F=a\psi_{,a}. \tag{C3}
\]

Let H=a^(1/3) bar F and select any smooth objective isotropic specific energy
Psi(H,r). Chain differentiation at fixed r gives

\[
 \psi_{,\bar F}=a^{1/3}\Psi_{,H},\qquad
 a\psi_{,a}=\tfrac13\Psi_{,H}:H. \tag{C4}
\]

Every such energy satisfies C3 identically. Conversely, C3 says the energy is
invariant along bar F -> exp(t)bar F, a -> exp(-3t)a, which holds H fixed;
locally this produces precisely this dependence (plus other held-fixed
internal variables). This resolves the scalar restriction constructively.
It does not assert the unrestricted tensor-distension identity for arbitrary
anisotropic A. Scalar distension admits arbitrary shear in H while requiring
only the spherical distension work to match the stress trace.

## 3. Explicit compressible elastic witness

Define x=r/r0, e=ln J, and b_iso=J^(-2/3)HH^T. Choose material constants
mu>0, K>0, Kg>0 and a coupling C (all have pressure units). One specific
Helmholtz energy is

\[
 \psi(H,r)=\frac{1}{r_0}\left[
 \frac{\mu}{2}(\operatorname{tr}b_{iso}-3)
 +\frac K2 e^2+C e\ln x
 +K_g(\ln x+x^{-1}-1)\right]. \tag{C5}
\]

This is an illustrative application closure, not a quoted parent formula or
identified material law. The 1/r0 factor converts a pressure-valued function
to energy per current phase mass. Its contribution to the parent's stored
energy is m_s psi_s per reference mixture volume; K is therefore a parameter
of this specific-energy normalization, not automatically a measured mixture
bulk modulus. No r0 factor cancels the current m_s prefactor during reaction.
The constitutive law is objective and isotropic because it depends on
invariants of HH^T and J. Direct differentiation gives

\[
 p=K_g(x-1)+Cx e,\qquad
 \sigma'=\phi x\left[
 \mu\operatorname{dev}b_{iso}+(Ke+C\ln x)I\right],\quad
 \rho a\psi_{,a}=\phi x(Ke+C\ln x). \tag{C6}
\]

The trace condition is exact. Both solids can use C5 with different constants,
densities, masses, and distensions while sharing F. In particular

\[
 a_A=Jr_A/r_{A0},\qquad a_B=Jr_B/r_{B0}; \tag{C7}
\]

neither relation sets a_s=J or bar J_s=1. Different phase EOS at the same
pressure generally give different intrinsic compressions.

The especially simple C=0 closure has independent compressible grain storage,
positive shear stiffness, and a skeleton logarithmic volumetric energy.
It satisfies PS-04 without requiring a nonzero constitutive density–strain
coupling. C!=0 exhibits a nontrivial pressure-path/Biot response.

### Admissible domain and limits of the witness

At a specified J the EOS is locally invertible if

\[
 Q=K_g+C\ln J>0,\qquad p+K_g>0,
 \qquad x=\frac{p+K_g}{Q}>0. \tag{C8}
\]

Then p_r=Q/r0>0 and the isothermal intrinsic bulk modulus at fixed H is
r p_r=x Q=p+Kg>0. This is a constitutive fixed-H modulus, not an arbitrary
coupled loading-path modulus.

A stronger local volumetric stability check uses y=v/v0=1/x and variables
(e,y). Apart from the isochoric shear part, r0 psi equals

\[
 U(e,y)=\tfrac12Ke^2-Ce\ln y+K_g(-\ln y+y-1).
\]

Its Hessian has entries K, -C/y, and (Kg+Ce)/y^2. It is positive definite
where K>0 and K(Kg+Ce)>C^2. At J=x=1 this is the nonempty condition K Kg>C^2.
The shear modulus is positive there. For example the dimensionless ratios
K=2, Kg=10, C=1, mu=1 meet these inequalities near the reference state.
No global rank-one-convexity, large-compression stability, full mixture
hyperbolicity, or phase-appearance theorem follows from this local check.
The logarithmic skeletal volumetric energy requires a declared operating
domain; its extension to arbitrary compression is not certified.

Pure compressible fluids can independently use the C=0 density part,
psi_f=K_f/r_f0 [ln x_f+x_f^(-1)-1], producing
p_f=K_f(x_f-1), p_f,r=K_f/r_f0>0, x_f>0. This is an illustrative barotropic
fluid EOS, not a claim that either real gas or water data follow it. A gas
can instead use psi_g=R_g theta ln(r_g/r_ref), producing p_g=R_g theta r_g>0
at fixed positive temperature. Actual EOS, offsets, and reaction chemical
data remain to be selected; thermodynamic positivity alone does not identify
them.

## 4. Fixed-pressure path and Biot derivative without fracture gradients

For the neutral phase fraction restriction p=p_E, C8 gives

\[
 v=\frac{1}{r_0}\frac{K_g+C\ln J}{p_E+K_g},\qquad
 \left.v_{,J}\right|_{p_E}=\frac{v_0 C}{J(p_E+K_g)},\qquad
 1-\bar B=\frac{a}{v_0}v_{,J}=\frac{C}{K_g+C\ln J}. \tag{C9}
\]

This is the actual derivative-defined coefficient for C5 with temperature,
material parameters, damage (if absent or frozen), and isochoric shape fixed.
It is not imposed independently. C=0 gives bar B=1 despite finite intrinsic
compressibility: at fixed pressure this particular density law has no common-J
response. For C>0 and Q>C, 0<bar B<1. The parent equations do not themselves
impose that interval for every constitutive state.

The Legendre potential is tilde psi=psi+p_E v, with density eliminated by the
EOS. Its fixed-pressure derivative obeys the parent cancellation identity.
Writing sigma'' for the associated fixed-pressure derivative of psi alone
recovers sigma'=sigma''+phi p_E(1-bar B)I for C5. On the physical states C1,
a=Jx changes along this equilibrated path. An actual process additionally
holding a fixed would impose x=a/J and is a different, generally incompatible
set of path controls. It must not be used to calculate C9. Parent fixed-factor
constitutive partials are defined on the extended state before restriction,
not by adding a physically fixed-a constraint to this equilibrated curve.

The full storage tangent of a four-phase reacting mixture does not follow from
C9 alone. It still depends on mass evolution, saturation constraints and the
other phase laws; the parent's additional classical-storage assumptions remain
additional assumptions.

## 5. Degradation and phase-volume current-metric fracture

Let d be common skeleton-attached damage and q=Grad_X d. With z=H^(-T)q,
choose a fixed intrinsic phase-volume toughness Gc and length ell>0, and set

\[
 T(d,z)=G_c\Gamma(d,z),\quad
 \Gamma=\frac{d^2}{2\ell}+\frac{\ell}{2}|z|^2,\qquad
 \psi^d=\frac{g(d)W(H,r)+E(r)}{r_0}+\frac{T(d,z)}r. \tag{C10}
\]

Here W is the first three terms inside the brackets of C5, including Ce ln x;
E=Kg(ln x+x^(-1)-1). This is an explicit illustrative split; no tensile-only
split is implied. Since Gamma has inverse-length units and Gc has
energy/area units, T has pressure units. The fracture storage is exactly
rho T/r=phi T per current mixture volume, or J phi T per reference volume.
There is no duplicated Gc contribution assigned to mobile fluids.

At fixed d,q,r, psi^d remains a function of H=a^(1/3)bar F and r. Thus C3
survives, *including* the current-metric derivative. The derivatives are

\[
 p^d=K_g(x-1)+gCx\ln J-T, \tag{C11}
\]
\[
 \sigma'^d=\phi x g\left[
 \mu\operatorname{dev}b_{iso}+(K\ln J+C\ln x)I\right]
 -\phi z\otimes T_{,z}. \tag{C12}
\]

Indeed delta z=-H^(-T)(delta H)^T z, so the metric contribution to the Cauchy
stress is -phi z tensor T_z, with mean -phi z dot T_z/3. The corresponding
a derivative contains exactly the same mean. Treating z as independent while
differentiating a and F, but then treating q as fixed in the stress formula,
would lose this chain term. One may instead use independent spatial z and
its objective rate, but must then add the same stress through
D_S z/Dt=grad_x(D_S d/Dt)-(grad_x v_S)^T z. The two descriptions cannot
be mixed or their metric stresses counted twice.

For fixed T, (T/r)+r partial_r(T/r)=0 and
r^2 partial_r(T/r)=-T. Thus the fixed-phase-volume insertion contribution of
the fracture term vanishes, while its pressure contribution does not. This
local statement does not set the constrained reaction force to zero: density,
phase allocation, current metric, toughness and common-composition responses
can all contribute along actual reaction variations.

For the chosen normalization the material single-prime fracture stress is the
anisotropic term in C12; an explicit phi T I also appears if one rewrites a
phase pressure stress using the *base* pressure p0=p^d+T. Keeping p^d as the
total thermodynamic pressure and adding that phi T I a second time would
count fracture pressure twice. The full parent constrained mixture stress is
not obtained by unconstrained differentiation of J phi T at a casually chosen
fixed phi; constraints and pressure work must be retained.

The one common damage variation supplies

\[
 \partial_d\mathcal E_{0S}=\sum_s
 \left[\frac{m_s}{r_{s0}}g'_s W_s+J\phi_s T_{s,d}\right],\qquad
 \Xi_0=\sum_s J\phi_s F^{-1}T_{s,z}. \tag{C13}
\]

The corresponding energetic bulk force is partial_d E0-Div Xi0. Boundary
microtraction is Xi0 dot N. Divergence includes gradients of phi_s, J,
toughness, length and metric; this cannot generally be frozen to a constant
Laplacian. Irreversibility and a nonnegative damage resistance still require
an explicit evolution law and its contribution to the *total* energy budget.

Multiplying both skeletal terms and their distension derivatives by the same
g(d) preserves C3. Degrading only the stress formula while retaining the
undegraded energy's pressure and distension derivatives does not. C11 retains
the associated g C density chain. Multiplying the entire energy, including E,
by g also preserves C3 but changes the EOS to p=g p_base-T; its intrinsic
pressure tangent tends to zero as g tends to zero. That is a different model.
For the elastic-plus-E portion of C10 with g>0, the local volumetric
Hessian criterion becomes K(Kg+g C e)>g C^2. Adding the fracture term at
fixed spatial z adds y T, which is linear in y and leaves that Hessian
unchanged. At fixed reference q it instead adds y T(e), giving entries
g K+y T_ee, -g C/y+T_e, and Q/y^2. The full determinant and first diagonal
entry must then be checked; the base criterion alone is insufficient.
For the quadratic current metric and fixed isochoric shape,
T_e=-(z dot T_z)/3 and T_ee=4 T_grad/9, where
T_grad=Gc ell |z|^2/2. At g=0 the base elastic stiffness vanishes while
the grain EOS remains compressible; the gradient term still has its
metric-dependent mechanical response. Residual stiffness can be stipulated, but is not derived.
For C!=0, W alone need not be nonnegative everywhere. Thermodynamic
admissibility of a constrained evolution does not prove this split is an
appropriate tensile-fracture driving energy. C=0 gives a simple nonnegative
W; a different tensile or completed-square split needs its own derivatives.

## 6. A scalar Biot coefficient does not capture every gradient chain

This distinction is essential for the proposed current-metric model. Define

\[
 Q=K_g+gC\ln J,\quad P=p_E+K_g+T(d,F^{-T}q),\quad
 x=P/Q,\quad v=v_0Q/P. \tag{C14}
\]

The EOS remains locally compressible when Q>0 and P>0. At fixed *spatial* z,
d and material parameters, C9 becomes 1-bar B=gC/Q. At fixed reference q
and fixed isochoric shape, however,

\[
 T_{,J}=-\frac{z\cdot T_{,z}}{3J},\qquad
 \frac{a}{v_0}v_{,J}
 =\frac{gC}{Q}-\frac{J T_{,J}}P
 =\frac{gC}{Q}+\frac{z\cdot T_{,z}}{3P}. \tag{C15}
\]

Moreover a general deformation variation changes T through shear as well as
through J. Directly differentiating the Legendre potential at fixed p_E,d,q
produces the tensor stress correction

\[
 \sigma'^d-\sigma''^d
 =\rho p_E\,v_{,F}F^T
 =\phi p_E\left[
 \frac{gC}{Q}I+\frac{z\otimes T_{,z}}P\right]. \tag{C16}
\]

For the isotropic quadratic crack metric T_z=Gc ell z, the extra tensor is
symmetric but generally anisotropic. C15 equals one third of the trace of the
bracket in C16; it is not a replacement for that tensor. The parent's scalar
Biot split concerns a volume-dependent response with its stated held-fixed
arguments. Extending the state by a convected damage gradient introduces the
additional chain C16. It would be incorrect to retain the parent's scalar
formula verbatim with q fixed while silently discarding this new deviatoric
pressure-path correction. Either use C16, or explicitly define fixed-spatial-z
Legendre derivatives and account for their convective metric power separately.
The gradient-free limit recovers C9 and the parent scalar structure.

If Gc or ell depends on intrinsic density, the fracture pressure becomes
r T_r-T rather than -T, and the EOS tangent changes again. If a common law
uses evolving A/B composition zeta=m_B/(m_A+m_B), g_zeta and T_zeta contribute to
insertion/reaction work and mixed tangents. Under a common-F variation at
fixed m_A,m_B, zeta is fixed. Independent density/fraction variations need not
hold zeta fixed. The phase-local witness in this report proves scalar
compatibility at fixed zeta, not the full cross-phase Coleman--Noll calculation.

## 7. Reproducible local checks

Executed with python3 and SymPy on 2026-10-26. The following seven checks
passed; the last checks three diagonal stress entries. The diagonal tensor
check is an algebraic illustration; the general tensor identity C16 follows
from delta z above. No PDE run, energy-budget simulation, or acceptance
claim is attached to these checks.

```python
import sympy as s
x,J,K,C,Kg,g,p,T,v0=s.symbols('x J K C Kg g p T v0', positive=True)
r,r0=s.symbols('r r0',positive=True)
eta,y=s.symbols('eta y',positive=True)
U=g*(K*s.log(J)**2/2+C*s.log(J)*s.log(x))+Kg*(s.log(x)+1/x-1)
checks={}
checks['pressure']=s.simplify(x*x*s.diff(U,x)-(Kg*(x-1)+g*C*x*s.log(J)))
Q=Kg+g*C*s.log(J); P=p+Kg+T
v=v0*Q/P; a=J*P/Q
checks['fixed spatial gradient B']=s.simplify(a/v0*s.diff(v,J)-g*C/Q)
Y=K*eta**2/2-C*eta*s.log(y)+Kg*(-s.log(y)+y-1)
checks['Hessian determinant']=s.simplify(s.det(s.hessian(Y,(eta,y)))-(K*(Kg+C*eta)-C*C)/y**2)
checks['fracture pressure']=s.simplify(r*r*s.diff(T/r,r)+T)
checks['fracture insertion']=s.simplify(T/r+r*s.diff(T/r,r))
l1,l2,l3,aa,q1,q2,q3,ell,G,d=s.symbols('l1 l2 l3 aa q1 q2 q3 ell G d',positive=True)
ls=[l1,l2,l3]; qs=[q1,q2,q3]; jb=l1*l2*l3; jt=aa*jb
zs=[qs[i]/(aa**s.Rational(1,3)*ls[i]) for i in range(3)]
iso=sum(li*li for li in ls)/jb**s.Rational(2,3)
W=g*(K*s.log(jt)**2/2+C*s.log(jt)*s.log(r/r0)+(iso-3)/2)/r0
W+=Kg*(s.log(r/r0)+r0/r-1)/r0
W+=G*(d*d/(2*ell)+ell*sum(z*z for z in zs)/2)/r
checks['trace with metric']=s.simplify(sum(li*s.diff(W,li) for li in ls)/3-aa*s.diff(W,aa))
for name,res in checks.items():
    assert res==0,(name,res)
    print('PASS',name)
Tj=G*(d*d/(2*ell)+ell*sum((qs[i]/ls[i])**2 for i in range(3))/2)
Qj=Kg+g*C*s.log(jb); Pj=p+Kg+Tj; vj=v0*Qj/Pj
for i in range(3):
    expected=g*C/Qj+G*ell*(qs[i]/ls[i])**2/Pj
    assert s.simplify((Pj/Qj)/v0*ls[i]*s.diff(vj,ls[i])-expected)==0
print('PASS tensor pressure correction, three diagonal entries')
```

## 8. Disposition and remaining work

PS-04's requested existence witness is supplied by C5 and the explicit
identity C4; C=0 already provides a useful compressible baseline, and C!=0
provides a controlled nontrivial Biot response. Both preserve separate
intrinsic solid densities, true-mass conservation and reaction-dependent
distension. Phase-volume fracture and a consistent degradation multiplier
preserve the scalar restriction with the additional pressure and metric terms
C11–C16. This establishes a nonempty local constitutive domain, not generic
admissibility of arbitrary energies or every possible load history.

Remaining requirements are material selection and calibration, a declared
fracture split, a full current-density action/insertion/damage-power audit,
cross-phase composition derivatives for Model II, active-phase handling,
capillary boundary-power accounting if retained, and code/PDE verification.
A separate candidate-fidelity audit must inspect the chosen candidate and its
complete balances. This constructive audit supplies no acceptance vote.
