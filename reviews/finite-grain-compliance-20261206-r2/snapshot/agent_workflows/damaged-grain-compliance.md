# Finite mineral compliance through fracture

Implementation handoff for GOAL.md item 10, 5 December 2026. The new material
response is specified in the manuscript. Existing simulation evidence and
the compiled material at the time of this amendment use the zero-compliance
Wilson–Landis specialization wherever damage activates the difference.

1. **Bind the two choices to the same energy.** Start from
   `eq:ct-damaged-grain-compliance`, `eq:ct-constituent-energy`,
   `eq:ct-mineral-pressure-residual` and `eq:ct-full-damage-compressible-root`.
   Use intrinsic compliance `beta_s = 1/K_s` for the physical mineral and
   `beta_s = 0` for the matched benchmark. The interpolation in the paper
   preserves the drained split and the strain coefficient in the mineral
   equation. At full damage it preserves the mineral's reference pressure
   tangent. Both the interpolation and the physical endpoint are material
   assumptions. Record input choice, derived compliance, units and app revision
   per run. Pin pre-amendment regression inputs explicitly to zero and update
   deck generators, restart checks and independent readers before comparison.

2. **Trace the implementation.** Update `moose_app/EQUATION_MAP.md` and
   `ADReferenceDamageEnergy`. Use the manuscript coefficient C in the root,
   its pressure and spatial derivatives, relaxed energy and damage force.
   Use the exact change in C in the old-to-new mineral increment, including
   damage changes at nonzero pressure. Propagate the implicit root through
   phase fractions, their gradients, capillary equilibrium and both phase
   masses. Assemble storage once through those masses. Preserve the
   zero-compliance endpoint without dividing by C there. Use a separately
   built executable so previous results retain their input and library binding.

3. **Verify the material before flow runs.** Compare compiled material outputs
   with an independent scalar root and derivatives of the unrelaxed potential
   at intact, partially damaged and fully damaged states. Check pressure,
   deformation, damage and gradient variations, mixed pressure/stress
   derivatives, small transient increments, and the suction branch. At full
   damage and zero effective mineral load the reference pore-volume tangent
   is phi_s0 times beta_s. Sweep positive compliance toward zero at fixed
   deformation and separately perform the small-opening benchmark reduction
   with zero compliance across the damage profile. Include compression states
   on both sides of the admissible pore-volume boundary. Reuse the existing
   material, Jacobian, mass and work tolerances and record numerical error.

4. **Measure the pressure response.** Start with a fully damaged, confined,
   single-water cell at prescribed pressure increments with incompressible
   water. Compare the boundary volume supplied with the predicted change in
   pore volume for each choice. Then replay a prepared single-fluid crack
   and a capillary gas–water crack with identical loads, meshes, time-step
   controls, tolerances, solver and preconditioner. Prepare a consistent initial
   equilibrium and inventory for each material. Record pressure histories,
   nonlinear and linear iterations, line-search rejections, time-step cuts,
   the minimum sampled porosity and saturation bounds, separate phase mass
   errors and the work balance. Report direct solves as such. If pressure-block
   conditioning is reported, use the same scaling, constraints and operating
   state for both operators. Positive storage is an analytical result. Solver
   improvement is an empirical question.

5. **Carry the results into the paper and checkpoint.** Retain the published
   Wilson–Landis viscosity correction and zero fully damaged grain compliance
   for the matched figure series. Use finite compliance in the physical
   single-water and capillary gas–water propagation sequence of item 9.
   Repeat its actual opening-resolution and flux checks. Label results by
   compliance, material revision and flow closure in the verification matrix.
   Record any inadmissible states and unresolved range. Update the scientific
   review snapshot after the constitutive and coupled evidence is available.
