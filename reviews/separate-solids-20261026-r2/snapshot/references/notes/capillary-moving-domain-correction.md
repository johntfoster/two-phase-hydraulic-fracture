# Moving-domain capillary correction: four pure compressible phases

Date: 2026-10-26. This constructive audit follows PS-10 and preserves
`capillary-boundary-power-audit.md` unchanged. It is not manuscript acceptance
or a candidate-fidelity clearance. The only new file is this report.

## 1. Result and scope

For the neutral, isothermal, elastic, equilibrium-capillary branch, a
functional-preserving correction closes the **local bulk momentum, extensive
energy, and entropy identities**, including arbitrary fluid relative
velocities and mass-conserving conversion. The correction keeps

\[
U_\gamma=\int_{V(t)}\phi\gamma\,dv
=\int_{V_0}J\phi\gamma\,dV_0,
\qquad V(t)=\chi_{\mathcal S}(V_0,t). \tag{C1}
\]

The capillary energy is unchanged; its current domain follows the skeleton.
The recipient storage/insertion convention and parent transfer-potential
normalization are also unchanged. The correction requires all of the following:

1. Retain the domain-transport term in the capillary variation. It adds
   \(+\phi\gamma n\) to the aggregate skeleton mechanical traction and leaves
   the local phase pressure-gradient equations unchanged.
2. Use conservative skeleton-volume rates of interfacial internal energy and
   entropy, together with the reversible capillary compression power
   \(\phi\gamma\operatorname{div}v_{\mathcal S}\). This pair leaves the
   fraction and pressure restrictions unchanged.
3. In the parent thermal energy balance, use **phase-following** intrinsic-
   density rates for the pressure/density work. The printed skeleton rate
   misses a nonzero relative-advection contribution. This second correction
   is independently necessary when fluids move relative to the skeleton; it
   cannot be replaced by the parent's stated observer-reassembly argument.

No new empirical interfacial force, transfer potential, or capillary energy
flux is needed for the local identities in this branch. The reversible
phase-fraction forces below follow directly from the existing pressure forces
and the capillary chain rule. Their power must be retained.

There is a boundary qualification. The corrected **mechanical** phase
tractions and the physical throughflow energy/momentum ledger are determined
below. A Hamilton variational problem allowing arbitrary independent normal
fluid-map variations on an open skeleton boundary also needs the ordinary
material/reservoir boundary-work ensemble. The parent's constituent-attached
transport identity does not specify that ensemble for a moving skeleton
control region. This report does not claim a complete open-boundary action
principle from the capillary correction alone. Closed material boundaries, or
an explicitly supplied open-system reservoir ensemble, avoid this ambiguity.

## 2. Source authority and retained state

The controlling parent is the 18-file snapshot at
`references/parent-theory`, revision
`b0610a4f520de54bd164d345e6654a8b206ba376`. All 18 SHA-256 values in
`provenance/parent-theory.json` matched before this continuation. The prior
report's preserved SHA-256 is
`a9f5c6b95bbe82f6200e3a0967b1a91574f728f3f8ef56ea112015c1a69195cf`.
The source contexts and macros were read in the preceding audit, and the
transfer-work, observer-reassembly, interaction, and energy-cancellation
contexts were reread here.

Abbreviations **VP**, **MC**, **MM**, and **TS** denote the parent's
`sections/virtual_power_derivation.tex`, `sections/multicomponent_solids.tex`,
`sections/material_mass.tex`, and `sections/technical_setting.tex`.

There are four single-component phases \(A,B,g,w\). Put
\(\mathcal S=\{A,B\}\), \(\mathcal F=\{g,w\}\),
\(\phi_S=\phi_A+\phi_B\), \(\phi=\phi_g+\phi_w\), and
\(S_f=\phi_f/\phi\). All active fractions and intrinsic densities are
positive; \(\rho_\xi=\phi_\xi\bar\rho_\xi\) is the partial mass density.
The solid phases have common motion \(v_A=v_B=v_S\), deformation gradient
\(F\), and Jacobian \(J\). Set

\[
D_S=\partial_t+v_S\cdot\nabla,\qquad
D_\xi=D_S+u_\xi\cdot\nabla,\qquad
u_\xi=v_\xi-v_S. \tag{C2}
\]

Write \(c_\xi\) for the parent's *rate* \(\dot c_\xi\) in this report,
not its accumulated conversion. It obeys

\[
\partial_t\rho_\xi+\operatorname{div}(\rho_\xi v_\xi)=c_\xi,
\qquad \sum_\xi c_\xi=0. \tag{C3}
\]

No particular stoichiometry or kinetic law is assumed. The algebra permits
any rates satisfying (C3); admissibility imposes a dissipation restriction.
No intrinsic-incompressibility condition is used.

Let \(\psi_\xi\) denote the parent mass-specific Helmholtz energy in its
elastic specialization. The needed local derivative identities are

\[
\rho_\xi D_\xi\psi_\xi
=\sigma_\xi':\nabla v_\xi
+\phi_\xi\frac{\bar p_\xi}{\bar\rho_\xi}D_\xi\bar\rho_\xi,
\qquad
\bar p_\xi=\bar\rho_\xi^2\psi_{\xi,\bar\rho_\xi},\quad
\sigma_f'=0. \tag{C4}
\]

For the solids, (C4) presumes an elastic energy satisfying the parent's
stress/distension compatibility requirements. It does not prove that an
arbitrary proposed solid EOS and elastic law meet those requirements.
Thermal derivatives are suppressed because \(\theta=\theta_0\) is constant.
Specific entropies and internal energies can still be recovered from a smooth
thermal extension, \(s_\xi=-\psi_{\xi,\theta}\),
\(e_\xi=\psi_\xi+\theta_0s_\xi\).

Define, only as audit shorthand,

\[
q=\phi\gamma(S_g,S_w;\theta_0),\qquad
q_u=\phi u_\gamma,\qquad q_s=\phi s_\gamma,\qquad
q_u=q+\theta_0q_s. \tag{C5}
\]

Scalar \(q\) is capillary Helmholtz energy per current mixture volume,
not the vector heat flux. The equilibrium parent restrictions are

\[
\gamma_f=\frac{\partial q}{\partial\phi_f},\quad
\sum_f\phi_f\gamma_f=q,\quad
\bar p_A=\bar p_B=\bar p_E,\quad
\bar p_f=\bar p_E+\gamma_f. \tag{C6}
\]

At constant temperature without history,

\[
\nabla q=\sum_f\gamma_f\nabla\phi_f,\qquad
D_Sq=\sum_f\gamma_fD_S\phi_f. \tag{C7}
\]

These are exact consequences of VP `primitive_gamma_derivatives` and
`equivalent_pore_pressure_capillary_relation`, not new mixing laws.

## 3. Independent coordinate variation and mechanical tractions

Let \(w_S=\delta x_A=\delta x_B\) be the common solid coordinate variation,
and let \(w_g,w_w\) be separate fluid coordinate variations. Let
\(\delta_\xi\phi_\xi\) denote the phase-carried scalar increment; its
Eulerian increment is
\(\delta\phi_\xi|_x=\delta_\xi\phi_\xi-w_\xi\cdot\nabla\phi_\xi\).
The exact capillary variation on the skeleton domain is

\[
\delta U_\gamma
=\int_V\sum_f\gamma_f\left(
\delta_f\phi_f-w_f\cdot\nabla\phi_f\right)dv
+\int_{\partial V}q\,w_S\cdot n\,da. \tag{C8}
\]

The first integral is VP `deltaU_fg`. The second is differentiation of the
domain in the **same** integral (C1). Equivalently it is
\(\int_V[q\operatorname{div}w_S+\nabla q\cdot w_S]dv\).
After integration by parts its two bulk solid terms cancel. Thus it adds
no solid bulk force. Its negative sign in \(T-U\) changes the solid boundary
coefficient by \(-qn\). The fluid-coordinate bulk coefficients remain
\(+\gamma_f\nabla\phi_f\); the direct fraction coefficients remain
\(-\gamma_f\). Therefore the parent pressure reconstruction (C6) is
unchanged. A domain term in the volume constraint is proportional to
\(\sum\phi_\xi-1\) and vanishes on admissible states.

With the parent's other local coordinate variations and the transfer relation
retained, the independent solid aggregate and fluid equations are

\[
\begin{split}
\rho_S a_S={}&\operatorname{div}\sigma_S'
-\phi_S\nabla\bar p_E+\rho_Sg+b_S
+c_S(\nabla\tau-v_S),\\
\rho_fa_f={}&-\phi_f\nabla\bar p_f+\rho_fg+b_f
+c_f(\nabla\tau-v_f),\qquad f=g,w,
\end{split} \tag{C9}
\]

where \(\rho_S=\rho_A+\rho_B\), \(c_S=c_A+c_B\), and
\(\sigma_S'=\sigma_A'+\sigma_B'\). Only the aggregate solid equation is
independent under a common motion. These bulk equations are unchanged from the
neutral equilibrium branch of VP `el_momentum_uniform` and
`el_mom_f_dynamic_capillary`.

Define the physical stress tensors

\[
\mathsf T_S=\sigma_S'-\phi_S\bar p_E I+qI,\qquad
\mathsf T_f=-\phi_f\bar p_f I,\qquad
\mathsf T=\mathsf T_S+\mathsf T_g+\mathsf T_w
=\sigma_S'-\bar p_EI. \tag{C10}
\]

Their mechanical tractions are
\(t_S=\mathsf T_Sn\), \(t_f=\mathsf T_fn\), and
\(t=t_S+t_g+t_w=\mathsf Tn\). In the Biot representation,
\(\mathsf T=\sigma''-B\bar p_EI\). The new capillary term belongs to the
**aggregate skeleton traction** because the integration domain was assigned
to the skeleton. Its split between A and B is not determined or needed when
their virtual motions coincide. Assigning one constituent all of it would
be a bookkeeping choice, not a derived constituent law.

The equivalent force decomposition of (C9) is

\[
\begin{split}
r_S&=\bar p_E\nabla\phi_S-\nabla q,\qquad
r_f=\bar p_f\nabla\phi_f,\\
\rho_i a_i&=\operatorname{div}\mathsf T_i+r_i+\rho_i g+b_i
+c_i(\nabla\tau-v_i),\qquad i=S,g,w,\\
\sum_i r_i&=0,\qquad
\sum_i r_i\cdot v_i=\sum_f\bar p_f u_f\cdot\nabla\phi_f.
\end{split} \tag{C11}
\]

The final two identities follow from (C6)–(C7) and \(\sum\phi_\xi=1\).
They are derived reversible phase-fraction forces, not new phenomenological
supplies selected to cancel an energy residual. The parent's dissipative
\(b_i\) remains unchanged and satisfies \(\sum_i b_i=0\).

Summing conservative momenta now gives

\[
\partial_t\sum_\xi\rho_\xi v_\xi
+\operatorname{div}\sum_\xi\rho_\xi v_\xi\otimes v_\xi
=\operatorname{div}\mathsf T+\rho g. \tag{C12}
\]

The common conversion coefficient \(\nabla\tau\sum c_\xi\) vanishes.
For a skeleton control volume, the momentum carried through its surface is
\(\sum_\xi\rho_\xi v_\xi(u_\xi\cdot n)\); it is retained separately from
the mechanical traction. This establishes the corrected total-force ledger.

## 4. Transfer convention and exact free-energy rate

For one component in each phase, the parent neutral potential and transfer
recovery become

\[
\mu_\xi=\psi_\xi+\frac{\bar p_\xi}{\bar\rho_\xi},\qquad
\Delta_\xi=D_\xi\tau-\frac12|v_\xi|^2,\qquad
L_\xi=\frac{\bar p_\xi}{\bar\rho_\xi}+\Delta_\xi. \tag{C13}
\]

The selected normalization is exactly

\[
D_S\tau=\tfrac12|v_S|^2,\qquad
\Delta_A=\Delta_B=0,\qquad
\Delta_f=u_f\cdot(\nabla\tau-v_S)-\tfrac12|u_f|^2. \tag{C14}
\]

Thus the insertion supply remains
\((\psi_\xi+L_\xi)\delta\mathcal C_\xi/J_\xi\). Neither its sign nor its
recipient-storage term is changed by moving the capillary domain.

For a phase-specific field \(a_\xi\), write the conservative skeleton rate

\[
\mathcal C_\xi(\rho_\xi a_\xi)
=D_S(\rho_\xi a_\xi)+\rho_\xi a_\xi\operatorname{div}v_S
+\operatorname{div}(\rho_\xi a_\xi u_\xi)
=\rho_\xi D_\xi a_\xi+a_\xi c_\xi. \tag{C15}
\]

For an unresolved skeleton-carried current-volume density \(a\), write
\(\mathcal C_S(a)=D_Sa+a\operatorname{div}v_S\). Its reference counterpart
is \(\partial_t(Ja)=J\mathcal C_S(a)\).

Using (C3) and (C4), independently of a proposed energy balance, gives

\[
\mathcal C_\xi(\rho_\xi\psi_\xi)
=(\sigma_\xi'-\phi_\xi\bar p_\xi I):\nabla v_\xi
-\bar p_\xi D_\xi\phi_\xi+\mu_\xi c_\xi. \tag{C16}
\]

Indeed \(D_\xi\rho_\xi=c_\xi-\rho_\xi\operatorname{div}v_\xi\), and
differentiation of \(\rho_\xi=\phi_\xi\bar\rho_\xi\) supplies the two
terms after the material stress. Add \(\mathcal C_S(q)\), use
\(D_\xi\phi_\xi=D_S\phi_\xi+u_\xi\cdot\nabla\phi_\xi\), and apply
(C6)–(C7). All common fraction rates cancel. The result is

\[
\boxed{
\sum_\xi\mathcal C_\xi(\rho_\xi\psi_\xi)+\mathcal C_S(q)
=\sum_{i=S,g,w}\mathsf T_i:\nabla v_i
-\sum_i r_i\cdot v_i+\sum_\xi\mu_\xi c_\xi.}
\tag{C17}
\]

This identity includes relative motion, conversion, intrinsic compression,
capillary storage, and all phase-fraction-gradient powers. In particular,
the term \(-\sum_f\bar p_f u_f\cdot\nabla\phi_f\) cannot be discarded
merely because \(\sum r_i=0\).

## 5. Kinetic energy and the parent reaction driving force

The conservative kinetic rate obtained by multiplying (C11) by \(v_i\) and
using mass balance is

\[
\begin{split}
\sum_\xi\mathcal C_\xi(\tfrac12\rho_\xi|v_\xi|^2)
={}&\operatorname{div}\left(\sum_i\mathsf T_i^Tv_i\right)
-\sum_i\mathsf T_i:\nabla v_i
+\sum_i r_i\cdot v_i+\sum_i b_i\cdot v_i\\
&+\sum_\xi\rho_\xi g\cdot v_\xi
+\sum_\xi c_\xi\left(v_\xi\cdot\nabla\tau-\tfrac12|v_\xi|^2\right).
\end{split} \tag{C18}
\]

In the last line, the half-kinetic source follows from conservative mass
transport; replacing it by \(-c_\xi|v_\xi|^2\) would be incorrect.
Since \(\sum c_\xi=0\), the conversion power in (C18) sums to
\(\sum c_\xi\Delta_\xi\). Combining (C17) and (C18) therefore gives

\[
\boxed{
\sum_\xi\mathcal C_\xi\left[\rho_\xi
\left(\psi_\xi+\tfrac12|v_\xi|^2\right)\right]+\mathcal C_S(q)
=\operatorname{div}\left(\sum_i\mathsf T_i^Tv_i\right)
+\sum_\xi\rho_\xi g\cdot v_\xi-\mathcal D,}
\tag{C19}
\]

where

\[
\mathcal D=-\sum_i b_i\cdot v_i
-\sum_\xi c_\xi(\mu_\xi+\Delta_\xi)
=\mathcal D_{\rm drag}+\mathcal D_{\rm rxn},\qquad
\mathcal D_{\rm rxn}=-\sum_\xi c_\xi(\psi_\xi+L_\xi). \tag{C20}
\]

This is exactly the parent isothermal reaction coefficient, with its kinetic
offset intact. The correction does not replace it by a chemical affinity
without that offset. The parent drag \(b_f=-K_f^{-1}u_f\),
\(b_S=-\sum_fb_f\), gives
\(\mathcal D_{\rm drag}=\sum_fu_f\cdot K_f^{-1}u_f\ge0\).
The general requirement is \(\mathcal D\ge0\); a nonnegative reaction
contribution separately is sufficient, not necessary. A parent Onsager law
\(c_\xi=\sum_m\nu_{\xi m}r_m\),
\(r_m=-K_m\sum_\xi\nu_{\xi m}(\psi_\xi+L_\xi)/\theta_0\) with
\(K_m\ge0\), is one sufficient reaction closure. Arbitrary mass-conserving
rates do not automatically satisfy it.

## 6. Extensive first law and entropy: required source correction

Let \(H_i\) denote the parent's internal-energy interaction supplies, with
ordinary/reaction transfers summing to zero and

\[
\sum_i H_i=-\sum_i b_i\cdot v_i=\mathcal D_{\rm drag}. \tag{C21}
\]

The parent can retain its fluid allocation of interfacial caloric storage.
At a single common temperature, the reversible work allocation between thermal
groups is bookkeeping, provided their sum is the following balance. Let
\(\mathcal Q\) be the total nonadvective heat/material-energy flux and
\(R_h\) the external heat supply. The corrected total thermal balance is

\[
\begin{split}
\sum_\xi\mathcal C_\xi(\rho_\xi e_\xi)+\mathcal C_S(q_u)
={}&\sum_\xi\left[
\sigma_\xi':\nabla v_\xi
+\phi_\xi\frac{\bar p_\xi}{\bar\rho_\xi}D_\xi\bar\rho_\xi
+(\bar p_\xi+\lambda)D_S\phi_\xi
-L_\xi c_\xi+H_\xi\right]\\
&+q\operatorname{div}v_S-\operatorname{div}\mathcal Q+R_h,
\qquad\lambda=-\bar p_E.
\end{split} \tag{C22}
\]

There are two explicit changes from neutral isothermal MC `MC_energy_balance`:

- Its \(D_Sq_u\) becomes \(\mathcal C_S(q_u)\), and the right-hand side
  gains the reversible **Helmholtz** capillary compression power
  \(q\operatorname{div}v_S\).
- Its density-work rate \(D_S\bar\rho_\xi\) becomes
  \(D_\xi\bar\rho_\xi\). This adds
  \(\sum_f\phi_f\bar p_f u_f\cdot\nabla\log\bar\rho_f\)
  to the right-hand side. The solid terms are unchanged because \(u_s=0\).

All fraction powers remain skeleton-following. Merely changing every heavy dot
to a phase dot would break the common volume constraint and is not this
correction. The capillary work is assigned to the same fluid thermal-storage
block if the parent's two-group bookkeeping is retained. The mechanical
stress carrying its boundary work belongs to the skeleton because its domain
does. Their relation is the explicit reversible work/transport identity,
not an empirical heat-transfer law.

To verify (C22) rather than defining missing power after the fact, use mass
balance to reduce its right-hand mechanical terms:

\[
\begin{split}
&\sum_\xi\left[
\sigma_\xi':\nabla v_\xi
+\phi_\xi\frac{\bar p_\xi}{\bar\rho_\xi}D_\xi\bar\rho_\xi
+(\bar p_\xi+\lambda)D_S\phi_\xi-L_\xi c_\xi\right]
+q\operatorname{div}v_S\\
&\hspace{1em}=\sum_i\mathsf T_i:\nabla v_i
-\sum_i r_i\cdot v_i-\sum_\xi\Delta_\xi c_\xi. \tag{C23}
\end{split}
\]

The stresses, reversible interactions, and \(\Delta_\xi\) on the right were
already derived from variation, phase momentum, and insertion stationarity.
Thus (C23) is an independently testable force/power map. Adding (C18) to
(C22), with (C21), gives the **extensive total first law**

\[
\begin{split}
&\sum_\xi\mathcal C_\xi\left[\rho_\xi
\left(e_\xi+\tfrac12|v_\xi|^2\right)\right]+\mathcal C_S(q_u)\\
&\qquad=\operatorname{div}\left(\sum_i\mathsf T_i^Tv_i-\mathcal Q\right)
+\sum_\xi\rho_\xi g\cdot v_\xi+R_h. \tag{C24}
\end{split}
\]

For \(V(t)\), its outward advective energy flux is
\(\sum_\xi\rho_\xi(e_\xi+|v_\xi|^2/2)u_\xi\cdot n\).
Boundary mechanical power is
\(t_S\cdot v_S+\sum_ft_f\cdot v_f\), including the derived
\(qv_S\cdot n\) once. The capillary internal energy has no separate
relative-advective flux; its skeleton transport is already in
\(\mathcal C_S(q_u)\). For different phase velocities, mechanical power
cannot be replaced by \((\sum t_i)\cdot v_S\) without retaining
\(\sum_ft_f\cdot u_f\).

The entropy inequality at uniform temperature is

\[
\sum_\xi\mathcal C_\xi(\rho_\xi s_\xi)+\mathcal C_S(q_s)
+\operatorname{div}(\mathcal Q/\theta_0)-R_h/\theta_0\ge0. \tag{C25}
\]

Subtracting the exact free-energy identity (C17) from (C22), using
\(e_\xi-\psi_\xi=\theta_0s_\xi\) and
\(q_u-q=\theta_0q_s\), shows that the left-hand side of (C25) is
\(\mathcal D/\theta_0\). This proves the local entropy/first-law consistency
of the correction in the stated branch. In particular,
\(\mathcal C_S(q_u)-\theta_0\mathcal C_S(q_s)=\mathcal C_S(q)\), whose
geometric term is canceled by the matching reversible power in (C22).
The fraction and intrinsic-pressure restrictions (C6) and (C4) are preserved.
Adding geometric storage without that power would instead leave an erroneous
\(-q\operatorname{div}v_S\) coefficient in the free-energy inequality.

The need for the density-rate correction is visible even before this
construction. The printed parent entropy chain contains

\[
\sum_f\phi_f\frac{\bar p_f}{\bar\rho_f}D_S\bar\rho_f
-\sum_f\rho_fD_f\psi_f
=-\sum_f\phi_f\bar p_f u_f\cdot\nabla\log\bar\rho_f
\tag{C26}
\]

after the pure-fluid EOS derivative is applied. Recombining the free-energy
observer terms changes their representation, not the value of (C26). The
unchanged density-work term must also be transformed. The correction in (C22)
is precisely this rate transformation; no new fluid-driving force is introduced.

## 7. Boundary ensemble and limits of the variational claim

Equation (C8) is the complete capillary first variation for independent bulk
\(w_S,w_g,w_w\) with the declared skeleton-domain motion. Its mechanical
boundary consequence (C10) is established. There is no missing empirical
capillary surface law in this averaged equilibrium branch.

For the rest of the action, however, VP `bd128_mod` uses constituent-attached
reference regions. If the **same** current skeleton region is used for every
phase integral while normal relative variations are free on its boundary,
the material-energy identity has the additional boundary transport

\[
\delta\int_{V(t)}\rho_\xi\psi_\xi\,dv
=\left(\delta\int\rho_\xi\psi_\xi\,dv\right)_{\rm phase\ attached}
+\int_{\partial V}\rho_\xi\psi_\xi(w_S-w_\xi)\cdot n\,da. \tag{C27}
\]

The kinetic term has the corresponding term with
\(\rho_\xi|v_\xi|^2/2\), and integration by parts in time on an open
material preimage also carries boundary fluxes. Therefore a completely free
normal fluid-map variation cannot discard these terms and call the remaining
mechanical coefficient the full open-system action boundary condition.

There are two distinct, legitimate levels of result:

- For a material/impermeable mechanical boundary, or variations whose normal
  phase-domain transports coincide, these additional relative-domain terms
  vanish. The correction proves the reported mechanical natural tractions
  within the parent's remaining variational convention. Arbitrary fluid
  relative motion in the interior and tangentially at the boundary remains
  allowed.
- For throughflow, (C12) and (C24) already give the physical momentum and
  energy fluxes. A complete variational initial-boundary-value problem must
  specify the material/reservoir boundary-work ensemble and compatible mass
  data before deriving free normal-map conditions. This is ordinary open-
  system boundary information, not a new capillary constitutive force.

This qualification prevents claiming full source-fidelity clearance from a
local power identity. It does not invalidate the demonstrated local correction
or require a replacement of the selected energy functional.

## 8. Source-to-correction map

| Parent source | Retained statement or explicit correction |
|---|---|
| MM:33–96, current configuration and phase maps; MC:26–102, common skeleton/rates | Identify the control region with the skeleton image; keep phase motion and intrinsic/partial density distinctions. |
| VP:39–118, `U_def`, `W_def`, insertion explanation | Same stored energy and positive recipient insertion work. No mass-prefactor or transfer-sign change. |
| VP:354–495, `deltaU_fg` | Add only the capillary moving-domain term in (C8); direct fraction coefficients unchanged. |
| VP:893–1090, pressure and equivalent-pressure relations | Preserve (C6); the domain correction is not a new pressure term. |
| VP:1190–1392, phase momentum and tractions | Bulk equations unchanged; aggregate solid traction gains \(qn\); fluid mechanical traction unchanged. Reversible force split (C11) has zero sum. |
| MC:650–808, current-volume capillary caloric definitions | Use conservative rates of these same densities; their specific values are not redefined. |
| MC:978–1071, `MC_energy_balance` | Conservative capillary storage, corresponding \(q\operatorname{div}v_S\) power, and phase-following intrinsic-density work give (C22). Retain skeleton fraction work and \(-L_\xi c_\xi\). |
| MC:1385–1680, entropy and reduced inequality; MC:2150–2230, observer reassembly | Conservative capillary entropy; transform pressure/density rate consistently with free-energy rate. Retain the otherwise nonzero residual (C26) during the audit. |
| MC:2828–2939, transfer recovery and normalization | Keep (C13)–(C14) exactly. Reaction power remains \(-\sum c(\psi+L)\). |
| MC:3978–4220, interphase interaction/heating | Keep drag and its equal-and-opposite energy accounting; reversible \(r_i\) is exposed separately, not absorbed into fitted drag. |
| MC:4936–5287, overall momentum/traction | Bulk divergence tensor unchanged; corrected aggregate traction equals its normal action. |
| VP:204–247 and TS:318–439, transport and boundary data | Distinguish mechanical traction from the unresolved open-system variational reservoir ensemble; retain physical advective fluxes. |

## 9. Reproducible local test with relative motion and conversion

The following SymPy calculation checks six identities with nonuniform positive
fractions/densities, nonzero relative velocities, nonzero conversion satisfying
\(\sum c=0\), capillarity, drag, and the parent tau normalization. It uses
one-dimensional constitutive jets to test algebra, not a calibrated material
model or full initial-boundary-value solution. Assigning the aggregate
capillary stress to the A row in the test is only arithmetic bookkeeping:
the A and B velocities are identical and only their summed power is used.

```python
import sympy as s
x = s.symbols('x', real=True)
a, b = s.symbols('a b', positive=True)
qab = 3*(a+b)+5*a*b/(a+b)
phi = [s.Rational(1,4)+x/100, s.Rational(1,5)-x/50,
       s.Rational(1,5)+3*x/100, s.Rational(7,20)-x/50]
q = qab.subs({a:phi[2], b:phi[3]})
gam = [s.diff(qab,a).subs({a:phi[2],b:phi[3]}),
       s.diff(qab,b).subs({a:phi[2],b:phi[3]})]
pE = 7+x
p = [pE,pE,pE+gam[0],pE+gam[1]]
rb = [2+x,3+x/2,1+x/3,4+x/4]
rho = [phi[i]*rb[i] for i in range(4)]
vS = 1+x/5
v = [vS,vS,vS+(1+x)/3,vS-(2-x)/4]
u = [vi-vS for vi in v]
c, psi = [-2,1,3,-2], [11,5,3,7]
z = x+s.Rational(1,7)
tau_t = vS**2/2-vS*z
Delta = [tau_t+v[i]*z-v[i]**2/2 for i in range(4)]
L = [Delta[i]+p[i]/rb[i] for i in range(4)]
sigma = [phi[0]*(2+x),phi[1]*(1+x*x),0,0]
T = [sigma[i]-phi[i]*p[i]+(q if i==0 else 0) for i in range(4)]
r = [p[i]*s.diff(phi[i],x)-(s.diff(q,x) if i==0 else 0)
     for i in range(4)]
bf = [2*u[2]+3*u[3],0,-2*u[2],-3*u[3]]
Dphi = [s.Rational(1,13),-s.Rational(1,17),s.Rational(1,19),
        -s.Rational(1,13)+s.Rational(1,17)-s.Rational(1,19)]
Drb = [(c[i]-rho[i]*s.diff(v[i],x)
        -rb[i]*(Dphi[i]+u[i]*s.diff(phi[i],x)))/phi[i]
       for i in range(4)]
Dq = gam[0]*Dphi[2]+gam[1]*Dphi[3]
Free = sum(sigma[i]*s.diff(v[i],x)+phi[i]*p[i]/rb[i]*Drb[i]
           +psi[i]*c[i] for i in range(4))+Dq+q*s.diff(vS,x)
mu = [psi[i]+p[i]/rb[i] for i in range(4)]
assert s.cancel(sum(r)) == 0
assert s.cancel(Free-sum(T[i]*s.diff(v[i],x)-r[i]*v[i]
                        +mu[i]*c[i] for i in range(4))) == 0
Kin = sum(v[i]*(s.diff(T[i],x)+r[i]+bf[i]+c[i]*(z-v[i]))
          +c[i]*v[i]**2/2 for i in range(4))
Pflux = sum(T[i]*v[i] for i in range(4))
Ddrag = -sum(bf[i]*v[i] for i in range(4))
Drxn = -sum(c[i]*(psi[i]+L[i]) for i in range(4))
assert s.cancel(Free+Kin-s.diff(Pflux,x)+Ddrag+Drxn) == 0
obs = sum(phi[i]*p[i]*u[i]*s.diff(rb[i],x)/rb[i] for i in range(4))
parentR = sum(sigma[i]*s.diff(v[i],x)
              +phi[i]*p[i]/rb[i]*(Drb[i]-u[i]*s.diff(rb[i],x))
              +(p[i]-pE)*Dphi[i]-L[i]*c[i] for i in range(4))+Ddrag
physicalR = sum(T[i]*s.diff(v[i],x)-r[i]*v[i]-Delta[i]*c[i]
                for i in range(4))+Ddrag
assert s.cancel(physicalR-parentR-q*s.diff(vS,x)-obs) == 0
assert s.cancel(sum(c[i]*(psi[i]+L[i])
                    -c[i]*(mu[i]+z*v[i]-v[i]**2/2)
                    for i in range(4))) == 0
assert s.cancel(Ddrag-(2*u[2]**2+3*u[3]**2)) == 0
for name, expr in [('q',q),('Ddrag',Ddrag),('Drxn',Drxn),
                   ('density observer correction',obs),
                   ('capillary compression power',q*s.diff(vS,x))]:
    print(name, float(expr.subs(x,s.Rational(1,2))))
```

All six identities passed. At \(x=1/2\), the nondimensional values were
\(q=2.3235585586\), \(\mathcal D_{\rm drag}=0.921875\),
\(\mathcal D_{\rm rxn}=0.5847555071\), density observer correction
\(0.2931999848\), and capillary compression power \(0.4647117117\).
Both correction terms are nonzero. The positive total dissipation demonstrates
one admissible local algebraic state, not global admissibility of unspecified
reaction/constitutive laws.

## 10. Disposition

The neutral isothermal equilibrium-capillary **local correction is derived and
power-checked** without changing the parent energy or insertion convention.
Its pressure/fraction restrictions, unchanged bulk phase equations, corrected
mechanical tractions, conservative force ledger, total first law, and entropy
residual are mutually consistent under the explicitly stated elastic-energy
compatibility assumptions. No arbitrary capillary force was added.

Remaining requirements are separate: specify a compatible elastic/distension
energy and actual material/kinetic data; supply boundary/reservoir conditions
for any open-boundary variational problem; extend the derivation if history,
dynamic capillarity, temperature gradients, or damage are reintroduced; and
obtain independent review of the concrete candidate and its implementation.
The derivative manuscript must label the variation and thermal-rate changes
as documented corrections, not inherited parent equations. Neither this
report nor its local checks grant scientific acceptance or verify legacy runs.
