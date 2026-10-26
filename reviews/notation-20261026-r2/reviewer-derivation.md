# Independent derivation and parent-notation review — round 2

Date: 2026-10-26. Simulated AI peer review, not journal acceptance.

## Candidate integrity and scope

Reviewed immutable `reviews/notation-20261026-r2/snapshot`, identifier
`ce0da605460217e39cef905f2b2af60f7463e961482f19258a177bf874f7bc99`.
The SHA-256 of the raw manifest equals this identifier. Independently rehashed
**127/127 payloads**, with no missing files or mismatches. Checked all 18 pinned
parent-provenance records against both the candidate parent copy and the
repository parent copy: **36/36 comparisons passed**. The pinned parent remains
revision `b0610a4f520de54bd164d345e6654a8b206ba376`.

Compared the full governing-section diff against round 1 and the scientific
payload hashes against the originally accepted final snapshot. All **81** files
under `moose_app/`, `validation/`, and `figures/`, excluding the equation-map
documentation, remain byte-identical. This review does not claim a new PDE
campaign. Only this report was written; neither snapshot was changed.

## Required-finding resolution

**ND-01 is resolved.** The skeletal coefficient is now `K_s^\star`, preserving
the parent's distinction from the intrinsic grain modulus `K_s`. The chosen
solid and fluid EOS coefficients are the reference evaluations `K_s|_0` and
`K_f|_0`, not falsely identified with their current tangent values. The candidate
explicitly states the varying current fluid tangent, and the same solid
relation follows directly at fixed damage/composition from the displayed EOS:

`bar rho_s * partial bar p_s/partial bar rho_s =
(K_s|_0) * bar rho_s/bar rho_s0`.

The reference values and skeletal coefficients remain the previous numerical
values. Code names may remain unchanged under the explicit equation-map
correspondence; no implementation alteration is needed for this notation fix.

## Reference shear-tangent consistency

The new displayed coefficient is
`bar rho_s0 * (partial^2 psi_s/partial F_12^2)|_0`.
Its definition is self-consistent, not a change of constitutive stiffness.
To check it, take the one-component perturbation
`F = I + epsilon e_1 tensor e_2`, holding the other constitutive arguments
fixed at the stated undamaged, no-gradient reference state. Then

- `J=1` exactly;
- `tr(F F^T)-3=epsilon^2`;
- `g_s(0)=1`, also for the specified common degradation;
- the density energy is independent of this shear perturbation;
- the crack energy vanishes because damage and its gradient are zero.

Thus the specific energy contains exactly one-half of the reference shear
tangent times `epsilon^2`. Its second derivative returns the coefficient used
in the energy after multiplication by `bar rho_s0`. The values `(1.4,0.9)` in
the verification section therefore reproduce the original energy and stress.
The defining tangent is an evaluated material constant: subsequent constitutive
differentiation does not differentiate its reference-state definition as a
current-state function. The text's reference evaluation makes this clear.

## Governing-equation assessment

The cross-phase composition rewrite remains algebraically equivalent. The two
partials of `rho_B/(rho_A+rho_B)` are respectively
`-rho_B/(rho_A+rho_B)^2` and `rho_A/(rho_A+rho_B)^2`; the expanded summed energy
partials reproduce the previous composition force times these factors. Their
density-weighted sum is zero, retaining the correct composition rate,
primitive multiplier contributions, mass potentials, and reduced deformation
derivative. No cross-phase derivative or reaction-power term is lost.

The parent pressure and neutral-potential conventions remain explicit.
Composition terms cancel in fraction stationarity but survive in mass
potentials. Transfer-work recovery and the reference normalization retain
`D_S tau/Dt=|v_S|^2/2` and all fluid kinetic offsets.

The free-energy, kinetic-energy, thermal, and entropy equations retain their
previous signs, source-carried terms, conservative capillary-domain storage,
and phase-following fluid-density work. Replacing the fixed-temperature alias
by the explicitly fixed common parent temperature does not alter rates or
mobility: the verification value `K_(1)/theta=0.08` is unchanged. Removing the
optional caloric and ideal-gas examples removes unused example notation; it
does not alter the exercised constitutive branch.

Strong and weak forms, natural tractions, phase-fraction forces, reference
mass interpretation, damage metric stress, and pressure-path correction remain
equivalent to the previously checked equations. The added label for scalar
reduced-energy derivatives changes no formula. The expanded material
coefficients give the same stress, pressure and constitutive derivatives.

## Findings

No required correctness or parent-notation defect remains in the reviewed
derivation. The candidate satisfies this review's algebraic-equivalence and
source-notation checks while preserving the numerical model and its stated
verification scope.

ACCEPT
