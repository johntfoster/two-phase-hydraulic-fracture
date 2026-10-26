# Four-phase compressible fracture — delivery summary

## Completed work

Both energetic formulations are derived from the exact preserved multicomponent
parent theory: constituent-specific degradation/fracture contributions to one
shared damage field, and a common solid fracture law depending on evolving solid
composition. All four single-component phases remain intrinsically compressible.
The manuscript includes Hamilton–d’Alembert, Coleman–Noll, complete density,
composition and current-gradient derivative chains, strong/weak forms, boundary
power, irreversibility, limiting cases, and equation-to-code traceability.
The capillary moving-domain and fluid-density-work corrections are explicit.

The implementation is a full-dynamic, positive-phase, one-dimensional plane-strain
MOOSE application. Its two fluid velocities, conversion momentum and kinetic
affinity offsets are retained. The three-dimensional constitutive identities
are checked at nonunit-J, nondiagonal states.

## Verification and review

- 204 constitutive/local-power checks reproduced exactly; maximum scaled
  derivative error 5.566405739121372e-10.
- Independent homogeneous reaction/damage reference: maximum energy-ledger
  defect 9.787309851461146e-15 and mass defect 4.440892098500626e-16.
- 18 compiled runs: homogeneous refinement, forced spatial tests, Jacobians,
  material probes and no-healing tests. Final independent reviewer rebuilt the
  application and reproduced all 18 raw CSVs and all eight generated decks
  byte-for-byte against the recorded prebuilt MOOSE framework.
- Homogeneous time convergence approaches first order; displacement/damage
  spatial orders approach two. No second-order fluid-mass claim is made.
- Three exact scientific ACCEPTs on one revised snapshot; three sequential
  Foster prose-edit cycles with equation/symbol/number/citation and scientific
  payload preservation proofs; three fresh exact final ACCEPTs on one
  post-editorial snapshot. These are simulated AI reviews, not journal acceptance.
- Clean 15-page LuaLaTeX build; all 60 equation labels and six citations resolve;
  final reviewer inspected every rendered page.
- All 970 preserved upstream/reference files reverified with zero mismatches.

## Files and integrity

Final snapshot:
`c2a61dd3eb195abb62c93161cf079028088f35066a4b87820cf570df71a7bf19`

The source ZIP contains 127 payloads plus MANIFEST.json and SNAPSHOT_ID. It
includes the manuscript/PDF, exact parent TeX, new MOOSE sources, input decks,
Python references/checkers, raw numerical records, dependency instructions and
licenses. Re-extraction and all hashes were checked. Follow SUPPLEMENT.md for
standalone reproduction; MOOSE itself is an external pinned dependency.

- four-phase-compressible-fracture-source-20261026.zip: SHA-256 `5be5745a5161d5c40b78fdadbe73d2dd0df221b32ac82bdaeeaa15e6f83e739c` (864192 bytes).
- four-phase-compressible-fracture-20261026.pdf: SHA-256 `d54ee13061e7e5317a12f47bb65467bb188b870b720b83fa0ca77dce3ba9f491` (250329 bytes).

The separate review-records ZIP contains the substantive review reports,
acceptance records, dispositions and editorial invariant proofs. It is not a
scientific computation input. Optional improvements were not treated as
required corrections or used to alter the accepted snapshot.

## Boundaries and provenance notes

This is not calibrated mineral behavior, a multidimensional crack-propagation
solver, phase appearance/disappearance treatment, general reservoir action, or
a nonuniform unforced discrete-energy theorem. Manufactured forcing verifies
operators; it is not physical validation. All parameter values are illustrative.

The historical prior-report digest in capillary-moving-domain-correction.md is
unshipped historical metadata, not a resolvable current-evidence binding. The
current note's own bytes are hash-verified. Complete legacy preservation belongs
to the full local repository; the smaller computational supplement does not
include or need to build the legacy application. The supplied main standalone
instructions distinguish reproduction from coordinator-only evidence capture.
Time-zero average-postprocessor rows are documented placeholders, not physical
zero-mass states; initial data and reported endpoint statistics are explicit.

Original code is Apache-2.0; original manuscript is CC-BY-4.0. Parent and
third-party rights are preserved. Delivery is private; nothing was published.
