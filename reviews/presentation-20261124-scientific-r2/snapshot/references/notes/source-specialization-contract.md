# Four-phase fracture: source-specialization contract

Date: 2026-10-26. Status: **working derivation contract; not fidelity clearance**.
The controlling parent is the unchanged 18-file closure in
`provenance/parent-theory.json`, revision
`b0610a4f520de54bd164d345e6654a8b206ba376`. The preparatory source audit is
`parent-source-audit.md`. Its findings PS-01 through PS-10 remain separate
obligations; the presence of this contract does not close them.

## 1. Scope and measures

There are four active, intrinsically compressible phases, with
\(\mathcal S=\{A,B\}\), \(\mathcal F=\{g,w\}\), and one component in each.
A and B have the common skeleton motion. Each fluid retains its phase
trajectory. The damage variable \(d\) belongs to the skeleton, with
\(0\le d\le1\); it carries no mass. A shared crack field is the primary
Model I construction; independent constituent fields are a distinct extension.

The first constitutive branch will be electrically neutral, isothermal,
elastic, with equilibrium capillarity and no capillary-history variable.
These restrictions remove electric, thermal-gradient, plastic and dynamic
capillary power only after their parent roles are identified. They do not
remove capillary storage, compressibility, reaction insertion, relative flow,
or mechanical interaction heating. The moving-domain capillary audit supplies
a conditional local force/power correction for this branch. Its extension to
damage and a complete boundary-value formulation remain required; see section 5.

Use \(\rho_\xi=\phi_\xi\bar\rho_\xi\) for current partial density,
\(m_\xi=J\rho_\xi\) for mass per skeleton-reference volume, and
\(\sum_\xi\phi_\xi=1\). Fluid \(m_f\) is a pulled-back field, not a conserved
mass attached to the skeleton. All four intrinsic densities evolve.
The current source \(\dot c_\xi\) retains the parent typography.
Use \(\zeta=\rho_B/(\rho_A+\rho_B)=m_B/(m_A+m_B)\) for the new cross-phase
solid mass fraction, so it cannot be mistaken for the source or for a parent
within-phase fraction \(\eta_\xi^\alpha\). Here every \(\eta_\xi^1=1\).

Let \(q=\nabla_Xd\), \(z=F^{-T}q\). The selected illustrative fracture
measure is per current solid-phase volume:
\[
 f_{\mathrm{frac}}^I=\sum_{s=A,B}\phi_sG_{cs}\Gamma_s(d,z),\qquad
 \Gamma_s=\frac{d^2}{2\ell_s}+\frac{\ell_s}{2}|z|^2.
\]
Here \(G_{cs}\) has units J/m², \(\ell_s\) has units m, and
\(f_{\mathrm{frac}}\) has units J/m³ of current mixture. This AT2-type
regularization is a constitutive choice, not a parent theorem. A reference
gradient metric would define a different constitutive model. The mass-specific
fracture contribution is \(G_{cs}\Gamma_s/\bar\rho_s\), using current
intrinsic density, not initial partial density. Mobile fluids have no brittle
fracture energy and no direct damage dependence in this baseline.

## 2. Parent-to-specialization map

Paths below are relative to `references/parent-theory/sections`. Every final
governing display must be classified as inherited (I), derived specialization
(S), new extension (E), or constitutive choice (C).

| Parent source / labels | Classification and required specialized content |
|---|---|
| `material_mass.tex`: `material_mass_2`, `current_conversion_rate_definition`, `component_spatial_mass` | I/S: \(\partial_t\rho_\xi+\operatorname{div}(\rho_\xi v_\xi)=\dot c_\xi\); \(\dot c_\xi=\dot{\mathcal C}_\xi/J_\xi\). |
| `material_mass.tex`: `unified_stoich_current` | S/C: \(\dot c_\xi=\sum_m\nu_{\xi(m)}r_{(m)}\), \(\sum_\xi\nu_{\xi(m)}=0\); actual stoichiometry remains application data. |
| `multicomponent_solids.tex`: `common_solid_skeleton_motion`, `MC_skeleton_phase_mass_balance` | I/S: common A/B motion, separate A/B masses; no fictitious fifth-phase balance. |
| `pulled_back_solid_skeleton.tex`: `solid_reference_fluid_component_balance`, `solid_reference_solid_component_balance`, `reference_relative_mass_flux` | S: \(\partial_tm_s=J\dot c_s\), \(\partial_tm_f+\operatorname{Div}W_f=J\dot c_f\), \(W_f=JF^{-1}\rho_f(v_f-v_{\mathcal S})\). |
| `multicomponent_solids.tex`: `MC_solid_distension_decomposition`, `MC_solid_true_mass_conservation`, `MC_solid_distension_mass_relation` | I: \(F=A_s\bar F_s\), \(J=a_s\bar J_s\), \(\bar J_s\bar\rho_s=\bar\rho_{s0}\), \(a_s\phi_s\bar\rho_{s0}=\phi_{s0}\bar\rho_{s0}+\mathcal C_s\). Never impose \(a_s=J\) in this compressible branch. |
| `virtual_power_derivation.tex`: `vp_principle`, `U_def`, `W_def`, `C1_def`–`C4_def` | I/S/E: retain \(\delta(T-U)+\delta W+\sum\delta C_k\); C3 becomes redundant. Storage uses current accumulated mass, insertion work has positive coefficient \(\psi_\xi+L_\xi\). Add signed microforce work. |
| `virtual_power_derivation.tex`: `primitive_gamma_derivatives`, `equivalent_pore_pressure_capillary_relation` | S: \(p_E=S_gp_g+S_wp_w-\gamma\); saturation derivatives and capillary boundary work remain. |
| `multicomponent_solids.tex`: `MC_phase_pressure_definitions`, `MC_volume_fraction_restrictions`, `MC_distension_force_definition`, scalar-distension subsection | I/E: re-collect pressure, fraction and distension coefficients from total extended storage; the phase-local formulas cannot simply be copied into Model II. |
| `multicomponent_solids.tex`: `MC_transfer_work_full_recovery`, `MC_transfer_work_reference_normalization`, `MC_admissible_conversion_component` | I/E: preserve one \(\tau\) and the selected normalization; establish the extended Euler identity before using \(D_{\mathcal S}\tau/Dt=|v_{\mathcal S}|^2/2\). |
| `multicomponent_solids.tex`: `MC_reaction_power_local_thermal_equilibrium`, `MC_interaction_energy_conservation`, `MC_mechanical_interaction_admissibility` | I/E: retain the reaction phase offsets and drag heating in total dissipation. |
| `pulled_back_solid_skeleton.tex`: `relative_flux_linear_system`, `modified_relative_flux_nonsingularity_condition` | S/C: damage may enter positive permeability, but the conversion-shifted resistance must separately remain invertible. |
| `multicomponent_solids.tex`: `MC_overall_momentum_nonlinear_biot`, `overall_natural_traction` | Explicit correction: moving-domain capillary variation restores aggregate mechanical traction to the bulk tensor normal action in the audited neutral branch. PS-10 remains open for the complete damage candidate and open-boundary action ensemble. |
| `multicomponent_solids.tex`: `MC_additive_free_energy`, common plastic-mobility discussion | E/C: sum common damage power before selecting kinetics; this analogy supplies neither toughness interpolation nor a degradation law. |

## 3. Total-storage derivative convention for Model II

The independent preparatory audit verifies this local extension under the
conventions below. The complete momentum/entropy derivation remains unfinished. Write the neutral material storage as
\[
 f=\sum_i\phi_i\bar\rho_i \psi_i(\{\phi_j,\bar\rho_j\},\mathcal X,d,z),
 \qquad U_{\mathrm{mat}}=\int f\,dv.
\]
The \(\psi_i\) are recipient-phase specific Helmholtz energies, with a declared partition
of common fracture energy. The parent's internal energy remains
\(e_i=\psi_i+\theta s_i\); isothermal conditions do not identify the two.
All derivatives below hold \(\mathcal X,d,z\) and the other displayed
primitive variables fixed. For a solid mass derivative, \(\mathcal X\)
contains the total maps \(A_s,\bar F_s\) and plastic maps
\(A_s^p,\bar F_s^p\), as in the parent's component-potential appendix.
If stress-free maps depend on \(\zeta\), their induced elastic-factor
variations must be included; fixing elastic factors instead defines a
different derivative. A useful partition for
Model II is
\[
 \psi_s=g(d,\zeta)\psi_s^++\psi_s^-
       +\frac{G_c(\zeta)\Gamma(d,z;\ell(\zeta))}{\bar\rho_s},
 \qquad \psi_f=\psi_f(\bar\rho_f).
\]
Thus the common fracture weight is \((\phi_A+\phi_B)G_c\), and is counted
once in total storage. This partition and mixing function are explicit
constitutive choices. Constituent-specific \(g_s,G_{cs},\ell_s\) give Model I.
Any stress-free-map dependence belongs in the total derivatives of \(\psi_s\).

Insert \(\zeta=\phi_B\bar\rho_B/(\phi_A\bar\rho_A+\phi_B\bar\rho_B)\)
into each specific energy before taking the independent primitive-coordinate
partials. In the action, \(M_i=\rho_{i0}+\mathcal C_i\) is the transported
weight on phase reference \(i\). The equality \(M_i/J_i=\phi_i\bar\rho_i\)
is imposed after coefficient collection. On the common-solid constraint surface,
\(\zeta=M_B/(M_A+M_B)\), but substituting that transported-mass ratio in
the off-constraint energy changes the explicit insertion derivatives and the
multipliers. Its insertion coefficient cannot be combined with the formulas
below. These formulas require positive active fractions and intrinsic densities,
positive total solid density, \(J>0\), and smooth constitutive derivatives.

The parent coordinate calculation holds each transported mass weight fixed
while varying intrinsic density or phase volume. It therefore differentiates
the specific energies, not the mass weights, in those variations. Define
\[
 H_{\bar\rho_i}=\sum_j\rho_j \psi_{j,\bar\rho_i}
                  =f_{,\bar\rho_i}-\phi_i \psi_i,\qquad
 H_{\phi_i}=\sum_j\rho_j \psi_{j,\phi_i}
                  =f_{,\phi_i}-\bar\rho_i \psi_i.
\]
In the material portion of C2/C1 stationarity this gives
\[
 \pi_i=\bar\rho_i H_{\bar\rho_i},\qquad
 \lambda=H_{\phi_i}-\frac{\pi_i}{\phi_i}
         =f_{,\phi_i}-\frac{\bar\rho_i}{\phi_i}f_{,\bar\rho_i}.
\]
For fluids add \(\gamma_i=\partial_{\phi_i}(\phi\gamma)\) to the right
side of the fraction equation. For phase-local energy these expressions
recover \(\pi_i=\phi_i\bar\rho_i^2 \psi_{i,\bar\rho_i}\) and
\(\lambda=-\bar p_i\) (solids) or \(-\bar p_i+\gamma_i\) (fluids).
Using \(\pi_i=\bar\rho_i f_{,\bar\rho_i}\) instead would incorrectly
count the transported mass weight a second time.

By contrast, a constituent-mass derivative does vary that mass weight:
\[
 \hat\mu_i=\left.\frac{\partial f}{\partial\rho_i}\right|_{\phi,\mathcal X,d,z}
 =\frac{f_{,\bar\rho_i}}{\phi_i}
 =\psi_i+\frac{\pi_i}{\rho_i}.
\]
Consequently the parent insertion variation and positive recipient-energy
supply retain
\[
 L_i=\hat\mu_i-\psi_i+\frac{D_i\tau}{Dt}-\frac12|v_i|^2.
\]
At this material-variation level the cross-phase terms enter \(\pi_i\) and
\(\hat\mu_i\) together, so choosing \(\psi_A+L_A=\hat\mu_A\) still yields
the selected skeleton law. A complete proof must also collect common-motion,
distension, gradient transport and first-law coefficients; this local identity
alone is not PS-06 or PS-07 clearance.

The exact cross-phase derivatives are
\[
 \zeta_{,\rho_A}=-\frac{\zeta}{\rho_A+\rho_B},\quad
 \zeta_{,\rho_B}=\frac{1-\zeta}{\rho_A+\rho_B},\quad
 \frac{D_{\mathcal S}\zeta}{Dt}
 =\frac{(1-\zeta)\dot c_B-\zeta\dot c_A}{\rho_A+\rho_B}.
\]
When \(f=f(\rho,\phi,\zeta,\ldots)\) is written before substituting
\(\zeta\), each chemical potential includes \(f_{,\zeta}\zeta_{,\rho_i}\).
For the displayed Model II,
\[
 f_{,\zeta}=g_{,\zeta}\sum_s\rho_s\psi_s^+
 +(\phi_A+\phi_B)(G_{c,\zeta}\Gamma+G_c\Gamma_{,\zeta}),
\]
plus derivatives of base energies and stress-free maps if composition-dependent.
The length contribution is
\(\Gamma_{,\zeta}=\ell_{,\zeta}[-d^2/(2\ell^2)+|z|^2/2]\).
The mixed derivatives of this same expression determine reaction–damage,
reaction–gradient, and mechanical tangent couplings. Updating toughness
after a reaction step without this source work is a different model.

### 3.1 Explicit common-solid composition terms

The independent audit CP-03 evaluates the displayed partition directly.
Write \(w_s=g(d,\zeta)\psi_s^++\psi_s^-\),
\(h=G_c(\zeta)\Gamma(d,z;\ell(\zeta))\), and
\(\Phi=\phi_A+\phi_B\). Thus
\(f_S=\sum_s\rho_s w_s+\Phi h\) and \(\psi_s=w_s+h/\bar\rho_s\).
For this subcase, \(w_s\) depends on its own intrinsic density and the
fixed mechanical/internal arguments in addition to \(\zeta\); \(h\)
has no additional density or fraction dependence. Define
\(K_\zeta=\partial_\zeta f_S\) before substituting the mass ratio and
\(Z_A=-\zeta/\rho_S\), \(Z_B=(1-\zeta)/\rho_S\), where
\(\rho_S=\rho_A+\rho_B\). The audit gives
\[
 H_{\bar\rho_s}
 =\phi_s\bar\rho_s w_{s,\bar\rho_s}|_\zeta
  -\frac{\phi_s h}{\bar\rho_s}+\phi_s K_\zeta Z_s,
 \qquad H_{\phi_s}=\bar\rho_s K_\zeta Z_s,
\]
\[
 \pi_s=\phi_s\bar\rho_s^2 w_{s,\bar\rho_s}|_\zeta
       -\phi_s h+\rho_s K_\zeta Z_s,
 \qquad
 \hat\mu_s=w_s+\bar\rho_s w_{s,\bar\rho_s}|_\zeta+K_\zeta Z_s,
\]
\[
 \lambda=-\bar\rho_s^2 w_{s,\bar\rho_s}|_\zeta+h.
\]
Composition terms cancel from the fraction restriction, but remain in
pressure multipliers, mass potentials, and reaction work. In particular,
\(K_\zeta\sum_s Z_s\dot c_s=K_\zeta D_{\mathcal S}\zeta/Dt\).
The fraction restriction alone cannot justify dropping this power.

If a stress-free map depends on composition, CP-04 supplies the additional
chain at fixed total and plastic maps:
\[
 \left.\partial_\zeta A_s^e\right|_{A_s,A_s^p}
 =-A_s^e A_s^p(\partial_\zeta A_s^0)(A_s^0)^{-1}(A_s^p)^{-1},
\]
with the same expression for the barred true-deformation factors. Contracting
these derivatives with the elastic energy derivatives contributes to
\(K_\zeta\). The scalar compatibility witness in
`compressible-energy-compatibility-audit.md` uses identity stress-free and
plastic maps, so these map derivatives vanish for that witness. A concrete
map-dependent Model II remains to be verified.

## 4. Damage work and finite-deformation checks

For total referential storage \(\mathcal E_0=Jf\), define
\(\Xi_0=\mathcal E_{0,q}\). External damage virtual work is
\(\int b_d\delta d\,dV+\int t_d\delta d\,dA\); dissipative work is
\(-\int R\delta d\,dV\). The damage block is therefore
\[
 \mathcal E_{0,d}-\operatorname{Div}\Xi_0+R-b_d=0,
 \qquad \Xi_0\cdot N=t_d.
\]
Its weak residual is
\(\int[(\mathcal E_{0,d}+R-b_d)v_d+\Xi_0\cdot\nabla_Xv_d]dV
-\int t_dv_d\,dA\). For a shared field, Model I sums the constituent
energetic forces before imposing this one balance. Independent \(d_A,d_B\)
require separate virtual work and evolution; tying them requires summing,
not imposing both independent balances on one field.

The corresponding first-law extension must contain the same microforce
power and boundary microstress flux. Only then does the residual damage
power become \(R\partial_td\ge0\). A sufficient irreversible law is
\(R\in\eta_d\partial_td+N_{[0,\infty)}(\partial_td)\), with
\(\eta_d\ge0\), together with the separate state bound \(d\le1\).

For the restricted damage block
\(\mathcal E_{0d}=Jf_d(m/J,F^{-T}q,d)\), at fixed masses and q,
\[
 \partial_F\mathcal E_{0d}
 =J[(f_d-\sum_i\rho_i f_{d,\rho_i})I-z\otimes f_{d,z}]F^{-T},
 \qquad \Xi_0=JF^{-1}f_{d,z}.
\]
This is a finite-deformation chain-rule test, not the full constrained parent
stress. Explicit fraction, elastic, distension and intrinsic-density arguments
add their derivatives. An implementation must state which variables are held
fixed and test the complete energy rather than reuse this restricted identity.

## 5. Evidence and remaining gates

`validation/check_fracture_contract.py` checks the local identities and a
nonunit-J gradient-metric derivative. Its output is local algebra/derivative
evidence, not PDE verification, convergence, fidelity clearance or acceptance.
The two follow-up reports have been received and dispositioned in
`audit-integration-2026-10-26.md`. The complete Model I/II rate collection
and constitutive derivation remain to be written. The cross-phase review is
local algebra clearance under section 3's conventions, not candidate fidelity.

The capillary follow-up C8, C22, and C26 identifies three linked changes in
the neutral isothermal branch: include the skeleton-domain shape variation;
use conservative current-volume interfacial internal-energy and entropy rates
with matching reversible compression power; and use phase-following intrinsic
fluid density work while retaining skeleton-following fraction work. The
resulting six local symbolic assertion groups were reproduced in
`validation/evidence/capillary-moving-domain-reproduction-2026-10-26.json`.
These are explicit corrections to the pinned parent, not inherited equations.
Its C17--C25 establish a conditional local power ledger without damage or
cross-phase storage. They must be extended before use in either fracture model.
A closed material boundary avoids the unresolved normal relative-domain action
terms; an open boundary additionally requires a specified reservoir ensemble.
Physical advective fluxes are already identified and cannot be discarded.

Before code adaptation: establish the admissible base energy, all four EOS,
the retained capillary force/power identity, complete rate collection, and
an equation-to-object map. Before review: build and inspect a manuscript,
freeze the exact parent contexts and all scientific artifacts, obtain an
independent block-by-block fidelity audit, and resolve every substantive
finding. The required scientific threshold remains three exact ACCEPTs on
one immutable snapshot, followed by three editorial cycles and a fresh
three-reviewer round. None of those gates has been passed by this contract.
