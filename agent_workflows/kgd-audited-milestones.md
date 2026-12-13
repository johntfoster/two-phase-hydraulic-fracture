# Audited KGD milestones

Complete KGD profiles and published pressure/length comparisons remain the
required outcome. Each finite trajectory should close at a useful milestone,
pass its original physical audits, and then supply a native checkpoint for
the next trajectory. This permits a failed gate to be investigated before
the entire final loading history is computed.

The first pair starts from the fully audited
`KGD-startup-fixed-dt1e-2-one-step-r1` state at normalized time0.01002.
Both calculations end at0.05002. The tested constant steps are0.02 and0.01,
with the same0.02 cap, physical inputs, reference mesh, native source and
nonlinear controls. The inviscid reference places the initial crack-growth
threshold inside this window. Actual growth must be measured from the saved
damage fields; the reference prediction does not establish growth.

`continue_verified_milestone_kgd.py` verifies all six source audits and
preserves its source files. Its optional step selection changes only the
constant timestep and shared cap in addition to the endpoint. The paired
input preflight verifies that the rendered decks differ only in that step.
`compare_milestone_timesteps.py` checks actual saved increments, identical
inherited fields and the same endpoint before computing field differences.
It retains the existing0.5percent field/scalar and0.001absolute damage targets.
These targets apply to the tested window. They do not establish an asymptotic
rate, complete KGD agreement or the physical opening range.

The detached campaign is
`.agent-runtime/detached-launches/KGD-onset-milestone-r1-state.json`.
Each history must pass the original damage, complete damage-history, phase
mass, pore-volume, work and matrix-storage checks before comparison. A
successful numerical execution alone is insufficient. After the first
qualified window, select the next endpoint around measured growth and the
required25,50and75reference-length profiles. Preserve all intermediate
records and quantify missing stages.

The two earlier open-ended trajectories were intentionally retired after
the replacement workers started. Their accepted files, native checkpoints,
inputs and terminal records remain preserved under `.archive/`, with the
handoff proofs in `provenance/KGD-milestone-forward-supersession-20261208-r1.json`
and `provenance/KGD-adaptive-full-milestone-supersession-20261208-r1.json`.
Their retirement is not a numerical failure. The old larger-step trajectory
had saved a normalized time0.02002 before cutover; the new pair uses the
already fully audited0.01002source to retain a common qualified start.

These matched benchmarks retain explicit zero damaged-grain compliance and
the published Wilson–Landis viscosity correction. The physical-compliance,
physical-viscosity opening studies remain separate outstanding work.

The first window is now independently audited. Both histories pass the six
original physical checks. Their final flux fields differ by8.581percent in
the declared reference-volume norm, exceeding the0.5percent working target.
Pressure differs by0.0001574percent, displacement increments by0.002892percent,
and damage by at most0.0004777. These comparisons establish a need for further
time refinement during growth. They do not qualify the0.02step for propagation.
The fine history's reference-line damage0.5crossing moves from5.5563at the
common source to6.7084at the endpoint. The25,50and75profiles are unavailable.

The original coarse producer accepted its target, then attempted a
7.27596e-12extra step because its endpoint remainder exceeded the framework's
1e-12absolute stopping tolerance. Its intentional nonzero exit remains
unchanged. `close_roundoff_endpoint.py` recovers that saved checkpoint with
1e-10absolute stopping tolerance, takes no new step and checks every saved
Exodus variable for exact equality. The independent audits use this closed
history. `compare_closed_milestone_timesteps.py` retains the original
trajectory metadata and explicitly records the closure disposition.

Future controls use `continue_verified_mpi_kgd_r2.py`, which adds that stopping
tolerance without changing physical or nonlinear gates. Two preflights at
steps0.01and0.005differ only in ConstantDT. The guarded campaign
`.agent-runtime/detached-launches/KGD-onset-refined-MPI4-r1-state.json`
waits for the active two/four-rank qualification campaign and resource handoff,
then advances both histories from the same audited four-rank native source.
It audits both histories, compares timesteps and extracts the profile and
published-observable diagnostics even if temporal comparison fails.
The original milestone and observer terminal failures are preserved; their
replacement is not a restart or a relabeling of those controllers.

Evidence is linked by
`provenance/KGD-onset-window-and-parallel-checkpoint-20261208-r1.json`.

`diagnose_matched_interval_flux.py` provides a separate backward-Euler timing
diagnostic. It accumulates accepted fine fluxes over each actual coarse time
interval, without interpolating states or changing the endpoint gate. The
two interval-averaged differences are4.597and3.244percent. The full-window
integrated flux difference is3.639percent. Matching intervals reduces the
discrepancy but does not remove the need for time refinement. Evidence:
`KGD-onset-matched-interval-flux-r1.json`.

The guarded first-profile campaign is
`.agent-runtime/detached-launches/KGD-first-profile-MPI4-r1-state.json`.
After the finer onset campaign completes its physical checks and comparison,
it uses that finest0.005step through endpoints0.15002,0.30002and0.50002.
Each completed milestone requires all six physical audits before another
native continuation. Profiles and published-observable reports are extracted
at every milestone. A failed onset temporal comparison remains recorded and
the resulting profiles remain provisional for time accuracy; this campaign
does not establish complete KGD agreement. The original target lengths25,
50and75and the separate physical-opening gate remain unchanged.

`continue_verified_mpi_kgd_r3.py` retains an existing1e-10absolute endpoint
tolerance across successive windows. The r2 driver is preserved for the
already prepared onset pair. A separate input-only control verifies that r3
accepts an audited source carrying this tolerance without adding it twice.

The published crack-region spacing0.2has a separate initial-state input,
`KGD-source-resolution-h0p2-preparation-r1`. The refinement generator first
reproduces the audited coarse mesh byte-for-byte, then changes only the mesh
path in its zero-pressure preparation deck. Material data, circular exterior,
quadrature, solver and initial analytic damage guess remain the same. No
coarse solution is transferred. The finer grid has26880bulk cells and108809
nodes, with12000uniform core cells. Its sampled reference Jacobians are
positive, and the pinned MOOSE input/initialization check passes. The two
receipts end in`-input.json`and`-MOOSE-input-check-r1.json`.

This input still requires its own nonlinear preparation, equilibrium/domain
audits and hydraulic history. It does not establish spatial convergence or
resolve a physical opening. The current physical-viscosity approximately
eight/finer opening gate remains separate.

The h0.2preparation now runs its own equilibrium on physical core5, with
the original equilibrium and domain auditors queued. The execution driver is
`run_kgd_spatial_preparation.py`; its observed single-rank library, actual
input, memory guard and terminal status are recorded separately from the
geometry preflight. This uses a distinct core from the four-rank timestep
cohort. The controller is
`.agent-runtime/detached-launches/KGD-spatial-preparation-r1-state.json`.

Two older prescribed-opening diagnostics using the earlier Biot input0.01
were intentionally superseded to release that core. Their raw histories,
native checkpoints, inputs, manifests and terminal receipts are preserved.
Their original nonzero exits remain unchanged and do not establish a
physical failure. Do not restart their old audit queues. Preservation and
ownership checks are in
`provenance/prescribed-opening-current-KGD-priority-supersession-20261208-r1.json`.

## Successive time refinement and profile-range continuation

The four-rank step-0.005 onset history now passes all six original physical
audits. Compared with step 0.01 at normalized time 0.05002, its pressure and
displacement-increment relative volume norms differ by 3.8032e-7 and
5.2163e-6. Relative flux differs by 0.0721568, so the original 0.005 target
remains failed. The maximum absolute damage difference is 7.1955e-5.
The receipt is `KGD-onset-mpi4-refined-time-comparison-r1.json`.

`KGD-onset-mpi4-refined-matched-interval-flux-r1.json` compares backward-Euler
flux integrals over identical accepted intervals. The full-window relative
difference is 0.0184726, versus 0.0363858 for the earlier 0.02/0.01 pair.
This diagnostic preserves the failed endpoint-flux gate. It establishes
neither a convergence rate nor complete KGD agreement.

The own h0.2 preparation has completed and passed its equilibrium and domain
audits. Its hydraulic cold control uses its own displacement, damage and
exterior-mode values; `verify_prepared_kgd_transfer.py` checks that transfer.
The control retains the coarse physical parameters and solver tolerances.
Spatial convergence still requires a completed hydraulic history and matched
comparison. Its controller is
`.agent-runtime/detached-launches/KGD-spatial-cold-r1-state.json`.

The fixed-0.005 profile-range continuation was intentionally superseded
after its accepted normalized time 0.07002. Its original terminal receipt,
accepted fields and native checkpoints remain preserved; it is not a passed
trajectory. The preservation record is
`provenance/KGD-profile-range-priority-supersession-20261208-r1.json`.
The replacement starts from the fully audited 0.05002 source, uses bounded
adaptive steps up to 0.02 and retains all physical gates between milestones.
Its driver is `continue_kgd_profile_range.py`, and its controller is
`.agent-runtime/detached-launches/KGD-profile-range-MPI4-r2-state.json`.
The planned endpoint is normalized time 3.51002, with intermediate profile
extraction at target half-lengths 25, 50 and 75. These profiles remain
provisional until time, mesh, finite-scale and boundary checks are complete.
The adaptive campaign does not replace the failed temporal accuracy test.

`derive_kgd_cell_opening.py` separately records the mesh-channel jump estimate
from Wilson--Landis Eq. (4.2). This estimate uses the first symmetric pair of
elements and distinguishes total current channel width from displacement
jump, the Figure 7 upper displacement from the Figure 6 full jump, and a
same-height elastic trace from a sharp-surface analytical opening. It does
not identify independent physical crack sides or satisfy completion item 9.
