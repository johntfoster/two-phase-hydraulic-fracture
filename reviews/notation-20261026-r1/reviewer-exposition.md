# Independent notation and exposition review

Reviewer role: notation, exposition, and rendered manuscript.
Review date: 2026-10-26.
Frozen snapshot: `d277f5ba2063dab4cd9ac2cac588fe08b7ec0384199c226bf168bbd85ec5d1c1`.
Scope: the exact `snapshot/` payload in this round; no manuscript edits were made.
This is a simulated AI review, not journal peer review.

## Integrity and scope

I recomputed SHA-256 for all **127/127** manifest entries: zero missing files and zero mismatches. The SHA-256 of the manifest itself equals both `SNAPSHOT_ID` and the assigned identifier above. There are no unlisted payload files after excluding the two self-describing metadata files. I rechecked all 127 hashes after reading and rendering the manuscript.

I read the manuscript root, macros, and all four included sections, compared the controlling parent root/macros and relevant governing and constitutive contexts, and compared the previous accepted snapshot. Only eight manifested payloads differ from that snapshot: the three manuscript build products, `defs.tex`, three manuscript sections, and `moose_app/EQUATION_MAP.md`. Numerical source/data files are unchanged. I did not rerun the numerical suite in this exposition review.

## Required corrections

### N1 — Preserve the parent's bulk-modulus meaning

Candidate `sections/coupled_theory.tex:130–146`, Eq. (10), uses `K_s` for a **skeletal** bulk coefficient and `K_{gs}` for grain compression. This directly conflicts with the controlling parent:

- `references/parent-theory/sections/multicomponent_solids.tex:6000–6010`, `eq:MC_component_transformed_volumetric_energy`, uses `K_s^\star` for the skeleton bulk modulus.
- `references/parent-theory/sections/correspondence_to_other_theories.tex:838–850`, `eq:biot_limit_porosity_tangent_storage`, uses `K_s` for the solid-grain bulk modulus.

Calling the candidate parameters material coefficients instead of aliases does not resolve this conflict. Restore the parent's distinction throughout the illustrative energy, stress, pressure, pressure-path, and limiting-case equations without changing the numerical constitutive family.

Do not mechanically rename `K_{gf}` to a constant `K_f` without preserving its definition: the parent defines the *current tangent* through `d\bar\rho_f/d\bar p_f=\bar\rho_f/K_f` at correspondence lines 810–811. For the candidate linear-density pressure law, that tangent is `K_{gf}\bar\rho_f/\bar\rho_{f0}`. An explicit reference-state evaluation of the parent modulus can represent the existing coefficient without creating a new alias. Apply the same care to grain reference/current moduli.

### N2 — The remaining non-phase-field coefficient exceptions are not authorized by the user's wording

The instruction is to use the parent notation throughout and introduce new notation only for phase-field quantities. The revision successfully removes most shorthand, but `\mu_{s0}`, `K_{gs}`, `K_{gf}`, `c_{v\xi}`, and `c_g` remain newly named, non-phase-field constitutive coefficients. I found no parent shear, heat-capacity, or ideal-gas coefficient convention matching the first or last two. The fact that these were already in the prior accepted fracture snapshot does not make them parent notation.

Use existing parent quantities/constitutive derivatives or explicitly evaluated coefficients for the retained verification family. The optional thermal-completion and ideal-gas examples can be described through the parent energy and entropy variables without inventing extra named constants; they are not necessary to introduce new governing fields. Do not silently change the verified energy family just to remove its parameter names. The sentence at lines 144–146 asserting that material coefficients are not new fields is insufficient to justify the requested exception.

### N3 — Repair missing local definitions

`\theta_0` first appears at lines 443–444 without being identified as the common fixed temperature, or related to the parent's `\theta_{\mathcal S}` and `\theta_{\mathcal F}`. Use the parent temperature notation and state the uniform, equal, fixed-temperature specialization explicitly. The optional ideal-gas quantity `c_g` at lines 652–653 is never defined; its removal under N2 resolves that omission. Likewise add the brief inherited definition `\rho=\sum_\xi\rho_\xi` where total momentum first uses `\rho`, and identify the damage-work variables `b_d`, `R`, and `t_d` at their first substantive appearance in Eq. (16), rather than relying on their later equations to reveal their roles.

These are localized notation/exposition repairs, not a request to reopen the verified scientific model or to alter its numerical results.

## Completed notation audit and positive findings

- The parent variables `\bar\rho_\xi`, `\rho_\xi`, `\phi_\xi`, `\bar p_\xi`, `\bar p_E`, `\pi_\xi`, `\lambda`, `\psi_\xi`, `\hat\mu_\xi`, `L_\xi`, `\tau`, `\mathcal C_\xi`, `\dot c_\xi`, phase velocities, relative mass fluxes, skeleton map, deformation, and scalar distension are retained with the component index suppressed only for the stated pure-phase specialization.
- The prior alternative intrinsic-density, capillary-energy, total-reference-energy, composition-ratio, composition-force, total-stress, reaction-affinity, and relative-velocity aliases are eliminated. Macros in `defs.tex` expand into parent expressions and do not create displayed symbols.
- The cross-phase composition argument is explicitly `\rho_B/(\rho_A+\rho_B)`, not the parent's within-phase component fraction. Its rate, explicit mass derivatives, held-fixed coordinates, and the distinction between transported and skeleton-reference mass measures are explained.
- The remaining `d`, damage gradients, `g_s/g`, `h_s/h`, toughness/length, damage forces/microstresses, viscosity/resistance, and damage loading quantities are phase-field-specific and fall within the permitted exception. Their damage/reference/spatial distinctions are consistent.
- The macro expanding composition forces uses the bound inner index `\zeta`, distinct from the free derivative phase. I found no incorrect capture of a free phase index. The locally declared phase index `t=A,B` also appears near time derivatives; its role is declared and causes no algebraic error, although reusing a parent phase dummy would improve readability.
- Current/reference gradients and phase/skeleton-following derivatives remain distinct. Replacing helper operators by the full conservative transport identity preserves its source term and physical meaning.
- The two accounting corrections remain explicitly distinguished from the printed parent: moving-domain capillary storage/traction/power and fluid-following intrinsic-density work. The revision does not introduce an additional empirical force when expanding them.
- All manuscript `ref`/`eqref` targets resolve and no duplicate labels were found. The newly separated derivative display numbered (46) lacks a source label; add one to meet the repository's numbered-and-labeled-display rule, even though no existing reference is broken.
- The verification claims retain their numerical values and qualifications: constitutive checks, the homogeneous reduction, dynamic 1D compiled scope, and the limits of spatial/physical validation are not exaggerated by the notation revision.

## Rendering

I rendered all 17 frozen PDF pages and inspected their contact sheet, then inspected enlarged pages 5, 7, 10, and 11 containing the long expanded constitutive/energy derivatives and weak forms. The expansions remain readable, equation numbers do not collide, and no clipping or margin overflow was observed. The frozen log reports no undefined-reference, overfull-box, or underfull-box warnings. Equation (46) and the following stress derivative (47) are appropriately separated for width.

## Disposition

The revision is a substantial improvement and the algebraic expansions appear coherent. It cannot yet receive exact acceptance under the user's strict notation requirement because of the direct parent modulus collision and the remaining unauthorized non-phase-field notation. Address N1–N3, label Eq. (46), and submit a new immutable snapshot for review.

MINOR REVISION
