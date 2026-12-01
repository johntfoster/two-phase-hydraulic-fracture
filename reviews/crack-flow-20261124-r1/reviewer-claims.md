# Independent review of model scope, notation, and claims

Snapshot b3b343d5c8e25e78698250294e490338a9ad44388bb7856c14d6a596b5be6bba.
The SHA-256 digest of MANIFEST.json agrees with SNAPSHOT_ID and the assigned
identifier. All 56 listed payload digests match. This is simulated AI review.

## Required revision

**CF-C01 — Distinguish the dissipative fluid stress from the parent reversible
effective stress.** In sections/crack_flow.tex:94–101, the rate derivative
is denoted by the parent's single-primed stress. In the frozen
references/parent-theory/sections/virtual_power_derivation.tex:336–349,
that symbol is expressly the fixed-intrinsic-density Helmholtz derivative.
The frozen parent sections/multicomponent_solids.tex:2253–2259 and
2298–2304 confirm its reversible role and vanishing value for these fluids.
Keep the parent's reversible stress at zero and use a viscous qualifier
on the new stress throughout the momentum, traction, reference residual,
and power identities. The formulas otherwise pass the sign and
normalization checks below.

## Optional clarifications

**CF-C02 — State the endpoint reductions on their proper domain.**
Sections/crack_flow.tex:198–209 uses the intact and broken values. A
constant-damage region makes the intended strong-form endpoint reduction
immediate because the viscous divergence also differentiates the transport
coefficient. The one-fluid limit is formal for the fluid subsystem. The
four-active-phase admissible domain in sections/coupled_theory.tex:23–32
does not include extinct constituent phases. The channel boundary condition
is a separate no-slip specialization.

**CF-C03 — State the spatial transformation of the matrix permeability.**
The viscous rate has the stated objectivity. The drag is objective when the
spatial permeability tensor obeys the tensor transformation under rigid
observer changes. An isotropic permeability is a direct example.

## Independent checks

- The two phase-energy curvatures are positive shear moduli weighted by
  current partial densities and multiplied by the respective degradation.
  For the stated quadratic laws, the normalized difference has a common
  factor of the square of one minus damage. The resulting complementary
  weights lie in the unit interval. The text correctly treats the link
  between stiffness and transport as a constitutive choice.
- The parent phase mass flux and drag at
  references/parent-theory/sections/pulled_back_solid_skeleton.tex:19–64
  give the stated square of phase fraction in the relative-velocity drag.
  The new drag therefore has the stated intact normalization. The parent
  phase pressure gradient and mass-conversion force remain intact, as in
  references/parent-theory/sections/virtual_power_derivation.tex:1306–1325.
- Varying the velocity at fixed fractions produces a fluid test gradient
  and a relative fluid–skeleton test contracted against the fraction
  gradient. Integration by parts yields a fluid divergence of the
  partial stress minus its fraction-gradient contribution, paired with the
  opposite skeleton contribution. Their sum is the divergence of the phase
  stresses. The spatial gradient pullback gives the displayed
  Jacobian and inverse transpose factors.
- The common rigid-body velocity cancels from the relative velocity, and
  rigid rotation contributes a skew term to the phase velocity gradient.
  Thus the deviatoric symmetric rate transforms objectively. Stress power
  together with interphase power equals the viscous traction flux minus
  twice the viscous potential density. Adding that density with the
  opposite sign in the internal-energy rate conserves total energy.
  This is compatible with the separate parent drag-heating condition in
  references/parent-theory/sections/multicomponent_solids.tex:3985–4024.
- At unit fluid fraction with constant intrinsic density, zero conversion,
  negligible inertia, and constant viscosity, integrating the stationary
  no-slip parabola yields the displayed factor of one twelfth in the cubic
  aperture conductance. The verification scope distinguishes this analytic
  check from verification of a diffuse numerical crack.

MINOR REVISION
