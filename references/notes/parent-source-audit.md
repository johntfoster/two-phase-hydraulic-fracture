# Preparatory audit of the controlling parent theory

Date: 2026-10-26. Scope: independent, read-only examination of the imported
parent source and the requested four-phase specialization. This report is the
only file written by this audit. No manuscript candidate, other auditor's
report, legacy implementation, or upstream working tree was reviewed. This is
a source-contract report, **not a candidate-fidelity clearance, scientific
acceptance, or implementation verification**.

## 1. Provenance and source scope

The controlling source is `references/parent-theory`, identified in
`provenance/parent-theory.json` as repository
`git@github.com:johntfoster/Compositional.git`, revision
`b0610a4f520de54bd164d345e6654a8b206ba376`, with recorded clean upstream status.
I independently recomputed SHA-256 for all 18 listed files: **18 matched, zero
missing files, zero mismatches**. This checks the imported bytes against the
manifest; it does not independently authenticate the upstream Git server or
verify a whole-repository export. The manifest covers the main source, macros,
bibliography, parent documentation, eleven included scientific sections, and
AI-use statement.

The root was read together with its macros. `main.tex:25,83–96,107` identifies
the complete explicit input closure; every referenced file is present. The
scientific contract below follows the balance, variational, constitutive,
pullback, limiting-case, and appendix contexts rather than only matching labels.
Noncontrolling introductions/conclusions were read as scope statements, not
used to certify their claims of consistency. Bibliographic entries were not
independently literature-verified in this preparatory audit.

Key hashes:

- `main.tex`: `c3851aeb803b6171213975cdf5370c7a06fe74d53f91fa1b04bfeb14becbc2fc`.
- `defs.tex`: `eb99bfa85b9d27aa952c0c9b5a380a0dc8d4f99c44ba4e83a3cc2b42ae707130`.
- `sections/virtual_power_derivation.tex`: `af58b4477c4beb49f80ab168711f20be7d65f91b97c5e9ece3cfae878cc59dcb`.
- `sections/multicomponent_solids.tex`: `c98ca183efbbac67ea25ccc273e9847f4eb78528ec32ebe8f60a2d761d79fb6f`.
- `sections/pulled_back_solid_skeleton.tex`: `2c57eace708a0a5ac69d9ec1970a38d7645a21e2db34e73ffaa8b73d0034bddd`.

All source citations below are relative to `references/parent-theory/sections/`.
Abbreviations: **MM** = `material_mass.tex`; **VP** =
`virtual_power_derivation.tex`; **MC** = `multicomponent_solids.tex`; **PB** =
`pulled_back_solid_skeleton.tex`; **CP** =
`appendix_component_potential_derivation.tex`; **TS** =
`technical_setting.tex`; **CT** = `correspondence_to_other_theories.tex`.
Line numbers refer to the verified imported bytes. Equation labels are stable
source identifiers, not claims about rendered numbering.

## 2. Authorized specialization and notation contract

Use the parent phase sets \(\mathcal S=\{A,B\}\),
\(\mathcal F=\{g,w\}\). Each phase has one component, hence
\(\eta_\xi^1=1\); its superscript may be suppressed explicitly. The four
mass-bearing phases remain distinct even though A and B have one skeleton
motion. Parent MM:34–41 describes phase/component indexing by trajectory;
MC:26–35 expressly admits multiple solid phases sharing one trajectory.
That later common-solid construction is the applicable parent branch.

The phase-field crack variable \(d\) is new notation and an internal scalar,
not a fifth phase: it has no partial density, saturation, independent mass
source, phase kinetic energy, or place in \(\sum_\xi\phi_\xi=1\).
The parent already uses bold \(\mathbf d\) for electric displacement and
\(\mathbf p_s\) for plastic state; define scalar damage locally and avoid
ambiguity. Ordinary dots follow a phase; the parent `\phasedot` macro
(`defs.tex:62–64`) follows the solid skeleton, as defined at MC:63–102.
Do not use the parent `\tr` macro casually: `defs.tex:70–72` defines a
special subscripted trace, whereas these continuum sections use
`\operatorname{tr}`.

Electrical neutrality \(z_\xi=0,\omega_\xi^+=0\), local thermal equilibrium,
isothermality, zero capillary history/dynamic resistance, zero plastic flow,
and negligible inertia are **separate optional specializations**. Four pure
phases alone implies none of them. A neutral isothermal first implementation
is a reasonable declared application scope, but should not erase the thermal
and interaction-energy derivation that establishes admissibility.

## 3. Equation-level inherited contract

| Parent source and labels | Four-phase consequence and status |
|---|---|
| MM:97–176, `material_mass_2`, `current_conversion_rate_definition`, `component_spatial_mass` | Inherited: \(J_\xi\rho_\xi=\rho_{\xi0}+\mathcal C_\xi\), \(\dot c_\xi=\dot{\mathcal C}_\xi/J_\xi\), \(\partial_t\rho_\xi+\nabla\cdot(\rho_\xi\mathbf v_\xi)=\dot c_\xi\). A current source is not the derivative of a current accumulated density unless derived. |
| MM:180–225, `phase_mass_fraction`, `phase_partial_density_representation`, `volume_fraction_constraint` | Inherited: \(\rho_\xi=\phi_\xi\bar\rho_\xi\), \(\sum_\xi\phi_\xi=1\). Intrinsic \(\bar\rho\), partial \(\rho\), and reference \(J\rho\) densities are different quantities. |
| MM:242–291, `unified_stoich_current`, `spatial_mass_4` | Specialized: \(\dot c_\xi=\sum_m\nu_{\xi(m)}r_{(m)}\), \(\sum_\xi\nu_{\xi(m)}=0\). Stoichiometry is mass-based or molar coefficients multiplied by molecular mass. No reaction stoichiometry was supplied by the request. |
| MM:578–602, `averaged_relative_flux_sum`, `separate_relative_flux_sum_closure` | With one component, the combined within-phase relative flux vanishes. Under the parent's stronger separately zero-sum constitutive split, each molecular-diffusion and dispersion flux vanishes. Bulk g/w flow relative to the skeleton remains. |
| MC:26–35, `common_solid_skeleton_motion`; MC:63–131, `MC_skeleton_rate_convention`, `MC_skeleton_phase_mass_balance` | Inherited: \(\mathbf v_A=\mathbf v_B=\mathbf v_{\mathcal S}\), \(F_A=F_B=F\), \(J_A=J_B=J\). Fluids retain their own phase trajectories and accelerations. |
| PB:374–423, `solid_reference_fluid_component_balance`, `solid_reference_solid_component_balance` | Specialized: \(\partial_t(J\phi_f\bar\rho_f)+\operatorname{Div}W_f=J\dot c_f\), \(f=g,w\); \(\partial_t(J\phi_s\bar\rho_s)=J\dot c_s\), \(s=A,B\). The J in these mesh balances is the skeleton J, not the fluid phase Jacobian. |
| PB:19–35,294–357, `relative_mass_flux_definition`, `reference_relative_mass_flux`, `solid_reference_flux_divergence` | Inherited: \(w_f=\rho_f(v_f-v_{\mathcal S})\), \(W_f=JF^{-1}w_f\); \(\nabla_x=F^{-T}\nabla_X\), \(J\operatorname{div}_xw_f=\operatorname{Div}_XW_f\). These are mass fluxes, not volumetric Darcy velocities. |
| VP:39–100, `vp_principle`, `T_def`, `U_def`, `W_def`, `C1_def`–`C4_def` | Inherited action sign and work conventions: \(\delta\int(T-U)dt+\int(\delta W+\sum\delta C_k)dt=0\). C3 is redundant after setting every \(\eta=1\). C1, four phase mass constraints C2, and the one insertion constraint C4 remain. Damage adds a coordinate/microforce-work block, not a mass constraint. |
| VP:222–247, `bd128_mod2`, `bd128_mod`; VP:317–344, `deltaU_uniform`, `var_cauchy_def` | Current-density weighted phase energy and its transported measure variation. The single-prime stress is a derivative at fixed intrinsic density. Gradient damage requires additional variations before this stress can be reused. |
| VP:893–935, `phase_pressure_storage`, `phase_pressure_all`, `el_lambda`; MC:2306–2461, `MC_phase_pressure_definitions`, `MC_volume_fraction_restrictions` | In the unextended neutral model, \(\pi_\xi=\phi_\xi\bar p_\xi\), \(\bar p_\xi=\bar\rho_\xi^2\psi_{\xi,\bar\rho_\xi}\), \(\bar p_A=\bar p_B=\bar p_E=-\lambda\). Damage or cross-phase energy with explicit fraction dependence requires re-collecting the density and fraction coefficients. |
| VP:354–495, `fluid_saturation_definitions`, `primitive_gamma_derivatives`, `pc_def`; VP:1030–1078, `equivalent_pore_pressure_capillary_relation` | Retained two-fluid capillarity: \(\phi=\phi_g+\phi_w\), \(S_f=\phi_f/\phi\), \(S_g+S_w=1\), \(\gamma_f=\gamma+\gamma_{,S_f}-\sum_hS_h\gamma_{,S_h}\). Neutral \(p_E=S_gp_g+S_wp_w-\gamma\), not simply the saturation-weighted pressure. |
| VP:1164–1188, `el_conversion_component`; MC:2828–2939, `MC_transfer_work_full_recovery`, `MC_transfer_work_reference_normalization`, `MC_admissible_conversion_component` | Retain one \(\tau\), all phase stationarity equations, and algebraic L recovery. The selected parent normalization gives \(D_{\mathcal S}\tau/Dt=|v_{\mathcal S}|^2/2\); the legacy incompressible A-phase transfer law is not this parent law. |
| VP:1190–1234, `el_momentum_uniform`, `phase_natural_traction`; VP:1242–1392, `el_mom_f_dynamic_capillary`, `fluid_natural_traction` | Retained conversion momentum \(\dot c_\xi(\nabla\tau-v_\xi)\). Fluid pressure force is \(-\phi_f\nabla\bar p_f\) in the neutral case. A/B common virtual motion gives their summed skeleton balance; separate constraint reactions require an explicit allocation. |
| MC:4936–5280, `MC_overall_momentum_nonlinear_biot`, `overall_natural_traction`; PB:448–486, `solid_reference_overall_momentum` | Overall momentum retains conversion kinetic insertion, and capillary temperature/history/dynamic-lag force terms if their states are retained. \(\sum\dot c_\xi=0\) cancels the common \(\nabla\tau\) sum, not generally \(-\sum\dot c_\xi v_\xi\). |
| PB:41–159, `fluid_phase_interaction_law`, `relative_flux_linear_system`, `modified_relative_flux_permeability` | The chosen drag closure yields resistance \(\phi_f^2\mu_f^{visc}\kappa_f^{-1}+\dot c_fI\). SPD permeability establishes drag dissipation, not nonsingularity or positive definiteness of this shifted resistance. Damage-dependent permeability must retain these separate checks. |
| MC:978–1071, `MC_energy_balance`; MC:1398–1625, `MC_entropy_inequality`, `MC_reduced_entropy_inequality` | Use these energy and entropy statements, including phase convection, source-carried storage, transfer work, constraint power, and interphase supplies. Adding a gradient state requires microstress power and boundary energy flux, not only an extra residual term. |
| MC:3325–3485, `true_plastic_driving_stress_definition`, `MC_residual_dissipation`; MC:3982–4024, `MC_interaction_energy_conservation`, `MC_mechanical_interaction_admissibility` | Preserve the combined thermodynamic inequality. Mechanical interaction satisfies \(\sum_\xi[(\rho_\xi e_\xi^{int})_{mech}+b_\xi\cdot v_\xi]=0\), while its temperature-weighted heating must be nonnegative. Force cancellation alone is insufficient. |

## 4. Reference energy and insertion work: a controlling distinction

The selected parent uses

\[
U_{mat}=\sum_\xi\int_{\mathcal B}\rho_\xi\psi_\xi\,dv
=\sum_\xi\int_{\mathcal B_{\xi0}}
(\rho_{\xi0}+\mathcal C_\xi)\psi_\xi\,dV_\xi.
\]

Its phase reference mass weight is the **current accumulated material
measure**, not an immutable initial weight. This is explicit in VP:222–247
and MM:499–507. On the common skeleton reference, a solid contribution is
\(m_s\psi_s\), with \(m_s=J\phi_s\bar\rho_s\). Pulling a fluid integral to
the solid mesh uses \(J\rho_f\); that is not an assertion that the fluid
accumulation is attached to the solid trajectory.

The interfacial energy is \(\phi\gamma\) per current mixture volume, with
\(\gamma\) per current pore-fluid volume (MC:503–509). Electrical enthalpy,
if kept, is \(\phi_\xi\omega_\xi^+\), with \(\omega_\xi^+\) per current
phase volume. These have different weights and cannot be interchanged with
mass-specific \(\psi_\xi\).

VP:105–122 explicitly pairs the stored-energy product-rule term
\(-\psi_\xi\delta\mathcal C_\xi/J_\xi\) with
\(+(\psi_\xi+L_\xi)\delta\mathcal C_\xi/J_\xi\) in virtual work. Their sum
is \(L_\xi\delta\mathcal C_\xi/J_\xi\). The cancellation does not remove
\(\rho_\xi\delta\psi_\xi\), nor does it imply zero chemical dissipation.
The first-law balance contains \(-L_\xi\dot c_\xi\) (MC:1046–1050);
source-carried energy and entropy restore
\(-(\psi_\xi+L_\xi)\dot c_\xi/\theta_\xi\) in the reduced entropy
inequality (MC:1493–1498). This is the complete required convention chain.

For the single-component unextended phase,
\(\hat\mu_\xi=\psi_\xi+\bar p_\xi/\bar\rho_\xi\) in the neutral case,
at the parent's specified held-fixed kinematics. CP:10–27 and 172–263 show
why composition-dependent stress-free maps must be included in a total mass
derivative. MC:2852–2863 gives

\[
L_\xi=\hat\mu_\xi-\psi_\xi+D_\xi\tau/Dt-|v_\xi|^2/2.
\]

The normalization at MC:2870–2906 is constitutive selection, not a consequence
that every possible transfer convention must share. Preserve that selection
when specializing the stated parent. TS:297–312 gives the corresponding
initial gauge \(\tau(x,0)=0\). A local skeleton evolution law needs initial
data; it does not acquire a diffusive facet flux just because \(\nabla\tau\)
appears in the fluid momentum law.

At common temperature, the reaction power remains

\[
\frac{r_{(m)}}{\theta}
\left[\mathcal A_{(m)}-
\sum_\xi\nu_{\xi(m)}(D_\xi\tau/Dt-|v_\xi|^2/2)\right],
\qquad \mathcal A_{(m)}=-\sum_\xi\nu_{\xi(m)}\hat\mu_\xi.
\]

This is MC:3158–3190, `MC_reaction_power_local_thermal_equilibrium`.
For reactions transferring mass among A, B, g, w the phase offsets generally
do not cancel. A kinetic law based only on traditional chemical affinity
requires a justified reduction. MC:3647–3662 closes the full weighted force.

## 5. Intrinsic compressibility and solid distension

For each \(s=A,B\), inherit MC:234–391:

\[
F=A_s\bar F_s,\quad J=a_s\bar J_s,\quad
\bar J_s\bar\rho_s=\bar\rho_{s0},\quad
a_s\phi_s\bar\rho_{s0}=\phi_{s0}\bar\rho_{s0}+\mathcal C_s,
\]

\[
\frac{D_{\mathcal S}a_s/Dt}{a_s}
=\operatorname{div}v_{\mathcal S}
+\frac{D_{\mathcal S}\bar\rho_s/Dt}{\bar\rho_s}.
\]

The labels are `MC_solid_distension_decomposition`,
`MC_solid_true_mass_conservation`, `MC_solid_distension_mass_relation`, and
`MC_solid_distension_evolution`. The true mass relation is an explicitly
adopted parent kinematic convention: conversion is allocated through
distension. It is **not** intrinsic incompressibility. Setting \(\bar J_s=1\)
or \(a_s=J\) would impose the old incompressible limit. Likewise
\(a_s\phi_s=\phi_{s0}\) holds only in the conversion-free case, not in a
reacting compressible solid.

The determinant relation fixes only volumetric distension. General anisotropic
\(A_s\) still needs a consistent constitutive treatment. A scalar distension
specialization is available at MC:5856–5925:
\(A_s=a_s^{1/3}I\), \(\bar F_s=a_s^{-1/3}F\), with the *trace* restriction
\(\operatorname{tr}\sigma_s'/3=\rho_s a_s^e\psi_{s,a_s^e}\).
It does not justify imposing the full tensor-distension restriction on an
arbitrary scalar-distension energy.

The parent reversible restrictions are compatibility conditions on the
chosen energy, not automatic identities for every function of its arguments:
MC:2346–2400 supplies both `MC_solid_stress_definition` and
`MC_distension_force_definition`. For the undamaged tensor case,

\[
\sigma_s'=A_s^{-T}\rho_s\psi_{s,\bar F_s^e}
(\bar F_s^e)^TA_s^T
=\rho_s\psi_{s,A_s^e}(A_s^e)^T.
\]

A proposed compressible base energy must satisfy the applicable version, or
the derivation must explicitly change the admissible-rate/kinematic space.
For example, an energy independent of scalar \(a_s^e\) can satisfy the scalar
restriction only when its single-prime stress has zero trace; an arbitrary
volumetric elastic energy cannot be added while retaining that claim.
This is a constructive constitutive gate, not a proof that no admissible
energy exists.

The pressure-path Legendre construction at MC:4582–4926 uses
\(\widetilde\psi_s=\psi_s+\omega_s^+\bar v_s+p_E\bar v_s\), with
\(\bar v_s=1/\bar\rho_s\). Its Biot coefficient is

\[
\bar B_s=1-\frac{a_s}{\bar v_{s0}}
\left.\frac{\partial\bar v_s}{\partial J}\right|_{p_E,\theta,\eta,E},
\qquad
\sigma_s'=\sigma_s''+\phi_s(1-\bar B_s)p_EI.
\]

The derivative is along a specified equilibrated volume path; it is not the
same derivative as fixed intrinsic density. Damage, evolving composition,
and a gradient metric enlarge the held-fixed list and may alter that path.
Do not import a constant Biot coefficient or an independent porosity-storage
tangent and call it derived. CT:828–857 expressly labels the familiar
storage tangent as an additional reciprocity/integrability assumption.

There is also a source boundary-power distinction that must remain visible.
MC:5197–5235 places \(\sigma''-Bp_EI+E\otimes d\) under the bulk
momentum divergence, whereas MC:5247–5280 gives the summed natural traction
\([\sigma''-Bp_EI+E\otimes d-\phi\gamma I]n\). The extra
\(-\phi\gamma I\) is explicitly identified at MC:5283–5287. A candidate
cannot simply equate its boundary traction with the tensor under that bulk
divergence when capillary storage is retained. Carry the exact parent virtual
boundary work and independently audit the integrated force/power identity,
including the allocation of unresolved interface work. This report records
the actual distinction; it does not assert that removing the term, adding it
to the bulk stress, or inventing an extra interface force is the valid repair.
The distinction disappears in the declared \(\gamma=0\) specialization.

## 6. What the plasticity analogy does and does not establish

The parent has two distinct constructions:

1. General phase energy depending on composition, MC:476–495,
   `MC_solid_general_free_energy`.
2. Optional additive component energy
   \(\psi_s=\sum_\alpha\eta_s^\alpha\psi_s^\alpha\), MC:5313–5425,
   `MC_additive_free_energy`, with component volume/mass conversion
   \(\eta_s^\alpha=\phi_s^\alpha\bar\rho_s^\alpha/\bar\rho_s\).

MC:5456–5492 says explicitly that additive energy does **not** give independent
component plastic flows: one composition-dependent phase mobility acts on the
common phase plastic rate. MC:3912–3977 explains that these uncoupled
nonnegative mobilities are sufficient closures; combined nonnegative power
is the broader restriction.

The valid fracture analogy is therefore: derive the common internal-variable
power from the *total chosen free energy*, then choose an admissible common
damage kinetics. The analogy does not derive an arithmetic toughness average,
a degradation function, a tension/compression split, a crack-length scale,
or a particular phase-field dissipation. Those remain constitutive choices.

There is an important indexing difference. A and B here are two pure phases,
not two components \(\alpha\) inside one multicomponent parent solid phase.
With \(\eta_A=\eta_B=1\), the old within-phase composition directions have
vanished. A common-solid composition variable, for example

\[
c=\frac{\rho_B}{\rho_A+\rho_B}
=\frac{m_B}{m_A+m_B},\qquad \rho_S=\rho_A+\rho_B,
\]

is an **explicit cross-phase extension**. It is not \(\eta_s^\alpha\) with
a changed name. Alternatively one could homogenize A/B into one two-component
solid, but that changes the four-phase representation and requires a derived
map of stresses, volumes, kinematics, and chemical potentials. It cannot be
silently used to avoid the cross-phase derivatives.

For the displayed mass fraction, common solid motion gives exactly

\[
\dot c=\frac{(1-c)\dot c_B-c\dot c_A}{\rho_S},\quad
\frac{\partial c}{\partial\rho_A}=-\frac{c}{\rho_S},\quad
\frac{\partial c}{\partial\rho_B}=\frac{1-c}{\rho_S}.
\]

On the left, the dot on the newly defined composition means its
skeleton-following derivative; the parent source symbols \(\dot c_A,\dot c_B\)
on the right remain phase mass-production rates. A final manuscript should use
distinct typography or a different composition symbol to avoid this collision.
In reference mass coordinates the same partials hold with \(\rho\) replaced
by \(m\). A solid **volume** fraction
\(v=\phi_B/(\phi_A+\phi_B)\) is different:

\[
v=\frac{c/\bar\rho_B}{(1-c)/\bar\rho_A+c/\bar\rho_B}.
\]

Under intrinsic compressibility, volume-based mixing introduces density
derivatives even at fixed solid mass composition.

## 7. Required damage extension: common derivational structure

Let \(q=\nabla_Xd\) on the common solid reference and, if a spatial crack
metric is selected, \(z=\nabla_xd=F^{-T}q\). Define one total referential
stored energy density \(\mathcal E_0\) before taking derivatives. Every term
must state whether it is per phase mass, phase volume, current mixture
volume, or reference mixture volume. The parent material part pulls back as
\(\sum_\xi J\rho_\xi\psi_\xi\); do not replace its solid factors by fixed
initial masses.

At fixed non-damage states the energetic microforce and microstress are

\[
\partial_d\mathcal E_0,\qquad
\Xi_0=\partial_q\mathcal E_0.
\]

Integration by parts supplies
\(\partial_d\mathcal E_0-\operatorname{Div}\Xi_0\) and boundary work
\((\Xi_0\cdot N)\delta d\). Thus Hamilton--d'Alembert with an explicitly
signed external microforce \(b_d\) and dissipative resistance \(R\) gives
the schematic microforce balance

\[
\partial_d\mathcal E_0-\operatorname{Div}\Xi_0+R-b_d=0,
\qquad \Xi_0\cdot N=t_d
\]

where the boundary and source signs are fixed by declaring external virtual
work \(\int b_d\delta d+\int t_d\delta d\). These equations are extension
identities, **not equations quoted from the parent**. They require the same
microforce power and flux in the first-law/entropy calculation. At fixed
reference coordinates, \(\partial_tq=\nabla_X\partial_td\), and after the
reversible derivative identifications the new dissipation is
\(R\partial_td\ge0\). An admissible example for growing damage is
\(R=\eta_d\partial_td+N_{[0,\infty)}(\partial_td)\),
\(\eta_d\ge0\), with a separately stated constraint \(0\le d\le1\).
The normal-cone inclusion is preferable to setting the energetic damage
coefficient to zero when irreversibility is active. A history-field
approximation requires its own energetic justification.

For spatial gradients,

\[
\frac{D_{\mathcal S}z}{Dt}
=\nabla_x\frac{D_{\mathcal S}d}{Dt}-(\nabla_xv_{\mathcal S})^Tz.
\]

Consequently \(-z\otimes\partial_zf\) contributes to the stress power for a
current energy density \(f\), together with volume and density terms set by
the normalization. One cannot insert \(|\nabla_Xd|^2\) in place of
\(|F^{-T}\nabla_Xd|^2\) and call it an equivalent pullback. They are distinct
reference- versus current-metric constitutive models. Either may be chosen,
but must be identified and verified.

A useful exact derivative check for a *damage contribution* written
\(\mathcal E_{0d}=J f(\{m_i/J\},F^{-T}q,d)\), with no other explicit F
dependence and all other arguments fixed, is

\[
\partial_F\mathcal E_{0d}
=J\left[\left(f-\sum_i\rho_i f_{,\rho_i}\right)I
-z\otimes f_{,z}\right]F^{-T}.
\]

It is not the full constrained parent stress: dependence through phase
fractions, distension, thermal maps, or an explicit elastic F argument must
be added. It shows why initial-state or fixed-J checks alone miss finite-
deformation stress errors. The spatial microstress is pulled back through
\(\Xi_0=JF^{-1}f_{,z}\) for this representation.

The Coleman--Noll extension must collect at least: elastic true-deformation
and distension rates; intrinsic-density rates; independent fraction rates;
solid composition/source rates; temperature rates if retained; damage and
damage-gradient rates; reaction progress; fluid relative motion/interactions;
and any retained plastic/capillary history rates. The source's observer
conversion at MC:1629–1677 is a rate identity, not permission to discard a
damage gradient advected at a different phase velocity. A skeleton-attached
crack field shared with a moving fluid requires an explicit relative-advection
power calculation if fluid free energy depends on it.

## 8. Model I: constituent-specific degradation and fracture energies

For a shared physical crack field, an admissible *representation to be
completed constitutively* is

\[
\mathcal E_{0S}^{I}
=\sum_{s=A,B}m_s\left[
g_s(d)\psi_s^+(\mathcal X_s)+\psi_s^-(\mathcal X_s)
+\chi_s(\mathcal X_s,d,q)\right].
\]

Here \(\psi_s^\pm\) designate a declared degradable/nondegradable energy
split, not a parent-imposed spectral split. \(\chi_s\) must have energy-per-
mass units. Its toughness normalization must be explicit. Fluid Helmholtz
storage remains compressible and may be independent of d. Setting
\(g_g=g_w=1\), with no fluid fracture-surface energy, is a physically clear
baseline; four phases do not imply four brittle toughnesses.

At fixed m and other states, the shared microstress and energetic force are
the **sums**

\[
\Xi_0^I=\sum_s m_s\chi_{s,q},\qquad
\mathcal E_{0S,d}^I=\sum_s m_s
\left[g_s'(d)\psi_s^++\chi_{s,d}\right].
\]

If \(\chi_s\) also contains a state-dependent crack metric or other damage
dependence, retain it. The divergence of the sum carries gradients of m,
toughness, length scale, and metric. Replacing it by a frozen coefficient
times \(\Delta d\) loses terms in reacting, heterogeneous material.

For example, if a physical phase-volume crack density is chosen as
\(f_s^{frac}=\phi_sG_{cs}\Gamma_s(d,z)\), then
\(\chi_s=G_{cs}\Gamma_s/\bar\rho_s\). With density-independent
\(G_{cs},\Gamma_s\), its partial thermodynamic pressure contribution is
\(-G_{cs}\Gamma_s\), and its fixed-phase-volume mass-potential contribution
is zero: \(\chi_s+\bar\rho_s\chi_{s,\bar\rho_s}=0\).
Conversely \(\chi_s=G_{cs}\Gamma_s/\bar\rho_{s0}\) is a distinct mass-
weighted constitutive choice with different pressure and mass derivatives.
The difference is not repaired by changing a label on Gc. This simple
calculation demonstrates why fracture weights must be selected before any
mixture rule or reaction affinity is derived.

Every solid stress, pressure, transfer potential and reaction force uses the
damage-extended energy. Differentiating only \(g_s\psi_s^+\) for stress but
leaving an undegraded pressure or mass derivative is consistent only if the
chosen split proves that result. Any stress-free map or length scale that
depends on density, composition, temperature, or damage adds its chain terms.

If the intended alternative is genuinely independent \(d_A,d_B\), introduce
two gradient arguments, two microforce balances, two boundary partitions, and
two irreversibility conditions. The sum then supplies total stress and
dissipation but does not reduce to one damage equation. Enforcing
\(d_A=d_B=d\) is a constraint reduction: sum the microforces under the
common virtual variation. Setting both independent balances to zero after
tying their fields would generally overconstrain the shared-field model.

## 9. Model II: one composition-dependent solid degradation and fracture law

Retain four phase masses while defining c as in Section 6. A clear general
referential form is

\[
\mathcal E_{0S}^{II}
=g(d,c)\mathcal E_{0S}^+
+\mathcal E_{0S}^-
+K(c,\text{other states})\Gamma(d,q,\text{metric states}).
\]

K includes **both** the physical toughness and its reference/phase-volume
weight; the notation does not assume K is Gc. State the units and whether
length scale and metric also depend on c. This form exhibits the common
solid response suggested by the parent's common plastic mobility, without
collapsing A/B masses or imposing an unproved mixture interpolation.

Required derivatives include

\[
\mathcal E_{0,d}=g_{,d}\mathcal E_{0S}^++K\Gamma_{,d},\quad
\mathcal E_{0,q}=K\Gamma_{,q},
\]

\[
\mathcal E_{0,c}=g_{,c}\mathcal E_{0S}^+
+g\mathcal E_{0S,c}^+
+\mathcal E_{0S,c}^-
+K_{,c}\Gamma+K\Gamma_{,c},
\]

with extra q/d derivatives if the elastic split itself has those arguments.
For every primitive state y, the full chain rule contains
\(\mathcal E_{0,c}c_{,y}\); do not take a fixed-c derivative and then use
it as a fixed-mass or fixed-volume derivative. In particular the composition
contributions to mass conjugates at fixed F and other reference masses are

\[
(\partial_{m_A}\mathcal E_0)_{comp}
=-\frac{c}{m_A+m_B}\mathcal E_{0,c},\quad
(\partial_{m_B}\mathcal E_0)_{comp}
=\frac{1-c}{m_A+m_B}\mathcal E_{0,c}.
\]

Their difference is \(\mathcal E_{0,c}/(m_A+m_B)\), and it contributes to
reaction driving forces. The total derivatives also include direct mass
weights and intrinsic-density responses. For the special current energy
\(f=\rho_S\Psi(c)\), the exact conjugates are
\(\mu_A=\Psi-c\Psi_c\),
\(\mu_B=\Psi+(1-c)\Psi_c\). This illustrates the missing term when Gc or
g is updated after a reaction step without corresponding chemical work.
It does not replace the parent's full constrained potential construction.

The divergence
\(\operatorname{Div}[K\Gamma_q]\) contains
\(K_c\nabla_Xc\cdot\Gamma_q\) and gradients of every other state-dependent
coefficient. Mixed tangent blocks must include \(g_{dc}\), \(K_c\),
\(\Gamma_{qc}\), deformation-gradient metric derivatives, and any
stress-free-map derivatives. If \(c\) is a mass ratio then its common-J
derivative at fixed m is zero, but it is not constant under independent
phase-density changes. If c is chosen as a volume ratio, density and
distension dependencies also enter through the mass-to-volume map.

The cross-phase coupling changes the derivative of *total* storage under
each phase insertion. The parent phase-local Euler identity cannot be
reused without deriving its replacement. Two legitimate derivation routes
are to eliminate c and differentiate total storage in the original phase
variables, or introduce c with its defining constraint and retain the
additional multiplier until the collected equations are reduced. Both must
recover the insertion-work partition and selected tau normalization, or
explicitly identify any required, authorized extension of that partition.
Assigning a common fracture energy arbitrarily to both \(\psi_A\) and
\(\psi_B\) without checking total derivatives is not sufficient.

## 10. Required findings and candidate gates

The following are preparatory requirements, not findings against a candidate
that has not yet been supplied.

| ID | Required resolution before a fidelity clearance |
|---|---|
| PS-01 — action/storage | Declare the current-density parent action and positive insertion supply \(\psi+L\); show the cancellation and the complete first-law/entropy chain with damage included. No fixed-initial-mass replacement without an explicit equivalence map. |
| PS-02 — phase/composition | Keep four phase masses. Define common solid composition separately from the absent within-phase composition coordinates and retain its full source, density, and fraction derivatives. |
| PS-03 — toughness measure | Select and dimension every fracture weight and crack metric. The parent does not choose these. Distinguish phase-volume, mixture-volume, and mass-weighted toughness and state fluid damage meaning. |
| PS-04 — compression/distension | Preserve \(\bar J_s\bar\rho_s=\bar\rho_{s0}\) with evolving \(\bar\rho_s\), and reaction-dependent distension. Exhibit a base energy satisfying the applicable stress/distension compatibility conditions. |
| PS-05 — common variations | Derive one shared damage microforce from the sum, and the aggregate A/B momentum from common motion. Do not overconstrain tied fields by independent constituent equations. |
| PS-06 — transfer closure | Retain parent L recovery, one tau field, and the selected normalization. Re-derive the Euler identity and insertion coefficients when cross-phase composition is added; do not graft the legacy tau law. |
| PS-07 — total dissipation | Check reaction offsets, drag heating, capillary and fracture storage, and microforce boundary power together. Nonnegative damage mobility or drag alone does not certify the full model. |
| PS-08 — active phases | State an active-phase scope with positive masses/fractions, or derive an appearance/disappearance extension. Parent TS and introduction assume active phases; \(c=m_B/(m_A+m_B)\), \(S_f\), C2 denominators, and L recovery are singular on different boundaries. Initially absent B cannot be handled by dividing by its initial bulk density. |
| PS-09 — constitutive data | Supply or explicitly leave symbolic the actual reaction stoichiometry, EOS for all four phases, elastic/distension law, toughness/degradation/length choices, kinetics, permeabilities, and boundary/initial conditions. These are underdetermined by the parent and request, not uniquely derivable mixture rules. |
| PS-10 — capillary traction | Preserve and examine the distinct bulk momentum tensor and summed natural traction at MC:5197–5287. If capillarity remains, demonstrate the corresponding integrated momentum and power accounting before claiming the candidate's boundary-value formulation is source-faithful. |

No demonstrable obstruction to *all* possible source-faithful fracture
extensions was established. The genuine current obstruction to a fidelity
clearance is that no concrete energy normalization, damage variation space,
cross-phase insertion derivation, or manuscript candidate has yet been
audited. The gates above describe what a constructive derivation must supply.
They must not be relabeled as a completed scientific review.

## 11. Local algebra and verification targets

On 2026-10-26, `python3` with SymPy independently checked:

- the two partial derivatives of a solid mass ratio;
- its source-driven rate with cancellation of common volumetric dilution;
- Euler homogeneity for \((\rho_A+\rho_B)\Psi(c)\);
- the pressure and fixed-phase-volume mass-potential contributions of
  \(G_c\Gamma/\bar\rho\).

All four checks returned the identities reported above. No simulation,
manuscript build, convergence study, calibration, or global thermodynamic
compatibility claim follows from these local checks.

For a candidate, the minimum useful tests are: mass and volume accounting at
nonzero reaction and finite J; finite-difference derivatives of one declared
total energy with respect to F, phase masses, densities, d and its gradient;
reaction-composition power including Gc and g derivatives; equivalence of
reference and spatial gradient formulations for the *same* metric choice;
microforce boundary power and irreversibility; reduction to the parent at
undamaged zero-gradient state; pure-A and pure-B active-phase limits; recovery
of Model I from Model II only under explicitly sufficient interpolation
conditions; and the neutral, no-reaction single-solid/single-fluid limit with
the parent's stated storage assumptions.

Finally, freeze this parent source closure with the candidate. A subsequent
independent reviewer must compare each candidate block to the exact sources,
including derivative conventions and all PS findings. This preparatory audit
provides no acceptance vote and no final source-fidelity verdict.
