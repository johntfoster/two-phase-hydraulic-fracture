# Wilson and Landis (2016): hydraulic fracture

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
