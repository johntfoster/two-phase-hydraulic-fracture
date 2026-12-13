# Complete growing-history comparison with matched mineral-root solves

The 200-interval scalar-root batch audit and comparison have completed.
`physical-water-growth-complete-scalar-root-reader-comparison-r1.json` passes
the unchanged 1e-10 numerical comparison gate. Maximum normalized power
difference is 2.747351695201098e-12; maximum relative-work-defect difference
is 2.380979422335698e-12. The maximum absolute power difference is
3.009613940712936e-18.

The original scalar work assembly and the batched work assembly use the same
independent Brent mineral-root solver for this comparison. The application,
saved state, reference geometry, work expressions and physical gates are
unchanged. This supplements the single-interval isolation in
`mechanical-reader-root-sensitivity.md`. The original independent bisection
reader and its failed 1e-10 comparison remain preserved.

Both complete histories retain physical failures at intervals 169, 176, 180
and 188, with identical new-upper-damage counts. The scalar-root batch command
therefore exits 1 after writing its complete raw audit receipt. This is the
expected rejection of those physical intervals; the separate reader-comparison
command exits 0. Neither outcome accepts the older growing trajectory.

The comparison supports the batched mechanical assembly across all saved
growth intervals when the mineral-root evaluation is matched. It does not
resolve the older trajectory's two failed local nodal-force checks or its
finite-step upper-bound work convergence. Those remain separate from the
reader's arithmetic. The current scalar-last physical-water trajectory must
pass its own full growth, conservation, nodal, boundary and fluid-energy gates.
Items 9 and 10 remain outstanding.
