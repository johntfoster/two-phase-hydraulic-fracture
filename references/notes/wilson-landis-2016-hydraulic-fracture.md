# Wilson and Landis (2016): hydraulic fracture

## KGD inlet and length conventions, 9 December 2026

The opening of Section 4, journal p. 277, describes constant point injection
at the crack center. Section 4.4, p. 284, specifies the central constant-rate
load and zero outer normal fluid flux. The current corner point source in
the quarter-domain matches that stated load geometry. Its finite-element
regularization and the contribution near the source to a whole-domain flux
norm require separate qualification under spatial refinement. Fixed-mesh
timestep comparisons retain the same spatial source and their existing flux
target. This check establishes no cause for
the measured injection-pressure discrepancy and changes no acceptance gate.
Figure 6 reports injection pressure, opening and crack length. Its caption
on p. 283 specifies near-crack spacing $h_e=\ell_0/5$.

The active energy conversion is $\ell_s=2\ell_0$. The current KGD inputs
use benchmark $\ell_0=1$, material $\ell_s=2$, seed half-length 5 and
spacings 0.5 and 0.2. The latter matches the printed source mesh ratio.
The onset subsection's former label $\ell_0=2$ was a notation error;
the inputs retain their original values. Evidence and source locators are in
`validation/evidence/reference-model/KGD-source-inlet-and-length-conventions-r1.json`.

Processed 24 November 2026. Status: ingested; literature and verification reference.

## Source and version

Zachary A. Wilson and Chad M. Landis, “Phase-field modeling of hydraulic
fracture,” *Journal of the Mechanics and Physics of Solids* **96** (2016),
264–290. DOI: [10.1016/j.jmps.2016.07.019](https://doi.org/10.1016/j.jmps.2016.07.019).

The [journal PDF](../pdfs/wilson-landis-2016-phase-field-modeling-hydraulic-fracture-journal.pdf)
was copied unchanged from `~/Downloads/1-s2.0-S002250961630285X-main.pdf`.
It has 27 physical PDF pages. Journal page 264 is PDF page 1; add 263 to
subsequent PDF page numbers. Metadata was verified against the PDF title page;
no external metadata or citation-count audit was performed.

The existing `Wilson & Landis 2016 - Phase Field Modeling of Hydraulic Fracture.pdf`
is a different version: an ICES Report 16-10 cover dated April 2016 precedes a
manuscript marked revised 26 June 2016 and accepted for JMPS. Preserve that
file and its original provenance. Prefer the final journal article for future
citations; use the page and equation locators below with that version.
The byte hashes and intake details are recorded in
[the intake record](../../provenance/reference-intake-2026-11-24-wilson-landis.json).

## Physical construction and evidence

The paper couples a fluid-saturated porous solid, a diffuse crack field,
and fluid flow through pores and open cracks. Its main contribution for this
project is the explicit treatment of fluid pressure and viscous flow within a
diffuse fracture, together with analytical comparisons.

- **Mass and measures:** section 2.1, journal pp. 266–267 (PDF 3–4),
  equations (2.2)–(2.6), distinguishes nominal fluid flux from spatial flux
  and writes solid and fluid mass balances on the aggregate reference domain.
  Solid mass is conserved without reaction in this construction.
- **Microforces and thermodynamics:** sections 2.3–2.5, pp. 268–273
  (PDF 5–10), equations (2.20)–(2.22) give microtraction and microforce
  balance; equations (2.33)–(2.38) collect solid free-energy restrictions
  and residual dissipation through a Coleman–Noll argument.
- **Constitutive energy:** section 2.6, pp. 273–275 (PDF 10–12),
  equations (2.49)–(2.59), introduces a pressure-based poro-enthalpy,
  tensile/compressive energy splitting, damage-dependent pressure coupling,
  and a gradient fracture term. The Biot compatibility relation (2.53)
  belongs to that constitutive model. It is not a derived closure for the
  present four-phase system.
- **Crack flow and fluid storage:** section 2.7, pp. 275–276 (PDF 12–13),
  equations (2.60)–(2.63) supply a phase-field-dependent Brinkman-type
  transition between Darcy and Stokes limits. Equations (2.64)–(2.65)
  allow small fluid-density changes through a linear pressure-density law.
  Describe the model's compressibility with this qualification.
- **Finite elements:** section 3, pp. 276–277 (PDF 13–14), equations
  (3.1)–(3.2), gives strong and weak forms. Displacement and crack-field
  interpolation is bilinear; fluid relative flux and pressure use a
  biquadratic/bilinear Taylor–Hood pair. Fluid storage uses backward Euler,
  and the coupled equations use Newton–Raphson iteration. The implementation
  simplifies the stress and microforce constitutive equations with a small
  deformation approximation while retaining configuration distinctions in flow.

The source crack variable equals one in intact material and zero in fully
broken material (equations (2.55), (2.61)). Its symbol and orientation must be
translated explicitly before any future comparison with project notation.
No such translation or equation specialization is asserted by this intake.

## Verification material and limitations

Section 4.1, pp. 277–280 (PDF 14–17), compares parallel-plate flow and cubic
aperture dependence. Its viscosity scaling, equations (4.3)–(4.5), addresses
opening localized at the element scale. Appendix A, pp. 286–287 (PDF 23–24),
derives this scaling. Treat it as a discretization-dependent construction,
not an intrinsic fluid property.

Section 4.2, pp. 280–282 (PDF 17–19), studies surface loading and consolidation.
Figure 4c reports the displacement at the reference point \(X=0\) scaled by
the common analytical instantaneous displacement in Eq. (4.9).
Equation (4.8) prescribes the fully degraded phase field and the pore
pressure throughout \(X\le 0\). The discrete case has a prescribed normal
traction at \(X=0\). The red phase-field curve in panel (c) lies below the
blue discrete-boundary curve at early times. The discussion below the
panel relates the change to faster fluid diffusion in the degraded
surface layer. The numerical comparison uses the plotted curves for
signed differences.
Equation (4.6) gives intact diffusivity in terms of the ratio of intrinsic
permeability to fluid viscosity. Section 4.2 gives the layer thickness
and mesh spacing relative to \(\ell_0\). It supplies no separate numerical
value for permeability relative to \(\ell_0^2\). That ratio controls the
relative weights of normal viscous stress and Darcy resistance over a
distance of order \(\ell_0\) in Eq. (2.63).
The fracture term in Eq. (2.52) gives the unloaded one-dimensional
stationary equation \(d-4\ell_0^2 d_{,XX}=0\) for \(d=1-\mu\).
With \(d(0)=1\) and decay into the intact half-space, the solution is
\(d=\exp[-X/(2\ell_0)]\). The consolidation fixture uses this profile
in a prescribed-width sensitivity. Equation (4.8) does not specify a
frozen profile for \(X>0\).
Section 4.3, p. 282 (PDF 19), compares critical pressure for a pressurized
plane-strain crack against linear elastic fracture mechanics, equation (4.10);
short cracks exhibit process-zone effects. Section 4.4, pp. 282–285
(PDF 19–22), compares KGD propagation in toughness- and viscosity-dominated
regimes. Its prescribed impermeable solid and incompressible Newtonian-fluid
benchmark assumptions need an explicit limiting-case definition here.
Section 4.5, pp. 284–286 (PDF 21–23), illustrates multiple-crack interaction;
use it as a demonstration rather than an independent analytical reference.

Appendix B, pp. 287–288 (PDF 24–25), reports mesh-orientation dependence and
an empirical element-Jacobian correction. For the stated relative-opening
range, the authors report errors near zero for aligned elements, about 4%
for 45 degrees, and 15% for 26.57 degrees. These are their reported numerical
results, not general error bounds. Appendix C, pp. 288–289 (PDF 25–26), gives
a smooth viscosity scaling for Newton iteration.

The native Figure 11 raster uses two ordinate scales. Calibration to
the printed absolute flux ticks gives the isolated black reference a
log–log slope of 2.998 and provides ordinates at 0.099–0.107 times the
legend expression for the same printed aperture. The project preserves
the published absolute-flow envelope in those coordinates and plots
the legend expression separately. The relative-error markers are
digitized against the right-hand ordinate.
[Figure 11 raster and cutoff audit](../../validation/evidence/wilson-landis/fig11-absolute-flux-and-cutoff-sensitivity.json).

The vector Figure 11 on page 48 of the preserved 55-page preprint
independently gives the black stroke a ratio of 0.0992–0.1018 to the
legend expression. Its colored strokes supply all 26 ordinates per
angle. Their ratios agree with the preprint error-marker centroids
within 0.96 percentage points.
[Preprint and journal comparison](../../validation/evidence/wilson-landis/fig11-vector-preprint-comparison.json).

## Project use

See [literature routing](literature-routing.md) for destinations and prerequisites.
The controlling parent snapshot remains the scientific authority. This article
supplies related theory, constitutive examples, and benchmark candidates; it
does not establish reacting A/B transfer work, separate A/B fracture energies,
or the project's gas/water closures. No manuscript equations, implementation
objects, bibliography entries, or verification claims were changed.

Local extraction and retrieval were generated with the unchanged pinned
`latex-research-ingest` script. The extractor reports 28 page segments because
of the trailing form-feed; the PDF itself has 27 pages. Use physical PDF pages
for citations. Title and Appendix B pages were also inspected as rendered images.

## Caption parameter audit, 3 December 2026

Rendered journal PDF pages19–20 (journal282–283) specify
$\sqrt{G_c/(E\ell_0)}=0.001$ in Figures5–6. The plain-text extraction
omits the radical. Therefore $G_c/(E\ell_0)=10^{-6}$. Earlier finite
center-crack inputs used $10^{-3}$ times their explicit scale squared.
Those receipts retain their actual numerical toughness and remain parameter-
family diagnostics; they are not caption-matched calculations. The squared
ratio differs by1000, changing pressure/opening scales by its square root
and the tough-KGD length/opening scales at fixed injected area by its cube root.
The source Figure6 abscissa is injected volume per unit height, $Qt/\ell_0^2$.
Rendered page20 also labels crack opening as the full displacement jump
$\Delta u/\ell_0$. Thus the model seed-face comparison uses $2u_y/\ell_0$,
with its sampling position stated explicitly.
The viscosity pressure panel ends at $p/\sigma_0=0.6$. Near the graph origin
the green stroke is clipped at that ceiling. For example, the digitized
volume0.01 entry is a stroke center0.432511 with half-width0.167492; its
upper outline reaches the plot ceiling. That center is not a resolved
physical pressure sample and the visible outline is not an upper bound
on the pressure. The opening footprint is also broad there. The completed
R400 prefix through volume0.01 is therefore reported without an endpoint
source-error score. Earlier initial-transient maximum differences that
include this footprint must not be interpreted as resolved curve errors.
The CSV files and historical plotted results remain unchanged; later-volume
comparisons must account for clipping and retained stroke bounds.
The cutoff on rendered page15 is
$\lambda_c=1+2\sqrt{G_c/(E\ell_0)}$; its radical must also be retained.

## Merging benchmark source check, 3 December 2026

The rendered final-journal Figure 8 caption on PDF page 22 also gives
`sqrt(Gc/(E ell0)) = .001`. Its uniform cell width is `ell0/2`, and the
caption lists permeability ratio `ell0^2/kappa = 1e14`, Biot coefficient
0.45, initial porosity 0.1, and viscosity/rate group `5e-12`. The four
snapshots have reported injected volumes 0.1, 0.85, 0.9 and 3.5 in the
caption's normalization. Section 4.5 specifies a 160-by-80 domain in source
length units and zero outer normal displacement and normal fluid flux.

The paragraph specifies the injected center crack's half-length as 10.
Natural-crack endpoints are not numerically specified there. Read their
geometry from the final-journal figure with uncertainty, or obtain the
original input data before claiming a geometry match. The imported historical
merging deck uses a tilted outer segment and is a candidate recipe, not
independent authority for the journal geometry. The caption's fluid coefficient
`c^f/rho_0^f` must be mapped from the source fluid energy before choosing a
water bulk modulus.

## Printed viscous trace and intact storage audit, 3 December 2026

The rendered final-journal page 275 prints a one-third trace subtraction in
Eqs. (2.60) and (2.63). The retained deviatoric flux-gradient benchmark
subtracts two thirds in three dimensions. The difference is a nonnegative
volumetric viscous rate. Its symbolic variations, heating, Piola pullback and
EG resistance are verified in `printed-wilson-landis-trace-symbolic.json`.
The explicit `printed_one_third` implementation has six compiled stress,
heating and resistance probes and a coupled Jacobian check. Existing legacy
plots retain their original trace convention; they do not establish equality
to the printed stress when the combined gradient has nonzero trace.

The independent symbolic check in `wilson-landis-intact-storage-identities.json`
recovers the source consolidation diffusivity, initial pressure and undrained
Poisson ratio exactly from the intact Biot storage. In particular, the
porosity multiplies the complete fluid factor in Eq. (4.7). No intact-storage
discrepancy is established by this audit.

The Figure 6 caption's toughness parameters have a separate normalization
ambiguity. With the declared plane-strain roots, the two dimensionless values
are 0.995225 and 55.96564. Using Young's modulus in both the toughness and
stress roots gives 0.971428 and 54.62742, agreeing with the printed 0.9714 and
54.63. This arithmetic identifies an ambiguity; it does not establish which
convention the authors' code used. The production inputs retain the declared
plane-strain mapping. See `wilson-landis-toughness-normalization.json`.
