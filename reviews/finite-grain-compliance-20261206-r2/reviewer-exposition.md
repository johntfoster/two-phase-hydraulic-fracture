# Independent simulated AI scientific review: exposition, notation and source fidelity

Snapshot: `48f996135dbac4fcdd6412150eea91c387d7278c74f8448bd144e5b2c264b31a`.

This is an independent review of the intermediate GOAL item 10 scope in `snapshot/REVIEW_SCOPE.md`, informed by `REPRODUCE.md` and `author_style_profile.md`. I read immutable snapshot sources and evidence only. I did not consult another review report or vote, alter sources, execute expensive application jobs, or access external source repositories. This verdict does not constitute full-project or journal acceptance.

## Integrity and reference authentication

**EX-I01 — verified.** SHA256 of the supplied `manifest.json` is exactly the identifier above and agrees with `snapshot-id.txt`. I independently hashed all **969 listed payloads**: all exist and match. The supplied original pressure-coupling reference manifest hashes to `b73664875f80b0009849d6ac800b9b70bfbc968eeb242464cd314439832de810`, equal to its original `snapshot-id.txt`. Each of its four reference-source payloads independently matches its original-manifest entry: `PROVENANCE.txt`, `finite_deformation_biot.tex`, `gajo_equivalence_appendix.tex`, and `wilson-landis-pages11-12.txt`. The provenance identifies reference revision `9e469c871ccf833287771e447b90761cc5c5ab03`.

I additionally resolved and rehashed **682 evidence bindings across 45 item10/direct-P0 receipt files** (`finite-grain-compliance-*.json` and `enrichment-jump-*-n24-*.json`). All match. The original confined-cell execution source requires the supplied hash-specific `.archive/20261205-confined-cell-r3-executed-source/verify_confined_grain_cell.py` resolution; the later reanalysis binds the ordinary snapshot reader. Neither was silently substituted for the other. The scoped evidence has no unresolved binding in this check.

## Scientific and exposition assessment

**EX-S01 — reference normalization and grain/skeleton distinction verified.** Locations: `sections/constituent_extension.tex`, `eq:ct-reference-material-moduli` through `eq:ct-constituent-energy`; `sections/coupled_theory.tex`, `eq:ct-matched-drained-modulus` through `eq:ct-biot-source-limit`; authenticated `reference-source/finite_deformation_biot.tex`, `eq:distention-mineral-volumetric-energy` and its pressure transform.

The paper identifies G and K as drained moduli per reference mixture volume, K_s as the mineral bulk modulus, and beta_s as the fully damaged intrinsic reference-pressure compliance. The factor phi_s0 in the endpoint storage is necessary and present. With damage zero, C=(phi_s0-K/K_s)/K_s, and expanding the squared penalty together with K(ln J)^2/2 recovers the reference volumetric energy exactly. This is a finite-deformation identity, rather than a fitted linear tangent. W_s, W', W'', B, bar J and J^e retain the authenticated reference meanings and normalizations. The collision between the reference pressure multiplier alpha and the present damage alpha is explicitly explained before the local d notation is used. The finite split is identified as a constitutive continuation; its small-strain correspondence is qualified appropriately.

**EX-S02 — amended energy and endpoint claims verified.** Locations: `eq:ct-damaged-grain-compliance`, `eq:ct-mineral-pressure-residual`, `eq:ct-mineral-branch`, `eq:active-constituent-piola`, `eq:active-constituent-damage-force`, `eq:ct-full-damage-compressible-root`, and `eq:ct-full-damage-mineral-storage`.

Differentiating the unrelaxed squared penalty gives the displayed mineral residual and the stated strain and damage-force terms, including the negative one-half C derivative term. At full damage the finite endpoint gives ln(bar J)+beta_s(p_E+h_s)bar J=0. Independent implicit differentiation gives d(J phi)/dp=phi_s0 beta_s bar J^2/[1+beta_s(p+h_s)bar J] for the stated fixed-field, single-fluid variation, hence phi_s0 beta_s at the reference zero-load state. The paper states exactly this reference tangent, without claiming a constant finite-pressure compressibility. Positive-tangent suction continuation and the separate positive-pore-volume restriction are explicit. Positive compliance is not presented as removing the pore-volume admissibility boundary.

At beta_s=0 and full damage the constrained endpoint is bar J=1. The separate Wilson–Landis subsection declares beta_s=0 throughout its derivation and states the pressure/fracture-energy small-opening scaling. It does not transfer the zero-endpoint storage formula to the physical-compliance model. The explicit distinction between intrinsic Newtonian flow and the matched Wilson–Landis dissipative choice prevents a constitutive reduction from being mistaken for full numerical benchmark recovery.

**EX-S03 — implementation and proportionate evidence agree with the exposition.** Locations: `moose_app/src/materials/ADReferenceDamageEnergy.C`, especially construction of `c`, `x`, `delta_c`, mineral root/increment, phase masses and damage force; `moose_app/EQUATION_MAP.md`, “GOAL item10”; `validation/reference_model/damaged_grain_reference.py`, `verify_damaged_grain_storage.py`; item10 material, Jacobian, limits, field-reference and confined-cell receipts.

The implementation preserves the strain coefficient while changing C, differentiates the root and C consistently, and forms transient storage through the separate reconstructed phase masses. No additional duplicated pressure-storage term appears in the reviewed path. The independent material reader differences an unrelaxed potential with its own stationary mineral volume. The tiny-increment reference uses 90-digit arithmetic and actual represented endpoint values. Material-value, Jacobian, transient-storage, field-reader and solved confined-cell evidence remain separately identified. Their positive flags are not used interchangeably. The bound library digest agrees with the reproduction supplement. The four confined cases distinguish the one- and two-element-per-direction meshes and report deterioration from one Newton iteration at zero compliance to two at physical compliance.

**EX-S04 — short coupled numerical claims are supported and scoped.** Locations: `sections/two_phase_grain_compliance_checks.tex`, `tab:grain-compliance-water`; the two `enrichment-jump-*-n24-compliance-solver-comparison-r1.json` receipts and each pair's transfer, mass, admissibility, mechanical, essential-work and fluid-work receipts.

Multiplication of the recorded nondimensional source pressures by the bound 1.2 GPa pressure unit gives the four tabulated kPa values. The pressure changes round correctly to -0.39% and -0.0017%; the reported Newton counts 6/4 and 7/4 agree with the recorded histories. Each material has its own equilibrium/inventory, and the input comparison isolates compliance and the corresponding prepared-state binding. Direct LU observations, line-search behavior and absence of time cuts are not promoted to a conditioning theorem.

All four raw mechanical audits retain their failed exact-zero essential-boundary flag. The corrected audits construct an explicit homogeneous test and bound the absolute sum of lift-work contributions, without clipping saved fields or loosening the 2e-6 relative work gate. The largest relative lift-work bound in these pairs is 2.26e-19. Separate fluid-work receipts retain temporal, projection and pressure-penalty remainders; separate phase-mass and sampled-domain evidence is supplied. The manuscript's small numerical residuals therefore have an identifiable audit meaning, rather than serving as a general energy-stability claim.

**EX-S05 — limitations and reproduction adequacy verified for this intermediate scope.** Locations: `REPRODUCE.md`, `agent_workflows/compliant-crack-comparisons.md`; `sections/two_phase_grain_compliance_checks.tex`, continuation discussion and `tab:initial-normal-refinement`.

The private supplement identifies external toolchain dependencies, the application digest, independent entrypoints, receipt parameters and fresh-copy/output requirements. The workflow distinguishes the accepted direct-P0 pairs from older diagnostic runs and retained failures. It provides an adequate private path for reproducing the scoped evidence; it is not a portable public release. No fresh application solve was undertaken in this review.

The text explicitly reports refreshed-scaling third-step failure and restricts the successful restart comparison to the tested fields/history. Admissibility is qualified by saved-state sampling. Opening candidates, actual deformed element chords, strain localization, flow localization and damage-band widths are kept distinct. The static refined-equilibrium table does not claim resolved propagating-crack flow. Longer stationary-tip histories and flux lying outside candidate openings are reported with their limitations. Complete Wilson–Landis figures, KGD profiles, item9 physical-viscosity propagation/opening verification and final scientific/editorial rounds remain outstanding.

## Findings and verdict

Required corrections: **none identified within this snapshot's intermediate item10 scope**.

Optional suggestions: none necessary for this acceptance decision. The supporting verification discussion is lengthy, but its explicit limitations and numerical provenance are useful at this checkpoint.

The amended constitutive law, its reference fidelity and endpoint interpretation, and the scoped material/confined/short coupled evidence are explained consistently. The evidence supports the measured direct-solver observations while preserving deterioration and unresolved physical-flow gates.

ACCEPT
