# Normal refinement selected from the current opening

GOAL item9 requires a coupled propagating water crack, followed by capillary
gas–water, with actual deformed normal spacing measured separately from opening
and damage width. The tools below prepare and check normal refinement; their
geometry predictions do not satisfy the propagation or flow-convergence gate.

`plan_loaded_opening_mesh_r2.py` starts from a completed physical-compliance
loading history with passed mass, domain, mechanical and fluid-work audits.
It uses the measured opening-candidate interval and the exact parent Q2 current
map. Only the reference rows intersecting selected candidate openings are
subdivided. Every original row edge, tangential edge and source-support face
is preserved. The subdivision is increased until the predicted full-current-
chord count reaches eight on every selected section. A nested finer grid is
then checked for at least sixteen. Counts refer to elements, not nodes,
quadrature points or clipped pieces of large cells.

The initial fixed-state demonstration is
`physical-water-loaded-normal8-16-plan-r2.json`, from the audited1ms physical
water state on the source-aligned mesh. The sections at reference x3.5 and
3.875mm predict13.7818 and8.01635 effective elements on the first grid, and
27.5625 and16.0323 on the second. The grids contain69,120 and126,912 QUAD9
cells. MOOSE imports both with278,113 and510,485 nodes and retains the domain,
four exterior boundaries and initial-segment node set; see
`physical-water-loaded-normal8-16-import-r1.json`.

The first planner failed on a thin-cell inverse ambiguity before producing
meshes. Its source and witness remain in
`physical-water-loaded-normal8-16-plan-r1-failure.json`.
`conditioned_opening_geometry.py` centers the inverse at the current cell's
center and scales coordinates by its center Jacobian. The historical edge
intersections, full-chord ledger and tolerances remain unchanged. The saved
witness agrees with an independent70-digit inverse to1.36e-17 in reference
coordinates. Curved manufactured cells through aspect ratio1e7 agree within
1.94e-13; invalid center maps remain rejected. This is not a global
injectivity certificate. The qualified inverse receipt is
`conditioned-current-opening-map-inverse-r1.json`. Closed-form affine and
quadratic chord controls are
`loaded-opening-normal-mesh-closed-form-controls-r2.json`.

`measure_conditioned_compliant_sections.py --mode opening` uses the same patch
fits and opening/localization definitions with the qualified inverse.
`--mode flow` retains the explicit-compliance field reconstruction and phase
profile quadrature. The saved-field replay is tracked in
`.agent-runtime/detached-launches/conditioned-physical-sections-replay-r1-state.json`.
Require that replay before adopting the adapter in new coupled comparisons.
The historical readers and receipts remain unchanged.

The current demonstration's intact-side traces are candidates, and its tip is
stationary. Re-equilibrate and solve each refinement with the same material,
physical viscosities, loading, source and time controls. Reconstruct each run's
own tip and compare matched injection stages and distances behind that tip.
Re-measure opening and full current chords in the new fields. If localization
or opening changes the actual count, refine again; do not reuse the frozen-map
prediction as the achieved resolution. Quantify side-fit sensitivity, phase
velocity profiles, inside/outside phase fluxes, applicable slit conductance and
all phase/work ledgers before reporting a verified opening range. The new tight-
matrix propagation family needs its own loaded-state measurements and mesh
selection; these1ms default-permeability predictions are not its verification.

The saved-field replay subsequently passed:
`conditioned-physical-sections-replay-r1.json` records exactly unchanged opening
fits, maximum relative integrated-flux change1.32e-12 and maximum relative
sampled velocity/flux change2.35e-11 against the fixed1e-9 comparison gate.
The geometry adapter is qualified for subsequent section diagnostics. New
coupled meshes still require their own opening and phase-balance evidence.


The tight-matrix1ms own-tip diagnostic is now available separately from the
default-permeability mesh plan. Read
`physical-grain-tight-water-n96-own-tip-opening-r1`,
`physical-grain-tight-water-n96-own-tip-flow-r1`, and the physical-unit
`physical-grain-tight-water-n96-own-tip-profiles-labeled-r1` PDF/CSV.
`summarize_own_tip_compliant_sections.py` binds matching time/station records
and preserves unavailable localization widths and their source error messages.
Its r1 summary setup failure assumed every strain width was available; the
archived source and failure receipt remain. The corrected r2 table reports
five sections25–500micrometres behind the current alpha0.5 tip. Primary
opening candidates17.9–84.9nm intersect1.564–1.609micrometre full normal
chords, giving0.0114–0.0528 effective elements. Sampled relative flux outside
the candidates is92.88–99.96%; half-damage widths are70.2–138.5micrometres.
The strain integral at100micrometres behind the tip is unavailable because
its quadrature failed. Physical sides, resolved propagation, slit conductance
and a physical-viscosity opening range remain unverified. Do not use the
half-damage width to count elements across these openings.


## Thin-cell translation diagnostic

`verify_thin_cell_translation.py` prescribes two affine gradients on QUAD9
patches with aspect ratios1,1e2,1e4,1e6,1e7, two reference coordinate origins
and three constant displacement translations. The60 cases use physical
beta_s=.04 in the current finite material, fixed damage and absent gas.
Exact invariance under constant displacement supplies the reference.
`thin-Q2-current-material-translation-r1` records every loaded library,
input, output and observed material J/Piola-stress extrema. At aspect1e4,
maximum translation changes are2.00e-14/9.60e-14. At1e6 they are
2.74e-12/1.06e-11, and at1e7 they are2.19e-11/8.48e-11. These are local
material variations in nondimensional test units, not coupled residuals or
a diagnosis of the live preparation. No gradient formula, solver gate or
constitutive law is changed. Actual saved-state and assembled-residual
witnesses would be needed before attributing a coupled failure to this effect.


The first69,120-cell preparation completed in26 nonlinear iterations and
passes its own sampled domain audit. `physical-water-normal8-static-opening-r1`
uses the qualified geometry reader on that equilibrium, not the frozen-map
prediction. At x3.5/3.875mm, primary opening candidates are69.90/39.38nm
and effective current counts12.41/7.21. Full chords range5.46–5.64nm.
The measurement remains static, with physical sides unaccepted. The finer
126,912-cell preparation starts from this equilibrium. Re-measure its own
fields and later both loaded, propagating histories; these counts cannot
satisfy item9 or verify the tight-permeability family's flow range.


The finer preparation also passes execution and sampled admissibility, in
2 nonlinear iterations. Its first opening-analysis attempt rejected a
reference patch point by4.44e-16 against the unchanged2.60e-16 guard.
The failure and exact point/cell witness are preserved in
`physical-water-normal16-static-opening-r1-analysis-failure`.
`measure_qualified_reference_opening.py` combines the existing qualified
current inverse with a centered reference-position sum. Its new control
`centered-reference-opening-map-controls-r1` checks the witness with70-digit
arithmetic and all4,494 patch points on each preparation. The old guard
rejects2 finer-grid points; the centered sum rejects none. The tolerance
is unchanged, and displacement, damage and F replay bitwise exactly.
Use the qualified wrapper for new measurements; the copied reader is its
internal core, and the historical readers remain unchanged.

The corrected finer measurement `physical-water-normal16-static-opening-r2`
gives69.90/39.38nm primary candidates and24.82/14.42 effective elements.
Candidate widths change by about0.0077%/0.0064% from the first grid.
Both finer excess-strain localization integrals retain quadrature roundoff
warnings and remain unavailable. No physical side or flow range is accepted.
`physical-water-normal8-16-loading-r1` now loads the two own equilibria in
sequence with the same default physical permeability and viscosities.
Each run requires exact boundary/seed transfer and its own phase mass,
sampled domain, corrected mechanical and fluid-work gates before proceeding.
Native checkpoints are enabled for later continuation. This is an initial
coupled-flow check, not the required propagating/tight-permeability study.

## Signed excess-gradient cross-check

The signed current-section density used by the opening reader is the
section derivative of the normal displacement relative to its fitted
background. On a section with fixed current unit normal n, define
psi = n dot (u - u_bg). Then

    d psi / ds = n dot [(F-I) - Grad_X u_bg] F^{-1} n.

Integrate each side with its own background. The signed integral over the
whole section is psi at the upper endpoint minus psi at the lower endpoint,
plus psi_minus minus psi_plus at the background switch. Account for that
jump; omitting it removes the extrapolated opening contribution. This
identity uses the same saved motion and fitted background, independently of
adaptive gradient quadrature. It does not determine positive/negative
parts, their quantiles, physical wall acceptance or flow resolution.

`physical-water-normal8-16-signed-primitive-r1` evaluates the identity on
both static preparations using the qualified current-map inverse. Summed
cell primitive differences and global endpoints agree within4.86e-16 in
normalized length. On the first mesh the available adaptive signed
integrals agree within6.39e-16. The finer original adaptive localization
warnings remain preserved. The source diagnostic is
`.agent-runtime/check-opening-signed-primitive-r1.py`; its exact bytes and
all saved-field inputs are bound in the receipt. A physical viscosity
opening range or propagating-crack result requires the separate item9 gates.

## Local-well terminal state after loading qualification

The physical-compliance local-well water history through 1s now passes its
active mass, domain and actual-operator work gates. Its exact no-load initial
repeat uses the existing static damage-force qualification, with the original
relative diagnostic retained; see `stationary-damage-ledger.md`.
`localwell-n48-water-t1-current-sections-summary-r1.json` reports five current
normal sections 25–500 micrometers behind the own half-damage tip. Primary
opening candidates are 1.533–6.396 micrometers, with only 0.01218–0.04980
current elements across them. Outside-candidate relative-flux magnitudes are
91.40–98.90%. Side fits, damage width and strain/flow localization remain
separate; physical walls and slit conditions are unaccepted.

`localwell-n48-water-t1-normal8-16-plan-r2.json` prepares two nested normal
grids from that frozen current map. They have 65,376 and 128,544 elements;
the minimum predicted full-chord counts across the five candidates are 8.002
and 16.005. The maintained application's mesh-only import passes QUAD9,
node/element and exterior/seed-boundary checks in
`localwell-n48-water-t1-normal8-16-import-r1.json`.

`plan_loaded_opening_mesh_r3.py` forecasts a subdivision from measured counts,
then verifies every final full chord with the same geometry reader. Repeated
geometry evaluations are cached. It does not claim a minimal subdivision.
Independent affine and quadratic-map controls agree with closed-form chord
counts in `opening-normal-planner-forecast-controls-r1.json`. The original
repeated-search planner was stopped only after this replacement succeeded;
its interrupted record and source remain preserved. No coupled simulation
was interrupted.

These are candidate mesh preparations, not achieved coupled resolution.
Tangential edges remain unchanged: the source spacing is 125 micrometers
and the phase-field length is 100 micrometers. Tangential, temporal and
side-identification controls remain necessary. Re-equilibrate each mesh
with the same finite material and physical data, solve its own history,
then measure its own opening, current chords, tip distances and profiles.
The original coarse tip shift is only 31nm, so it does not supply the
required propagating-crack comparison. Keep KGD forward verification as the
current priority; capillary gas–water follows single-water verification.
