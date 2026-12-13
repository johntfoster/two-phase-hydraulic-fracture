# Final independent simulated review — numerical evidence and source fidelity

Scope: the reference-model damage extension and its Wilson–Landis constitutive small-opening limit in the frozen scientific snapshot. This review does not establish journal acceptance or verify spatial fracture propagation. No earlier reviewer report or verdict was consulted.

## Snapshot integrity

The SHA-256 digest of `manifest.json` is `6cba4eefbfcd7cde68e76442f4cfebc12374157e1e6b24c4e5a905de325d0a80`, matching `snapshot-id.txt` and the requested identifier. All 44 payload files are present and match their declared hashes. The snapshot was not modified.

## Independent reproduction

Copied only the frozen `proof.py` and `check.py` into `.agent-runtime/final-reference-evidence-independent/` and ran them there. Both completed with exit code zero. All ten symbolic differences are identically zero. Every numerical case and every reported auxiliary defect exactly matches the frozen evidence JSON.

The reproduced maxima for eta = 1e-2, 1e-3, 1e-4 are:

| Quantity | 1e-2 | 1e-3 | 1e-4 |
| --- | ---: | ---: | ---: |
| Energy | 0.05164940155610065 | 0.005193163637477127 | 0.0005196004641403462 |
| Stress | 0.14647962103282097 | 0.014522996206590477 | 0.001450588331442404 |
| Fluid content | 0.005896224045004006 | 0.0005891566941913506 | 0.00005891101971200463 |
| Damage force | 0.09685035709831702 | 0.009740048833117854 | 0.0009745544670725081 |
| Microstress | 0.00002816148890025759 | 0.000002788730429434047 | 0.0000002790226286963904 |

These values round to every entry in Table 3. The intact reference-energy, compression-split, finite-rotation and scalar-distension defects also match the appendix: approximately 1.39e-15, 2.22e-16, 7.63e-17 and 8.10e-12.

## Scientific and source assessment

The pinned reference source defines `W_s = rho_s0 psi_s` per reference mixture volume, `p = -(1/phi_s0) partial W_s / partial bar J`, and `W' = W'' + phi_s0 p bar J`. The revised single-solid section preserves those symbols, factors and held-fixed variables. Plasticity is excluded explicitly, so replacing J^e by J is justified. The source neo-Hookean shear term, logarithmic distension/mineral energy and mineral residual are recovered exactly in the uniform intact field, not only to quadratic order.

The new logarithmic storage penalty in `sections/coupled_theory.tex:741–748` produces the stated mineral equilibrium on differentiation. At zero damage its expansion, combined with the drained volumetric term, equals the pinned source energy. The finite split partitions the source drained energy and tends to the Wilson–Landis spectral split. The numerical implementation evaluates the same finite split through principal logarithmic strains. Its stable expm1 formula is algebraically equivalent to the reference isochoric neo-Hookean energy.

The source-to-Wilson–Landis conversion is correct: B_0 = 1-K/K_s, phi_0 = 1-phi_s0, and 1/N = (phi_s0-K/K_s)/K_s. This equals their Eq. (2.53). The limiting fluid content, pressure coupling and signed spectral strain energies agree with the preserved Wilson–Landis Eqs. (2.57)–(2.59), including the damage-variable reversal. Pressure elimination and energy differentiation are performed in the proper order. Current-solid-volume fracture weighting and the spatial crack-gradient metric remain in the finite calculation.

The small-opening scaling of strain, pressure and toughness is explicit. The full-damage intrinsic-volume constraint is acknowledged. The single-solid extension is distinguished from the four-phase logarithmic example, and the intrinsic Newtonian flow closure is distinguished from the Wilson–Landis flux-gradient law. The text does not claim a production implementation, a reacting extension or new spatial propagation verification. New and historical constitutive evidence use distinct directories.

## Required changes

None within this review scope.

## Optional observations

V-O1 — `validation/moose/wilson_landis/reference_model_reduction/check.py:144–153`: the finite pure-compression numerical fixture is hydrostatic. Adding a nonhydrostatic state with all principal stretches below one would broaden the illustration; the existing analytic partition establishes the general compression claim.

V-O2 — `validation/moose/wilson_landis/reference_model_reduction/proof.py:39–44`: the symbolic split-limit test is an algebraic leading-coefficient identity, rather than symbolic matrix-log differentiation. The manuscript's stated expansion and the independently evaluated finite-deformation tests provide the additional support, so this does not undermine the current qualified claim.

ACCEPT
