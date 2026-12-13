# Active goal — reference-model multiphase fracture

Requested 3 December 2026. Status: ACTIVE.
Native goal thread: `01a2335f-bc15-7743-918e-46f6358f4841`.

Implement only the revised finite-deformation pressure-coupling damage theory.
The starting single-solid law is the accepted reference-model extension in
`reviews/reference-model-reduction-20261203-final-r2/snapshot/`, identified by
`b73664875f80b0009849d6ac800b9b70bfbc968eeb242464cd314439832de810`.
Make its constituent multiphase extension explicit before implementing it.
Previous constitutive branches and previous simulation results do not verify
this implementation and must not remain selectable as active alternatives.

The system has compressible solids A and B sharing displacement and damage,
and separate gas and water masses and velocities. Retain separate constituent
fracture energies and material data. Use the reference's G, K, K_s, bar J,
W_s, W', W'' and B notation and correct reference/current normalizations.
Pressure and saturation use enriched Galerkin discretization; displacement
uses quadratic continuous elements. Pressure and saturation use the parent
four-phase centered conservative EG formulation with residual-based entropy
viscosity, including the cell/facet detector and accepted-state coefficient
freeze. Independent upwind transport is not the production method. Reactions and phase appearance remain
disabled in the initial verification suite.

Completion requires:

1. Clean obsolete generated runs and sync conflicts; preserve immutable source,
   review and licensing provenance and an archive of superseded source.
2. One active manuscript constitutive model, a derived multiphase extension,
   equation-to-object mapping and independent scientific review.
3. MOOSE implementation of that model alone, with consistent stresses,
   material tangents, pressure equilibrium, storage and crack forces.
4. Fresh constitutive, conservation, pure-phase and small-strain tests,
   gas–water Buckley–Leverett core floods, and fixed-opening flow tests.
5. Fresh Wilson–Landis Figures 1–11 comparisons with all model, boundary,
   regularization and resolution assumptions recorded. Distinguish published
   numerical curves, analytic references, and application illustrations.
6. Quantified discrepancies, convergence and limitations; no inferred exact
   figure agreement from the constitutive limit alone.
7. Three exact independent ACCEPT reviews, three Foster prose cycles and fresh
   final three-reviewer acceptance of the final scientific snapshot.

The active intrinsic Newtonian shear and a Wilson–Landis-matched benchmark
flow closure must be clearly distinguished. A flow comparison option does not
authorize a second solid constitutive model. No old small-strain solid material
may substitute for the finite model in the new figures.

Cleanup provenance is in `provenance/revision-20261203/`. Previous source and
run-input archives are in `.archive/20261203-previous-work/`; old immutable
reference and review trees remain intact. The old goal checkpoint was archived
before starting this goal. The current checkpoint is
`.agent-runtime/goal-checkpoint.json`.
