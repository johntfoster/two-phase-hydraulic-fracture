# Side fits at a fixed current cut

The original opening reader evaluates the two fitted wall traces at the
reference centerline station. Their mean current image defines its section
origin. Changing the fitting window changes that mean tangential image.
Consequently, equal reference anchors and own-tip metadata alone do not prove
that candidate fluxes were integrated at the same current station.

The strict first pairing queue rejected this mismatch before producing any
growing-case flux comparison. Preserve its failed receipt,
`physical-water-candidate-window-flux-pipeline-r1.json`.

Use `pair_aligned_fit_with_fixed_flow_window.py` for diagnostic comparisons.
It fixes the current origin to the original full-window measurement, finds
one common reference shift for both fitted sides, and rebases their existing
polynomials at that point. It requires a unique increasing tangential map,
a normal opening jump and a matching normal midpoint, with residuals below
2e-12 in verification length units. It rejects targets outside the fitting
patch. No field is refitted and no opening is clipped.

Recompute the candidate's current element chords at this fixed cut. Retain
the original full-window geometry and damage widths. Exclude strain profiles
evaluated using the old shifted origin. Record the reference shift, original
misregistration and alignment residuals. Compare full-window flux records
exactly with the original full-window reader before interpreting candidate
fluxes. Both lab-frame and solid-relative fluxes remain instantaneous section
measurements; they do not establish a moving-section mass ledger.

The earlier fitting-window sensitivity receipts and plots remain evidence
for fits at common reference anchors. Their candidate current geometries
and distances require this alignment before use in matched-current-section
comparisons. Their physical-wall and opening-resolution acceptance flags
remain false. The original full-window profiles, tip tracker and simulation
mass and work audits retain their separate scope.

The analytical controls in `verify_side_fit_current_cut.py` cover rotated
linear and quadratic maps, a varying opening, closed sides, preservation of
the maps and gradients, and unreachable targets. They verify this geometric
operation; they do not identify physical walls in an unresolved diffuse crack.

The completed pipeline receipt is
`validation/evidence/reference-model/physical-water-aligned-candidate-window-flux-pipeline-r2.json`.
It binds eight stage/window pairs and40 candidate sections. Summarize it with
`summarize_aligned_candidate_profiles.py`; the saved summary is
`physical-water-growth-aligned-current-cut-summary-r1.json` and its CSV has
the same stem under `build/reference-model/`. The labeled figure is generated
by `plot_aligned_candidate_profiles_r2.py`. The first plotting version is
retained with its receipt; the second shortens axis labels to avoid overlap.

The summary reports candidate openings of0.513–4.408 micrometers against
intersected current chords of250.36–251.77 micrometers. Its largest candidate
opening-to-chord ratio is0.01751. It therefore supplies an unresolved coarse
baseline. The physical opening range and near-tip resolution limit remain
unset. Some signed candidate-to-window flux ratios are negative: the two
intervals have opposing net flows at those instants. Do not interpret the
ratio as a bounded mass partition or use it as a cubic-law acceptance test.
