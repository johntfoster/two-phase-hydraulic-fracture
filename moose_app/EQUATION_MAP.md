# Equation map: manuscript labels to MOOSE objects

This map binds the equations of the rewritten manuscript (sections `s1`–`s9`,
appendices `a1`–`a4`, December 2026) to the objects that implement them. The
earlier development log is archived at
`.archive/manuscript-before-claude-rewrite-20261211/EQUATION_MAP-before-rewrite.md`.

Notation changes from the earlier manuscript: crack-density length
`ell_s = 2 ell_0` (input parameter `length` is `ell_s`); degradation `g_d -> g`,
mineral weight `g_m -> m`; degradation shape `a -> omega` (`degradation_shape`).

## Constitutive law (`ADReferenceDamageEnergy`, `ReferenceDamageConstitutive.h`)

| Manuscript | Implementation |
| --- | --- |
| `eq:kinematics`, `eq:fractions`, `eq:distension`, `eq:pore-volume` | current fractions, `fracture_solid_fraction`, `fracture_<f>_fraction`, mineral root `bar J` |
| `eq:mass-reference`, `eq:fluid-content` | `fracture_<f>_reference_mass`, fluid-storage increment |
| `eq:fluid-eos`, `eq:capillary-derivatives` | fluid bulk moduli `fluid_bulk`; capillary offset/curvature |
| `eq:intact-energy`, `eq:spectral-energy`, `eq:finite-split` | drained energy with Hencky-ratio split |
| `eq:degradation-functions` | `g(alpha)` with `degradation_shape = omega`, `m(alpha)=alpha^2(3-2alpha)` |
| `eq:storage-coefficient`, `eq:crack-density`, `eq:solid-energy` | `C(alpha)`, `h_s` with `toughness = G_cs`, `length = ell_s`, `beta_s` |
| `eq:mineral-equation`, `eq:broken-mineral` | scalar mineral root (bracketed Newton) |
| `eq:total-stress-explicit`, `eq:microstress` | stress and damage-gradient flux consumed by `ADFractureMixtureMomentum`, damage kernels |
| `eq:damage-force` | damage residual source; `eq:irreversibility` via `VariableOldValueBounds`/`ConstantBounds` and `vinewtonrsls` |
| `eq:flow-weights` | `ADReferenceDamageEnergy` with `flow_drag_exponent = n`: `fracture_drag_weight = (1-d)^n`, `fracture_shear_weight = d^2` (paper: n = 8); `flow_drag_exponent = 0` keeps the legacy `g`, `1-g` |
| `eq:crack-capillary`, `eq:crack-capillary-quadratic` | `ADReferenceDamageEnergy` `crack_capillary_curvature` = c_F (default: equal to `capillary_curvature` = c_R): c(d) = c_R + m(d)(c_F - c_R); energy `J pore (offset + c S^2/2)`, damage force `+ J pore m'(d)(c_F - c_R) S^2/2`, `gradpE` gains `c_d S^2/2 grad d`; gas pressure gradient in `ADFracturePhasePressureGradient` (coupled `damage`) gains `c'(d) S grad d`; EG enrichment `eg_pressure_enrichment_g` uses c(d) |
| `eq:slit-relperm`, `eq:slit-multiplier` | `ADFractureFluidBalance` `slit_layer = wall` (water) / `core` (gas), `other_fraction`, `other_viscosity`, `slit_permeability_floor` (1e-4): apparent viscosity times (S+eps)/(k_slit+eps), also passed to `fracture_flow_viscosity_f` for EG transport; generator flag `--slit-layers` |
| lumped storage (s6 "Lumped storage") | `ADFractureWeakBalance` `lumped = true` on the continuous `pw_g`, `pw_w`, `sg_g` rows with `[Quadrature] type = GAUSS_LOBATTO`; cell rows (`pressure_cell_*`, `saturation_cell_*`) lumped with the same nodal rule via `lumping_variable = pw`/`sg` (r11; generator flags `--lumped --lumped-cells`), so the EG gauge multipliers stay at round-off; conserved mass reported by `LumpedElementIntegralMaterialProperty` (`lumped_mass_g`, `lumped_mass_w`) |

## Balance laws and flow

| Manuscript | Implementation |
| --- | --- |
| `eq:total-momentum` | `ADFractureMixtureMomentum` |
| `eq:rate-potential`, `eq:viscous-stress`, `eq:brinkman` | `ADFractureFluidBalance` (`brinkman_shear = intrinsic_newtonian`) + `ADFractureWeakBalance`; `ADFracturePhasePressureGradient` for the pressure force |
| `eq:apparent-viscosity`, `eq:app-corner-aperture`, `eq:app-smooth-aperture` | `ADFractureFluidBalance` `minimum_open_stretch`, `smooth_viscosity_scaling`, `apparent_viscosity_stretch` from `ADQ1ApparentViscosityStretch`; the intrinsic closure multiplies the factor by the total fluid fraction; `element_mean_fraction = true` uses element-mean fractions in the closure (built in `.agent-runtime/claude-closure-src-r10`; check `validation/application/slit_distribution_check.py`) |
| `eq:eg-flux`, `eq:app-brinkman-mobility`, `eq:app-paired-rows` | `ADEGPhaseMassFlux`, `ReferenceEGBrinkmanTransport` (`shear_viscosity` optional), `ADFracturePressureJumpFace`, `ADFracturePressureExteriorWork` |
| `eq:app-entropy-form` – `eq:app-entropy-viscosity` | `ADEGEntropyDiffusion`, `ADEGEntropyDiffusionFace`, `ReferenceEGFluxJumpIndicator`, `ReferenceEGEntropySpread`, `ReferenceEGEntropyViscosityAux` (phase maximum in input `ParsedAux`) |
| point sources (Appendix discretization) | `ReferenceEGPointMassSource`, `ReferenceEGPointMassInjection` |
| `eq:app-exterior-stiffness`, `eq:app-exterior-functional` | `QuarterCircleExteriorData`, `ADQuarterCircleExterior`, `ADQuarterCircleExteriorModes` |
| impermeable outer boundary | `ADPhaseNoNormalFlow` |

## Verification and application drivers

| Manuscript | Script |
| --- | --- |
| `tab:reduction` | `validation/reference_model/reduction/{proof,check}.py` |
| `tab:matrix-flow`, `fig:matrix-flow` | core-flood and capillary-matrix records in `validation/evidence/reference-model/` |
| `fig:slit-flow` | intrinsic-channel records (both-phase EV reductions) |
| `fig:slit-subelement` | `validation/application/slit_aperture_check.py`, `plot_slit_aperture.py` |
| `tab:consolidation`, `fig:consolidation` | Wilson–Landis Fig. 4 explicit-surface records |
| KGD (`sec:benchmarks`) | `validation/application/kgd_theory_closure.py`, `kgd_similarity.py`, `kgd_theory_compare.py` |
| gas–water fracture (`sec:two-phase-fracture`) | `validation/application/gas_water_fracture.py` |

## Objects not used by the manuscript

Diagnostic and solver-experiment objects remain compiled but are not part of
the model: Jacobian/residual probe problems, split-convergence and LU/KSP
registration user objects, `VIReducedFieldSplitPreconditioner`,
`PrescribedNodalValue`, `ADUniformScalarField`, `ADFractureNormalStretch`,
`ReferenceEGDarcyTransport` (Darcy oracle) and `ReferenceEGLegacyFluxTransport`
(Wilson–Landis flux-gradient closure, used only to reproduce their published
fixed-strip curves).
