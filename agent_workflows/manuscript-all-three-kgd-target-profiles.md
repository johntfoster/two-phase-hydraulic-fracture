# Manuscript with all three attained toughness profiles

The canonical working build is `build/main.pdf`,74 pages with15 labeled
figures. Figure14 on page72 now compares the nearest accepted states to all
three toughness-regime half-length targets25,50 and75. Actual half-lengths
are24.8173,49.9079 and75.0202 at normalized injected volumes0.42017625,
1.26210618 and2.37579829. No saved field is interpolated. At the third target,
the plotted displacement-trace differences are6.86%,7.11% and7.20% at
reference heights0.5,1 and2. The published sampling height is unspecified;
these are not physical surface-opening errors.

The qualified coarse history contains176 states through volume2.51002. Its
endpoint inlet pressure is0.07271174 in the stated normalization, compared
with the published stroke midpoint0.06713391 and half-width0.00302574. The
8.31% midpoint discrepancy remains outside the plotted stroke. All175
intervals pass the six physical checks, including signed damage-constraint
work, and the final native checkpoint reproduces all21 solution/scalar
groups exactly. The earlier89-state profile prefix is unchanged.

The text also reports the qualified18-state fine history through0.10502,
with31 Newton updates on its last increment and final reported residual
1.699545e-13. Its original17-state prefix and final native readback are exact.
The fine continuation toward0.15002 is a separate, still-running history.

Only `sections/kgd_onset_window_checks.tex` changes in the manuscript.
Figures1--13 retain pixel-identical pages, Figure15 retains its artifact and
placement, and existing equation numbers remain unchanged. All15 figure
bindings and250 total file bindings pass. Changed pages69 and72 and their
neighbors68--73 were rendered and visually inspected. The six final images
are under `build/KGD-all-three-target-profiles-paper-r1/`.

The authoritative manifest is
`validation/evidence/reference-model/KGD-all-three-target-profiles-r2-manuscript.json`.
The nonpromoted r1 manifest inherited obsolete global availability fields;
its figure data and PDF were correct. The r2 manifest explicitly corrects
those fields and records toughness targets25/50/75 and viscosity target25
separately. The discrepancy and preserved r1 record are documented in
`KGD-three-target-manifest-availability-correction-r1.json`. Do not select
the r1 manifest as authority or rewrite it. The predecessor, unfinalized
wording render and current snapshot remain immutable under `.archive/`.

This working update establishes target attainment and balance/restart checks.
Full pressure-range coverage, viscosity targets50/75, mesh/time convergence,
the later joint limiting path, physical-viscosity opening resolution,
capillary gas--water propagation and final scientific acceptance remain open.
The coupled coarse trajectory continues to3.51002; the viscosity owner already
includes windows through6.01002 to cover its longer published range. Preserve
the independent corrected r2 matched-history replay. Use the r29 observer for
actual current process ownership. No duplicate figure rebuild is required for
this checkpoint, and no publication or site deployment has occurred.
