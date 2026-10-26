# Independent source-fidelity review: notation round 2

- Frozen snapshot: `reviews/notation-20261026-r2/snapshot`.
- Snapshot ID: `ce0da605460217e39cef905f2b2af60f7463e961482f19258a177bf874f7bc99`.
- Review date: 26 October 2026.
- Independent simulated AI review; scope is parent-notation fidelity and preservation of the verified constitutive model.

## Verified integrity and resolved findings

All **127/127** payload SHA-256 digests match `MANIFEST.json`; its digest equals the stated snapshot ID. All **18/18** pinned parent files match `provenance/parent-theory.json`. The implementation, validation and numerical figures are unchanged from round 1, for which this reviewer independently reproduced all 204 constitutive check records exactly. Those checks were not rerun in round 2.

The optional caloric `c_v` and unused ideal-gas `c_g` examples have been removed, resolving both required findings from round 1. The fixed common temperature is now explicitly the parent's `theta = theta_S = theta_F`; the numerical reaction mobility remains `K_(1)/theta = 0.08`, with no change in kinetics. Parent density, pressure, phase rate, neutral-potential and phase/component distinctions remain intact.

The reference grain/fluid coefficients `K_s|_0` and `K_f|_0` are distinguished from current tangent moduli. For the stated EOS the current tangent is the reference coefficient times intrinsic-density ratio, as now explicitly stated for the fluid. This correction avoids falsely assigning a constant current bulk modulus to the logarithmic density energy.

The explicit shear tangent is mathematically consistent. At the stated undeformed, undamaged, zero-gradient reference state, a simple shear `F = I + t e_1 tensor e_2` has `J = 1` and `tr(F F^T) - 3 = t^2`. Consequently `bar rho_s0 partial^2 psi_s / partial F_12^2 |_0` recovers exactly the tested shear coefficients 1.4 and 0.9. The macro introduces no rendered alias, and the damage and density terms do not contaminate this reference derivative.

## Required minor source-notation correction

The new use of **`K_s^star` as the unchanged mass-specific-energy parameter is not yet the same normalization as the pinned parent's quantity**.

The parent `sections/multicomponent_solids.tex`, `eq:MC_component_transformed_volumetric_energy` and `eq:MC_component_double_prime_trace_from_energy` (approximately lines 6001--6033), introduces the transformed volumetric energy and explicitly obtains

`tr(sigma_s'')/3 = K_s^star log J`.

By contrast, the proposed `eq:ct-model-I` and `eq:ct-compatible-family` place this coefficient inside a mass-specific energy divided by `bar rho_s0`, and yield the volumetric contribution

`phi_s (bar rho_s/bar rho_s0) g_s K_s^star log J`

to the phase single-prime stress. At zero damage and zero pressure this still differs from the parent phase-stress coefficient by `phi_s`. Thus the notation substitution preserves the old numerical law, but the assertion “The parent K_s^star is the skeletal bulk modulus” disguises a different normalization. Identical physical units and the generic name “bulk modulus” do not establish identical parent meaning.

**Required resolution:** retain the verified numerical energy but express this reference bulk-energy coefficient as an explicit reference derivative of the parent specific energy, analogous to the new shear derivative, or provide a precise conversion to the parent's phase-stress-normalized `K_s^star`. Do not simply change the energy coefficient numerically to force equality. Update the code-to-equation mapping accordingly. An explicit reference tangent along isotropic deformation at fixed intrinsic density is sufficient and needs no new symbol; the existing numerical values 2.6 and 1.8 can be retained as values of that tangent.

This is a local normalization/notation correction, not evidence that the unchanged numerical model is incorrect. No other required corrections were identified in this round.

MINOR REVISION
