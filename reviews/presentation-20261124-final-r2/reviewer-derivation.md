# Independent simulated derivation review

Snapshot `91ac006756c40e5b0f02c74adb738ca58cea7e598c2c20137ca7e40277d026d5`

I recomputed the manifest SHA-256, verified all 140 listed payloads, and checked all 18 files named in the pinned parent provenance at revision `b0610a4f520de54bd164d345e6654a8b206ba376`. The pre-edit baseline and the frozen candidate contain byte-identical multisets of 66 equation environments, 72 equation labels, 13 citation commands, and three figures or tables. The notation definitions and bibliography also match byte for byte.

- **RD-01**, `sections/coupled_theory.tex` and Appendices A–C. The phase-attached insertion measure and rate agree with the parent's material mass derivation. The single-component action retains the positive recipient-phase insertion work and the transfer reference normalization. The pullback of the fluid flux uses the common solid reference. Capillary fraction equilibrium specializes the parent equivalent pressure with the neutral electrical contribution zero. The split into true mineral deformation and scalar distension retains the common skeleton Jacobian.
- **RD-02**, `sections/coupled_theory.tex:197` onward. The stored phase-field energies combine in one microforce. The explicit crack term cancels in the mass potential and enters solid pressure, while the spatial gradient contributes to the effective stress. The pressure tangent is a derivative at fixed reacted masses and reference crack gradient. The rearrangement retains these distinctions and the detailed local energy and thermal identities.
- **RD-03**, `sections/verification.tex:30` and `sections/discussion.tex:13`. The final correction identifies the implemented separable volumetric term as a function of the skeleton Jacobian, independently of the intrinsic density energy. This agrees with `validation/fracture_constitutive.py:70` and respects the parent's distinction between skeleton volume ratio and mineral distension. The conclusion now ties the Stokes limit to fully damaged, incompressible, source-free single-fluid creeping flow and the plate result to the stationary no-slip channel. These are prose clarifications of existing conditions.

Required findings: none. Optional findings: none.

ACCEPT
