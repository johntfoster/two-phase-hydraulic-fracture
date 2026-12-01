# Independent final derivation review

The SHA-256 of the final manifest is
51ec4d781ea1d8c07d0aed85a992e52353fc9b258bd4392f6c61b4c23c70448e.
All 57 payload hashes and all 18 parent-source hashes matched. The Biot
source at revision 9e469c871ccf833287771e447b90761cc5c5ab03 matched the
specified file digest
95d84b7a27bc9d151f384e059dd4dd52a4bedb467b42b106165ba5f38d922bce.

## Findings

- **BFD-01 — Constitutive variation.** Sections/coupled_theory.tex:126 and
  :251 distinguish the intrinsic-density argument from its mass-constrained
  kinematic realization. At fixed skeleton deformation, differentiation
  of the logarithmic distension and mineral terms gives the two signed
  pressure terms in line :622. The current mineral-volume crack term
  contributes the pressure shift with the sign required by the frozen
  parent's intrinsic specific-volume derivative.
- **BFD-02 — Pressure residual and tangent.** Sections/coupled_theory.tex:639
  and :862 agree with independent implicit derivatives of the mineral
  residual with respect to deformation and crack energy. Differentiating
  the spatial gradient at fixed referential gradient gives the positive
  dyadic contribution. The frozen parent's pressure transform adds pressure
  times intrinsic specific volume. At fixed reactant and product reference
  masses, subtracting the total-volume work yields the negative reference
  pore volume as pressure derivative. This gives the mixed stress tangent
  in line :885.
- **BFD-03 — Intact reduction.** Sections/coupled_theory.tex:898 reproduces
  the Biot source's volume energy, mineral residual, and nonlinear Biot
  coefficient after conversion of distension stiffness from reference
  mineral volume to reference mixture volume. An independent SymPy
  comparison verified equivalence of the normalized residual and pressure
  tangent and recovered the reference coefficient. The final paragraph
  identifies the scope of this solid-coupling reduction and its relationship
  to fluid storage.
- **BFD-04 — Local evidence.** The frozen matched-Biot checker passed.
  It exercises both constituent energies, mixed reference derivatives,
  the pressure tangent, and the intact limit. The manuscript identifies
  the earlier spatial tests with the separable energy.

## Required and optional changes

None.

ACCEPT
