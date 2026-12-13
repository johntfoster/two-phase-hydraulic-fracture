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
