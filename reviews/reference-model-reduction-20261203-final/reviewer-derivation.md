# Independent final simulated scientific review — derivation

Scope: the finite-deformation reference-model damage extension, its exact intact correspondence, and its Wilson–Landis constitutive small-opening limit. This is a simulated AI review, not journal acceptance or verification of a production MOOSE material or fracture-propagation calculation. No earlier reviewer report or verdict was consulted.

## Snapshot integrity

The SHA-256 digest of `manifest.json` is `6cba4eefbfcd7cde68e76442f4cfebc12374157e1e6b24c4e5a905de325d0a80`, matching the declared identifier. Independently rehashed all 44 listed payloads: no missing files and no mismatches. Scientific source was read only from the frozen final snapshot.

## Derivation assessment

The intact energy and pressure convention in `sections/coupled_theory.tex:634–674` reproduce the pinned reference-source energy and mineral law. The symbols G, K, K_s, phi_s0, bar J, W_s, W', W'' and B retain their reference meanings and volume normalizations. The absent plastic deformation is explicitly stated before suppressing the elastic superscript. The reversible coefficient B is distinguished from the source's finite pressure multiplier alpha. No independent distension modulus is introduced.

The finite elastic split in `sections/coupled_theory.tex:699–735` is mathematically admissible under its stated K >= 2G/3 restriction. Its weights are nonnegative and sum to one away from a rigid rotation, and its zero-energy extension at rotations is continuous. It is objective because both the reference drained energy and the logarithmic spectral weights depend on objective strain invariants. A negative-semidefinite logarithmic strain has zero tensile weight, leaving its drained compression energy undegraded. Expanding the reference drained energy and log U at the identity gives the usual quadratic isotropic energy and its signed spectral parts. Multiplying by the bounded partition weights therefore produces the claimed Wilson–Landis leading elastic split. This finite extension is correctly identified as a constitutive choice, not as an equation uniquely prescribed by Wilson–Landis.

For an independent scalar check, let phi = phi_s0, k = K/K_s, chi = g_m(1-d), c = (phi-k)(1-chi)/K_s and x = k(1-chi). These are review algebra only, not proposed manuscript symbols. The storage penalty is `[x ln J - phi ln bar J]^2/(2c)`. At zero damage, adding the drained `K (ln J)^2/2` gives exactly the reference logarithmic distension and mineral terms: the coefficients of `(ln J)^2`, `ln J ln bar J`, and `(ln bar J)^2` agree independently. The uniform intact-field qualification at `sections/coupled_theory.tex:752` correctly ensures zero fracture energy.

Differentiation with respect to bar J gives the stated intrinsic-pressure equation `phi ln bar J - x ln J + c(p+h_s)bar J = 0`. Its positive-pressure monotonicity and reference-connected suction branch are described correctly. The pressure transform W' = W'' + phi p bar J preserves the source convention. Stationarity cancels the implicit mineral derivative, giving `-partial_p(W'-Jp) = J-phi bar J`, the reference water volume. The intact derivative produces the source's finite B, including the pressure-dependent denominator.

At the reference state with higher-order fracture energy, the mineral tangents give B = 1-x = B_0+(1-B_0)chi and pressure compliance c. The Wilson–Landis identification `1/N = (phi_s0-K/K_s)/K_s` equals their `(B_0-varphi_0)(1-B_0)/K` exactly. Thus intact Biot matching and the damaged storage match are both obtained, rather than inferred from one another.

Under the stated scaling, the first-order mineral solution is `phi (bar J-1) = eta(x tr eps_hat-c p_hat)+O(eta^2)`. Substitution into the pressure potential yields, after removing the constant initial fluid-volume term, the pressure work `-(1-x)p_hat tr eps_hat`, storage `-c p_hat^2/2`, the spectral elastic energy, and `phi h_hat`. This independently verifies the signs and factors in the limiting energy. Differentiation yields the displayed limiting stress, fluid content, damage force and microstress in Appendix C.2. Current-solid-volume crack weighting and the spatial gradient metric survive in the finite calculation; their leading limits and the effective reference toughness are consistent with the stated eta-squared scaling.

The full-damage intrinsic-volume constraint, finite-compressibility limitation, single-solid/incompressible-water scope, and distinction from the active intrinsic Newtonian flow law are stated explicitly. A constitutive limit is not presented as a completed spatial propagation verification.

## Reproduced verification

Executed both frozen verification scripts in memory, suppressing artifact writes so neither the snapshot nor live scientific files changed. All ten symbolic checks return zero. The numerical checks pass for exact intact finite energy, compression, mineral stationarity, five limiting coefficients, finite objectivity and the scalar-distension identity. The maximum scaled differences at eta = 1e-4 are approximately 5.1960e-4 for energy, 1.4506e-3 for stress, 5.8911e-5 for fluid content, 9.7455e-4 for damage force, and 2.7902e-7 for microstress. They show the reported first-order trend.

## Required changes

None identified within this review scope.

## Optional note

D-O1 — `validation/moose/wilson_landis/reference_model_reduction/check.py:41`: the tiny numerical cutoff at a zero spectral denominator is appropriate for this verification witness at the tested scales. A future production material should define and verify its derivatives at rotations and spectral switching states explicitly. The manuscript does not claim such a production implementation, so this is outside the present acceptance scope.

ACCEPT
