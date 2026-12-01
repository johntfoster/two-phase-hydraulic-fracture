# Independent final evidence review

Snapshot 51ec4d781ea1d8c07d0aed85a992e52353fc9b258bd4392f6c61b4c23c70448e.
I independently rehashed the manifest and all 57 payloads. Every hash
matched, and the snapshot contains no unlisted payloads. The Biot
source at revision 9e469c871ccf833287771e447b90761cc5c5ab03 has SHA-256
95d84b7a27bc9d151f384e059dd4dd52a4bedb467b42b106165ba5f38d922bce in
both the committed blob and the supplied checkout.

**FE-01, source reduction.** The frozen parent source
references/parent-theory/sections/multicomponent_solids.tex:4610–4690
identifies the pressure conjugate to intrinsic specific volume and the
term that cancels the implicit volume derivative in the pressure transform.
The final derivation retains this term, fixes the current reacted reference
masses during differentiation, and accounts for the spatial crack-gradient
metric. In sections/coupled_theory.tex:896–922 the intact-limit drained
modulus is per reference mixture volume. Converting the distension
coefficient to this measure gives the source coefficient by the relation
K/(1−K/(φ_s0 K_s)). Dividing the intact mineral residual by the grain-plus-
distension coefficient normalized by the grain coefficient gives the source
residual. The resulting pressure tangent agrees with the source at
finite_deformation_biot.tex:643–651 and :702–725. The adjacent prose limits
the exact correspondence to the solid energy, mineral pressure equation,
and reversible stress tangent, with fluid storage supplied independently.

**FE-02, evidence and scope.** I ran the frozen
validation/check_matched_biot.py successfully. Its finite differences
perturb the deformation, reference mass, fraction, phase field, and
referential phase-field gradient for both solids. It independently
differences reversible stress and the pressure potential at suction, zero
pressure, and positive pressure, then checks the intact source residual
and pressure tangent under compression and extension. Those checks
support the local statements in sections/verification.tex:15–31. The next
subsection and its captions attribute the historical finite-element
evidence to the separable energy and reserve spatial verification of the
new law. The frozen build log contains no LaTeX warnings or overfull boxes.

Required revisions: none.

ACCEPT
