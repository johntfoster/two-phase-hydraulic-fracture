# Simulated AI scientific review — exposition, notation and claim scope

Snapshot: `91f8364755694f9d088bdf39553de7f1f853292a69d22312f7acd4944546fb20`.

This is an intermediate review of item10's finite-grain energy, material and local/confined/short coupled verification. It is not full-project acceptance, journal review, or an editorial-only review. I read only this immutable snapshot and did not consult other reviewer reports or run application simulations.

## Integrity and review limits

The SHA256 of `../manifest.json` is exactly the declared snapshot ID and the value in `../snapshot-id.txt`. All **963** manifest payloads were individually read and SHA256 checked; there were no absent files or mismatches. `BINDING_RESOLUTIONS.json` records the archived confined-cell auditor resolution and lists no unresolved entries. The scoped material, storage, Jacobian and confined-cell receipts identify application library `f79f04a964e664433c6c673316f7dcf7b783399ac11807743939f6bba34284a5`; those library bytes are included in the verified payloads. This establishes recorded-byte integrity, not independent replay of every computation.

The exact unpublished `fosterBiotCoupling` revision cited in `all.bib:24–28` is not independently supplied as a reference source in this snapshot. The related Foster–Xu 2025 published PDF is present, but it is not that revision. I therefore assess the amendment against the intact reference equations explicitly reproduced in `sections/coupled_theory.tex:459–491` and the accepted reference-law premise of this intermediate review. I do not certify byte-level correspondence of those reproduced equations to the unpublished source revision.

## Required corrections

None identified in the scoped amendment.

## Scientific findings

**EXP-01 — Physical distinction and normalization are sound.** `sections/constituent_extension.tex:5–34` distinguishes drained skeleton moduli per reference mixture volume from intrinsic mineral stiffness. The text defines the endpoint compliance locally, retains `G`, `K`, `K_s`, `bar J`, `J^e`, `W_s`, `W'`, `W''` and `B`, and explains the factor `phi_s0`. It treats the compliance interpolation as a constitutive choice. Setting the physical endpoint to `1/K_s` preserves mineral compressibility while skeleton tensile stiffness degrades; setting it to zero supplies the explicitly restricted benchmark. No independent distension modulus or second pressure-storage contribution is introduced.

**EXP-02 — The primary finite equations are visibly consistent.** The penalty in `eq:ct-constituent-energy`, mineral residual in `eq:ct-mineral-pressure-residual`, Piola stress in `eq:active-constituent-piola`, and damage derivative in `eq:active-constituent-damage-force` agree under differentiation at fixed intrinsic volume followed by substitution of equilibrium. In particular, the compliance derivative contributes the negative quadratic term in the damage force. The current-solid-volume crack energy supplies both its intrinsic pressure and spatial-gradient metric contributions. The intact interpolation recovers the reproduced intact reference energy algebraically. At full damage the finite endpoint yields `ln(bar J)+beta_s(p_E+h_s)bar J=0`; its zero-load reference pore-storage tangent is `phi_s0 beta_s`, rather than `beta_s` alone. The zero endpoint is correctly interpreted as a constraint, avoiding division by zero in the implementation.

**EXP-03 — Limits and domain restrictions are appropriately separated.** `sections/coupled_theory.tex:339–363, 505–508, 641–728` retains the positive mineral-root derivative under suction, positive pore-volume restriction, explicit zero benchmark endpoint, and the small-opening fracture-energy ordering. The text does not infer admissible porosity from a positive root alone. It also distinguishes the Wilson–Landis constitutive limit from a complete dissipative flow reduction. In `ADReferenceDamageEnergy.C`, the same amended coefficient is used in the root, spatial derivative, damage force and stable inventory increment. The independent scalar reader `validation/reference_model/damaged_grain_reference.py` differences the unrelaxed potential rather than importing the compiled stress formula. The material, volume-action and 90-digit storage receipts state their narrower purposes and do not label prescribed-state checks as coupled-flow verification.

**EXP-04 — Quantitative comparisons support the stated narrow claims.** The two `enrichment-jump-*-n24-compliance-solver-comparison-r1.json` receipts reproduce the table's pressure conversion, water pressure reduction of approximately 0.39%, gas–water reduction of approximately 0.0017%, and Newton counts 6/4 and 7/4. Their matching is explicitly within each fluid pair; separately prepared initial equilibria and inventories are disclosed. The confined-cell audit records the stated endpoint responses and the deterioration from one Newton iteration to two under physical compliance. `sections/two_phase_grain_compliance_checks.tex:119–135` additionally reports the failed third-step rescaling control. These observations do not support a universal conditioning or robustness claim, and none is made.

**EXP-05 — Work and admissibility qualifications prevent overinterpretation.** The four raw short mechanical audits retain their failed exact-zero essential-boundary flags. Their corresponding `*-essential-work-r1-bound-lift.json` receipts construct the homogeneous test, account explicitly for boundary-lift work, and retain the original `2e-6` gate for both the corrected residual and the absolute-sum omitted-work bound. Separate fluid-work and phase-mass receipts pass. The manuscript includes temporal and EG remainders and consistently describes admissibility as sampled. It does not turn these short tests, static normal refinements, or stationary-tip continuations into propagating-crack, no-slip-wall, slit-conductance, universal positivity or physical-viscosity opening-resolution results.

## Optional notes

**EXP-O01 — Make the static table independently cautious.** At `sections/two_phase_grain_compliance_checks.tex`, table `tab:initial-normal-refinement`, consider changing the column heading “Opening” to “Opening candidate.” The adjacent text and caption context already give the necessary qualification; this would preserve it when the table is read alone.

**EXP-O02 — Supply the exact reference for future source audits.** For a subsequent self-contained reference-fidelity review, include the private cited `9e469c871ccf833287771e447b90761cc5c5ab03` source or an immutable extract of its relevant equations and definitions with provenance. This is a reproducibility recommendation, not evidence that the present amended equations are incorrect. Private source distribution and publication authorization remain separate.

The scoped amendment is scientifically coherent and its claims remain within the recorded verification. Full Wilson–Landis figure recovery, developed KGD, propagating single-fluid and capillary gas–water opening resolution, and final scientific/editorial acceptance remain outside this verdict.

ACCEPT
