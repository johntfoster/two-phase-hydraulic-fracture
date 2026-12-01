# Independent source-fidelity review

Snapshot 79ac9ac19a76c0dfd3a3a96b14d86c8c5d19f682cf566d7c03ca9a83158fcf71. I verified the manifest digest, all 57 payload digests, inventory completeness, and all 18 files in the parent provenance manifest. The Biot comparison checkout is at 9e469c871ccf833287771e447b90761cc5c5ab03 and its finite-deformation section matches SHA-256 95d84b7a27bc9d151f384e059dd4dd52a4bedb467b42b106165ba5f38d922bce.

## Required issues

None.

## Findings

- **BSC-01, source normalization.** The mass-specific energy and reference-density scaling at `sections/coupled_theory.tex:126` and `:894` recover the source's reference-mixture energy at `finite_deformation_biot.tex:606`. Multiplication by the intact reference solid mass gives the source mineral coefficient as the reference solid fraction times the grain modulus. Relaxation at zero pressure gives the series modulus in the candidate. Expressing the distension coefficient through that modulus gives exactly the source's prefactor, mineral residual, branch denominator up to positive scaling, and nonlinear Biot coefficient at source lines 646–650 and 720–725.
- **BSC-02, fixed quantities and pressure work.** Frozen parent lines 2306–2357 and 4611–4686 differentiate the mass-specific energy at fixed solid mechanical arguments and add equivalent pressure times intrinsic specific volume. The candidate retains these conventions and holds the current reacted solid masses and reference crack gradient fixed in the pressure transform. The crack energy per current mineral volume contributes with a negative sign to thermodynamic pressure. Differentiating its spatial metric at fixed reference gradient gives the positive dyadic in the fixed-pressure volume derivative. The correction reduces to the parent fraction-weighted phase Biot correction for a uniform phase field.
- **BSC-03, branch and evidence.** The admissible mineral interval and positive local slope at `sections/coupled_theory.tex:646` preserve the source's mineral-stiffness and scalar-branch conditions. The frozen matched-Biot checks passed. An independent centered mixed derivative of the transformed energy at nonunit Jacobian and a nonzero material crack gradient agreed with the candidate Piola pressure tangent to an absolute error of 8.17e-9. The verification section assigns the previous spatial results to the separable energy.

## Optional clarification

- **BSC-04.** The manuscript's intact comparison is exact for the mechanical energy, mineral residual, and pressure tangent. The companion work uses an exponential water equation of state in `implicit_ad_implementation.tex:90`, and the four-phase example uses a linear water density law in `sections/coupled_theory.tex:663`. A short qualification near the intact limit could make the scope of the comparison more explicit. The current statements already identify the recovered object as the Biot coupling.

ACCEPT
