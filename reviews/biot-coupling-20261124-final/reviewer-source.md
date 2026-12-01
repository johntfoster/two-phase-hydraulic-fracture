# Final source-fidelity review

Verified manifest SHA-256 51ec4d781ea1d8c07d0aed85a992e52353fc9b258bd4392f6c61b4c23c70448e and all 57 payloads. All 18 parent-source hashes matched. The Biot source checkout reports revision 9e469c871ccf833287771e447b90761cc5c5ab03 and its constitutive source file has SHA-256 95d84b7a27bc9d151f384e059dd4dd52a4bedb467b42b106165ba5f38d922bce.

## Findings

- **BFS-01. Pressure and mixture conventions.** Frozen parent equations MC_phase_pressure_definitions, MC_volume_fraction_restrictions, and MC_phase_legendre_transform use per-mass storage, intrinsic density, capillary-adjusted equivalent pressure, and pressure conjugate to intrinsic specific volume. The final manuscript preserves these conventions in coupled_theory.tex:240 and :618. In particular the crack energy divided by intrinsic density contributes minus its current-mineral-volume density to the intrinsic pressure, and the common equivalent pressure retains the individual gas and water pressure offsets.
- **BFS-02. Exact matched-logarithmic limit.** The per-mass solid energy and stiffness conversion in coupled_theory.tex:139 and :906 recover the cited source equations distention-mineral-volumetric-energy and verification-mineral-factors after multiplying by reference solid mass. With the intact distension stiffness denoted by D for this check, the required drained modulus is the reference solid fraction times D times the mineral modulus divided by their sum. Substitution recovers the full source pressure tangent and its reference value, independently verified by symbolic simplification. The local slope and mineral stiffness restrictions in the manuscript preserve the admissible-branch conditions of the source.
- **BFS-03. Pressure tangent and verification scope.** The fixed-reference-gradient derivative in coupled_theory.tex:859 retains the crack metric in the pressure tangent. The positive metric term follows from the negative deformation derivative of the spatial gradient magnitude at fixed reference gradient. The frozen constitutive check passed for pressure work, both solid energies, the finite-strain pressure tangent, and the intact limit. The final text confines the exact comparison to solid energy, mineral pressure, and reversible stress. The fluid barotrope is a separate storage closure, and the historical spatial evidence is expressly assigned to the separable energy.

No required revisions.

ACCEPT
