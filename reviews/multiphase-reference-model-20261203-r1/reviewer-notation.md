# Independent simulated scientific review: notation and source fidelity

## Snapshot integrity and scope

The SHA-256 digest of `manifest.json` is
`f567e850f1859d05469bc56dfce2add48350de4836b15d71991e02e3e16c93d6`,
matching the declared identifier. All 26 payload hashes were independently
recomputed and match. The snapshot was read without modification; no other
reviewer report was consulted.

This review covers the constituent theory and implementation contract, not
an implementation-complete claim or a new spatial benchmark result. I read
the active root and included sections, the constituent extension, equation
map and traceability YAML, and the preserved original finite-deformation
pressure-coupling source. The unreferenced homogeneous benchmark file is not
part of the active compilation graph.

## Assessment

The active material law is the reference-model damage energy. The previous
quadratic logarithmic degradation and separable examples are absent from the
active constitutive section, and the published Wilson–Landis potential is
identified as comparison data rather than an alternative active solid model.
The verification section expressly requires fresh multiphase and spatial
evidence. The abstract and conclusions do not claim that the new multiphase
material or rerun propagation curves are already verified.

The source symbols and normalization are consistent. The preserved reference
uses `W_s = rho_s0 psi_s`, the intrinsic mineral volume `bar J`, material
moduli `G`, `K`, and `K_s`, pressure potentials `W''` and `W'`, and reversible
coefficient `B`. The active single-solid subsection uses those symbols and
identifies `F^e = F` in the absence of plasticity. The drained baseline is
correctly written `W''(F,0)`; its new tensile/compressive superscripts are
explicitly identified as part of the fracture extension.

For multiple solids the implicit material selection is stated locally.
The calibration fraction normalizes each specific energy, while the current
reference mass weights its mixture contribution. Substitution of
`bar J_s = J phi_s rho_bar_s0/(J rho_s)` in the fraction variation gives the
stated logarithmic mineral equation with the calibration factors intact.
The one-solid reduction uses the reference mass
`phi_s0 rho_bar_s0`, so it recovers the single-solid normalization without
introducing a separately named distension modulus or a fitted Biot input.

The common damage field `alpha` is translated to `d` in the single-solid
comparison, Wilson–Landis uses `mu=1-d`, and its Biot `alpha` is distinguished
from both the fracture field and the reference reversible `B`. The difference
between exact intact finite correspondence and the damaged small-opening
limit is explicit, including toughness scaling, constrained full-damage
intrinsic volume, phase-volume fracture weighting, and the distinct active
fluid shear law.

The changed flow weights follow the normalized simple-shear probe. A simple
shear has equal positive and negative leading spectral contributions;
subtracting the fully damaged, undegraded compressive half gives the displayed
stiffness-weighted mean of tensile degradation. Constituent density factors
are held fixed during the probe as stated. The text distinguishes this
transport interpolation from a thermodynamic necessity.

The source displays contain no explicit rendered-line breaks inside paired
square brackets. Enriched Galerkin pressure and saturation and continuous
quadratic displacement are stated consistently in the manuscript and plan.

## Required correction

**E1 — Missing stress-equation target in the implementation map.**
`moose_app/EQUATION_MAP.md:14` maps `ADFractureFluidBalance` to
`eq:ct-flow-stress`, but that label does not exist in any active source.
The actual partial Newtonian stress is labeled
`eq:ct-flow-viscous-stress` in `sections/crack_flow.tex:102`.
Replace the nonexistent target with that actual label. This is a narrow
traceability correction; it does not change the constitutive law. All other
backtick equation/section targets in the frozen implementation map resolve.

## Optional clarification

**E-O1 — Removal of an absent constituent.**
`sections/coupled_theory.tex:464–466` states the fixed zero-reference-mass
reduction correctly. When translating it into code, explicitly remove an
absent constituent before evaluating its intrinsic-density or calibration
ratios. This prevents the limiting statement from being mistaken for
permission to evaluate a zero-over-zero intrinsic state. The current fixed
absence versus phase-appearance distinction is sound.

MINOR REVISION
