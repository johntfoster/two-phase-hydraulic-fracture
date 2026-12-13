# Active goal — finite-deformation fracture with capillary two-phase flow

Requested 3 December 2026. Status: ACTIVE.
Native goal thread: `01a2335f-bc15-7743-918e-46f6358f4841`.

Amended by the user on 4 December 2026: refocus the paper on capillary gas--water
flow, finite deformation and phase-field fracture, with one solid constituent.
This amendment supersedes the earlier requirement to retain separate A/B solid
constituents. Chemical production, conversion, kinetics and reaction-focused
exposition leave the active manuscript. Preserve their immutable source and
review provenance. The active goal remains unfinished.

Amended 5 December 2026. Fracture may destroy skeleton stiffness while the
remaining mineral retains its intrinsic pressure compliance. Implement the
energy in completion item 10 for the physical flow studies. Choose its zero
fully damaged compliance explicitly for matched Wilson–Landis comparisons.

Amended 7 December 2026. Stabilize both mobile phase mass balances with one
enriched gas saturation and its water complement. The two accepted-state
residual detectors supply a common viscosity. Apply opposite artificial
volume fluxes and weight each by its own intrinsic density. Include their
mass-flux sum in the total-fluid pressure row. Rebuild all manuscript figures
under this amendment and continue the outstanding verification and review.

Implement only the revised finite-deformation pressure-coupling damage theory.
The starting single-solid law is the accepted reference-model extension in
`reviews/reference-model-reduction-20261203-final-r2/snapshot/`, identified by
`b73664875f80b0009849d6ac800b9b70bfbc968eeb242464cd314439832de810`.
Make its one-solid, two-fluid specialization explicit before adapting the
implementation interface. Retain separate gas and water mass balances and
capillary pressure work.
Previous constitutive branches and previous simulation results do not verify
this implementation and must not remain selectable as active alternatives.

The system has one compressible solid skeleton and separate gas and water
masses and velocities. Use one solid damage field and fracture energy.
Use the reference's G, K, K_s, bar J,
W_s, W', W'' and B notation and correct reference/current normalizations.
Pressure and saturation use enriched Galerkin discretization; displacement
uses quadratic continuous elements. Pressure and saturation use the parent
four-phase centered conservative EG formulation with residual-based entropy
viscosity, including the cell/facet detector and accepted-state coefficient
freeze. Independent upwind transport is not the production method. The active
model has no chemical sources or phase conversion. Initial verification
excludes phase appearance.

Completion requires:

1. Clean obsolete generated runs and sync conflicts; preserve immutable source,
   review and licensing provenance and an archive of superseded source.
2. One active manuscript constitutive model, a derived one-solid/two-fluid formulation,
   equation-to-object mapping and independent scientific review.
3. MOOSE implementation of that model alone, with consistent stresses,
   material tangents, pressure equilibrium, storage and crack forces.
4. Fresh constitutive, conservation, pure-phase and small-strain tests,
   gas–water Buckley–Leverett core floods, and fixed-opening flow tests.
5. Fresh Wilson–Landis Figures 1–11 comparisons with all model, boundary,
   regularization and resolution assumptions recorded. Distinguish published
   numerical curves, analytic references, and application illustrations.
   Prioritize the complete KGD fracture profiles and pressure/injection curves.
   Demonstrate computational recovery in the controlled small-opening limit,
   using the finite material itself. Include the necessary flow-closure and
   boundary specializations; the constitutive limit alone is insufficient.
6. Quantified discrepancies, convergence and limitations; no inferred exact
   figure agreement from the constitutive limit alone.
7. Three exact independent ACCEPT reviews, three Foster prose cycles and fresh
   final three-reviewer acceptance of the final scientific snapshot.
8. Incorporate the relevant verification results and labeled figures into the
   manuscript: constitutive reductions, matrix Buckley--Leverett floods, phase
   conservation, capillary and flow limits, single-fluid hydraulic fracture,
   and subsequent gas--water fracture studies. State remaining discrepancies
   and convergence limits explicitly.
9. Verify flow through an opening, propagating crack on the deforming mesh
   using the physical phase viscosities. Start with a single fluid, then
   repeat for capillary gas--water flow. The prescribed-width slit tests
   provide the fixed-geometry baseline.

   At several stages of growth, sample sections normal to the crack at
   documented distances behind the advancing tip. Measure the local opening
   from the normal displacement difference and state how the two sides are
   identified in the diffuse field. Report the deformed element spacings
   across the opening, where the opening and velocity gradients localize,
   and the number of elements carrying them. Record the phase-field band
   width separately.

   Test approximately eight elements across the current physical opening
   against a finer mesh at matched stages and locations. Compare the opening,
   the profile of each phase's along-crack velocity across the opening,
   and each integrated phase volume flux. Where fully developed slit flow
   applies, check conductance against the cubic law using the independently
   measured opening. Quantify refinement differences and report the smallest
   opening and near-tip extent for which the flow is resolved. Use this
   evidence to delimit the range over which physical viscosities suffice
   without an aperture correction. Retain the Wilson–Landis apparent
   viscosity correction in matched benchmarks that call for it.

10. Implement and verify finite grain compliance through full damage.
    Follow the [implementation and verification handoff](agent_workflows/damaged-grain-compliance.md).
    At the next implementation checkpoint, record the status of this item,
    the compliance used by each run family, and the first outstanding test.
    Recover the intact reference and the Wilson–Landis constitutive choice
    in the same material. Verify storage, pressure and damage tangents,
    phase conservation, work and pore-volume admissibility. Measure pressure
    solver behavior against the zero-compliance control at matched settings.
    Report the measured effect including any deterioration. Item 9 requires
    the physical compliance and physical viscosities for its new water and
    gas–water propagation studies. Existing runs retain their original scope.

11. Assemble the symmetric interior-penalty operator for each mobile phase
    using the cellwise maximum of the gas and water accepted-state viscosity estimates.
    Verify equal-density cancellation in the total row, unequal-density
    mass and work balances, exchange of phase labels, smooth convergence,
    the shock and breakthrough, and the pure-fluid endpoints. Rerun every
    figure with active two-fluid transport. For each single-fluid reduction,
    verify the zero saturation gradient and jump. For prescribed fields,
    identify the solved rows and verify the contribution of stabilization to
    the plotted quantity. Regenerate these figures from their qualified
    inputs. Bind every figure and quantitative claim to its
    applicable evidence before final review.

The active intrinsic Newtonian shear and a Wilson–Landis-matched benchmark
flow closure must be clearly distinguished. A flow comparison option does not
authorize a second solid constitutive model. No old small-strain solid material
may substitute for the finite model in the new figures.

Cleanup provenance is in `provenance/revision-20261203/`. Previous source and
run-input archives are in `.archive/20261203-previous-work/`; old immutable
reference and review trees remain intact. The old goal checkpoint was archived
before starting this goal. The current checkpoint is
`.agent-runtime/goal-checkpoint.json`.
