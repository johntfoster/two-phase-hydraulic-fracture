# Independent cross-phase derivative audit

Date: 2026-10-26. Scope: preparatory contract, principally section 3; **not scientific acceptance and not whole-candidate fidelity clearance**.

## Snapshot and method

The audited root was exclusively `snapshot/` beneath this report's directory. I independently SHA256-hashed `manifest.json`: `418e1ea070dd22223b6a72b9e38bbde3ee4951d355b4e8173342303c9dc4a6c2`, matching the requested identifier. All 22 listed payload files independently match their manifest hashes; the directory contains no unlisted payload files. No snapshot file was modified. No earlier review report or earlier result-count summary was consulted.

I inspected `references/parent-theory/main.tex`, `defs.tex`, the actual variational source, the multicomponent-solid source and both appendices, together with the contract and validation script. The source bibliography and historical agent instructions were included in the byte-integrity check, not used as external scientific authority or editing instructions. No external literature was needed for this bounded derivation. I did not execute the supplied numerical script; its coverage below is assessed from its source, independently of the stored evidence result.

Location abbreviations below: **C** = `references/notes/source-specialization-contract.md`; **V** = `references/parent-theory/sections/virtual_power_derivation.tex`; **MC** = `references/parent-theory/sections/multicomponent_solids.tex`; **AP** = `references/parent-theory/sections/appendix_component_potential_derivation.tex`; **AE** = `references/parent-theory/sections/appendix_single_phase_energy_audit.tex`; **T** = `validation/check_fracture_contract.py`. All locations refer to this immutable snapshot.

## Findings and bounded derivations

### CP-01 — The transported-weight derivative extension is locally valid, with an essential off-constraint convention

**Locations:** C:78–121; V:68–115 (`U_def`, `W_def`, `C1_def`, `C2_def`), V:219–247 (`bd128_mod2`, `bd128_mod`), V:313–332 (`deltaU_uniform`), V:715–733 (`deltaC2_lines`).

Write `r_i = bar(rho_i)`, `rho_i = phi_i r_i`, and `M_i = rho_i0 + C_i` on each phase reference. The operative extension of the parent is

`U_mat = sum_i integral M_i e_i({phi_j,r_j},X,d,z) dV_i`.

During independent coordinate variations, `M_i` is held fixed when `phi_j` or `r_j` is varied. The equality `M_i/J_i = phi_i r_i` is imposed when evaluating the collected coefficients on the constraint surface. Consequently the material contribution is

`delta U_mat = integral [sum_i H_ri delta r_i + sum_i H_phii delta phi_i + sum_i e_i delta C_i/J_i + other-coordinate terms] dv`,

with exactly

`H_ri = sum_j rho_j e_j,ri = f_,ri - phi_i e_i`,

`H_phii = sum_j rho_j e_j,phii = f_,phii - r_i e_i`.

This is a new cross-phase extension of the parent's phase-local specific energies, not a quotation of an existing parent cross-phase theorem. It is nevertheless a legitimate extension of its mass-weighted variational construction.

**Essential assumption:** insert `zeta = phi_B r_B/(phi_A r_A + phi_B r_B)` into the specific energies before these primitive-coordinate derivatives. The equality with the transported-mass ratio `M_B/(M_A+M_B)` holds on the common-solid constraint surface, not throughout the independent variations. Using the transported-mass ratio directly inside the off-constraint energy instead moves cross terms into the explicit `delta C_i` coefficients and changes the constraint multipliers. Mixing the resulting insertion coefficient with the contract's `pi_i` would double count or omit the cross term. C:78–103 specifies the primitive-coordinate convention sufficiently for this local calculation, but an explicit sentence making this off-constraint distinction would prevent implementation mistakes.

The local formulas require active positive `phi_i`, positive `r_i`, positive solid total density and `J>0`; smooth energy derivatives, or an explicitly selected nonsmooth derivative convention; and one consistently declared recipient-energy partition. Phase disappearance is not covered by divisions by `rho_i` or `phi_i`.

### CP-02 — C1/C2 signs, total mass potential and C4 insertion cancellation are correct

**Locations:** C:104–132; V:715–726, 766–790, 834–864, 1164–1186; MC:582–625, 2756–2778, 2828–2915; AP:8–28, 82–170, 172–267.

The independent scalar coefficients in `-delta U + delta C1 + delta C2` are

`-H_ri + pi_i/r_i = 0`,

`-H_phii + lambda + pi_i/phi_i = 0`.

Thus `pi_i = r_i H_ri` and `lambda = H_phii - pi_i/phi_i` have the stated signs. The fluid capillary contribution is `-gamma_i delta phi_i` in `-delta U_gamma`, so **adding** `gamma_i` on the right of the fraction equation is correct. For the parent phase-local neutral energy with no explicit fraction dependence, this recovers `pi_i = phi_i r_i^2 e_i,ri` and `lambda = -pi_i/phi_i` (plus `gamma_i` for a fluid).

At fixed fractions, all other phase masses and the declared kinematic/internal fields,

`mu_hat_i = partial f/partial rho_i = f_,ri/phi_i = e_i + pi_i/rho_i`.

The use of the **total** material energy derivative here is essential. Taking only `partial(rho_i e_i)/partial rho_i` would omit the other phase's cross-response. The parent's AP proves its own within-phase identity using its density/composition restrictions; it does not itself prove the new cross-phase identity. The displayed total-energy product rule supplies the requisite new local proof.

The parent C4 variation contributes `-D_i tau/Dt` to the insertion coefficient. The weight variation contributes `-e_i`, while prescribed recipient supply contributes `+(e_i+L_i)`. Hence

`0 = |v_i|^2/2 + L_i - D_i tau/Dt - pi_i/rho_i`.

Combining with the preceding identity gives exactly C:126. Choosing `e_A+L_A=mu_hat_A` then gives `D_S tau/Dt=|v_S|^2/2`. Because A and B share the motion, B has the same zero offset. It does **not** follow that either fluid offset vanishes: `D_f tau/Dt-|v_f|^2/2` remains in general. MC:3153–3195 explicitly retains such phase offsets in reaction power.

**Notation clarification:** the contract's `e_i` must mean its extended specific **Helmholtz** energy in this variational block. The parent uses `psi_i` for that quantity and `e_i=psi_i+theta s_i` for internal energy (MC:627–636, 806–870). Isothermal conditions alone do not identify internal and Helmholtz energy. Rename this contract symbol, or explicitly state that it is not the parent's internal-energy symbol before writing the first-law extension. No local sign error is present when the Helmholtz interpretation is used.

### CP-03 — Explicit Model II calculation confirms both the cross-chain terms and their limited cancellation

**Locations:** C:85–93, 134–153; T:43–65.

For an explicit readable subcase let

`a_s = g(d,zeta) psi_s^+ + psi_s^-`,

`h = G_c(zeta) Gamma(d,z;ell(zeta))`,

`Phi = phi_A + phi_B`, `rho_S = rho_A + rho_B`,

so `f_S = sum_s rho_s a_s + Phi h` and `e_s = a_s + h/r_s`.

Assume in the formulas immediately below that, apart from zeta, `a_s` depends only on its own intrinsic density and declared mechanical/internal fields; h has no additional density/fraction dependence. Denote pre-substitution derivatives at fixed zeta by a vertical bar and put

`K = (partial f_S/partial zeta)|rho,phi,X,d,z`,

`Z_A = -zeta/rho_S`, `Z_B = (1-zeta)/rho_S`.

Then direct differentiation yields

`H_rs = phi_s r_s a_s,rs|zeta - phi_s h/r_s + phi_s K Z_s`,

`H_phis = r_s K Z_s`,

`pi_s = phi_s r_s^2 a_s,rs|zeta - phi_s h + rho_s K Z_s`,

`mu_hat_s = a_s + r_s a_s,rs|zeta + K Z_s`,

`lambda = -r_s^2 a_s,rs|zeta + h`.

Thus the same composition-chain contribution enters both `pi_s/rho_s` and `mu_hat_s`, and cancels from `H_phis-pi_s/phi_s`. This is **not** permission to remove it from mass potentials or reaction work. For example the explicit mass-rate contribution is

`K (Z_A dot(c_A)+Z_B dot(c_B)) = K D_S zeta/Dt`.

The common-motion dilution terms cancel because `rho_A Z_A + rho_B Z_B = 0`. C:136–150 gives the correct derivative and source-rate formulas, including `ell_,zeta[-d^2/(2 ell^2)+|z|^2/2]`.

The fracture partition counts `Phi h` once, not twice: each term `rho_s h/r_s = phi_s h` occupies its own solid phase-volume fraction. It is a per-current-solid-volume constitutive choice, not a per-total-mixture-volume or per-reference-volume crack functional. For composition-independent h, its isolated pressure-multiplier contribution is `-phi_s h` and its fixed-fraction mass potential contribution is zero. Composition-dependent h restores the nonzero `Phi h_,zeta Z_s` mass-potential contribution.

**Invalid shortcuts to exclude:** `pi_i=r_i f_,ri`; retaining `pi_s/phi_s=-lambda` in Model II despite nonzero `H_phis`; differentiating at fixed zeta when the requested derivative holds other masses fixed; or adding h once per phase without its phase-volume factor. None of these substitutions is made by the local contract equations.

### CP-04 — Solid stress-free-map and distension compatibility remain a distinct, unproved gate

**Locations:** C:82–93, 130–132, 185–188; MC:234–338, 348–391, 394–473, 619–625, 2306–2400, 4693–4747; AP:172–263.

The contract's unspecified `X` must not silently equate two different held-fixed conventions. The parent absolute mass potential fixes the total kinematic maps `A_s`, `bar F_s` and plastic maps; its elastic factors vary if stress-free maps depend on composition. Its Coleman–Noll state sets instead use elastic factors. The appendix explicitly carries the induced stress-power derivatives between these representations.

For a new stress-free map depending on zeta, the needed chain rule is obtained directly from the parent multiplicative split:

`partial A_s^e/partial zeta|A_s,A_s^p = -A_s^e A_s^p (partial A_s^0/partial zeta) (A_s^0)^(-1) (A_s^p)^(-1)`,

and analogously for `bar F_s^e`. Their contractions with the energy derivatives must enter K and consequently both `H_rs` and `H_phis`. Freezing the elastic factors while calling the result a fixed-total-map mass potential is invalid.

C:93 and C:148 acknowledge these derivatives but do not specify or verify a map-dependent model. Likewise the parent has two stress/distension restrictions, not merely a selectable density EOS. The polynomial validation surrogate explicitly disclaims those restrictions. The local identity therefore remains correct for an energy composed into a consistent set of fixed arguments; whether the proposed full compressible constitutive model satisfies both parent stress/distension restrictions is **unresolved**, as the contract already states. The identity is not a substitute for that gate.

### CP-05 — Damage metric, microtraction and dissipation signs are locally consistent

**Locations:** C:36–48, 155–188; T:67–143.

With reference domain and `q=Grad d`, integration by parts of `-delta integral E0` plus `+b_d delta d + t_d delta d - R delta d` gives exactly

`E0,d - Div Xi0 + R - b_d = 0`, `Xi0.N = t_d`.

The outward microtraction contribution has the negative sign in the residual written in C:165–167 and positive external boundary power `t_d dot d`. Under the stated dissipation convention, multiplication by dot d gives external damage power minus stored-energy rate equal to `integral R dot d`. The stated normal cone on nonnegative rates gives `R dot d = eta_d (dot d)^2 >= 0`; the state upper bound must also remain enforced. Independent constituent fields cannot be constrained to one shared field while retaining two independent damage stationarity equations.

For `E0d=J f_d(m/J,F^(-T)q,d)`, at fixed m,q,

`delta rho_i = -rho_i tr(F^(-1) delta F)`,

`delta z = -F^(-T) (delta F)^T z`.

These give exactly

`partial_F E0d = J[(f_d-sum rho_i f_d,rhoi)I-z tensor f_d,z]F^(-T)`,

`Xi0 = J F^(-1) f_d,z`.

The tensor order and minus sign are correct, including away from unit J. This restricted expression omits explicit fraction and solid-map derivatives by construction. It is not the complete fracture stress for the displayed phase-volume Model II unless those extra arguments and held-fixed choices are supplied.

### CP-06 — Boundary-power clearance and coupled thermodynamics cannot follow from the local checks

**Locations:** C:19–25, 69, 172–188, 190–205; V:435–449, 1328–1352; MC:5140–5287, 3982–4048; AE:41–67, 103–163.

The actual parent source distinguishes the tensor under the overall bulk divergence from its summed natural traction. In the neutral, isothermal, equilibrium-capillary limit, MC's bulk tensor has `sigma''-B p_E I`, whereas the natural traction has the additional `-phi gamma I`. The scalar fraction relation and the correct microtraction sign above neither remove nor resolve that boundary-power distinction. A general mechanical weak form must carry its explicit capillary boundary accounting. The contract appropriately withholds that clearance.

Likewise the parent single-phase energy appendix establishes a specified nonporous electrical-energy correspondence, not a new reacting four-phase fracture first law. The extension still has to collect common-solid motion, distension, damage-gradient transport, recipient internal-energy/entropy supply, microstress boundary flux, reaction phase offsets and mechanical interaction heating using one energy convention. Isothermal and electrically neutral restrictions do not delete the last two mechanisms.

## What the local validation can establish

T:28–41 checks the rational zeta chain rule, dilution cancellation, a selected homogeneous mass-weighted surrogate and the isolated `h/r` pressure/mass cancellation. T:43–65 checks product-rule and fraction cancellation identities for one cross-phase polynomial energy. T:67–75 checks integration by parts for a variable microstress in one dimension. T:78–143 checks finite differences of a density-dependent, current-gradient surrogate at two nonunit-J deformation states. These are relevant algebraic/derivative checks; none checks the complete constrained variational system, an admissible Model II constitutive energy, map-dependent solid stress powers, the actual phase-volume fracture energy's complete mechanical derivative, capillary boundary power, or a first-law/dissipation closure. The anisotropic-looking test deformations do not change the fact that the surrogate's spatial-gradient dependence is isotropic.

A passing product-rule check is not independent evidence for physical source fidelity: the definitions of H, pi and mu already enforce that identity. It usefully detects implementation mistakes but cannot validate the chosen recipient partition or the off-constraint convention. Rehashing ensures source identity, not correctness. No PDE verification, convergence result or acceptance inference is warranted here.

## Disposition

No algebraic correction is required to the section 3 scalar identities under CP-01's convention. Recommended bounded clarifications are to state that convention explicitly, identify the fixed total solid maps when defining the mass potential, and reserve a distinct symbol for extended Helmholtz energy rather than reusing the parent's internal-energy `e_i`. CP-03 gives explicit formulas suitable for incorporation without assuming a constitutive closure that has not been derived. CP-04 and CP-06 remain open gates, not defects supposedly closed by the local identity.

**Conclusion: valid-local-block — explicitly not whole-candidate fidelity clearance.**
