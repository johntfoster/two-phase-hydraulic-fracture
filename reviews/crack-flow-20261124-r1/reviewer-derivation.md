# Independent scientific review of the crack-flow derivation

Simulated AI peer review. The manifest SHA-256 is
b3b343d5c8e25e78698250294e490338a9ad44388bb7856c14d6a596b5be6bba.
All 56 manifest payloads were rehashed and matched. The scientific scope is the
flow extension and its interfaces with the frozen four-phase model.

- **CF-D01 — Verified, Hamilton–d'Alembert signs and traction.**
  In sections/crack_flow.tex:63–138, the rate derivative at fixed state
  gives the stress contraction and the fraction-gradient contraction
  against fluid-minus-skeleton tests. The negative derivative belongs to
  dissipative virtual work in the parent sign convention (vp_principle,
  W_def). Integration by parts gives fluid force
  \(\operatorname{div}\boldsymbol\sigma_f'-
  (\boldsymbol\sigma_f'/\phi_f)\nabla\phi_f\), the opposite
  fraction-gradient force on the skeleton, and the added fluid traction
  \(\boldsymbol\sigma_f'\mathbf n\). Their total force is the divergence of
  the mixture-area viscous stress. The parent fluid_phase_interaction_law
  supplies the drag normalization, including \(\phi_f^2\) when relative
  velocity is used. The conversion momentum term has the sign and
  normalization of el_mom_f_dynamic_capillary.
- **CF-D02 — Verified, pullback and angular momentum.**
  In sections/crack_flow.tex:140–156, the pullback uses \(J\) for both
  volume terms, \(\mathbf F^{-T}\) for the spatial scalar gradient, and
  \(J\boldsymbol\sigma_f'\mathbf F^{-T}\) for the referential stress. This
  matches the residual sign of ct-momentum-weak. Nanson's formula maps the
  natural traction to the reference domain. The tests with a common normal
  component give the aggregate normal traction. A superposed rigid motion
  rotates the fraction-gradient term and adds
  \(\phi_f\dot{\mathbf Q}\mathbf Q^T\) to the transformed viscous rate.
  The added tensor is skew, so symmetrization removes it. The
  mixture-area stresses are symmetric, and the fraction-gradient
  supplies cancel in total angular momentum.
- **CF-D03 — Verified, thermal power and shear probe.**
  In sections/crack_flow.tex:158–196 the fluid and skeleton forces give
  the viscous traction flux and the negative of twice the viscous potential
  density by the stress product rule. Including this density as positive
  heating supplies the matching isothermal entropy production, with the
  parent drag heating accounted for separately through
  MC_interaction_energy_conservation. The simple-shear probe in lines
  15–59 has unit determinant, so the constituent bulk and density energies
  contribute zero curvature along it. The two positive remaining shear
  curvatures give a positive denominator on the active-solid domain. Their
  common normalized quadratic loss gives the stated weights and leaves
  viscosity and permeability as separate material data.
- **CF-D04 — Required clarification, incompressible reduction.**
  In sections/crack_flow.tex:201–216, setting intrinsic density constant with
  the finite-modulus law ct-fluid-eos forces constant intrinsic pressure and
  prevents the specified longitudinal channel pressure gradient. State the
  incompressible reduction as \(\left.K_f\right|_0\to\infty\) with bounded
  pressure and bounded pressure derivatives, or replace the barotropic law
  by the density constraint and its pressure multiplier. With one fluid and
  zero conversion, mass conservation then supplies zero velocity divergence
  while the pressure remains available to drive the stated parallel-plate
  profile. This correction concerns the limiting argument and leaves the
  rate potential and four-phase balances intact.
- **CF-D05 — Optional, closed energy equation.**
  In sections/crack_flow.tex:190–196, the text correctly states the
  incremental energy terms. A separate display for the extended closed
  energy identity could help trace a later explicit continuum residual.

MINOR REVISION
