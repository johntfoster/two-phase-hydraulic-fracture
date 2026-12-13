# Independent final simulated scientific review — evidence and source fidelity

Scope: the frozen reference-model damage extension and its Wilson–Landis constitutive small-opening limit. This is a simulated AI review, not journal acceptance or verification of spatial fracture propagation.

## Snapshot integrity

The SHA-256 of `manifest.json` is `b73664875f80b0009849d6ac800b9b70bfbc968eeb242464cd314439832de810`, matching the declared snapshot identifier. All 44 payload hashes were rechecked; none was missing or mismatched. The review used only this snapshot and its included reference-source extracts. Verification scripts were copied to `.agent-runtime/r2-final-evidence-independent/` and executed there; frozen sources and evidence were not modified.

## Reproduction

Both `proof.py` and `check.py` exited successfully. All ten symbolic residuals are identically zero. All numerical evidence fields except the necessarily different copied-script path in `input_sha256` reproduced exactly, including every Table 3 entry after its displayed rounding.

The maximum scaled errors at eta = 1e-2, 1e-3, 1e-4 are:

| Quantity | 1e-2 | 1e-3 | 1e-4 |
| --- | ---: | ---: | ---: |
| Energy | 0.0516494015561 | 0.00519316363748 | 0.000519600464140 |
| Stress | 0.146479621033 | 0.0145229962066 | 0.00145058833144 |
| Fluid content | 0.00589622404500 | 0.000589156694191 | 0.0000589110197120 |
| Damage force | 0.0968503570983 | 0.00974004883312 | 0.000974554467073 |
| Microstress | 0.0000281614889003 | 0.00000278873042943 | 0.000000279022628696 |

The auxiliary intact finite-energy, compressive split, finite rotation and scalar-distension defects also reproduce the frozen data and the rounded manuscript values. The observed decrease supports the stated first-order convergence of the scaled constitutive coefficients.

## Scientific and source correspondence

The pinned reference defines W_s = rho_s0 psi_s per reference mixture volume, p = -(1/phi_s0) partial W_s/partial bar J, W'' by substitution of the mineral equilibrium state, and W' = W'' + phi_s0 p bar J. Revised Section 5.1 uses those same symbols and normalizations and reproduces the actual finite neo-Hookean/logarithmic energy and mineral law. Absence of plasticity explicitly permits J^e = J. Its finite B and B_0 agree with the source, with B distinguished from the finite pressure multiplier alpha.

The intact zero-pressure baseline is correctly identified as W''(F,0); the +/- superscripts are explicitly new fracture quantities. No independent named distension modulus is introduced. The finite split partitions the exact baseline energy, is objective, retains pure compression, and has the signed spectral quadratic limit. The numerical eigenvalue/expm1 evaluation is algebraically equivalent to the displayed energy and avoids small-strain cancellation in the neo-Hookean term.

Expanding the damaged logarithmic storage penalty at zero damage recovers the source energy exactly, not merely its Hessian. Its bar J derivative gives the displayed mineral residual, including the (p+h_s) bar J factor. The symbolic calculation verifies the exact intact mineral/B relations, damaged reference coupling and storage, and the leading pressure potential. The map 1/N = (phi_s0-K/K_s)/K_s equals the Wilson–Landis expression (alpha-varphi_0)(1-alpha)/K after B_0 = 1-K/K_s and varphi_0 = 1-phi_s0. This agrees with the included original Wilson–Landis Eq. (2.53) and the content, stress and damage relations in Eqs. (2.57)–(2.59).

The numerical witness solves pressure equilibrium before evaluating and differentiating W'-Jp. It retains both current-solid-volume fracture weighting and the spatial fracture-gradient metric. Energy, stress, fluid content, damage force and microstress are compared at the correct eta scalings. The fixed damage/reference gradient and eta-squared toughness assumptions are stated. The fully damaged state is disclosed as a constrained volume limit. Neither manuscript nor README claims that this revised constitutive family has already been used to reproduce propagation curves or that the active intrinsic Newtonian flow closure equals the Wilson–Landis dissipation law. Earlier evidence remains explicitly separate.

## Required corrections

None identified within this scope.

## Optional verification notes

V-O1 — The finite compression fixture in `validation/moose/wilson_landis/reference_model_reduction/check.py` is hydrostatic. A future nonhydrostatic state with all principal stretches below one would broaden the numerical illustration of the general undegraded-compression property already established by the spectral construction.

V-O2 — The symbolic split-limit check is an algebraic identity after assigning the leading spectral coefficients, rather than a matrix-log derivative calculation. The manuscript states the expansion and the numerical witness evaluates the full finite split, so the combined evidence supports the claimed limit. These witness scripts should retain their present material-point scope when used in a future implementation handoff.

ACCEPT
