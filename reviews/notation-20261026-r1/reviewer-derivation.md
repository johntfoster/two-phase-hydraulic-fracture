# Independent derivation and parent-notation review

Date: 2026-10-26. This is simulated AI peer review.

## Candidate and integrity

Reviewed immutable candidate `reviews/notation-20261026-r1/snapshot`, identifier
`d277f5ba2063dab4cd9ac2cac588fe08b7ec0384199c226bf168bbd85ec5d1c1`.
The SHA-256 of the raw `MANIFEST.json` bytes equals that identifier. Independently
rehashed **127/127 listed payloads**, with no missing files or mismatches.
Checked the 18 parent-provenance records against both candidate-bundled and
repository-pinned parent files: **36/36 comparisons passed**. Parent revision is
`b0610a4f520de54bd164d345e6654a8b206ba376`.

Compared candidate with `reviews/final-20261026-r1/snapshot`. Exactly eight
payload hashes differ: three build products, `defs.tex`, three manuscript
sections, and `moose_app/EQUATION_MAP.md`. All **81** payloads under
`moose_app/`, `validation/`, and `figures/`, excluding the equation-map document,
are unchanged. No new numerical campaign was performed or is claimed here.
Review was read-only except for this report.

## Required correction

### ND-01 — preserve the parent's distinction between skeleton and grain moduli

**Location:** candidate `sections/coupled_theory.tex:131–146`,
`eq:ct-model-I`, and the corresponding occurrences in
`eq:ct-compatible-family`.

The candidate assigns `K_s` to the **skeletal** bulk-energy coefficient and
`K_{gs}` to the grain-density coefficient. This is not the parent's notation:

- `references/parent-theory/sections/multicomponent_solids.tex:5999–6008`
  explicitly uses `K_s^\star` for the skeleton bulk modulus in
  `eq:MC_component_transformed_volumetric_energy`.
- `references/parent-theory/sections/correspondence_to_other_theories.tex:838`
  explicitly uses `K_s` for the **solid-grain** bulk modulus in the Biot storage
  specialization. The fluid counterpart is `K_f` at line 810.

Calling these parameters “not ... aliases for parent quantities” does not
resolve the reuse of the parent's `K_s` for a different physical role. The
user specifically requested parent notation throughout, with new notation
restricted to phase-field quantities. Restore the skeleton/grain distinction
and document the correspondence of the illustrative coefficients to the
parent material parameters, including the reference state where necessary.
In doing so, do not identify a reference EOS coefficient with a current tangent
bulk modulus without its density factor: for the present linear-density EOS,
the intrinsic tangent modulus is
`bar rho_s * partial bar p_s / partial bar rho_s = K_gs * bar rho_s/bar rho_s0`
at fixed damage/composition. Keep the numerical energy and parameter values
unchanged. The existing equation-map documentation can preserve the old code
identifiers while giving their corrected manuscript meaning.

This is a localized notation/source-fidelity defect, not evidence that the
underlying verified constitutive example must change.

## Substantive mathematical checks

1. **Cross-phase composition rewrite.** Let the old ratio denote
   `rho_B/(rho_A+rho_B)` solely for this comparison. Its partial derivatives
   are `-rho_B/(rho_A+rho_B)^2` and
   `rho_A/(rho_A+rho_B)^2`. Therefore the candidate's expanded
   `sum_zeta [rho_zeta partial psi_zeta^d/partial rho_t +
   phi_zeta partial h_zeta/partial rho_t]` is exactly the old
   `K_zeta Z_t`. The weighted sum over `t` is zero by degree-zero
   homogeneity. The candidate's composition rate, raw energy rate, primitive
   multipliers, and neutral potentials retain this chain rule. Fixed partial
   densities versus fixed ratio give the same intrinsic-density partial for
   this restricted constitutive dependence. There is no lost conversion term.

2. **Pressure and potential convention.** The revised barred intrinsic
   pressures, equivalent pressure, and neutral `hat mu_xi` restore parent
   names. `pi_s` retains the cross-phase contribution; it is not silently
   replaced by `phi_s bar p_s`. Fraction variation cancels that contribution,
   while the mass potential retains it. Explicit crack insertion cancels
   between `psi_s` and `pi_s/rho_s`, as in the accepted formulation.
   The neutral/electrochemical distinction is explicitly stated and the parent
   transfer reference and `D_S tau/Dt=|v_S|^2/2` are preserved.

3. **Energy and rates.** The removed conservative-rate operator is expanded
   correctly using phase transport and the source-carried energy term.
   Parent entropy `mathfrak s_xi`, interfacial internal energy `u_gamma`, heat
   flux, and interaction supply replace the old aliases without changing the
   signs. The moving-domain capillary storage/power correction and the
   phase-following intrinsic fluid-density correction remain present.
   Free-energy and kinetic-energy identities have opposite reversible
   fraction-interaction powers; their sum recovers the same total-energy law.
   The kinetic one-half conversion term has not been dropped.

4. **Strong/weak forms.** Replacing reference mass aliases by `J rho_xi`
   preserves their independent-variable meaning, explicitly stated before
   reduced-energy differentiation. Composition homogeneity removes the common
   volumetric dilution contribution to the deformation derivative. The
   resulting pressure sum and metric stress therefore equal the previous
   reduced-energy derivative. Reference momentum weak forms retain the same
   pressure-fraction forces and natural tractions, with current boundary work
   explicitly equivalent by Nanson's formula. The scalar tests have merely
   been renamed; no additional mass evolution equation is introduced.
   Damage and transfer-potential weak forms preserve their operators.

5. **Constitutive example and dissipation.** Expanding the former elastic,
   grain-energy, density-ratio, and reaction-offset aliases reproduces the
   old model. The parent reaction mobility `K_(m)/theta_0` has the same value
   as the old numerical mobility, and the reaction/drag/damage dissipation
   signs are unchanged. The degree-zero composition law and tensor
   pressure-path derivative are retained. No scientific change requiring a
   new PDE verification campaign was identified.

## Disposition

The main algebraic notation migration is sound. Resolve ND-01 and freeze a
new candidate before claiming complete compliance with the user's notation
instruction. No additional required mathematical correction was identified.

MINOR REVISION
