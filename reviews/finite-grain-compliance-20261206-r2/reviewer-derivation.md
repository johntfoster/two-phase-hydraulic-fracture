# Independent simulated AI scientific review — derivation and correctness

Snapshot: `48f996135dbac4fcdd6412150eea91c387d7278c74f8448bd144e5b2c264b31a`.
Scope: the intermediate item10 constitutive amendment and supplied local/confined/short coupled evidence. This is not full-project acceptance. I consulted only this immutable snapshot and its original nested reference-source files; no other reviewer reports, mutable manuscript, or source repository was consulted. No application runs or source edits were made.

## Integrity

**D-I01 — verified.** SHA256 of the enclosing `manifest.json` equals both the declared ID and `snapshot-id.txt`. All **969** listed payload files exist and match their listed SHA256 values. The nested accepted reference manifest has SHA256 `b73664875f80b0009849d6ac800b9b70bfbc968eeb242464cd314439832de810`, matching its supplied identifier. Its four supplied reference-source files independently match that original manifest:

- `finite_deformation_biot.tex`: `95d84b7a27bc9d151f384e059dd4dd52a4bedb467b42b106165ba5f38d922bce`.
- `gajo_equivalence_appendix.tex`: `d3e0f0cc045c98d77238a1290ae02aec3f360813e0265148f000c5bda3f31136`.
- `wilson-landis-pages11-12.txt`: `dde194eea9c271e2e36c87eb2001c8f6621bc634e930251819c0b729a074149e`.
- `PROVENANCE.txt`: `ed66d8eacd9447e23ca98ef1596453b0298a38ea33d54584cde2b3cbdcba7637`.

The provenance identifies reference revision `9e469c871ccf833287771e447b90761cc5c5ab03`. This verifies the supplied original manifest and four source files, not absent payloads from the earlier complete snapshot.

## Scientific assessment

**D-C01 — no required correction.** `sections/constituent_extension.tex:22–45` and `moose_app/src/materials/ADReferenceDamageEnergy.C:363–401` use the same coefficients
`C=c0(1-chi)+phi0 beta_s chi`, `c0=(phi0-K/Ks)/Ks`, and `x=(K/Ks)(1-chi)`.
The factor `phi0` in the fully damaged compliance is essential and correct. With `A=x ln J-phi0 ln r`, differentiating the unrelaxed energy plus `phi0 r h` gives `A=C(p_E+h)r`. Thus the stated mineral residual follows without additional storage. At intact damage the square completes exactly to the accepted reference distension-plus-mineral energy, at arbitrary finite admissible deformation and intrinsic volume; the agreement is stronger than a tangent match.

**D-C02 — no required correction.** `sections/coupled_theory.tex:330–407` and material lines 397–417 give the correct envelope derivatives. The penalty contributes `x(p_E+h)r F^{-T}` to Piola stress and `x_d(p_E+h)r ln J-C_d(p_E+h)^2 r^2/2` to the damage coefficient. The current solid-volume crack energy supplies the stated microstress, local crack force, and spatial-gradient metric stress. The implicit spatial derivative at material lines 403–405 includes `C_d`, `x_d`, pressure, damage-gradient and deformation effects with denominator `phi0+C(p_E+h)r`. The pressure transform cancels root derivatives in the first derivatives; they remain necessary in consistent tangents.

**D-C03 — no required correction.** Material lines 30–90 and 369–392 select the positive-tangent mineral branch. Nonnegative effective mineral load gives a unique positive root. Suction needs the stated branch condition and does not guarantee existence for arbitrary loading. The separate positive-pore-volume rejection at lines 412–415 is necessary: finite grain compliance cannot make arbitrary compression admissible. The supplied limits receipt checks both accepted and rejected sides of the pore boundary for compression and suction. No unrestricted positivity claim is warranted or made by the scoped results.

**D-C04 — no required correction.** The old/new increment is algebraically exact. Writing `b=C(p_E+h)`, subtraction of the same mineral equations gives
`phi0 delta_z+b_new r_old expm1(delta_z)=x_new delta_lnJ+delta_x lnJ_old-delta_b r_old`.
The implemented `delta_b=C_new delta(p_E+h)+delta_C(p_E_old+h_old)` and exact polynomial `delta_chi` retain the damage contribution at nonzero pressure. The determinant increment and phase-mass product differences are also exact identities. Lines 448–449 telescope to the separate new-minus-old gas/water inventories, so no pressure storage is counted twice. The preserved 90-digit, 14-history receipt checks representable endpoint changes rather than nominal decimal differences; I inspected its reference and increment construction.

**D-C05 — no required correction.** `sections/coupled_theory.tex:625–728` correctly distinguishes the endpoints and limiting regimes. At full damage the physical endpoint satisfies `ln r+beta_s(p_E+h)r=0`; its pore-volume pressure tangent is `phi0 beta_s r^2/[1+beta_s(p_E+h)r]`, reducing to `phi0 beta_s` at zero effective load and `r=1`. The zero endpoint imposes `r=1` and is evaluated without division by zero. The Wilson–Landis specialization sets beta to zero throughout damage, scales pressure and displacement together, and scales fracture energy quadratically. Finite beta retains additional leading-order storage and therefore cannot claim the identical Wilson–Landis limit. The text also correctly qualifies the separate dissipative flow closure.

I independently performed 22 scalar checks using Python Decimal arithmetic at 75-digit precision: the intact energy identity, pressure-loaded and suction full-damage roots for both compliance choices, and fixed-root finite differences of coupling/gradient contributions to deformation, damage and microstress. The largest absolute discrepancy was `1.43e-40`. This supplements the supplied compiled evidence; it is not a replay of that evidence.

**D-E01 — evidence supports the declared intermediate scope.** The supplied material, volume-Jacobian, storage, limits and confined-cell receipts retain their distinct verification categories and bind the stated application library `f79f04a964e664433c6c673316f7dcf7b783399ac11807743939f6bba34284a5`. The four direct-P0 water/gas-water comparisons preserve separate phase ledgers and explicit essential-test lift audits. Their raw exact-zero essential-test failures remain false in the corrected receipts, rather than being erased; the corrected tests retain the existing residual and absolute-lift work gates. `sections/two_phase_grain_compliance_checks.tex:1–108` reports empirical direct-solver counts, and lines 109 onward retain solver deterioration and unresolved opening/propagation qualifications. Positive constitutive storage is not presented as a general robustness theorem.

## Findings and limits

Required corrections: **none**.

**D-O01 — optional documentation completeness**, `moose_app/EQUATION_MAP.md:194–209`: the referenced ancillary `references/notes/storage-increment-precision.md` is absent from this snapshot. The implementation, supplied independent readers and high-precision receipt are sufficient to audit the scoped increment, so this does not block acceptance. Including the note would make that navigation reference self-contained in a future snapshot.

No MOOSE replay or manuscript rendering was performed in this review. Full Wilson–Landis figure recovery, developed KGD, propagating physical-viscosity water/capillary cracks, measured-opening refinement and final scientific/editorial rounds remain outstanding exactly as declared by `REVIEW_SCOPE.md`.

ACCEPT
