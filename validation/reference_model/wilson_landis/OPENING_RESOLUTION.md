# Flow resolution across a propagating opening

GOAL.md item 9 is an outstanding coupled finite-deformation convergence and
physical-flow gate. Fixed-width slits supply its analytical baseline.
Prescribed-pressure mechanical prefixes do not solve fluid velocities and
cannot satisfy this condition.

## Sequence and fixed data

Verify the measurement on prescribed openings first. Then test a propagating
single-fluid crack with physical viscosity and no aperture multiplier. Repeat
with capillary gas--water flow after the single-fluid test passes. Retain the
published apparent-viscosity correction for matched Wilson--Landis cases;
label those cases separately and preserve their existing evidence.

Use the active intrinsic Newtonian closure, one solid, separate fluid masses,
centered conservative EG pressure/saturation, accepted-state entropy viscosity
and quadratic displacement. The controlling labels are
`eq:ct-flow-rate-potential`, `eq:ct-flow-viscous-stress`,
`eq:ct-flow-reference-weak`, `eq:ct-flow-viscous-dissipation` and
`eq:ct-flow-plate-limit`. Complete the one-solid equation specialization and
traceability before adopting results into the refocused paper.

Record physical and nondimensional viscosities and their unit conversion,
EOS, capillary law, permeability, fracture data and stabilization parameters.
Keep these data fixed across mesh refinements. The physical-viscosity branch
has no opening/stretch multiplier; the matched-source branch retains the
published correction. Their results have separate acceptance records.

## Matched stages, tip and sections

Use several accepted stages spanning early and later growth. Match the imposed
loading and cumulative injected phase masses, also reported as volumes at the
stated reference densities. Report actual tip/length differences. Supplementary
comparisons at matched crack length must report the injection-history mismatch.
Interpolate only between accepted states and retain the bracketing records.

Define the seed-connected damage ridge and tip convention before evaluating
conductance. Start with its alpha = 0.5 end crossing and check alpha = 0.25
and 0.75 sensitivity. A nonzero damage tail does not identify the tip.
Use current arclength behind the tip, with initial stations at distances
0.25, 0.5, 1, 2 and 5 times ell0 and farther stations where length permits.
Retain unavailable and ambiguous stations. Record current centers, tangents,
normals and reference-to-current maps. Match documented distances behind each
run's own tip. Exclude inlet/boundary disturbances from fully developed claims.

## Opening independent of the damage band and flow

Select intact-side regions outside localized opening strain. Start with damage
alpha <= 0.05 and test thresholds 0.025 and 0.1, sampling-window extent, and
linear/quadratic fits. Extrapolate each one-sided deformation map to the SAME
reference centerline point Xc. Define

    a = n dot (u_plus(Xc) - u_minus(Xc)).

These two trace values give an objective displacement-difference opening:
a common affine or rigid motion gives zero. A raw displacement difference
between separated reference points can include background strain and finite
rotation. Do not count the reference trace separation as opening.

The extrapolated current traces identify the two sides of the physical opening.
Quantify side-selection/extrapolation uncertainty. Do not infer a from Q,
conductance, a damage-contour separation or the assumed phase-field length.
Record negative, closed and ambiguous openings without an absolute value or
floor. Admit a section to the verified range only when side-identification
uncertainty is below the opening accuracy target.

Separately report current damage-band widths at alpha = 0.1, 0.5 and 0.9.
They describe the diffuse field and are not physical apertures. Measurement
controls must include affine motion, finite rigid rotation and a known
localized displacement transition.

## Deformed spacing and localization

Intersect each section with the actual quadratic current element maps
x_h = X_h + u_h. Use current line measure and verify mapping/intersections.
For each intersecting element, record its full normal chord h_n,e, its portion
inside the measured opening and its position. Report the intersected element
count, min/median/max spacing and N_eff = a / max(h_n,e) over elements
intersecting the opening. Full chords prevent a tiny clipped part of a large
element from appearing well resolved. Count elements, not nodes or quadrature
points. Reference spacing and damage-band counts do not establish resolution.

Target approximately eight actual current elements across a, with N_eff about
eight or better; compare with sixteen and add thirty-two where needed.
Control tangential and temporal accuracy separately. If strain or velocity
gradients remain in the same few stretched cells after reference refinement,
report the section as unresolved and retain the actual current counts.

Measure excess normal stretch relative to the intact-side background fits.
Retain the signed integral and compressive contribution. For the positive
opening contribution, record its 5%--95% cumulative span, peak location and
the smallest set of cells carrying 90% of it. For each fluid, do the same
for the squared normal gradient of along-crack relative velocity. Record
physical viscous-heating localization too. These locations, widths and
carrying-cell counts remain separate from a and the damage-band widths.

## Phase profiles, fluxes and conductance

Reconstruct EG fields with BOTH continuous and cell parts. Use

    q_f = phi_f (v_f - v_s),    v_f = v_s + q_f/phi_f.

Reconstruct intrinsic velocity only for a present phase. Report transverse
profiles of phi_f, intrinsic along-crack velocity, velocity relative to the
solid, and q_f dot t, in physical and opening-normalized normal coordinates.
Do not hide a dilute phase's velocity error by weighting that error with phi_f.

Integrate each phase's relative volume flux over the measured opening AND
over a wider fixed section into the matrix. Report the outside-opening
contribution. Retain absolute volume and mass fluxes where wall motion or
compression matters. A moving-section mass ledger uses the section's own
boundary velocity and its storage; solid-relative flux alone is not the
flux relative to an advancing tip section.

For a stationary, fully open no-slip slit with uniform phase fractions,
negligible drag/inertia and fully developed flow, compare with

    Q_f = -phi_f a^3 (partial_s pbar_f)/(12 mu_f).

Use each phase's pressure gradient, its physical viscosity and independently
measured a. Include wall-motion/gravity contributions when present in the
chosen reference. For variable-fraction capillary sections, document whether
the simple cubic-law assumptions hold. Where they do not, use an independent
reduction of the active weak form with measured coefficients, or report mesh
convergence without claiming the simple cubic law. Never fit a from Q.
Report absolute errors when flux or driving gradient is too small for a
relative conductance comparison.

## Accuracy and range report

Predeclare working spatial targets of 2% differences in opening and each
integrated phase flux, and 5% relative L2 norms of the differences between
intrinsic/relative velocity profiles, with 5% peak-speed differences. Compare
the profiles themselves, not only their separate norms. Report absolute errors and signed fluxes
as well. Compare eight/sixteen, then sixteen/thirty-two when necessary, and
report sensitivity of the verified range to 2% and 5% accuracy levels. Eight
is a hypothesis to test, not a universal sufficiency rule. These accuracy
targets supplement the existing conservation, positivity, Jacobian and
weak-work gates; those gates remain unchanged.

Record pressure-penalty and entropy-diffusion work separately from physical
viscous heating. Control stabilization influence, longitudinal errors and time
errors before attributing an outcome to physical viscosity or transverse
resolution. Distinguish a persistent closure/applicability discrepancy from
an unresolved profile.
For an applicable slit reference, propagate opening uncertainty into the
cubic conductance and report it with the reference discrepancy. Spatial
convergence alone does not establish agreement with that physical reference;
restrict the reported physical-viscosity range accordingly.

For each accepted stage and station, retain opening/uncertainty, deformed
spacings, carrying-cell locations/counts, damage and flow widths, all phase
profiles and fluxes, conductance applicability/reference and refinement errors.
Report the tested opening interval, smallest verified opening, closest verified
distance behind the tip and unresolved near-tip region for the stated material
and loading range. Retain failed sections. Single-fluid and capillary gas--water
cases have separate statuses. No existing fixed-geometry or mechanical-only
receipt closes item 9.

## Measurement implementation and its limits

`opening_geometry.py` extrapolates one-sided displacement traces to the same
reference point and intersects a current section with exact QUAD9 edges.
It retains full current chords and clipped opening portions. Tensor Bernstein
bounds exclude cells that the line cannot intersect. Midpoint inverse maps
identify the retained intervals; a sampled positive-Jacobian check is a local
diagnostic, not a global injectivity certificate. Coincident edges, overlapping
coverage and missing side samples are rejected explicitly.

Run the independent geometry controls with a fresh receipt name:

```sh
python3 validation/reference_model/wilson_landis/verify_opening_geometry.py --name opening-geometry-check
```

Affine motion, rigid rotation, known positive/negative localized jumps,
curved edges, an interior quadratic bubble and actual-current mesh refinement
pass. A deliberate localization control retains two current cells across the
opening while its nominal reference count increases from 8 to 16 to 32;
the measured effective counts remain below two. This negative control detects
the false inference of physical resolution from reference refinement.

`measure_saved_quarter_opening.py` applies these measurements to saved
one-solid QUAD9 displacement/damage fields, with an explicitly requested
quarter-domain reflection. It records linear/quadratic fit and intact-side
selection sensitivity, candidate current chord counts and separate damage
contour widths. The short source-corrected square KGD preflight supplies a
first field diagnostic; it is not a propagating physical-viscosity test.
Its side traces are not accepted as physical sides. Velocity/heating
localization, phase profiles/fluxes, moving-tip matching and a verified opening
range remain outstanding. Preserve these diagnostic limitations when using
the measurement tools on subsequent propagating runs.


### Current-section phase-profile integration

`section_profiles.py` samples exact current-map inverse points and integrates
solid-relative and absolute phase volume fluxes, with optional density-weighted
absolute mass fluxes. Intrinsic velocity is reconstructed without phase weighting
as `vs + q/phi`. Absent/inadmissible phases are rejected rather than clipped.
One-sided interface traces and velocity jumps are retained: a broken cellwise
velocity gradient alone would omit these jumps. The caller must supply each
phase's complete reconstructed state, including EG cell enrichment where relevant.

`verify_section_profiles.py` checks rotated Poiseuille sections with 8/16/32
current cells, pure/dilute fractions, moving-solid flux conversion, nonuniform
two-phase fractions and distinct unweighted velocity profiles. Signed localization
controls retain compression and the cells carrying 90% of positive weight.
Localization quantiles use weighted sample positions and require independent
quadrature refinement before interpreting a continuum width. The primary receipt
is `current-section-profiles-controls-r3.json`; the initial exact-floating-point
comparison failure is preserved separately.

`measure_circular_section_flow.py` exercises the integration on completed circular
single-water comparison fields with explicit quarter reflection. The two-step
startup exercise agrees at quadrature orders 8 and 16. Its user-specified section
extent is not measured aperture; the named published correction is active. It
therefore provides neither physical-side acceptance nor propagating-opening
resolution. Proof: `provenance/current-section-profiles-controls-and-saved-fields-20261204-r1.json`.
The active intrinsic-flow adapter, strain/velocity/heating localization on saved
fields, advancing-tip matching and physical-viscosity range remain outstanding.


`validation/reference_model/measure_intrinsic_fracture_section.py` now adapts
the section integrator to completed one-solid intrinsic water and capillary
gas--water fracture fields. It uses actual current-map gradients, both EG
parts and phase-specific viscosities. Normal intrinsic/relative velocity-gradient
and physical shear-heating localization retain cell identities. Current
gradients pass an inverse-map finite-difference check. The first saved-field
8/16 quadrature comparison controls integrals but leaves sampled localization
widths unresolved (up to 10.8% change). Replace the weighted-node quantiles by
controlled cumulative integration or refine until widths converge. Excess
opening-strain localization, physical sides, matching behind a moving tip and
actual physical-aperture refinement remain pending; sampling extent is not
aperture. The new evidence does not close item 9.


The current adapter defaults to cellwise adaptive cumulative integration,
with separately integrated positive and negative density.
`verify_cumulative_localization.py` controls its analytic quantiles and the
aggregation of disjoint chords belonging to the same cell. The saved capillary
startup positions agree at tolerances 1e-9/1e-11. The former weighted-node
width failure is retained; it does not describe the current cumulative method.
These are integration controls on prescribed sections, not physical-side or
spatial-resolution acceptance. Peak positions use endpoint and local subinterval
searches and carry no global certificate for arbitrary profiles.

### Graded reference meshes and audit prerequisites

`../transverse_mesh.py` writes conforming QUAD9 rectangles with a uniform
normal core and graded exterior spacing on the same six-unit reference square.
The fixed inlet support stays aligned to element faces. Manufactured affine
stretch/rotation controls give approximately 8/16/32 effective current elements
across a prescribed test width. This width is a geometry fixture, not measured
fracture opening. MOOSE mesh-only import preserves QUAD9 and the wall/starter
names; the imported bulk subdomain is `domain` (ID 1), rather than the uniform
fixture's ID 0. A future prepared-field transfer must use that actual subdomain.

Admissibility now reconstructs gradients from the actual reference QUAD9 map.
The phase-mass audit uses each rectangle's area and facet length, with `hmin`
reserved for the production pressure/entropy penalty scales. Incomplete,
duplicated and nonaffine rectangle layouts are rejected. The opening sampler
uses actual reference axes and spacings. Existing uniform-field replays pass.
The imported-grid affine-flux check detects substituting `hmin` for facet
length. Proofs are
`provenance/transverse-geometry-and-reference-map-20261205-r1.json` and
`provenance/rectangle-field-audits-and-replays-20261205-r1.json`.

Before coupled graded-field adoption, adapt mechanical-work increments,
fraction-gradient directions, reference volume/facet measures and the energy
audit to these maps. Adapt the straight-tip reference-row lookup and prepared
input/transfer interface too. Retain their uniform-case controls. The current
mechanical/energy adapters require square uniform grids; geometry and mass
controls do not override that requirement. Record physical units and actual
deformed counts after solving. Tangential, temporal and stabilization effects
remain independent controls, and item 9 remains outstanding.

Same-material mechanical preparation now supports mesh continuation through
normal levels 8, 16, 32 and an intermediate level 48. Independent assembly
of the static displacement residual and damage KKT conditions passes the
unchanged absolute 1e-10 gate, with reference energy agreeing within 1e-12.
Volume/facet/corner pore samples pass. These checks establish stationary
preparations, not stability or a continuous positivity certificate. The
level-64 solve initialized directly from level 32 failed its line search;
that failed execution is preserved. Level 48 converged from level 32 without
changing the material parameters or convergence tolerances.

At reference station 3.5, the four static primary opening candidates are
0.00857, 0.00991, 0.01099 and 0.01166. The effective counts based on actual
deformed chords are only 0.088, 0.193, 0.389 and 0.566. Physical side
identification remains unaccepted, and these are zero-pressure preparations,
not propagating flow. They do not establish the item-9 opening range.
Proofs: `provenance/mesh-continuation-static-equilibrium-20261205-r1.json`
and `provenance/mesh-continuation-intermediate48-20261205-r1.json`.

Normal64 prepared through level48 also passes static equilibrium and sampled
admissibility. The primary opening candidate is 0.01216, spanning only 0.723
effective current elements. The candidate sides remain unaccepted. Preserve
the failed direct32-to64 initialization alongside this successful solver path;
neither supplies propagating-flow resolution. Proof:
`provenance/mesh-continuation64-via48-20261205-r1.json`.

Normal84 prepared through level64 passes the independent static residual,
damage KKT and sampled admissibility checks. Its final sampled pore minimum
is 0.18793; the primary opening candidate is 0.01265 with 0.893 effective
current elements. Physical side identification remains unaccepted. This is
still substantially below the required current-opening resolution. Proof:
`provenance/mesh-continuation84-via64-20261205-r1.json`.

The graded32 six-step water history passes strict transfer, all saved-state
pore/J/damage/saturation/density samples, phase-cell ledgers and aggregate
mechanical weak work. Maximum water cell mass-rate defect is 8.70e-14 and
maximum relative mechanical-work defect is 2.65e-10 against 2e-6. The new
`measure_intrinsic_flow_profiles.py` reconstructs intrinsic phase velocities,
solid-relative phase fluxes, EOS densities, shear heating and current normal
velocity gradients on exact inverse-map section points. Affine-deformation,
EG-enrichment and quadratic-shear controls for water and gas-water give a
maximum absolute discrepancy of 5.56e-17 against 1e-12. Section quadrature
orders 8 and 16 are compared. Candidate-opening and full sampling-window
integrals remain separate, with interface traces retained.

The labeled diagnostic figure is
`build/reference-model/graded32-water-six-step-profile-figure-r1-section1.pdf`.
At reference x=3.5 and time0.06 the full-window relative water flux is
-1.5746e-5, while the fluid intrinsic velocity is positive. At a near-center
sample the solid velocity is 0.02258 and water velocity is 0.02066, consistent
with the negative relative flux. The section intersects the reference inlet
support. Physical sides, developed slit conditions, propagation and physical
viscosity resolution remain unverified. Conditional cubic-law values are
reported as diagnostics only. Proof:
`provenance/graded32-flow-profiles-and-mechanical-work-20261205-r1.json`.

Normal126 converged static equilibrium passes the terminal-state sampled
admissibility gates, with final minimum pore fraction0.18639, and independent
weak equilibrium/KKT checks. Its projected initial solver guess has minimum
corner pore fraction -0.15756 and fails the unchanged all-state audit. Both
verdicts are retained. `verify_static_preparation_endpoint.py` checks only the
converged static state; it requires the bound equilibrium receipt and the
explicit declaration that the guess is not a loading history. This exception
in sampling scope applies only to static preparation. All saved coupled
loading states must remain admissible. Proof:
`provenance/static126-endpoint-and-initial-guess-exclusion-20261205-r1.json`.

The fine uniform 200-step fixed-inlet history passes aggregate mechanical weak
work with maximum relative defect 5.63e-8 against 2e-6. Its fluid-energy ledger
is running from frozen actual-rectangle auditor sources. The graded level-84 six-step
water completes and passes strict transfer, all saved sampled admissibility
and phase mass; maximum water cell mass-rate defect is 7.37e-12. At reference
station3.5 its final candidate opening is 0.01440 with 1.016 effective current
elements, while the outside-source station3.875 has candidate0.00914 with
0.940 effective current elements. Physical sides remain unaccepted, and
mechanical work/propagation resolution are not adopted from these measurements.
Proof: `provenance/fine200-work-and-graded84-mass-20261205-r1.json`.

The nonmatching static transfer from level168 to level252 fails the mineral pore domain before
an equilibrium is reached. Independent volume-point reconstruction finds a
witness with source J=0.99560 and transferred J=0.63591 at the same reference
point. This isolates an initial-gradient transfer defect rather than a
negative-pore equilibrium of the source field. The first nested-central336
wrapper terminated with code143, leaving only the initial saved state; its
application exit is unknown and that prefix is excluded. The fresh336 retry
completed, with independent audits pending. The measured static reference/
current-spacing summary remains below the eight-element target and cannot
supply a propagating resolution limit. Proof:
`provenance/static-transfer252-and-interrupted336-20261205-r1.json`.

Static336 retry passes independent equilibrium and all saved volume/facet/
corner samples. The nested initial-transfer minimum-J witness agrees with
the source to 2.1e-15 at the same point. Its primary opening candidate is
0.01368 with 2.653 effective current elements. Local nested subdivision of
parent rows within reference distance0.05 from the crack preserves all parent
and source-support edges. Restricting the unchanged parent Q2 current map
predicts7.64/15.14/30.13 effective current elements on6496/7600/9808-cell meshes.
These are geometry predictions, not new coupled or propagating measurements.
The first target preparation converged and is under independent audit. Proof:
`provenance/nested-current-opening-targets-20261205-r1.json`.

The independent mechanical-work audit now uses the analytic implicit mineral
root gradient, including F gradients and the damage Hessian. Twenty-seven
complex-step controls agree within 1.09e-17, with affine-reference polynomial
Hessian errors below 1.26e-12. Water and capillary work replays pass the
unchanged 2e-6 relative gate; work differences from the prior scalar audit
are below 1.45e-18. The old graded84 failure remains a negative control.
Exact fixed-seed damage initialization makes the source-free seed increment
and weak-work residual exactly zero. Only that IC block changes the previous
flow input bytes. Proofs:
`provenance/exact-seed-and-analytic-fraction-gradient-20261205-r1.json` and
`provenance/analytic-work-replays-and-seed-negative-control-20261205-r1.json`.

Re-equilibrated nested static preparations pass all saved admissibility
samples and independent equilibrium at 7.973 and 16.024 effective current
elements. Their opening candidates are0.01367262 and0.01367151; physical
sides remain unaccepted. Proof:
`provenance/nested-static8-and16-measurements-20261205-r1.json`.

Coupled starts on those two meshes stop during INITIAL evaluation at raw
quadrature damage1+9.99e-15, above the unchanged material roundoff guard.
Passive probes show bounded nodal damage for both reader-order layouts and
no own-side Q1/AD-material overshoot. A neighbor face physical-to-reference
inverse-map error is a hypothesis to test. No constitutive tolerance was
relaxed and no damage or pore fraction was clipped. Probe JIT/preload and
property-name bootstrap failures are preserved separately from the successful
passive probe. Proof:
`provenance/nested-initialization-and-reader-probes-20261205-r1.json`.

The fine200-step fixed-inlet fluid-energy ledger passes at maximum relative
chemical-mass residual6.82e-9. Strict seeded-damage and displacement IC data
also pass. These results are now in the manuscript, which builds to42 pages;
rendered page18 was inspected. This remains balance verification rather than
resolved propagation. Proof:
`provenance/fine200-energy-and-manuscript-20261205-r1.json`.


## Comparing profiles across different meshes

`../opening_profile_comparison.py` compares the recorded transverse profiles
at the same normalized position within each independently measured interval.
It constructs a separate interpolant through each cell's Gauss samples and
one-sided traces. The squared difference is integrated on the union of both
meshes' section boundaries, so a discontinuity remains a discontinuity.
Each phase's intrinsic velocity, solid-relative velocity and relative volume
flux has its own absolute and relative L2 error and peak difference. Phase
volume fractions do not weight the velocity error. Independently recorded
integrated phase fluxes and interval widths are compared separately. A zero
reference retains absolute errors and has no relative error denominator.

These are differences between recorded interpolants. Source-profile sampling
accuracy, matched loading/injected masses and own-tip distances, physical-side
identification, fit uncertainty and the original mass/work/domain gates must
also pass before using them to establish the physical-viscosity range.
An equal individual norm or peak speed does not establish profile agreement.

`../verify_opening_profile_comparison.py` supplies analytical controls for
8/16, 16/32 and 32/64 profile partitions, moving-solid Poiseuille flow,
pure/dilute phases, opposite-sign equal-norm profiles, a shifted discontinuity,
different measured interval widths and a zero reference. Four malformed-data
controls reject missing traces, nonfinite velocity, nonfinite integrals and
inconsistent phase counts. See `opening-profile-refinement-comparison-controls-r1.json`.
All nine intervals of the qualified 13.5ms current-normal water profiles also
pass exact self-comparison in `opening-profile-recorded-data-compatibility-r1.json`.
These tests qualify the comparison tool and recorded-data interface. Actual
propagating eight/finer comparisons and the verified opening range remain open.

### Comparisons between qualified current-section records

`validation/reference_model/compare_current_opening_meshes.py` compares two
completed loading histories after their eight original active mass, domain,
damage and work checks. Supply each run's independently measured opening and
its phase-profile receipt retaining both sampling quadratures:

```sh
python3 validation/reference_model/compare_current_opening_meshes.py \
  coarse-flow-profile fine-flow-profile \
  --coarse-opening coarse-current-opening \
  --fine-opening fine-current-opening --name current-section-comparison
```

The reader requires the same compiled library, physical data, unit scales,
time-step setting, accepted comparison time and integrated prescribed phase
mass source. It compares the generated loading inputs after replacing only
the mesh path and each run's own prepared-field path. Boundary conditions,
source shape, residual rows, pressure and entropy penalties, and solver
settings remain in that comparison. Match sections by current arclength
behind each run's own measured tip. Reference station coordinates may differ.

The output retains profile differences on the union of cell partitions,
signed phase fluxes, full current normal chords, side-fit candidate ranges,
damage widths and deformation, flow and heating localization. The opening
accuracy target uses the displacement opening even when the accompanying
profile spans a wider sampling window. Sampling estimates remain separate
from mesh differences. A zero reference retains its absolute error.

`current-opening-mesh-comparison-guards-r2.json` records rejection of
mismatched inputs and unsaved stages.
`current-opening-mesh-comparison-saved-field-control-r3-execution.json`
checks zero differences on the same qualified saved fields and binds source
bytes before and after execution. This control verifies the comparison
reader; it does not verify independent mesh convergence. The initial control
and earlier source are retained with their disposition records. Physical
side identification, resolved propagation, applicable slit conditions and the
verified opening range still require the separate evidence above.
