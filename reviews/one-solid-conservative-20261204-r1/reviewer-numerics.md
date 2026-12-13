# Independent simulated AI review — numerical verification and source fidelity

Snapshot: `5d05704d1640dcc874f73d59d3dca040d3d252e8d5792cc5c3ca47955dad542b`.
Scope: `snapshot/REVIEW_SCOPE.md`. This report reviews the one-solid conservative
specialization and its stated evidence limits. It does not accept the unfinished
implementation interface, complete Wilson–Landis comparisons or GOAL item 9.

## Integrity and reproduction

The SHA-256 of the exact manifest bytes equals the declared snapshot identifier.
All 117 listed files were present and matched their hashes; there were no
missing files or mismatches. I read the immutable snapshot and did not inspect
other reviewers' reports.

I copied the snapshot to `.agent-runtime/one-solid-r1-numerics-replay/`, made
only that private copy writable, removed its copied two-fluid result because
the script deliberately refuses overwrite, and independently ran:

1. `python3 validation/reference_model/reduction/proof.py`;
2. `python3 validation/reference_model/reduction/check.py`;
3. `python3 validation/reference_model/reduction/verify_two_fluid_power.py`.

All completed successfully. The ten symbolic differences are zero. Numerical
energy, stress, incremental fluid content, damage-force and microstress errors
reproduce the supplied values, including their approximately tenfold decrease
under successive scale reduction. All numerical result fields match the
supplied receipt; its sole relocation difference is the absolute source-path
key in `input_sha256`, whose digest remains identical. The new two-fluid power
receipt reproduces exactly.

The variable-fraction test independently differentiates the intrinsic-velocity
rate potential, compares that result with the transformed flux and solid-rate
residuals, and checks aggregate power against physical heating. The integrated
omission controls change the flux-test work by approximately 15.35% and 5.49%
for the two prescribed phases. With stationary solid motion, their omitted
terms remain approximately `-9.57113e-4` and `-6.37980e-5`. Thus this test can
detect the specific missing fraction-gradient term; a zero-solid-velocity
assumption does not remove it. The test uses prescribed analytic fields and
correctly disclaims coupled MOOSE or opening-resolution verification.

## Required change

**N1 — Correct the observable label in the small-opening figure.**
Locations: `sections/two_phase_small_opening_checks.tex:35–42`, and panel (a)
of `build/reference-model/wilson-landis/circular-small-opening-three-pressure-prefixes-paper-r2.pdf`.

The panel title says “Normalized opening,” and the caption describes (a) as
normalized opening and (b) as opening increments. The actual ordinate is the
point displacement `u_y(0,2 ell0)/eta`. The surrounding text and supplied
comparison receipt also call the computed quantity normalized displacement.
No pair of solid-side traces or other definition establishes this point
value as a physical aperture. This distinction matters because the amended
verification condition explicitly separates physical opening from diffuse-field
and displacement observations.

Rename the panel title and the corresponding caption descriptions to
“normalized transverse displacement” and “normalized transverse displacement
increments,” or supply a justified, explicit opening-surrogate definition.
The existing data and the fixed-mesh convergence interpretation can remain.
Do not imply that these point-displacement observations measure the physical
opening required by item 9.

## Optional notes and scoped checks

**N2 — Remove an obsolete scope qualifier during prose cleanup.**
Location: `sections/eg_discretization.tex:116`. “For the Darcy core flood”
is sufficient; “nonreacting” is unnecessary in the refocused formulation.
This is editorial and does not affect the numerical construction.

**N3 — Preserve the distinction between reviewed derivation evidence and
pending coupled evidence.** Locations: `sections/verification.tex:18–48,
65–77`, `sections/two_phase_small_opening_checks.tex:14–31`, and
`sections/discussion.tex:17–29`. The current text appropriately labels the
three-scale observation as a fixed-mesh short pressure prefix, says no phase
transport equation is solved, and leaves KGD propagation, complete source
figures, matrix-flow verification and physical-viscosity opening resolution
outstanding. Retain these limits. I inspected the supplied comparison metadata
and plotted observable; I did not independently rerun the historical pressure
prefix simulations or their field-based audits in this theory-only review.

The archived pre-specialization EG source was supplied. Its comparison with
the candidate shows that the detector removes `J dot c_g` and retains the
prescribed reference source `f_g`. Other EG changes are the one-solid velocity
notation. The shared centered phase flux, paired gas diffusion in pressure and
saturation rows, facet detector, same-state entropy normalization and
accepted-state coefficient freeze are retained. Subtracting the two numerical
rows leaves the water residual exactly. Prescribed injection is also retained
in the later point-source formulas. No independent upwind transport is
introduced by this specialization.

The constitutive checks and analytic work identities support the stated
one-solid derivation. They do not certify a one-solid application interface,
spatial transport convergence, hydraulic propagation or the physical opening
range. Apart from N1's observable label, I found no required numerical or
source-specialization change within this scoped candidate.

MINOR REVISION
