# Independent notation and exposition re-review

Date: 2026-10-26.
Frozen snapshot: `ce0da605460217e39cef905f2b2af60f7463e961482f19258a177bf874f7bc99`.
Role: notation, first-use definitions, parent fidelity, and rendered exposition.
This is a simulated AI review, not journal acceptance. No snapshot or manuscript file was edited.

## Integrity

All **127/127** manifested file hashes match, with no missing or unlisted payloads. The manifest SHA-256 equals the assigned identifier and `SNAPSHOT_ID`. I rechecked all 127 hashes after the review. Relative to the r1 snapshot, the changes are limited to the three manuscript build products, macros, coupled theory, verification text, and the implementation equation map. Numerical source and evidence files are unchanged; this review does not claim a new numerical rerun.

## Required-finding disposition

**N1 resolved.** The skeleton bulk parameter is now the parent's `K_s^\star`, distinguished from the parent's grain `K_s`. The density energies use the explicitly evaluated parent reference tangents `K_s|_0` and `K_f|_0`. These are evaluations of existing quantities, not new renamed moduli. The reference state is defined immediately after Eq. (10); the fluid evaluation and current tangent are stated immediately after Eq. (42).

I independently differentiated the displayed fluid pressure law. It gives
`K_f = \bar\rho_f (\partial\bar p_f/\partial\bar\rho_f) = (K_f|_0)\bar\rho_f/\bar\rho_{f0}`,
and at reference density its value is exactly `K_f|_0`. This preserves both the parent current-tangent meaning and the old verified constant coefficient. The analogous grain pressure retains the same reference/current distinction at fixed damage and remaining constitutive coordinates. The renamed reference coefficient is propagated through the stress, pressure, incompressible limit, density elimination, and pressure-path denominator. No change to the numerical energy family is introduced by these evaluations.

**N2 resolved.** The ungrounded shear alias is replaced by the explicit reference derivative of the parent's specific energy, `\bar\rho_{s0}(\partial^2\psi_s/\partial F_{12}^2)|_0`. This is a component derivative of an existing energy and deformation, not a new physical symbol. Its reference state is locally defined. I independently checked the simple-shear path `F=I+z e_1\otimes e_2`: determinant is one, the trace increment is `z^2`, and the displayed derivative recovers exactly the previous shear coefficient when damage and its gradient vanish. The reference numerical values remain 1.4 and 0.9. The optional `c_{v\xi}` and `c_g` examples are removed, while the thermal-completion requirement is expressed through parent energy/entropy quantities. Searches found no remaining manuscript occurrences of those removed constants, the old modulus aliases, the old shear alias, or `\theta_0`.

**N3 resolved.** The common fixed temperature is explicitly identified with the parent solid and fluid temperatures at the outset. This common-temperature specialization propagates to the first law, entropy inequality, reaction mobility, dissipation, and homogeneous verification without altering the numerical mobility 0.08. Total density is defined as the phase sum at its first use. The external damage force, internal resistance, and boundary microtraction are locally identified after their introduction in Eq. (16).

The derivative display numbered (46) now has the source label `eq:ct-reduced-scalar-derivatives`.

## Complete notation and exposition judgment

The r1 full audit remains applicable to the unchanged material, and I checked the revised definitions and propagation against that audit. Intrinsic versus partial density, material versus skeleton-reference mass, phase versus skeleton rates, pressure/multiplier distinctions, capillary density, and the parent transfer convention remain explicit. The composition ratio and its derivatives are written in existing densities instead of a new composition variable. Source macros expand to parent expressions. New named physical quantities are confined to the phase-field construction: damage, its gradients and energy/degradation, fracture parameters, microforces, viscosity/resistance, and loading.

The reference evaluation marker is locally specified rather than used as a substitute field. Numeric material choices are still clearly constitutive examples, not purported unique deductions from the parent. The original two extensive-accounting corrections remain expressly identified. No free/dummy-index capture is introduced. Current/reference gradients, spatial/reference damage microstress, reaction indices, and coordinate components retain their distinct roles. All `ref` and `eqref` targets resolve and no labels are duplicated. Scientific and verification qualifications are unchanged.

## Rendering

I rendered and inspected all 17 pages as a contact sheet and inspected enlarged pages 3 and 10, where the new explicit shear tangent and reference/current bulk-modulus expressions enter. The longer expressions remain readable, equations and numbers remain within margins, and no clipping or overlap was observed. The frozen log reports no undefined-reference, overfull-box, or underfull-box warnings.

## Verdict

All required findings from my r1 review are resolved. The revision meets the requested parent-notation discipline without changing the retained verified constitutive family. No required correction remains.

ACCEPT
