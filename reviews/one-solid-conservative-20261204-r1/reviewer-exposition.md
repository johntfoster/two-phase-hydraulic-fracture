# Independent simulated AI review: exposition, notation and claims

Snapshot: `5d05704d1640dcc874f73d59d3dca040d3d252e8d5792cc5c3ca47955dad542b`.
Scope: the one-solid conservative gas--water specialization described in
`REVIEW_SCOPE.md`. This is a scoped scientific review, not final acceptance
of the project, the application interface, hydraulic propagation or GOAL item 9.

I computed SHA-256 from the exact bytes of `manifest.json` and obtained the
declared identifier. I independently rehashed all 117 listed payloads. There
are no missing files or hash mismatches. I read the source hierarchy, author
profile, specialized governing and flow sections, verification and conclusions,
and the normalization and reduction passages. I inspected the supplied PDF's
rendered Figure 1 on page 16, using an image rendered from the immutable PDF.
I did not read another review report or edit the manuscript or snapshot.

## Required changes

**E1 — Name the measured observable as displacement, not physical opening.**
`sections/two_phase_small_opening_checks.tex:36`--`42` calls panel (a)
“Normalized opening at (0,2 ell0)” and panel (b) “Normalized opening
increments.” The panel (a) ordinate actually states `u_y(0,2 ell0)/eta`, and
panel (b) uses a displacement increment relative to the prepared state. The
body text at lines 21--30 correctly calls these displacements. A single
sample of vertical displacement away from the common reference crack line
is not the independently measured two-sided normal-displacement opening
required by the current opening-resolution protocol. Even with symmetry,
a factor and a choice of side trace would need justification before calling
it the physical aperture. Rename the figure title and caption to normalized
vertical displacement and normalized displacement-increment differences, or
derive and document an actual opening observable. Preserve the data and the
explicit fixed-mesh, nonpropagating scope. This clarification matters because
the paper separately promises opening/conductance verification and should
not let this figure appear to provide that measurement already.

**E2 — Define the fracture parameters where the solid fracture energy first
appears.** `sections/constituent_extension.tex:33`--`40` introduces `G_cs` and
`ell_s` in the crack-energy equation without stating their physical meanings
or normalization. Define `G_cs` as the solid's intrinsic fracture-energy
parameter, give its energy-per-area units, and define `ell_s` as the
regularization length. Retain the statement that `h_s` is per current solid
volume and that `J phi_s h_s = phi_s0 bar J h_s`. The later Wilson--Landis
identification of mixture fracture energy and the relation `ell_s=2 ell0`
should remain where used. These local definitions are needed to distinguish
an intrinsic solid parameter from the reference-mixture fracture energy
that carries the factor `phi_s0`.

## Findings within scope

The active mixture has one solid, gas and water consistently. Chemical source,
conversion and transfer-potential equations are absent from the governing
sections. References whose original titles concern reactions remain accurate
source attributions; mechanical normal-reaction multipliers in the boundary
appendix are not chemical terms.

The meanings of partial and intrinsic density, solid reference mass, reference
and spatial gradients, equivalent pressure, and capillary derivatives are
stated near first use. The solid energy retains `G`, `K`, `K_s` and `bar J`,
with the fixed reference-mass normalization. The exterior subsection keeps
phase-volume weights and explains their cancellation in calibrated mixture
units. The retained mass potentials have a defined stored-energy role and
are not presented as chemical evolution unknowns.

The intrinsic Newtonian closure and its relative-flux test terms are explained
explicitly. In particular, the lower-order term from the gradient of the
reciprocal phase fraction is retained and described as nonzero for a
stationary solid. The active closure is distinguished from the named
Wilson--Landis flow comparison, whose published apparent-viscosity correction
is retained. The text does not claim that a constitutive limit alone proves
full hydraulic agreement.

The verification and conclusion sections explicitly leave complete KGD
profiles, published pressure/injection comparisons and gas--water fracture
studies unfinished. The short pressure prefixes are identified as prescribed
pressure tests without solved transport, spatial convergence or a propagation
pressure. The physical-viscosity resolution study is separately outstanding.
The two changes above clarify observables and units; they require no new
constitutive model or additional hydraulic agreement claim.

No optional changes are required for this scoped decision. Fresh review of a
revised immutable snapshot is needed; this verdict supplies no ACCEPT vote.

MINOR REVISION
