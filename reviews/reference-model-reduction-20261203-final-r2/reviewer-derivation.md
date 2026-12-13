# Independent final derivation review

This is a scoped simulated AI scientific review of the immutable final-r2 snapshot. It is not journal acceptance or verification of spatial fracture propagation. I did not consult other reviewer reports and did not alter scientific sources.

## Snapshot integrity

The SHA-256 of `manifest.json` is `b73664875f80b0009849d6ac800b9b70bfbc968eeb242464cd314439832de810`, matching the declared identifier. All 44 payload hashes verified. Both verification scripts were copied into an isolated temporary runtime workspace and run there; the frozen payload was not modified.

## Independent derivation assessment

`sections/coupled_theory.tex:634–674` reproduces the pinned pressure-coupling reference's neo-Hookean/logarithmic energy, mineral-volume equation, pressure transform, and finite reversible Biot coefficient. The normalizations agree: `W_s=rho_s0 psi_s`, `rho_s0=phi_s0 bar_rho_s0`, and `partial W_s/partial bar_J=-phi_s0 p`. Suppressing the elastic superscript is justified by the absence of plasticity. The zero-pressure baseline is now written as the reference's `W''(F,0)`; the spectral superscripts are explicitly identified as the new fracture split. I found no erroneous source-symbol attribution in this construction.

The finite split in Eqs. (39)–(41) is nonnegative under the stated restrictions, sums exactly to the reference drained energy, vanishes in its tensile part under purely compressive principal logarithmic strains, and is frame indifferent. Its continuous definition at proper rotations is appropriate for the energy. The logarithmic strain is `eta sym grad u_hat + O(eta^2)`, while the source drained energy has quadratic term `Omega^+ + Omega^-`; hence the split has the claimed spectral quadratic limit.

Expanding the storage penalty in Eq. (42) at zero damage, together with the drained `K (ln J)^2/2` contribution, recovers the entire reference logarithmic volumetric energy exactly. The stated uniform-intact-field condition removes the fracture contribution, so this correspondence is finite-deformation equality, not merely a tangent match.

For independent checking, denote the coefficient `(phi_s0-K/K_s)(1-g_m)/K_s` by `c` and `(K/K_s)(1-g_m)` by `x` within this review only. The volume penalty is `[x ln J-phi_s0 ln bar_J]^2/(2c)`. Its derivative produces exactly the displayed mineral residual `phi_s0 ln bar_J-x ln J+c(p+h_s)bar_J=0`. Its residual is strictly increasing for nonnegative effective pressure; the suction branch qualification is correct. Implicit differentiation gives the displayed damaged Biot coefficient and positive storage tangent at the stated reference order.

The transform `W'-Jp` has negative pressure derivative equal to `J-phi_s0 bar_J`, by mineral stationarity. With the prescribed eta-scaling, the order-eta mineral solution yields the limiting coupling term, negative pressure-square term, and reference-phase-weighted crack energy in Eq. (48). Differentiation reproduces the appendix's stress, fluid content, damage force and microstress, with the signs appropriate to `mu=1-d`. The current-volume fracture factor and spatial metric contribute beyond the retained order, as stated. The material mapping to Wilson–Landis is consistent, including `1/N=(phi_s0-K/K_s)/K_s`.

## Reproduction and claim boundaries

Both `proof.py` and `check.py` passed. All ten symbolic differences were zero. The numerical results reproduce the convergence table and the reported intact finite-energy, compression, rotation and scalar-distension defects. Stress, content, damage force and microstress converge under the declared scaling. The work correctly distinguishes this constitutive result from new MOOSE implementation or propagation verification. The constrained full-damage limit and the separate active intrinsic Newtonian shear closure are disclosed.

## Required changes

None identified within the review scope.

## Optional observation

D-O1: A future production material needs explicit derivative handling at rotations and spectral switches. The numerical witness's tiny energy cutoff is adequate for these verification states but is not a complete production tangent strategy. The present manuscript does not claim otherwise.

ACCEPT
