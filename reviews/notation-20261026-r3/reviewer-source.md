# Independent source-fidelity review: notation round 3

- Frozen snapshot: `reviews/notation-20261026-r3/snapshot`.
- Snapshot ID: `0cc935d6554ee12f3a68cf6c191908cff5afafa844e2b10ad7d7efd517eb12d9`.
- Review date: 26 October 2026.
- Independent simulated AI review. Scope: parent-notation fidelity, precise reference-tangent normalization, and continuing support for the unchanged scientific results.

## Integrity and evidence

All **127/127** manifest payload hashes match. The manifest SHA-256 digest equals the stated snapshot ID. All **18/18** pinned parent-source provenance hashes match. All **81/81** implementation, validation and figure payloads, excluding the intentionally revised equation map, are byte-identical to the accepted final scientific snapshot.

This reviewer independently reproduced all **204/204** constitutive checks in notation round 1: complete check records and source hashes matched the canonical evidence exactly, with maximum scaled error **5.566405739121372e-10**. Because all scientific implementation/evidence payloads remain unchanged, those checks were not repeated in rounds 2 or 3. No new compiled MOOSE execution is claimed by this notation review.

## Resolution of required findings

The optional non-parent caloric and ideal-gas symbols identified in round 1 remain removed. The parent common-temperature notation and reaction mobility normalization remain correct.

The round-2 normalization issue is resolved. The coefficient in the mass-specific volumetric energy is no longer called the parent's transformed phase-stress modulus `K_s^star`. It is explicitly

`bar rho_s0 [partial^2 psi_s / partial(log J)^2]|_0`,

with the derivative following varying `J` at fixed isochoric deformation `J^(-1/3) F`, at the undeformed, undamaged, zero-gradient reference state. This uses the parent specific energy and existing deformation measure without introducing a new rendered modulus symbol.

For this check, write `F = exp(t/3) I` and hold the other independent constitutive arguments fixed. Then `log J = t`, the isochoric invariant equals three, the grain-density energy is constant along the derivative, and fracture storage is zero. Since the chosen normalized degradation has `g_s(0)=1`, the second derivative of the specific energy is the original numerical volumetric coefficient divided by `bar rho_s0`. Thus the displayed tangent exactly preserves the original values **2.6 and 1.8**, with no phase-volume factor missing or inserted. The stress expression includes the original phase-density weighting, and the equation map now explicitly distinguishes this tangent from the parent's phase-stress-normalized quantity.

The parallel reference shear tangent is also consistent: along `F=I+t e_1 tensor e_2`, `J=1` and the isochoric invariant increases by `t^2`; multiplying the second specific-energy derivative by `bar rho_s0` returns the unchanged **1.4 and 0.9**. Reference grain/fluid moduli retain their tangent meanings and are explicitly distinguished from their current values.

## Full source-consistency disposition

The round-1 source findings remain satisfied: intrinsic density and pressure use parent bars; neutral potentials retain hats; current mass production and accumulated material insertion remain distinct; fluid-attached and skeleton-reference mass measures are not conflated; the parent's phase-following and skeleton-following material rates are used consistently; reaction mobility includes the parent temperature normalization; and cross-phase solid mass ratios are not relabeled as within-phase component fractions.

The expanded composition derivatives retain the tested mass-potential terms and their cancellation in phase-fraction equilibrium. Spatial damage-gradient stress, conservative energy accounting, transfer kinetic offsets, and numerical verification scope are unchanged. New rendered state/force notation is damage-associated, while source macros merely expand to the parent's existing quantities and explicit derivatives. Historical implementation identifiers are mapped rather than silently reinterpreted.

No required corrections remain within this review scope. All findings concern the exact round-3 snapshot above; earlier reports retain their historical verdicts.

ACCEPT
