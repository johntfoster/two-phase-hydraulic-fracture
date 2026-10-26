# Independent simulated scientific review — derivation and correctness

## Scope and integrity

Reviewed snapshot: `fbee6048bce28393b52ab9a7cba1e275c59528ca1b2aa3949c331613d19198b1`.

This is an independent simulated scientific review, not an external human referee report. I read only the assigned frozen snapshot and used independent scratch calculations under `/tmp`. I did not read a live manuscript, another review, or a parent reviews-directory listing. The current authority is `references/notes/constituent-scope-contract.md`: two distinct solid phases A/B, separate constant constituent toughnesses and lengths, one shared motion and damage field, and the unchanged Model I numerical branch. Historical common-solid/Model II material is not treated as a current scientific claim.

Initial integrity verification:

- SHA-256 of the exact `MANIFEST.json` bytes equals both `SNAPSHOT_ID` and the assigned identifier above.
- All **134/134** listed payloads were rehashed: **0 missing, 0 mismatched**.
- Recursive enumeration inside the snapshot found **0 unlisted payloads**, excluding exactly the two self-excluded metadata files `MANIFEST.json` and `SNAPSHOT_ID`.
- Independently checked the separate parent provenance inventory: **18/18** files match `provenance/parent-theory.json`, revision `b0610a4f520de54bd164d345e6654a8b206ba376`.

## Overall assessment

The constituent-only theory is internally coherent and faithful to the stated single-component, neutral, isothermal, scalar-distension specialization of the packaged parent. The two corrections to the parent's printed extensive accounting are explicit and can be justified independently. I find no derivational defect requiring a change before accepting the stated theory and limited verification claims.

In particular, the manuscript does not merely rename a common composition-dependent solid: the storage is the sum of two phase-volume-weighted crack energies, each solid retains its intrinsic density and mass balance, and one aggregate microforce follows from the common damage field. It correctly distinguishes phase-volume weighting from mass weighting, and it does not confuse cancellation of an explicit crack term in the fixed-fraction mass potential with absence of pressure/reaction coupling.

Acceptance here is for the stated theoretical model and one-dimensional implementation scope. It is not a finding of global ellipticity, material calibration, multidimensional crack-path validation, or a nonuniform discrete-energy theorem. None of those is claimed by the final verification section, so their absence is not a required revision.

## Independent reconstruction

For clarity in this report only, let `M_xi = J rho_xi`, `z = F^{-T} q_d`, and `G = phi gamma`. These are algebraic abbreviations, not proposed manuscript notation.

### Phase-volume storage, pressure and mass potential

The reference constituent contribution is

`E_s = M_s psi_s^d(F, M_s/(J phi_s), d) + J phi_s h_s(d,z)`.

At fixed `F, phi_s, d, q_d`, differentiating with respect to `M_s` gives

`E_{s,M_s} = psi_s^d + bar(rho)_s psi^d_{s,bar(rho)_s}`.

The crack term has zero explicit mass derivative. Equivalently, with the parent's mass-specific energy `psi_s = psi_s^d + h_s/bar(rho)_s`,

`bar(p)_s = bar(rho)_s^2 psi^d_{s,bar(rho)_s} - h_s`,

and `psi_s + bar(p)_s/bar(rho)_s` produces precisely the same cancellation. At fixed `M_s`, the fraction derivative is instead `-J bar(p)_s`, so crack storage still shifts fraction equilibrium and the recovered density. This verifies `ct-pressures-potentials`, `ct-fraction-equilibrium`, and `ct-reduced-scalar-derivatives`; adding a separate explicit `h_s/bar(rho)_s` to the reported mass potential would be wrong.

### Mechanical metric and the complete constrained derivative

At fixed reference damage gradient,

`delta z = -F^{-T} (delta F)^T z`,

so the crack-gradient contribution to spatial effective stress is `-z tensor xi_d`. Simultaneously, `delta bar(rho)_xi = -bar(rho)_xi tr(F^{-1} delta F)` at fixed reference mass and fraction. Including the derivative of `J G` gives

`E_F = J [sum_s sigma'_s - (sum_xi phi_xi bar(p)_xi - G) I] F^{-T}`.

Only after fraction equilibrium may the pressure scalar become `bar(p)_E`. The crack-energy volume term and its density derivative are both necessary; the negative gradient-metric stress alone is not the complete derivative. The candidate retains all of them.

I independently implemented this scalar energy and analytical derivatives in a scratch calculation, without importing candidate Python functions. Three nondiagonal finite-deformation states were checked against centered differences of all nine deformation entries, four reference masses, four independent fractions, damage, and three reference-gradient entries: **63 scalar comparisons**. The maximum scaled error was **5.007624315211956e-10**, using a relative perturbation scale `2e-6`. This is a new reviewer check, not a recount of the manuscript's 119 recorded checks.

### Local power and conversion

Phase mass balance gives

`(phi_xi bar(p)_xi/bar(rho)_xi) D_xi bar(rho)_xi = (bar(p)_xi/bar(rho)_xi) dot(c)_xi - bar(p)_xi D_xi phi_xi - phi_xi bar(p)_xi div(v_xi)`.

For a fluid, `D_f phi_f = D_S phi_f + (v_f-v_S) dot grad(phi_f)`. The skeleton-following fraction terms cancel against `sum_f gamma_f D_S phi_f` using equilibrium and `sum_xi D_S phi_xi=0`. What remains is exactly the pressure work, reversible relative fraction-gradient power, and `sum_xi muhat_xi dot(c)_xi` in `ct-free-rate`.

An independent numerical evaluation at a pressure-equilibrated state with nonzero nondiagonal deformation rate, two nonzero relative velocities, fraction gradients, conversion, damage rate and damage-rate gradient gave raw rate `0.04292627350862348` and collected rate `0.04292627350862347`: absolute defect **6.938893903907228e-18**. Intrinsic-density rates were constructed from phase mass balances, not chosen incompatibly.

The conservative kinetic rate has source coefficient `v_xi dot grad(tau) - |v_xi|^2/2`, because the kinetic storage source supplies one half of the mass-production kinetic term. Since total mass production vanishes, the common Eulerian `partial_t tau` may be added to this source sum. Combining it with the free-energy source recovers `sum_xi (psi_xi+L_xi) dot(c)_xi`, not just chemical-potential power in a moving reacting system. This validates the signs and the factor one half in `ct-kinetic-rate` and `ct-total-energy`.

## Block-by-block source fidelity and correctness

Parent paths below are under `references/parent-theory/sections/`; candidate equation labels are in `sections/coupled_theory.tex`.

1. **Measures, mass balances and distension — consistent inherited specialization.** Candidate lines 23–69, `ct-measures` through `ct-distension`, agree with `material_mass.tex:127,164,176` (`material_mass_2`, `current_conversion_rate_definition`, `component_spatial_mass`), `multicomponent_solids.tex:345–391` (solid material mass, true mass conservation, distension mass relation), and `pulled_back_solid_skeleton.tex` (`reference_relative_mass_flux`). In particular, the fluids' `J rho_f` is explicitly a skeleton-reference mass, not their phase-attached material mass. The equality `a_s=J` is not imposed at finite grain compressibility.

2. **New fracture state and phase-volume storage — valid extension, not inherited fracture theory.** Candidate lines 71–171, `ct-state`, `ct-gradient-rate`, `ct-energy-partition`, `ct-constituent-energy`, `ct-two-fracture-terms`, and `ct-damage-force`, extend the parent's phase-specific energy in `virtual_power_derivation.tex:74` (`U_def`). Each `G_cs` and `ell_s` belongs to its own phase; varying fractions changes the weights, not those material parameters. The common damage force and microstress are the sum of constituent derivatives. There is no unauthorized common-solid composition model in these equations.

3. **Action, constraints and recipient insertion work — faithful.** Candidate lines 176–211, `ct-action` through `ct-source-work`, retain the parent's signs and transported weights from `virtual_power_derivation.tex:35–100` (`vp_principle`, `W_def`, `C1_def`–`C4_def`). The pure-phase normalization constraint is correctly redundant. Damage adds signed internal resistance and positive external force/microtraction work; it does not introduce mass. The positive `psi_xi` insertion contribution has not been silently removed.

4. **Primitive restrictions, pressure and mass potentials — correct.** Candidate lines 213–257 agree with parent `multicomponent_solids.tex:2307–2440` (`MC_phase_pressure_definitions`, `MC_volume_fraction_restrictions`) and `virtual_power_derivation.tex` (`equivalent_pore_pressure_capillary_relation`). Differentiation of specific energies at fixed transported weights is distinguished from differentiation of reduced total storage. The explicit crack cancellation and the persistent pressure coupling follow by the independent differentiation above. `pi_s=phi_s bar(p)_s`, rather than intrinsic pressure itself, is the appropriate multiplier normalization.

5. **Transfer potential and kinetic offsets — faithful.** Candidate lines 258–280, `ct-insertion`, `ct-tau`, directly specialize parent `multicomponent_solids.tex:2830–2940`, particularly `MC_transfer_work_full_recovery`, `MC_transfer_work_reference_normalization`, and `MC_admissible_conversion_component`. Selecting A gives `D_S tau/Dt=|v_S|^2/2`; it does not give a solid-free-energy-driven tau rate. The fluid offset expands correctly as relative velocity dotted with `grad(tau)-v_S`, minus one half relative speed squared.

6. **Stress and scalar compatibility — correct gradient extension.** Candidate lines 282–300, `ct-stress-microstress`, `ct-scalar-compatibility`, are compatible with parent `MC_solid_stress_definition`, `MC_distension_force_definition`, and the scalar subsection at `multicomponent_solids.tex:5857–5925`. For `F=a_s^(1/3) bar(F)_s`, the two scalar chain derivatives agree provided the gradient metric is transported, as the manuscript explicitly requires. The result is a trace restriction, not a claim of arbitrary tensor-distension compatibility. An individual constituent stress allocation is implicit in the additive energy; see optional comment D-002.

7. **Capillary shape variation and tractions — justified correction with appropriate boundary limitation.** Candidate lines 302–331, `ct-domain-variation`, `ct-tractions`, add the missing moving-domain surface term to the parent's `deltaU_fg`/`primitive_gamma_derivatives` in `virtual_power_derivation.tex:440–472`. Degree-one homogeneity gives both `sum phi_f gamma_f=G` and `sum phi_f grad(gamma_f)=0`. Consequently the aggregate traction is `sum sigma'_s - bar(p)_E I`, and the reversible phase-fraction forces sum to zero but do not have zero individual power. The closed material-boundary condition and linked normal variations at lines 16–21 and 752–757 are essential and are actually stated. General reservoir boundary claims are expressly excluded.

8. **Momentum and conservative mixture momentum — correct.** Candidate lines 333–363 preserve the parent coordinate force structure, pressure-volume factors and insertion momentum. Summing the phases removes `grad(tau) sum dot(c)` but leaves `-sum dot(c) v` in acceleration form. The latter cancels only when converting the left side to conservative momentum. Both displayed versions are correct. The relative-flow rearrangement at lines 631–641 agrees with the parent's `relative_flux_linear_system`; nonsingularity of the source-shifted resistance is correctly kept separate from drag positivity.

9. **Damage microforce, irreversibility and dissipation — correct.** Candidate `ct-damage`, `ct-damage-weak`, and `ct-irreversibility` have mutually consistent signs and natural microtraction. The Piola pullback is `Xi_d=J F^{-1} xi_d`. Normal cones enforce nonnegative rate and the upper bound; with initial damage in `[0,1]`, no separate lower-state cone is required. The normal-cone products vanish almost everywhere along admissible absolutely continuous evolution. Thus `R dot(d)=eta_d dot(d)^2` and the dissipation expression is valid. Spatially varying fractions are properly retained inside the microstress divergence.

10. **First law, entropy and complete power collection — consistent, with declared departures from the printed parent.** Candidate lines 379–550, especially `ct-conservative-rate`, `ct-entropy`, `ct-thermal-first-law`, `ct-coleman-noll`, and `ct-total-energy`, can be traced to parent `MC_skeleton_conservative_transport_identity` (line 185), `MC_energy_balance` (line 1071), `MC_entropy_inequality` (line 1446), `MC_reaction_power_local_thermal_equilibrium` (line 3190), and `MC_interaction_energy_conservation` (line 3998). Conservative capillary storage requires the skeleton-volume term, and fluid intrinsic-density work follows each fluid, unlike the constrained fraction rates. The candidate supplies the omitted terms explicitly rather than calling the printed parent unchanged. Its actual damage power, free-energy derivative, and microforce balance yield `a_d-Y=R`. Drag heating cancels mechanical interaction work in internal-plus-kinetic energy, whereas drag, reaction, and damage remain dissipative in the free-plus-kinetic identity. Isothermal does not mean zero entropy or an insulated boundary; the manuscript correctly states this.

11. **Reaction law and constitutive family — admissible within the stated domain.** Candidate lines 555–629 preserve the parent temperature-weighted reaction coefficient and full transfer-work potential. The negative linear mobility produces a nonnegative squared reaction dissipation. The illustrated density energy differentiates to the displayed linear density-pressure relation, including `-h_s` for each solid. The shear and volumetric coefficients expand to the parent's reference mass-specific derivatives; no inconsistent modulus renormalization was found. Compression is degraded too, and the lack of a tensile-only split, global ellipticity guarantee or calibration is candidly stated. Positivity and phase-disappearance restrictions are not hidden.

12. **Reduced energy, weak forms, boundary work and limits — consistent.** Candidate lines 643–832 correctly distinguish constrained reference-energy coordinates from the off-constraint action. All mass, fraction, momentum, damage, transfer and kinematic residuals have the expected integration-by-parts signs. The solid weak pressure/traction tensor and its reversible fraction force reproduce the stated bulk equation; likewise for each fluid. Reference acceleration includes fluid advection relative to the skeleton. The closed-boundary energy inequality follows only with the stated work conditions. The `d=0`, equal-constituent crack-parameter, zero-capillarity and infinite-grain-modulus limits are correctly qualified. Differentiating the pressure-eliminated density at fixed reference damage gradient gives the tensor correction in `ct-tensor-pressure-path` with its displayed positive sign. The warning about reacting quasistatics retaining kinetic conversion terms is mathematically necessary, not a defect.

## Verification scope and readiness

`sections/verification.tex:10–31` distinguishes constitutive/local-power checks from PDE verification. Lines 33–120 give a genuinely homogeneous reduction: fixed homogeneous deformation, zero velocities, uniform phase variables and constant transfer potential satisfy the spatial equations, while reaction and damage evolve. The source convention, viscosity per reference volume, and energy identity are consistent with the governing equations. Lines 130–203 restrict the compiled evidence to one-dimensional plane strain and distinguish forced manufactured operators from an unforced energy-decay demonstration. The fixed-time-step fluid-mass convergence limitation is accurately disclosed.

The active-scope selection in `SUPPLEMENT.md` and `references/notes/constituent-scope-contract.md` appropriately identifies Model I as the unchanged numerical realization. I did not require or rerun a new multidimensional PDE calculation or physical calibration. This review reconstructs the governing algebra and checks scoped claims; it is not an independent rerun of every archived solver log.

## Comments and requested actions

**REQUIRED: none.**

**D-001 — OPTIONAL; supplementary scope wording.** `SUPPLEMENT.md:94–102`, under “Claimed scope,” still says “Model I/II shared damage field” and uses the historical “C=0 elastic witness” shorthand. The opening active-scope section already makes the correct distinction, so this does not overturn the manuscript scope. For cleaner delivery, say that the current claim concerns Model I only and label Model II expressly as archived implementation evidence; either explain or remove the unintroduced `C=0` shorthand in this current-scope paragraph. No numerical rerun or governing-equation change is warranted.

**D-002 — OPTIONAL; constituent stress notation.** At `sections/coupled_theory.tex:282–300`, the aggregate effective stress is displayed immediately before a per-solid scalar compatibility identity. The additive energy makes the intended per-solid allocation clear: `sigma'_s = rho_s psi^d_{s,F} F^T - phi_s grad(d) tensor h_{s,grad(d)}`. Displaying this definition once would make the use of individual `sigma'_s` in the following trace equation transparent. This is exposition, not a missing force or an algebraic correction.

## Final integrity recheck

After the scientific inspection and independent scratch calculation, I repeated the manifest digest, complete recursive payload inventory, all 134 payload hashes, and all 18 parent provenance hashes. The manifest still has the assigned digest; all payload and parent checks pass, with no missing, mismatched, or unlisted payloads beyond the two declared metadata exclusions. No frozen file was edited.

ACCEPT
