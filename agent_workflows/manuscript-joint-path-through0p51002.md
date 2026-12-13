# Manuscript update: matched joint path and qualified endpoints

The canonical working PDF now has74 pages and15 labeled figures. Figure13
on page67 adds the43-state joint opening-path comparison. Table16 includes
the matched0.31002 and0.51002 endpoints. The text states the remaining
7.72%/7.71% published-pressure discrepancies and distinguishes the joint
material path from an isolated finite-strain test or convergence rate.

The same update reports the audited fine endpoint0.10002, its17 saved states
and exact native replay. It also reports the coarse endpoint2.03460984 and
144 accepted intervals, with pressure8.27% above the published stroke
midpoint. The complete89-state prefix used by the existing target25/50
profile figure is unchanged. No later unqualified fields enter this build.

Only `sections/joint_undrained_benchmark_limit.tex` and
`sections/kgd_onset_window_checks.tex` change. Existing equation numbers are
preserved. The fourteen existing figure placements retain their artifact
bytes, and the first twelve figure pages are pixel-identical. The new figure
has fresh input checks for its single-water reduction: EG pressure, quadratic
displacement, omitted gas saturation defaulting exactly to zero, and zero
saturation gradient, jump and entropy diffusion. The existing reduced,
prescribed and active two-phase families retain their verified classifications.
The constrained unit-density core remains a distinct variant. The core file
and all its data are unchanged.

Build with the configured LuaLaTeX latexmk recipe. All changed pages and their
neighbors,65–74, have been rendered and visually inspected. Every current
figure binding and placement passes; all15 figures precede the references.
The controlling manifest is
`validation/evidence/reference-model/KGD-joint-path-through0p51002-r1-manuscript.json`.
The predecessor and new manuscript/evidence snapshots are immutable under
`.archive/`. The old manifest remains a historical record. The local companion
staging is the original October project and references no current manuscript
or figure; no deployment or current-site consistency is claimed.

This is an updated verification record, not final scientific acceptance.
The full KGD curves, target75 profile, later mesh/time and joint-limit
comparisons, physical-viscosity opening gate, capillary gas–water propagation
and final review requirements remain open. The active MOOSE jobs continue
independently with their existing physical equations and tolerances.
