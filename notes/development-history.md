# What we tried: development history of the finite-deformation hydraulic-fracture model

*Draft, 13 December 2026. Written for engineers who want to know which ideas
were tested on the way to the current paper, why they were dropped, and what
replaced them.*

The current paper (main.tex, sections s0-s9 and appendices a1-a4) describes
one compressible solid with gas and water in its pores. It uses a
finite-deformation pressure-coupling phase-field law, enriched Galerkin (EG)
pressure and saturation with entropy-viscosity stabilization, quadratic
displacement, and a fraction-weighted intrinsic Newtonian flow closure in
the crack. Getting there took about seven weeks, a lot of computation and
several changes of direction. This document summarizes that work by theme.

**Where the raw material is.** The run records, runbooks and scripts
summarized here have been removed from the working tree. They are kept in a
private local archive. The few that were previously tracked are also in git
history, but most were never committed, so for those the archive is the
only copy. The immutable review snapshots (`reviews/`), the dated
provenance records (`provenance/`) and the author-correction register
(`agent_workflows/author-corrections.md`) are unchanged and remain the
authoritative account of each decision. Dates are 2026. Most of the work
after 1 December was never committed, so dates come from provenance record
names and runbook text rather than from git.

---

## 1. Formulation changes

**Four compressible phases with reactions (26 Oct).** The project began as
a "compressible four-phase fracture" model. Four single-component phases
were derived from the parent multicomponent mixture theory, keeping its
mass weights, recipient-storage convention and tau normalization. Two
energy constructions were compared: constituent energies sharing one damage
field, and a single composition-dependent solid energy. The derivation went
through Hamilton-d'Alembert, Coleman-Noll and the strong and weak balances.
It was implemented as an 18-row, fully dynamic 1D MOOSE application
(`FourPhaseRow1D`, `FourPhaseEnergy1D`) and passed a full review cycle.
What we learned:
- The legacy material law, transfer law and crack metric could not simply
  be transplanted.
- The inherited incompressible-solid identities were rejected.
- Independent audits found missing capillary boundary/rate terms and
  fluid-density work terms.

**Separate A/B solid energies (26 Oct to late Nov).** The composition-dependent
common solid was removed. Two solid constituents A and B kept separate
toughnesses G_cA and G_cB but shared one motion and one damage field.
Reactions and A-to-B conversion stayed in scope. A notation pass restored
the parent theory's symbols throughout (204 constitutive checks passed). On
24 Nov a revision of the parent energy accounting withdrew an unconditional
capillary traction/storage correction until the domain conventions had been
compared fully (notes/parent-accounting-*). The 1 Dec checkpoint added a
Biot limit, a viscous crack-flow extension and a matched-Biot check. The
constituent and homogeneous convergence figures (`figures/`) and the
`validation/check_*` scripts belong to this era.

**Refocus to one solid, gas and water (4 Dec).** The author removed chemical
production, phase conversion and kinetics, and archived the A/B extension.
The pressure-coupling damage law was kept. The governing theory,
thermodynamic identities, weak forms and EG detector were rewritten for one
solid with conservative gas and water masses, and accepted in a scoped
review. The 1D four-phase application and its objects were deleted.

**Finite grain compliance through damage (item 10, 5-7 Dec).** The compiled
law had effectively set damaged-grain compliance to zero wherever damage
was active. Item 10 interpolates the mineral compliance through damage
within the same energy. Physical runs use beta_s = 1/K_s; matched
Wilson-Landis runs use beta_s = 0 explicitly. Checks on a confined fully
damaged cell, graded water and an eight-case capillary box all passed, the
box with field errors near 1e-15. An analysis showed that finite compliance
supplies pressure storage but no shear resistance at full damage.

**Pressure-work evaluation (7-10 Dec).** An integrated-by-parts evaluation
of pressure work on thin elements was built in an isolated experimental
build: a volume gradient term, an interface jump and exterior traction.
After passing identity and operator gates it was ported into the maintained
app as a selectable option. It agrees with the default evaluation to 4e-12
on 8x8 controls. The current objects `ADFracturePhasePressureGradient`,
`ADFracturePressureJumpFace` and `ADFracturePressureExteriorWork` descend
from it.

**Benchmark material limits (8 Dec).** An impermeable elastic KGD comparison
requires porosity, storage and Biot coupling to vanish together. We derived
a joint parameter path (phi_0 ~ sqrt(eta), S_p ~ eta). This calculation
became the "low-storage" calibration used by the current KGD runs
(phi_s0 = 0.999, B_0 = 1.00625e-3, intact storage about 1e-5). With the
older B_0 = 1e-2, about 90% of the injected water went into matrix storage.

**Crack flow closure (11-12 Dec).** The earlier drag and shear weights,
g_D = g(alpha) and g_S = 1 - g_D, choked the crack in tight rock: the
conductance came out about 1000 times below the cubic law. The paper now
uses the indicator weights g_D = (1-alpha)^n and g_S = alpha^2 with n = 8
(`flow_drag_exponent`). Pointwise phase fractions combined with the
quadratic in-element opening made cracks conduct 1.6 to 10 times the cubic
law, which put viscosity-regime KGD pressures 12% low. Element-mean
fractions (`element_mean_fraction`) replaced them. Crack capillary
curvature c(alpha) and slit relative-permeability layers were added to the
closure the same week.

**Wilson-Landis flux-gradient shear (retired as a model, kept as an
oracle).** The Wilson-Landis "relative flux-gradient" shear with its
printed one-third bulk correction, together with their apparent-viscosity
aperture correction, was used for every matched KGD run through 11 Dec. On
11 Dec the author ruled that KGD must use the paper's own closure and be
compared with the analytic KGD solutions. Otherwise the benchmark tests
Wilson and Landis's shear measure rather than our model. The legacy closure
(`ReferenceEGLegacyFluxTransport`) remains only to reproduce their published
fixed-strip curves.

## 2. Discretization and stabilization

- **Independent upwind transport (retired).** This was an early transport
  experiment. It was replaced on 3 Dec by the parent four-phase centered
  conservative EG formulation with residual-based entropy viscosity: a
  cell/facet detector, accepted-state frozen viscosity, a shared centered
  flux, a pressure penalty and paired diffusion terms. The author's
  correction register forbids bringing upwinding back as production.
- **Both-phase entropy viscosity (item 11, 7 Dec).** Each phase gets its own
  accepted-state estimate and the cell uses the larger. The two opposite
  artificial volume fluxes are each weighted by their own density, so they
  do not cancel in the pressure row. A mass-ledger control confirmed that
  omitting the EV term is detected.
- **Entropy-penalty sensitivity (7 Dec).** With the pressure penalty held at
  4, face penalties of 4, 100 and 1000 reduced the core-flood jumps from
  0.022 to 1.1e-4. The startup jump stayed unchanged, because the frozen
  viscosity is zero on the first step.
- **Quadrature.** Higher Gauss rules (3, 5, 6, 8 points) on the circular
  fixed-state problem showed that total-energy changes near 7e-6 do not
  imply converged projected forces. Going from 3-point to 5-point Gauss on
  coupled KGD moved pressure by 0.055% over one interval.
- **Point sources versus a finite source.** Injection flux through a point
  source has no finite continuum L2 norm, and inlet contour fluxes differed
  by 14-32% between meshes. A smooth source of fixed size replaced point
  injection for refinement studies. The paper's gas-water problem uses a
  compact source one element wide.
- **Lumped storage (12 Dec).** With consistent-mass storage, the pressure
  undershot beside the crack and drove the gas density nonpositive in
  Newton iterates after breakdown. Lumped storage on the continuous rows
  (Gauss-Lobatto) cut the undershoot about fivefold. It is now the paper's
  choice for gas-water runs.

## 3. Solver and globalization experiments

Throughout, production stayed the coupled monolithic reduced-space
`vinewtonrsls` with variational-inequality bounds on damage and a direct LU
factorization. None of the experiments below changed a physical equation
or an acceptance gate. Most were dropped because they showed no repeatable
speedup.

- **Lee-Mikelic-Wheeler-Wick flow/mechanics splitting (5-11 Dec).** This
  was a fixed-stress-type split with a vanishing stabilization term,
  accepted only against the original coupled residual. On a 96-element
  fixture the split matched the direct solve to 3e-14 but took 11 times as
  long. Aitken acceleration and tuning of the stabilization parameter L
  brought it to rough parity, with no repeatable gain. Loaded, the first
  mechanics line search failed because 99.99999% of the direction norm lay
  on damage entries that asked for forbidden healing. We also tried
  dropping the displacement-damage Jacobian block (tangent omission), the
  published extrapolated-damage momentum, and a three-block
  displacement/damage/flow split. Each one either stalled or produced no
  speedup. The 11 Dec bottleneck review closed the line, noting that the
  hardest problem, static preparation, involves only displacement and
  damage.
- **Preconditioning (6-7 Dec).** The pressure Schur field split segfaulted
  because it indexed the full system while the reduced-space VI solve had
  shrunk it. A VI-reduced field split (`VIReducedFieldSplitPreconditioner`)
  with true-residual Krylov convergence worked but needed 150 to 980
  linear iterations against 4 for direct LU. A solid/fluid partition took
  8 to 17 iterations but exhausted METIS memory on refined meshes.
- **Direct-solver memory on the refined physical-water mesh (5-8 Dec).** The
  first loaded solve on the 65k-element mesh was killed for running out of
  memory. We tried MUMPS out-of-core storage, AMD/METIS orderings, workspace
  and pivot-threshold settings, SuperLU_DIST for the fluid block, and
  custom LU registrations that drop exact zeros, refine iteratively or free
  the factor after each apply. Every one failed memory or buffer limits
  before a loaded step. These registration objects remain compiled but
  unused.
- **Variable ordering (7 Dec).** MOOSE's automatic scaling indexes scalar
  variables inconsistently. Declaring scalars last fixed scaling factors
  that had drifted to 1e13, and it remains a rule for new inputs.
- **Verification tooling.** We built saved linear-system replays,
  exact-arithmetic and quadruple-precision residual checks, and per-frame
  KKT checks of damage history. They separated solver error from roundoff
  and found no missing tangent terms.
- **Fraction-gradient elision (7-9 Dec).** The flux-gradient benchmark
  branch never used phase-fraction gradients, so an opt-in switch skipped
  computing them. It cut runtime by about 16% in one comparison and was
  integrated into the maintained app.
- **Static preparation of the fine physical-water crack (5-11 Dec).** The
  65k-element displacement/damage equilibrium would not converge. Attempts:
  - Nested grids.
  - Block initial guesses.
  - Alternating sweeps, which made things worse.
  - A proximal damage term.
  - An energy-merit line search, built through revision r4. The r4 version
    reversed non-descent Newton directions.

  The fine r4 run hit the 60-iteration limit with no accepted step. A
  frozen-direction probe reached its time cap. The checkpoint still names
  this initializer as current, but it has no accepted result.
- **Timestep controllers.** IterationAdaptiveDT with target 20 and window 4
  cut the step after converged 28-iteration solves; target 40 with window 8
  fixed this. Hard Newton caps of 40, rather than physics, blocked several
  KGD steps. A scale-one Newton predictor reduced one increment from 45
  updates to 3.

## 4. Benchmark recovery: Wilson-Landis and KGD

- **Consolidation (Wilson-Landis Fig. 4a/b; recovered).** The explicit-surface
  consolidation reproduces the series solution and the published curves
  with mass errors below 1.2e-13. It is in the paper (fig:consolidation,
  tab:consolidation).
- **Diffuse consolidation (Fig. 4c/d).** Refinements up to 1600/320 passed
  their audits. Two labeling errors were corrected without changing any
  numbers. This result was in the previous manuscript but is not in the
  current one.
- **Fixed strip (Figs. 2-3).** An independent Q2 operator reproduces the app
  to 9e-12, and all 72 Figure 3 points lie within the digitized stroke
  width. Figure 2 was never recovered: peak errors were 81% closed and 12%
  open. Cutoff fits and drag exponents 4, 6 and 8 were tried and not
  adopted.
- **Small-opening and hydraulic scaling family (4-8 Dec).** The scaling is
  t ~ eta^-3, source ~ eta^4, permeability ~ eta^3, G_c ~ eta^2. It passed
  mass, work and domain checks at six scales. It survives in the paper as
  the hydraulic scaling with eta = 0.01.
- **Figure 5 and the circular domain (4-7 Dec).** We ported the
  prescribed-pressure fixture to a quarter domain with a modal elastic
  exterior and an algebraic pressure unknown. The damage residual was
  renormalized by 1/G_c; a load-row rescaling was rejected; a stable-gradient
  reader fixed a precision problem at small strain. Convergence through the
  pressure peak and the Figure 5 comparison stayed open. The circular
  exterior survives as Appendix a4 (`ADQuarterCircleExterior*`).
- **Matched Wilson-Landis KGD (7-11 Dec).** This was the largest single
  computational effort, about 70 runbooks and several thousand evidence
  records. It used the Wilson-Landis apparent-viscosity closure, zero
  damaged-grain compliance, h = 0.5 and h = 0.2 meshes, four-rank MPI, and
  six independent audits per accepted history. It produced:
  - Qualified startups.
  - Milestone windows.
  - Matched-history coarse/fine comparisons at the fine mesh's accepted
    times. These needed restart (not recover) handling of MOOSE's
    TimeSequenceStepper.
  - Profiles at half-lengths 25, 50 and 75.
  - A four-stage mesh table.

  The coarse toughness pressure stayed about 8% above the published curve.
  Ruled out as causes: longitudinal pressure loss (2e-7), finite-strain
  corrections (0.01-0.03%), the first-cell interpolation floor (0.26%) and a
  halving of eta (0.009%). The working explanation was a loaded damage band
  whose width scales with the mesh, but it was never confirmed. Endpoint
  flux differences of 7-9% between time steps never met the 0.5% target.
  The 11 Dec ruling (section 1) made this whole family obsolete. KGD is now
  run with the paper's own closure and low storage, in the toughness
  (K = 56) and viscosity (K = 0.995) regimes, and compared with a
  semi-analytic self-similar solution (`kgd_similarity.py`). Those runs,
  KGD-theory-toughness-r4 and KGD-theory-viscosity-r5, are in progress.

## 5. Opening-resolution studies (item 9)

The protocol (validation/reference_model/wilson_landis/OPENING_RESOLUTION.md)
works as follows:
- Measure the opening from intact-side traces.
- Measure the actual deformed normal element spacing.
- Measure flow localization separately from damage-band width.
- Ask for about 8 elements across the opening, compared with 16 and 32.

Every measurement at physical viscosity and compliance found the opening
far from resolved:
- N_eff between 3e-5 and 0.05.
- Openings of nanometres to a few micrometres against element chords of
  1.6 to 250 micrometres.
- Up to 99.96% of the flux outside the candidate opening.

Tools built for this included a conditioned inverse of the current
configuration (valid to aspect ratio 1e7), normal-refinement planners,
fit-window and cut-alignment diagnostics, and mesh continuation through
intermediate levels.

Changes to the local-well setup helped but did not finish the job:
- A traction-free exterior with rigid pins and a fluid-follows-solid
  boundary condition cut the source pressure about eightfold.
- Softer "compliant skeleton" moduli were tried.

Even so, tips advanced only tens of nanometres. Moving-water runs on the
maintained app showed 191 kPa at the source but -2.7 kPa at the damage tip.
Item 9 remains open as a separate gate.

In the current paper, the sub-element question is handled differently.
The slit sub-element check (fig:slit-subelement) compares the closure with
the slit law at prescribed openings. The gas-water application keeps the
opening below about two cross-crack elements, because larger openings
compress the outer element face until the pore space closes (found
12 Dec, run r8).

## 6. Capillary matrix, core flood and the gas-water application

- The one-solid Buckley-Leverett core flood at 16, 32 and 64 cells
  approaches the entropy solution. It remains in the paper; this part of
  the scope is reserved to the author.
- Closed-core capillary redistribution, first with zero and then with
  finite grain compliance (K_s = 25), converges in mesh and time. It is in
  the paper as fig:matrix-flow.
- The paired gas-water EV fracture checks and the capillary compression
  box were intermediate gates. The current capillary-band equilibrium
  check (fig:capillary-band) replaced them.
- The gas-water application went through revisions r1 to r14 between
  11 and 13 Dec:
  - Toughness reduced from G_cs = 0.05 to 0.0125.
  - Lumped storage added (r8).
  - Element-mean fractions added (r10).
  - Semismooth Newton dropped for gas-water, where it needed 18 or more
    iterations.

  The r14 runs (water at S_g = 0.3 and 0.6, gas at 0.1) are in progress.

## 7. Audit and qualification infrastructure

The independent scalar readers were too slow for full histories. Batched
and cached versions of the mass, work and centreline readers were built.
Each was qualified against the scalar reader at unchanged gates before it
was adopted. Accepted-history snapshot readers copied hash-verified field
states from live runs without pausing them. Every run was bound to the
hash of the shared library it actually loaded. This held across several
binary builds (the frozen f79 build, the 69d1c7f and 7b03500 maintained
builds, and the later `claude-closure-src-r4` to `r10` builds). That
binding is what made it possible to identify which records still match the
current theory and which do not. The current paper relies only on the r4,
r9 and r10 closure builds and the f79 finite-grain build.

## 8. Lessons for engineers

1. Fix the physical closure before buying accuracy. About half of December
   went into resolving an 8% gap in a benchmark whose flow law was later
   ruled out of scope.
2. Splitting and fancy preconditioners did not beat a direct coupled VI
   solve at these sizes. Memory, not iteration count, was the hard limit.
3. Controllers and caps (Newton limits, adaptive-step windows, clock
   round-off) caused many apparent convergence failures. Check them before
   suspecting the physics.
4. Smeared cracks under finite deformation need the opening resolved
   relative to the cross-crack element size. Otherwise outer-face pore
   closure ends the run.
5. Point sources make inlet fluxes mesh-dependent. Use finite sources for
   refinement studies.

## Where the removed material is

The cleanup ran in two passes on 13 December 2026, both at the author's request.
- **First pass:** 2,092 files from retired code paths and superseded revisions.
  These were almost all untracked, so their only copy is in the author's private
  local archive.
- **Second pass:** about 6,100 files from the opening-resolution (GOAL item 9),
  matched Wilson–Landis KGD, grain-compliance (GOAL item 10) and figure-recovery
  studies, together with the scripts that only they used. These were committed
  first, so they remain in git history at commit `09e8e77`.
