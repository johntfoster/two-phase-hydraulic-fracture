# Independent source-fidelity and evidence review

- Review date: 26 October 2026.
- Frozen snapshot: `reviews/notation-20261026-r1/snapshot`.
- Snapshot ID: `d277f5ba2063dab4cd9ac2cac588fe08b7ec0384199c226bf168bbd85ec5d1c1`.
- Scope: fidelity to pinned parent notation; mathematical equivalence of the notation revision; continuing support for numerical claims. This is an independent simulated AI review, not external peer review.

## Integrity and evidence

The SHA-256 digest of `MANIFEST.json` equals the stated snapshot ID. All **127/127** manifest payloads match. All **18/18** files in `provenance/parent-theory.json` match their pinned digests. The controlling parent revision is `b0610a4f520de54bd164d345e6654a8b206ba376`.

Comparison with `reviews/final-20261026-r1/snapshot` finds eight changed payloads: the PDF, log and auxiliary build files; `defs.tex`; the equation map; and the introduction, coupled-theory and verification sections. In particular, **81/81** implementation, validation and figure payloads, excluding the intentionally updated equation map, are byte-identical.

I independently executed the frozen `validation/check_full_constitutive.py` with `/home/jfoster/miniconda3/envs/moose/bin/python -B`, capturing stdout in memory. All **204/204** checks pass; every complete check record and every recorded source digest matches `validation/evidence/full-constitutive-extended-2026-10-26.json` exactly. Maximum scaled discrepancy is **5.566405739121372e-10**, against the stated **3e-7** tolerance. No files in the snapshot were modified by this check. I did not rerun the compiled MOOSE suite: its implementation, input decks, raw results and evidence are unchanged, and this review does not claim a new compiled run.

## Source notation and mathematics

The major requested repair is effective:

- Intrinsic density and pressure use the parent's bars; the equivalent pressure is `bar p_E`, and the neutral potential is `hat mu_xi`. The latter is grounded in the parent's `eq:MC_absolute_neutral_component_potential` and `eq:MC_neutral_component_euler_identity`; the neutral/electrochemical equality is stated rather than silently dropping the distinction.
- Phase indices, skeleton motion, reference/current domains, current mass flux and phase-attached insertion retain the parent meanings. `J rho_f` is explicitly distinguished from a fluid-attached material measure.
- Phase-following intrinsic-density derivatives and skeleton-following phase-fraction derivatives remain distinct. The two previously established accounting corrections have not been removed by cosmetic substitution.
- The reaction rate uses `K_(m)/theta_0`, matching the isothermal specialization of the parent's `eq:onsager_reaction_rate_variational`; the code-to-manuscript map explicitly identifies the old numerical mobility with this ratio. No temperature factor was inadvertently inserted into the numerical problem.
- The cross-phase mass ratio is written explicitly; it is not substituted for the parent's within-phase component fraction. The former composition-chain shorthand is expanded into derivatives with respect to both partial solid densities. The identity `rho_A partial_A + rho_B partial_B = 0` holds for the degree-zero composition functions and preserves the cancellation in fraction equilibrium, while retaining the required contribution to the mass potentials. The distinction between `pi_s/phi_s` and the fixed-composition intrinsic pressure in Model II is explicitly stated.
- The reference-energy derivatives, spatial damage-gradient metric, conservative total-momentum identity, transfer kinetic offsets and closed-system energy inequality are algebraically equivalent to the accepted formulation after expansion of the old aliases. The substantive constitutive model and numerical parameter values have not changed.
- New damage notation is appropriately damage-specific. The source-level macros `compforce`, `refenergy` and rate macros expand to displayed parent expressions and do not introduce new rendered aliases.

The essential shear/skeletal/grain moduli in the illustrative verified energy are clearly identified as numerical constitutive parameters, not replacement names for parent fields. Their retention keeps the tested energy explicit. The package explains why historical code and audit identifiers remain unchanged.

## Required minor correction: remove unnecessary non-phase-field example symbols

The user's instruction is expressly narrower than ordinary mathematical equivalence: new symbols should be associated with phase field. Two optional, untested examples still introduce non-parent material symbols that are unnecessary to this manuscript:

1. `sections/coupled_theory.tex`, caloric paragraph near lines 443--448: the optional thermal completion introduces `c_{v xi}`. The parent caloric quantities are already present. Remove the optional explicit caloric formula/constant and retain the statement that the isothermal energy admits a smooth thermal completion and does not imply zero entropy.
2. Same file, paragraph immediately after `eq:ct-fluid-eos`, near lines 658--661: the unused ideal-gas alternative introduces `c_g`. Remove this optional alternative; the explicitly stated barotropic test energy already supplies both fluid closures and all reported verification.

These are small scope/notation fixes, not demonstrated scientific or numerical defects. They do not require changing the verified energy, data, code, essential test parameters, or parent source. No other required corrections were identified within this review scope.

MINOR REVISION
