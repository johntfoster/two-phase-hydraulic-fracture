# Independent simulated scientific review — derivation and correctness

This is a simulated AI review of the frozen revision, not journal peer review.

## Snapshot verification

Manifest SHA-256 independently calculated as
`1f39e6e455324cadc5657fa2117d109b52551be0d6669cea0bfa07d4c47a58dd`, matching
`snapshot-id.txt` and the assigned identifier. All 44 listed snapshot files
were independently rehashed: no missing payloads or mismatches. Review scope
is the revised reference-model extension, its notation and its constitutive
verification. No working manuscript or snapshot file was changed.

## Derivation findings

No required correctness changes were found.

1. `sections/coupled_theory.tex:634–675`: the one-solid specialization uses the
   reference's actual variables and normalizations. The displayed energy,
   mineral equation, Legendre transform and reversible Biot coefficient agree
   with the pinned source under the explicitly stated elastic specialization
   F^e=F and J^e=J. The distinction between reversible B and the reference's
   finite pressure multiplier alpha is retained.

2. `sections/coupled_theory.tex:699–735`: the finite split is mathematically
   admissible under the stated K>=2G/3 restriction. The source drained energy
   is nonnegative; the spectral fractions lie between zero and one and sum to
   one. For a rotation both drained energy and its defined parts vanish.
   With logarithmic strain L=eta sym(grad u_hat)+O(eta^2), the source drained
   energy is eta^2[Omega^++Omega^-]+O(eta^3), so the ratio construction gives
   eta^2 Omega^pm+O(eta^3). This also explains the limiting derivatives away
   from spectral switching surfaces. Superposed rotations leave F^T F and J
   unchanged, establishing objectivity of the bulk split. The spatial-gradient
   norm in the crack term is objective as well.

3. `sections/coupled_theory.tex:737–774`: write phi=phi_s0,
   x=(K/K_s)(1-g_m), c=(phi-K/K_s)(1-g_m)/K_s. The volume penalty is
   [x ln J-phi ln(bar J)]^2/(2c). Its intrinsic-volume derivative, including
   phi bar J h_s, produces exactly
   phi ln(bar J)-x ln J+c(p+h_s)bar J=0. At zero damage the expansion of the
   penalty together with K(ln J)^2/2 is identically the source logarithmic
   distension/mineral energy. For nonnegative p+h_s the mineral residual is
   strictly increasing on positive bar J, with opposite infinite endpoint
   limits, proving the claimed unique root. The suction branch qualification
   is appropriate.

4. `sections/coupled_theory.tex:776–847`: stationarity removes implicit mineral
   derivatives from the pressure transform. Thus -partial_p(W'-Jp)=J-phi bar J
   is the water reference volume. At the unstressed reference state,
   B=1-x=B_0+(1-B_0)g_m and partial_p(J phi_w)=c, as written. Expanding the
   mineral root gives bar J=1+eta[x tr(eps_hat)-c p_hat]/phi+O(eta^2).
   Substitution yields the stated -B p_hat tr(eps_hat)-c p_hat^2/2 pressure
   terms, plus the spectral elastic terms and phi G_cs_hat crack energy.
   The parameter map to Wilson–Landis Eq. (2.53) is exact:
   (B_0-varphi_0)(1-B_0)/K=(phi-K/K_s)/K_s.

5. `sections/reference_equations.tex:228–271`: stress, storage, damage and
   gradient coefficients follow by differentiating the limiting potential.
   The damage derivative of the pressure-squared term has the stated positive
   g_m derivative coefficient. The reference microstress is 2 phi G_cs_hat
   ell_0 grad_X d. The small-opening fracture scaling, constrained full-damage
   limit and separate flow-law condition are all explicit; the manuscript
   does not incorrectly assert a universal fully compressible finite-parameter
   reduction or a spatial fracture-simulation verification.

## Independent execution

Reran both frozen `reference_model_reduction` scripts with filesystem artifact
writes suppressed; no frozen or working evidence was overwritten. All ten
symbolic identities were zero. The numerical checks passed exact intact
finite energy, compression, mineral stationarity, all five limiting quantities,
frame indifference and the scalar-distension identity. Maximum scaled errors
at eta=1e-4 were approximately 5.1960e-4 (energy), 1.4506e-3 (stress),
5.8911e-5 (fluid content), 9.7455e-4 (damage force), and 2.7902e-7
(microstress), consistent with the frozen table and first-order convergence.

## Optional notes

- **D-O1** — `sections/coupled_theory.tex:752`: “At d=0 ... h_s=0” uses
  “intact” in the ordinary field sense, including zero damage gradient.
  Writing “For an intact field d=0, grad_X d=0” would make this local
  qualification maximally explicit. The surrounding setting makes the
  intended meaning clear; this does not invalidate the intact correspondence.
- **D-O2** — `validation/moose/wilson_landis/reference_model_reduction/check.py:41`:
  the tiny denominator cutoff is harmless at the tested scales, but a future
  production implementation should explicitly define derivatives at rotations
  and spectral switching states instead of treating this witness code as a
  complete nonlinear material implementation. The present manuscript makes
  no such implementation claim.

ACCEPT
