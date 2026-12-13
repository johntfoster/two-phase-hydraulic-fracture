# Comparisons over an audited saved-history prefix

`compare_kgd_common_prefix_region.py` compares a completed shorter history
with the initial saved states of a completed longer history. Both histories
must pass all six physical audits and retain independently verified prepared
initial states. For a same-spacing refined-core extent comparison, every
saved time of the shorter history must match the longer history's initial
time sequence. All requested comparison stages must lie in that prefix.
The physical equations, material parameters and integration rules retain
the checks in `compare_kgd_common_region.py`, which remains unchanged.

Backward Euler advances from previous states. Later saved states in the
longer trajectory do not enter a comparison of earlier states. The reader
therefore permits different final times while retaining the complete
shorter-history time check. It does not interpolate a solution or qualify
a still-running source history. The negative controls reject a reversed
prefix and a requested stage beyond the shorter history.

The equal-history control reproduces every stage and field metric of the
previous comparison exactly. Evidence is
`validation/evidence/reference-model/KGD-common-prefix-reader-controls-r1.json`.

The first extended comparison is
`validation/evidence/reference-model/KGD-core120-vs40-h0p5-growth-through0p15002-r1.json`.
It compares 17 saved states with the initial time sequence of the 43-state
baseline, using seven noninitial stages through normalized time 0.15002.
The integration region is the common reference core, [0,40] by [0,4].
Both meshes have spacing 0.5 there. Their refined-core extents are 120 and
40; the outer physical radius remains 160 in both cases. Thus this is a
refined-core extent check, not an outer-domain convergence study.

At the endpoint, relative L2 differences are 2.54644e-8 for the displacement
increment, 2.15533e-10 for pressure, 8.14943e-8 for relative volume flux and
1.27536e-8 for damage. The shorter-core damage-contour half-length is
13.09464824. Neither target length 25 nor the later targets are qualified
by this interval. The original temporal flux gate, spatial refinement,
physical opening tests and full Wilson--Landis comparisons remain outstanding.

The live observer `validation/reference_model/wilson_landis/observe_kgd_core_extent.py`
now handles the remaining completed compact-core segments, steps26,31,36,41
and42. It waits for all six physical audits, checks every inherited variable
and mask against the preceding native history, verifies the retained initial
state against its own preparation, and compares every saved stage with the
completed full-core baseline. It starts no physical solve. Each comparison
keeps its own evidence and the observer stops for inspection on a failed
check. The launch receipt is
`.agent-runtime/detached-launches/KGD-core40-extent-comparisons-r1-launch.json`.

These are same-spacing refined-core extent comparisons. The compact core is
a cost-control candidate for target25 only; the full-core trajectories remain
necessary for targets50 and75. Neither the observer finishing nor small extent
differences establish temporal, spatial or physical-opening convergence.
