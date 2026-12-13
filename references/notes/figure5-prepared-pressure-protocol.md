# Figure 5: prepared crack and prescribed pressure

The source is the final journal Wilson–Landis paper, Section 3 and Section 4.3,
journal pages 276–277 and 282. The local original is
`references/pdfs/wilson-landis-2016-phase-field-modeling-hydraulic-fracture-journal.pdf`.
The rendered-caption audit in `wilson-landis-2016-hydraulic-fracture.md`
establishes the radical in the toughness ratio. Plain PDF text loses it.

Section 4.3 prescribes the crack by a phase-field Dirichlet condition, increases
uniform pressure over the entire mesh and identifies unstable propagation.
It represents the infinite surrounding solid by a circular exterior map.
The passage does not give a numerical propagation detector or all exterior
material/remote-loading values. Searching the full extracted article did not
find an all-simulations material declaration that supplies those missing values.
The explicitly stated Biot and porosity values in the consolidation/merging
examples therefore remain example-specific evidence.

| Quantity | Source statement | Current implementation |
| --- | --- | --- |
| Constitutive kinematics | Small-strain stress and microforce approximation; reference-domain balances retained | Sole finite-deformation reference-model extension, including the current crack-gradient metric |
| Crack seed | Phase field zero on a line, using the source's intact variable | Damage one on the line; zero-pressure displacement/damage equilibrium before irreversible loading |
| Initial surrounding profile | Preparation algorithm not specified in the passage | Exponential solver guess may relax; the converged profile becomes physical history |
| Pressure | Uniform over the mesh and increased until growth | Prescribed uniform pressure bath; this fixture has no solved pressure/saturation or phase-mass rows |
| Infinite exterior | Circular Dirichlet-to-Neumann map | Independently derived, verified C6 modal exterior; not a claim to reproduce the authors' source code |
| Remote pressure/stress | Values not explicitly supplied in Section 4.3 | Exterior pressure equals prescribed interior pressure; remote total stress is zero |
| Displacement | Bilinear quadrilaterals in Section 3 | Quadratic displacement, as required for this app |
| Damage | Bilinear quadrilaterals | Continuous linear damage |
| Crack-region spacing | h = ell0/5 | h = 0.2 for ell0 = 1; additional refinements remain necessary |
| Poisson ratio | 0.25 | 0.25 from reference-mixture G = 0.375 and K = 0.625 |
| Toughness | sqrt(Gc/(E ell0)) = 0.001 | E = 0.9375 and reference-mixture Gc = 0.9375e-6 |
| Material pressure coupling | General theory gives Biot/storage compatibility; Figure 5 passage does not assign every value | B0 = 0.45 and initial pore fraction 0.1 are explicit verification choices |

The intrinsic phase toughness is the reference-mixture toughness divided by
the calibration solid fraction, 0.9. The parent's phase-volume aggregation
also supplies exterior G/K/B. These conversions are documented in
`exterior-mixture-weights.md`; no new averaging rule is introduced here.
The active material has K_s = K/0.55. Choosing an incompressible water EOS
makes the pressure-source work pressure times current water-volume change.
The given-pressure mechanical problem does not verify phase transport.

A quantitative Figure 5 comparison must distinguish the propagation pressure
from Newton failure, early diffuse damage adjustment and a fixed-profile
opening probe. The initial equilibrium must pass its constrained damage and
mechanical checks. During loading, verify native field continuity, previous-
state damage bounds, loaded phase equilibrium, positive sampled pore volumes,
and water-pressure/exterior source work. Record any failed state and accepted
prefix. A solver iteration limit is not a propagation detector.

The existing fixed-profile controls isolate radius/modes, mesh and physical
loading choices. Their last mesh refinement changes the displacement probe
10.98%, so they do not certify a growth mesh. Current prepared pressure
prefixes are separate evidence. The two-step finer wrong-pressure omission
signal is below its unchanged detection gate. The subsequent eight-advance
continuation reaches pressure 4e-5 and supplies a 1.90e-4 wrong-pressure
signal against the unchanged 1e-5 gate. Independent history, damage, work and
source-power checks pass; the primary damage receipt is `phase-r2`, as recorded
in `circular-fine-pressure-eight-advance-qualified-r1.json`. This qualifies the
longer prefix without changing the shorter prefix's failed witness.

The separate labeled `circular-fine-pressure-eight-advance-contours-r1.pdf`
shows opening and axis damage-contour adjustments over that continuation.
The contours d = 0.25, 0.5 and 0.75 move by different amounts. Their movement
measures diffuse-profile adjustment and does not supply a propagation criterion.

For a controlled small-opening check, let eta be a positive scale tending to
zero. Scale pressure by eta and fracture energies by eta squared, holding
geometry, length and elastic/mineral moduli fixed. Compare displacement divided
by eta and the normalized critical pressure. This is the ordering used by the
active manuscript's constitutive reduction. Reducing pressure alone while
keeping fracture energy fixed is a different experiment. Spatial and exterior
convergence remain separate requirements. The source's bilinear displacement
and this app's quadratic displacement can also differ at the same finite h.

No current prepared-crack prefix establishes the published critical-pressure
curve. All model choices and unresolved source values must accompany that
comparison; they must not be adjusted solely to fit the plotted markers.

The fixed-pressure potential, admissible damage directions and the distinction
between a negative-curvature witness and a full stability certificate are
specified in `pressure-controlled-propagation-criterion.md`. A modal difference
between pressure steps includes the changing affine background; it must be
corrected before use as a fixed-pressure stability direction.
