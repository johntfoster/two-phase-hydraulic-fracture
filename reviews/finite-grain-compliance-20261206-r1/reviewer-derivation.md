# Independent simulated AI scientific review — derivation

Snapshot: `91f8364755694f9d088bdf39553de7f1f853292a69d22312f7acd4944546fb20`.

This review concerns the finite-grain-compliance amendment and its declared local, confined and short prepared-crack evidence. It does not approve the whole project, propagation, opening resolution, completed Wilson–Landis figures, or a general solver-conditioning claim. I read only the immutable snapshot and its manifest/identifier, and did not consult other reviews. No MOOSE simulations were launched.

## Integrity and reproduction

**D-01 — Verified snapshot and scoped bindings.** SHA256 of `manifest.json` equals the declared identifier and `snapshot-id.txt`. I rehashed all **963** listed payloads: none was missing or mismatched. I additionally checked all **264** bindings in the finite-grain-compliance receipts against snapshot files, applying `BINDING_RESOLUTIONS.json` by both logical path and expected digest. All resolve. In particular the historical confined-cell auditor resolves to its archived executed bytes, while the subsequent audit binds the current snapshot auditor. The active material source and the executed cohort material source are byte-identical. The supplied application library hashes to `f79f04a964e664433c6c673316f7dcf7b783399ac11807743939f6bba34284a5`.

The environment's `python` alias is absent; `python3` is available. This did not prevent read-only analytical checks. I independently recomputed all 14 stored transient material probes with 90-digit arithmetic and the principal Lambert-W representation of the mineral root, rather than the archived Newton iteration. The largest relative discrepancy against the compiled phase increments is **4.673e-16**; expected zero rates satisfy the stated absolute gate. No external framework rebuild or expensive replay was attempted. There is no unresolved missing payload or binding in the scoped checks I examined.

## Scientific findings

**D-02 — Compliance and intact normalization are consistent.** `sections/constituent_extension.tex:6–43` distinguishes drained moduli per reference mixture volume, intrinsic grain compliance, and fixed reference solid mass. With `chi=g_m`, `x=(K/K_s)(1-chi)` and `C=c0(1-chi)+phi_s0 beta_s chi`, the units of `C` are inverse pressure and the numerator of the penalty is dimensionless. The factor `phi_s0` in the damaged endpoint is necessary. At damage zero, completing the square in the new energy recovers the intact finite reference energy at `sections/coupled_theory.tex:464–477`, not merely its quadratic approximation. The pressure transform and fixed-mass volume conversion agree with the supplied Foster–Xu reference's pressure-transform/Biot construction and intrinsic-volume identities. `moose_app/src/materials/ADReferenceDamageEnergy.C:368–373` implements those coefficients directly.

**D-03 — Mineral equilibrium, admissibility and storage are correct.** Differentiating the unrelaxed energy plus `phi_s0 p_E r` with respect to `r=bar J` gives exactly `phi_s0 log(r)-x log(J)+C(p_E+h_s)r=0` (`coupled_theory.tex:332–363`). Writing `t=p_E+h_s`, its pressure derivative at fixed deformation/damage/gradient gives

`d(J phi)/dp_E = phi_s0 C r^2 / (phi_s0 + C t r)`.

Thus storage is positive on the specified positive-tangent branch when `C>0`. At full damage and zero mineral load it is `phi_s0 beta_s`; intrinsic compliance alone would have the wrong normalization. Suction requires an existing positive-tangent root as well as positive pore volume. The implementation brackets the increasing branch and rejects inadmissible pore volume (`ADReferenceDamageEnergy.C:58–85,403–415`); it does not assert that finite compliance removes the compression boundary. The supplied suction and both-sides-of-pore-boundary probes support the qualified statement.

**D-04 — Relaxed stress, damage and gradient terms follow the same potential.** The envelope derivative holds mineral volume fixed before substituting equilibrium. It gives the `x t r F^{-T}` stress, the spatial-gradient metric stress, and damage contributions `t r x_d log J -(t r)^2 C_d/2`. These agree between `coupled_theory.tex:365–407` and `ADReferenceDamageEnergy.C:397–417`. In particular, the sign and factor one-half of the new compliance derivative are correct. The implemented spatial root gradient includes pressure, saturation, damage and crack-energy gradients and the common positive-tangent denominator. The independent reader differentiates the unrelaxed scalar potential at fixed independently solved mineral volume (`validation/reference_model/damaged_grain_reference.py:20–30,52–76`). Its reported material maximum scaled defect is 4.898e-10; mixed pressure reciprocity has maximum defect 1.541e-10, both below the unchanged 2e-6 gate. These are distinct value/derivative checks, not a proof of global stability.

**D-05 — The transient increment retains damage-dependent compliance exactly.** Subtraction of the old and new mineral equations with `y=log(r_new/r_old)` gives

`phi_s0 y + C_new t_new r_old expm1(y) = x_new Delta(log J) + Delta(x) log(J_old) - Delta(C t) r_old`.

The code uses `Delta(C t)=C_new Delta(t)+Delta(C)t_old` and the exact polynomial damage increment (`ADReferenceDamageEnergy.C:338–346,378–392`). The separate phase-rate product at lines 442–450 telescopes to the difference of reconstructed old/new phase masses, retaining deformation, saturation, EOS and damage changes. It introduces no additional physical storage term. The independent Lambert-W recomputation above directly confirms the difficult tiny-increment cases, including damage changes at nonzero pressure and suction.

**D-06 — Both endpoints and the Wilson–Landis qualification are sound.** At physical full damage, `C=phi_s0/K_s` and `x=0`, so the mineral equation reduces to `log(r)+beta_s t r=0`. At explicit zero compliance, the full-damage endpoint is the constrained `r=1` limit. The material evaluates this without division by zero. The manuscript explicitly sets beta_s zero throughout the damage profile for the matched Wilson–Landis reduction and scales fracture energy with the square of the small-opening parameter (`coupled_theory.tex:503–507,641–728`). Finite physical compliance contributes first-order storage and does not recover that tangent merely by reducing strain. The text also retains the separate flow-closure qualification. These restrictions are scientifically necessary and correctly stated.

**D-07 — Evidence claims remain within their demonstrated domain.** The confined-cell audit checks separately supplied boundary volume and numerical mass flux, retaining the signed backward-Euler energy remainder. The four prepared-crack comparisons preserve independent initial equilibria and distinguish separate gas/water mass work from mechanical work. The raw exact-zero essential-test failures remain visible; the subsequent explicit lift bounds their omitted work without modifying the solution or relaxing the 2e-6 work gate. Across these four lift receipts the largest relative essential-work bound is 2.259e-19. The manuscript reports direct-solver counts as empirical observations and explicitly records the third-step failure under changed scaling (`two_phase_grain_compliance_checks.tex:19–20,41–59,79–116`). It distinguishes sampled admissibility, static candidates and short transients from propagating-crack or physical wall-resolution evidence. Those distinctions are appropriate.

## Required corrections

None identified within this intermediate review scope.

## Optional notes

**D-N01 — Make the general storage expression explicit.** Consider displaying the positive-branch derivative in D-03 next to `eq:ct-full-damage-mineral-storage` (`coupled_theory.tex:649–659`). The endpoint and physical interpretation already follow correctly, so this is an exposition improvement rather than a correctness requirement.

Outstanding whole-project scientific, editorial, propagation and opening-resolution gates remain outstanding under this verdict.

ACCEPT
