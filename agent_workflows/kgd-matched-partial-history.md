# KGD mesh comparison with a loaded fine-history file

The new comparison extends the qualified coarse trajectory from normalized
volume 0.27274308 to 0.47143449 using the exact accepted fine increments. It
tests whether the previously measured spatial sensitivity persists later in
growth. Both meshes use the same finite material, zero fully damaged grain
compliance, boundary conditions and published Wilson--Landis flow correction.
The reference spacings are 0.5 and 0.2. Two meshes establish no convergence rate.

The current fine field has 26880 bulk elements. Direct coordinate and full
QUAD9 core checks confirm a uniform 0.2-spaced reference rectangle extending
to 120 in the along-crack direction and 4 in the normal direction. The earlier
width 40 study is a separate calculation. Its extent does not describe this
production field. This geometry check supplies no physical opening resolution.

The latest fine native file contains 16 loaded states, starting at 0.25274308.
It is not an unloaded full history. The previous matched coarse and fine
histories contain 30 states through 0.27274308. The schedule preflight checks
both overlapping fine states, including Q2 displacement and flux, independent
Q1 damage and pressure, pressure enrichment, scalar modes and the boundary
reaction. These values and times are exact. The coarse schedule retains its
30-state prefix and adds the 14 later fine times. No fields are interpolated,
merged or written into a new fine recovery file.

The coarse extension first requires exact zero-advance native recovery.
It then solves the 14 new intervals on two MPI ranks with the original
residuals and stopping tolerances. The first failed nonlinear attempt stops
the experiment; extra cutback times cannot satisfy the matched schedule.
The declared forward budget is 7200 seconds. CPU 12 and 14 share hardware
threads with other cohorts; the four-rank main KGD affinity is unchanged.
No timing improvement may be inferred from this shared execution.

After the solve, every physical interval must have qualified damage, phase
mass, admissibility, signed work and storage evidence, followed by exact
endpoint native readback. The verified audit path retains an unchanged
qualified prefix only after exact field and mass-power comparisons. Every
new interval and every exterior-work check remains evaluated. Raw failed
work rows remain failed and require the existing constraint-work correction.

The comparison uses the actual fine frame index and a separate unloaded fine
reference for the initial energy and contour length. Using the loaded file's
first frame instead would change the incremental-energy comparison. Controls
at 0.27274308 reproduce all earlier physical results exactly using both full
and loaded partial fine files. The first old-fixture metadata failure is
preserved. Corrected checks require the schedule-proof metadata on every new
coarse replay; the older fixture is allowed only at its known matched endpoint.

The explicit native checkpoint counter follows the raw restarted execution,
not the length of the combined coarse analysis history. A completed matched
comparison still establishes neither a resolved physical crack opening nor
full Wilson--Landis agreement. Physical-viscosity water and capillary gas--water
opening studies remain separate outstanding requirements.

Current owner: `.agent-runtime/queue-KGD-matched-mesh-through0p471434-r1.py`.
Its plan and checks are in
`validation/evidence/reference-model/KGD-coarse-fine-history-through0p471434-r1-plan.json`,
`KGD-matched-partial-schedule-through0p471434-r2.json`,
`KGD-partial-aware-comparator-partial-regression-r1.json` and
`KGD-current-fine-uniform-core-geometry-r1.json` in that evidence directory.
