# Quasistatic momentum at homogeneous full damage

The analytical diagnostic
`fully-damaged-quasistatic-solid-force-limit-r1.json` tests a limiting patch of
the active model. It is not an advancing-crack computation. Assume one water
phase, uniform full damage, zero damage gradient, strictly tensile homogeneous
deformation, no inertia or body force, and no imposed skeleton reaction.

At full damage the mineral strain coefficient x vanishes. The tensile drained
stress and damage-gradient stress also vanish. The finite-compliance mineral
root retains a positive solid volume fraction, while the relaxed aggregate
reversible stress is −pI. This stress limit follows from the independent energy
derivative for both beta_s=0 and beta_s=1/K_s; finite grain compliance supplies
pressure storage but does not supply shear resistance or skeleton drag.

The active intrinsic viscous closure adds the same partial fluid stress sigma_w
to aggregate momentum and fluid momentum. Since g_D=0, the local balances under
these assumptions are

\[
 0=-\nabla p+\nabla\cdot\sigma_w,
 \qquad 0=-\phi_w\nabla p+\nabla\cdot\sigma_w.
\]

Subtracting them gives 0=−phi_s grad(p). A finite remaining solid fraction
therefore requires a balancing skeleton force if a pressure gradient is to
persist in this idealized patch. Prescribing the skeleton motion in a fixed
channel can supply a reaction; that channel check does not establish the
unconstrained coupled limit. Finite grain compliance alone does not remove this
restriction.

The diagnostic checks six material states and the local force subtraction.
It does not establish incompatibility of a diffuse propagating crack, where
partial damage, compression, damage gradients, inertia or other forces may
remain. It does not establish the cause of an observed nonlinear failure.
Before changing the active closure, measure the residual forces and active
mechanisms in the actual saved fields. Do not introduce a drag or stiffness
floor merely to obtain convergence.

Source equations are `eq:ct-damaged-grain-compliance`,
`eq:ct-mineral-pressure-residual`, `eq:ct-total-momentum` and
`eq:ct-flow-brinkman`. The receipt binds the material, fluid-balance and aggregate
momentum implementations and the manuscript sources. This is an analytical
limitation check, not a compiled coupled verification gate.

The follow-up saved-field check
`physical-history-full-damage-premise-sampling-r2.json` samples final-state Q1
damage at the actual4x4 volume quadrature points of two completed histories.
The200ms coarse-water history has maximum0.939607 and the1.5ms fine serial
history0.998920. Neither has an exact full-damage volume sample or a sample
within1e-6 of full damage. These histories therefore do not demonstrate the
homogeneous full-damage premise. This sampling is not a continuous-field or
force-balance certificate. Revision1 is preserved as the preliminary ad hoc
observation; revision2 binds the durable sampling source.
