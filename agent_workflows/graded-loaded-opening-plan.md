# Graded meshes for measured loaded openings

Use `plan_graded_loaded_opening_mesh.py` after the saved source history passes
all six domain, mass, nodal-force and work gates. The input opening comes from
the independently qualified displacement-patch reader. The planner preserves
the parent edges and source-support faces. It adds a narrow central strip,
then grades the normal spacing toward the outer parent edges. An optional
tangential subdivision is shared by the eight-element and finer plans.

`graded-opening-map-controls-r1.json` checks the exact Q2 restriction and
current chords against affine and quadratic maps, including an insufficient
mesh. The planner evaluates the full normal chords on the restricted loaded
map. It chooses a strip spacing giving at least eight effective current
elements at every supplied station and bisects the normal grid for the finer
comparison. These are predictions on a frozen parent state. Each new mesh
needs its own equilibrium, fluid inventory, loading history and measurements.
Physical wall identification and the opening/velocity/flux accuracy gates in
`validation/reference_model/wilson_landis/OPENING_RESOLUTION.md` remain required.

The first application is `physical-water-current-growth14-graded-opening-plan-r1`.
It uses the fully audited current-library water snapshot through144.5ms, whose
reference tip is stationary. The predicted meshes have15744 and31488 QUAD9
elements, with96 tangential cells. Their minimum predicted current-opening
counts are8.56 and17.12. The source candidate openings span169--664nm; their
coarse current element chords are about250micrometers. Neither the candidates
nor the predicted counts establish a verified physical opening range.

The separate stiff-skeleton low-permeability input is
`cases/physical-stiff-water-low-permeability-r1.json` under the reference-model
validation directory. It changes only permeability from the default physical
case, from1e-14 to1e-18 square meters. The solid moduli, mineral compliance,
physical viscosities, fracture data and unit scales stay fixed. Its own
24-by24 equilibrium and sampled domain pass. The preparation deck is identical
to the original stiff-water deck; its parallel execution is recorded separately.
The short loading uses one rank and must pass all balance gates before pressure
or crack-growth interpretation. The original high-permeability study remains
separate. Do not reuse the loaded high-permeability state as a low-permeability
inventory. Resize the graded plans from the new case's measured growth stages
before its eight/finer comparison.
