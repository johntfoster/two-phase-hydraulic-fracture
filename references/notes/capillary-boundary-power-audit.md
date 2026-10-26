# Capillary momentum and boundary-power audit

Date: 2026-10-26. Scope: PS-10, an independent preparatory source-convention
audit. This is neither a review of a fracture candidate nor an acceptance vote.
Only this report was written. The parent and legacy sources were not changed.

## 1. Finding

The two parent displays are an **exact algebraic consequence of its printed
variation**: the tensor under the overall momentum divergence and the summed
natural traction differ by the isotropic tensor \(\phi\gamma I\). The difference
is not removed by the pressure reconstruction, the Biot transformation, or the
dynamic-capillary force. Retaining the capillary volume-force term gives an
exact weak formulation of those printed equations.

However, the declared interface and boundary work does **not** establish that
this formulation conserves the momentum and energy of a closed material
mixture with the reported natural traction as its complete mechanical load.
The source supplies neither the additional boundary force nor its associated
power. The discrepancy survives a neutral, isothermal, conversion-free,
common-velocity specialization with nonzero capillary storage. This is an
equation-level obstruction to PS-10 clearance under the declared current-volume
storage and physical-traction interpretations. It is not a proof that every
restricted solution is impossible, or that the mixture framework must be
discarded.

The geometric origin is identifiable. The capillary term is varied at fixed
spatial domain in `deltaU_fg`, while material storage uses phase-attached
pullbacks. Transport of the boundary of the capillary-energy integral is absent
from that variation. Adding the corresponding moving-domain term would change
the aggregate natural traction by exactly the missing amount. That is a
conditional correction of the domain convention, not an identity already
present in the pinned source. It has not been adopted here.

## 2. Authority, notation, and inspected source contexts

The controlling parent is `references/parent-theory`, revision
`b0610a4f520de54bd164d345e6654a8b206ba376`, recorded in
`provenance/parent-theory.json`. All 18 manifest SHA-256 values were recomputed
and matched. Key inspected hashes are:

- `main.tex`: `c3851aeb803b6171213975cdf5370c7a06fe74d53f91fa1b04bfeb14becbc2fc`.
- `defs.tex`: `eb99bfa85b9d27aa952c0c9b5a380a0dc8d4f99c44ba4e83a3cc2b42ae707130`.
- `sections/virtual_power_derivation.tex`:
  `af58b4477c4beb49f80ab168711f20be7d65f91b97c5e9ece3cfae878cc59dcb`.
- `sections/multicomponent_solids.tex`:
  `c98ca183efbbac67ea25ccc273e9847f4eb78528ec32ebe8f60a2d761d79fb6f`.

The root and macros were read, including the root's section-inclusion closure.
For the disputed chain I read the complete variational section, the
interfacial storage definitions, the complete subsystem energy and entropy
statements and accompanying interpretation, the pressure/fraction restrictions,
residual and capillary dissipation, the mechanical interaction closure, the
complete overall momentum/traction subsection, its solid-reference pullback,
and the technical-setting boundary data. Bibliographic ancestry and unrelated
constitutive closures are not independently certified by this audit.

Below **VP**, **MC**, **PB**, and **TS** mean, respectively,
`sections/virtual_power_derivation.tex`, `sections/multicomponent_solids.tex`,
`sections/pulled_back_solid_skeleton.tex`, and `sections/technical_setting.tex`
under that parent. Lines identify the pinned bytes, not rendered equation
numbers.

The audit introduces temporary symbols

\[
q=\phi\gamma,\qquad
T=\sigma''-B\bar p_E I+E\otimes d,\qquad Q=T-qI. \tag{A1}
\]

Here scalar \(q\) is capillary energy per current mixture volume, with pressure
units; it is not the parent's vector heat flux \(\mathbf q_\xi\). All stresses
are tension-positive. The parent heavy-dot rate is
\(D_{\mathcal S}/Dt=\partial_t+v_{\mathcal S}\cdot\nabla\), not a conservative
volume rate (MC:63–102, `MC_skeleton_rate_convention`). The symbols in (A1)
are audit shorthand and do not replace manuscript notation.

Controlling anchors are:

| Operation | Exact source context |
|---|---|
| Action and external work | VP:39–100, `vp_principle`, `U_def`, `W_def`; VP:49–58, `interphase_force_global_balance` |
| Material transport and stress boundary term | VP:204–351, `bd128_mod2`, `bd128_mod`, `deltaU_uniform`, `var_cauchy_def` |
| Capillary current-volume storage and its variation | VP:354–509, `interfacial_internal_energy`, `transported_volume_fraction_variation`, `deltaU_fg`, `primitive_gamma_derivatives` |
| Constraint and collected coordinate terms | VP:633–873, `deltaC1_app`, `deltaC2_lines`, `collected_full` |
| Pressure reconstruction | VP:1030–1090, `saturation_weighted_primitive_potential_sum`, `equivalent_pore_pressure_capillary_relation` |
| Phase tractions and fluid pressure-force reduction | VP:1190–1392, `phase_natural_traction`, `fluid_capillary_pressure_gradient_collapse`, `fluid_natural_traction` |
| Capillary caloric normalization and rate | MC:650–808, `MC_interfacial_legendre_relation`, `MC_interfacial_helmholtz_rate` |
| Energy and entropy | MC:978–1163, `MC_energy_balance`; MC:1385–1680, `MC_entropy_inequality`, `MC_reduced_entropy_inequality` |
| Fraction restrictions and capillary dissipation | MC:2390–2470, `MC_volume_fraction_restrictions`; MC:3499–3585, `MC_dynamic_capillary_dissipation` |
| Interaction power | MC:3978–4024, `MC_interaction_energy_conservation`, `MC_mechanical_interaction_admissibility` |
| Overall momentum and traction | MC:4936–5310, especially `interfacial_state_gradient_identity`, `MC_overall_momentum_nonlinear_biot` (label line 5235), `overall_natural_traction` (label line 5280) |
| Reference and boundary consequences | PB:430–505, `solid_reference_overall_momentum`; TS:286–439, especially lines 318–323 and 421–432 |

The applicable workflow is the source-specialization audit's energy/work
convention branch. The repository router selected manuscript interpretation
through `latex-manuscript-request-router`. No new physical closure was assumed.

## 3. Direct sum of the exact coordinate variation

Let \(w\) be a common virtual displacement assigned to all phases. Summing
the phase coefficients in VP `collected_full` cancels
\(-\lambda\sum_\xi\nabla\phi_\xi\) and the interphase forces. Define

\[
\ell_f=\mathcal L_f^{\rm sat}-\sum_gS_g\mathcal L_g^{\rm sat},\quad
F_\gamma=\sum_f\gamma_f\nabla\phi_f,\quad
F_{\rm dyn}=\sum_f\ell_f\nabla\phi_f
=\phi\sum_f\ell_f\nabla S_f. \tag{A2}
\]

The last equality uses \(\sum_fS_f\ell_f=0\). Before any capillary gradient is
absorbed into a divergence, the aggregate mechanical equation is

\[
\sum_\xi\rho_\xi a_\xi
=\operatorname{div}Q+\rho g+C+F_\gamma+F_{\rm dyn},
\qquad
C=\sum_{\xi,\alpha}\dot c_\xi^\alpha(\nabla\tau-v_\xi). \tag{A3}
\]

To obtain \(Q\), sum the boundary coefficient
\(\sigma_\xi^{\prime+}-\sum_\alpha\pi_\xi^\alpha I\), then apply
\(\sum_\alpha\pi_\xi^\alpha=\phi_\xi\bar p_\xi\), the solid pressure
relation, the Biot split, and \(\sum_fS_f\gamma_f=\gamma\). This gives exactly
\(Q=T-qI\) and \(\bar t=Qn\). In particular, `deltaU_fg` supplies a bulk
coefficient but no capillary boundary term; the phase-energy and mass-constraint
integrations by parts supply the reported boundary coefficient.

The chain rule for \(q\) is

\[
\nabla q
=F_\gamma+
\phi\gamma_{,\theta}\nabla\theta_{\mathcal F}
+\phi(\nabla h)^T\gamma_{,h}. \tag{A4}
\]

Thus with

\[
R=-\phi\gamma_{,\theta}\nabla\theta_{\mathcal F}
-\phi(\nabla h)^T\gamma_{,h}
+\phi\sum_f\ell_f\nabla S_f, \tag{A5}
\]

equation (A3) becomes \(\sum\rho a=\operatorname{div}T+\rho g+C+R\),
which is precisely MC `MC_overall_momentum_nonlinear_biot`. This proves that
the roll-up is algebraically correct. It also identifies the force hidden by
the change of stress representation: \(F_\gamma+F_{\rm dyn}=\nabla q+R\).

For a smooth control region \(V\), integration gives

\[
\int_V\sum\rho a\,dv
=\int_{\partial V}\bar t\,da
+\int_V(\rho g+C+R)\,dv
+\int_{\partial V}q n\,da. \tag{A6}
\]

The last term is not generally zero. Stoichiometric mass conservation does
not remove it. More explicitly, put \(p=\sum\rho_\xi v_\xi\) and
\(M=\sum\rho_\xi v_\xi\otimes v_\xi\). Phase mass balance gives
\(\partial_t p+\operatorname{div}M=\sum\rho a+\sum\dot c_\xi v_\xi\).
Because \(\sum\dot c_\xi=0\), the conservative form is

\[
\partial_t p+\operatorname{div}M
=\operatorname{div}T+\rho g+R. \tag{A7}
\]

On a skeleton-moving region the inertial transport is
\(\sum\rho_\xi v_\xi[(v_\xi-v_{\mathcal S})\cdot n]\). Neither that
transport nor the conversion momentum supplies the missing \(qn\) traction.

There is an exact source-faithful weak identity:

\[
\int_V(\sum\rho a-\rho g-C)\cdot w
=\int_{\partial V}\bar t\cdot w
-\int_VQ:\nabla w
+\int_V(\nabla q+R)\cdot w. \tag{A8}
\]

Equivalently, using \(T\) in the weak stress integral requires the boundary
term \((\bar t+qn)\cdot w\), not \(\bar t\cdot w\). Merely integrating
the bulk equation by parts and inserting \(\bar t\) loses this term. Equations
(A6)–(A8) are mathematical identities; they do not establish an external source
of the remaining capillary resultant.

## 4. Independent kinetic-plus-storage power test

Use the following admissible branch to isolate the issue: neutral phases,
uniform temperature, no capillary history, zero dynamic lag, no conversion or
component-relative flux, and common instantaneous velocity
\(v_\xi=v_{\mathcal S}=v\). Keep \(\gamma\ne0\). Set external heat and
ordinary interphase heat exchange to zero; the summed mechanical interaction
power cancels under the parent's own closure. No intrinsic incompressibility
is imposed. With temperature-independent \(\gamma\), its entropy is zero and
\(u_\gamma=\gamma\).

Write \(e=\sum\rho_\xi e_\xi\), \(k=\sum\rho_\xi|v|^2/2\),
\(L=\nabla v\), and \(D=\partial_t+v\cdot\nabla\). Phase mass balance yields

\[
\phi_\xi\frac{D\bar\rho_\xi}{\bar\rho_\xi}+D\phi_\xi
=-\phi_\xi\operatorname{div}v. \tag{A9}
\]

Summing MC `MC_energy_balance` and using (A9) and
\(\sum\phi_\xi\bar p_\xi=\bar p_E+q\) gives

\[
De+e\operatorname{div}v+Dq=Q:L. \tag{A10}
\]

This is the equation actually printed: the capillary term is \(Dq\), not
\(Dq+q\operatorname{div}v\). The kinetic equation from the same parent is

\[
Dk+k\operatorname{div}v=v\cdot\operatorname{div}T+\rho g\cdot v. \tag{A11}
\]

The physical energy density per current mixture volume is \(e+k+q\). Its
integral over a material region obeys the Reynolds identity. Adding (A10),
(A11), and the required capillary geometric term gives

\[
D(e+k+q)+(e+k+q)\operatorname{div}v
=\operatorname{div}(T^Tv)+\rho g\cdot v. \tag{A12}
\]

Consequently the source predicts

\[
\frac{d}{dt}\int_{V(t)}(e+k+q)\,dv
-\int_{V(t)}\rho g\cdot v\,dv
-\int_{\partial V(t)}\bar t\cdot v\,da
=\int_{\partial V(t)}q\,v\cdot n\,da. \tag{A13}
\]

This is an independent total-power test, not a residual defined to force a
desired cancellation. It uses the actual parent energy balance, mass balance,
momentum balance, and current-volume normalization. It is enough to refute a
generic claim that the declared traction is already the complete boundary
power for the retained capillary system. It does not assert that an arbitrary
test field solves every EOS and evolution equation.

The same geometric issue is visible in entropy. MC:650–669 defines
\(\phi\mathfrak s_\gamma\) per current mixture volume, but MC:1439–1446 uses
only its skeleton derivative. An extensive skeleton-volume entropy balance
requires its additional product with \(\operatorname{div}v_{\mathcal S}\),
unless compensating flux or supply is explicitly included. In the branch used
for (A13), interfacial entropy vanishes, so the power obstruction does not rely
on any disputed entropy constitutive assumption.

## 5. Can existing work or interface declarations close the difference?

No compensating term was found in the controlling contexts:

- VP `W_def` contains phase traction, electrical, body/interaction, insertion,
  and saturation work, but no independent \(qn\) boundary loading or capillary
  boundary-motion work.
- MC:1090–1092 assigns no separate interface-relative advective energy flux.
  MC:1449–1451 and TS:421–422 similarly exclude a separate interface entropy
  flux. Following the skeleton does not remove the geometric rate of an
  extensive current-volume quantity.
- MC:3988–3999 cancels the summed mechanical interaction supply against phase
  interaction power. It cannot supply a nonzero external resultant when
  VP:49–58 also requires \(\sum b_\xi=0\). In the common-velocity test both
  mechanical interaction contributions sum to zero.
- Dynamic saturation power vanishes in the test, as do conversion, electrical,
  thermal-gradient, and history-gradient powers. They cannot resolve its
  nonzero capillary boundary residual.
- MC:5283–5287 calls the \(-qI\) term a stored interfacial contribution and
  states that additional external-surface physics needs a separate surface
  model. This is not a specification of the missing surface force or work.
- TS:429–432 requires integrated pure-traction compatibility. Substituting the
  reported natural traction into that condition still gives (A6), not its
  version with the final integral removed.

Thus a well-defined generalized-coordinate calculation exists, but its
interpretation as a closed physical mixture is incomplete under the declared
loading. Treating \(F_\gamma\) as an imposed spatial-background force would
change the physical interpretation of internal capillary storage. Introducing
an external interface force solely to cancel (A13) would be a new closure,
not a derivation from the source.

## 6. Constructive geometric correction and its limits

For a current-volume capillary integral whose domain moves with a common
boundary displacement \(w_b\), the shape-transport identity is

\[
\delta\int_{V_\epsilon}q_\epsilon\,dv
=\int_V\delta q\vert_x\,dv
+\int_{\partial V}q\,w_b\cdot n\,da. \tag{A14}
\]

The first term is the convention used in VP `deltaU_fg`. The second follows
from differentiation of the integration domain; it introduces no arbitrary
constitutive parameter. For a common phase boundary displacement it changes
the Hamilton boundary coefficient from \(\bar t-Qn\) to
\(\bar t-Qn-qn\). The natural aggregate traction becomes
\(\bar t=Tn\), while compact-support bulk variations are unchanged. With
that traction, (A7) and (A12) have matching force and power fluxes in the
restricted branch audited above.

This establishes a justified *conditional* correction, not permission to
silently replace `overall_natural_traction`. The source does not specify the
needed phase-boundary allocation when the phase variations differ. A full
revision must state the moving capillary domain, its boundary velocity, how its
variation is assigned to the independent phase maps, and how internal-variable
and thermal transport are treated. The full first-law and entropy collection
must then be repeated, particularly outside the uniform-temperature,
common-velocity branch. Adding only the missing geometric storage term to MC
without the matching mechanical-work changes would change its constitutive
restrictions and is not the correction proved here.

Importantly, the correction can preserve the **selected energy functional**.
Once the common current region is identified with the skeleton image,
\(V(t)=\chi_{\mathcal S}(V_0,t)\), the same integral is exactly

\[
U_\gamma=\int_{V(t)}\phi\gamma\,dv
=\int_{V_0}J\phi\gamma\,dV_0,\qquad
\frac{d}{dt}(Jq)=J\left(D_{\mathcal S}q+q\operatorname{div}v_{\mathcal S}\right).
\tag{A15}
\]

No \(\gamma\), density normalization, reference mass weight, or
\((\psi_\xi+L_\xi)\) insertion-work coefficient has been replaced in (A15).
The domain and product rules are being made consistent with the stated
current-volume storage and skeleton observer. The parent mass section already
describes \(\mathcal B\) as the common current configuration
(`material_mass.tex`:33–56), and MC explicitly assigns the unresolved interface
to the skeleton control volume. These provide a source-grounded reason to
pursue this functional-preserving derivation correction in the new work.
GOAL's authorization to resolve inconsistencies permits such a documented
investigation without changing the pinned parent. It does not make every
corrected display automatically inherited or certify full source fidelity.
One must identify the changed variation/transport equations and propagate
them through independent phase coordinates, thermal groups, total momentum,
total power, and the entropy inequality before claiming that the correction
is complete. This audit establishes the aggregate geometric correction and
its restricted power check, not that full propagation.

Alternatively, retaining the exact fixed-domain variation requires an explicit
physical interpretation and a complete external force/power ledger. None is
specified by the parent. This audit does not choose that new model.

Special boundary data can hide the discrepancy: \(qv\cdot n=0\) removes
(A13), and a constant spatial \(q\) makes \(\int qn\,da=0\) on a closed
surface. These are different conditions. Constant nonzero \(q\) still gives
nonzero power during volume change. Neither condition proves generic closure.
Capillarity has not been switched off in this audit.

## 7. Reproducible checks

The following was run with `python3` and SymPy from the project root. All six
assertion groups passed; all 18 parent hashes matched. The force and power
witnesses are smooth local fields testing the balance identities, not full
constitutive initial-boundary-value solutions.

```python
from pathlib import Path
import json, hashlib, sympy as s
p = Path('references/parent-theory')
m = json.loads(Path('provenance/parent-theory.json').read_text())
assert all(hashlib.sha256((p / f['path']).read_bytes()).hexdigest()
           == f['sha256'] for f in m['files'])
a, b, h, th, k, c = s.symbols('a b h th k c', positive=True)
q = (a+b)*(k*a*b/(a+b)**2+h*h+c*th)
ga, gb = s.diff(q, a), s.diff(q, b)
assert s.simplify(a*ga+b*gb-q) == 0
ax, bx, hx, tx = s.symbols('ax bx hx tx')
grad = lambda f: (s.diff(f,a)*ax+s.diff(f,b)*bx
                  +s.diff(f,h)*hx+s.diff(f,th)*tx)
assert s.simplify(a*grad(ga)+b*grad(gb)
                  -s.diff(q,h)*hx-s.diff(q,th)*tx) == 0
assert s.simplify(ga*ax+gb*bx-grad(q)
                  +s.diff(q,h)*hx+s.diff(q,th)*tx) == 0
x, g0 = s.symbols('x g0', positive=True)
qx = g0*(s.Rational(1,3)+x/6)
net_traction = -(qx.subs(x,1)-qx.subs(x,0))
cap_body = s.integrate(s.diff(qx,x),(x,0,1))
assert s.simplify(net_traction+cap_body) == 0
q0, v = g0/3, x
missing_power = q0*v.subs(x,1)-q0*v.subs(x,0)
assert s.simplify(missing_power
                  -s.integrate(q0*s.diff(v,x),(x,0,1))) == 0
J, Q = s.symbols('J Q', positive=True)
Jdot, Qdot = s.symbols('Jdot Qdot')
assert s.expand((Jdot*Q+J*Qdot)-J*Qdot-Q*Jdot) == 0
```

For the unit-interval force witness, natural traction resultant is
\(-\gamma_0/6\), while the retained capillary volume force is
\(+\gamma_0/6\). Their cancellation verifies (A3), not an absence of that
force. For the constant-storage expansion witness \(q=\gamma_0/3\),
\(v=x\), the missing boundary power is \(\gamma_0/3\), although the net
\(qn\) force is zero. A unit-area prism supplies the same three-dimensional
result with \(v=(x,0,0)\).

## 8. Disposition

PS-10 remains **unresolved for a generally deforming capillary boundary-value
problem with the parent traction as the full physical load**. The exact
algebra, weak boundary correction, and independent power obstruction are now
specified. The source is not cleared by retaining a warning alongside a
different traction implementation.

Affected downstream work includes the overall momentum weak form, Neumann
loading, reference traction \(JQF^{-T}N\) versus \(JTF^{-T}N\), reaction-free
capillary limits, and total-energy verification. Fracture microstress boundary
power is additional and cannot repair this pre-existing capillary term by
itself. No implementation or old numerical result was certified here.

The remaining requirement is a declared and consistently propagated domain/
boundary-work convention, followed by independent fidelity and scientific
review of the actual candidate. EOS, toughness, reaction, and permeability
data are separate constitutive gaps; choosing them does not settle this
force-and-power discrepancy.
