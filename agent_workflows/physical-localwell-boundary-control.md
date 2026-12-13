# Physical local-well boundary control

The qualified clamped pure-water history through 1 s stores 77.3248% of
injected reference volume in water compression and 22.6752% in mineral
compression. Domain-volume change is negligible. The fixed-state uniform
storage tangent predicts the final mean pressure within 0.0332%. These
measurements motivate a boundary comparison; they do not prove why the crack
barely grows. Evidence is
`validation/evidence/reference-model/localwell-n48-water-t1-closed-storage-partition-r1.json`.

The new comparison permits exterior solid motion with zero aggregate natural
traction. Three scalar displacement pins remove rigid motion. The initial
step is a fresh equilibrium on the original 2304-cell mesh with the same
physical mineral compliance, material, seed, quadrature and solver tolerances.
The original clamped solution is only an initial guess. The independent
equilibrium reader must include every exterior displacement degree of freedom
except the three pins. Its force, damage and energy thresholds remain those
of the original reader. Pore admissibility requires a separate domain audit.

The eventual transient boundary must impose intrinsic fluid velocity equal
to the discrete solid displacement rate. This preserves zero relative flow
on a moving material boundary with matching quadratic interpolation. Keeping
absolute fluid velocity zero would impose different physical data. The
isolated `ADFluidFollowsSolidBC` passes all seven controls on one and two MPI
ranks. Its qualification is
`validation/evidence/reference-model/solid-following-fluid-boundary-controls-qualified-r1.json`.
The original two-rank composite reader rejection is preserved: the application
printed identical global Jacobian reports on both ranks. The supplemental
reader checks all requested action/row keys and rejects missing, conflicting
or excessive reports without another solve.

The new preparation plan is
`validation/evidence/reference-model/localwell-n48-traction-free-preparation-r1-plan.json`.
Its application cap is 600 s. A successful application exit alone does not
qualify equilibrium. Only after equilibrium and domain checks pass may a
same-load moving-boundary flow comparison proceed. Compare expansion, mineral
and fluid storage, pressure and damage growth before making a causal claim.
The existing matched Wilson–Landis trajectories retain their original boundary
data, zero damaged-grain compliance and published flow correction.

The unloaded intermediate mesh measurements are separate evidence. Their
candidate apertures change by about 1–3% with refinement, but actual deformed
normal chords give only about 4.5 effective elements across the fine candidate
opening. Reference spacing would suggest roughly 9–14. Neither these static
measurements nor the boundary controls establish physical walls, propagating
flow, slit conductance or completion item 9. The diagnostic plot is
`build/reference-model/localwell-qualified-preparations-normal-geometry-r3.pdf`;
it is not a new manuscript figure.

The same-source injection is now prepared as
`localwell-n48-moving-boundary-water-t1-r1`. Its input contract preserves every
variable, material, source, volume and facet residual, quadrature, solver and
output section from the clamped T1 history. It changes only exterior mesh
node sets, essential boundary data and the prepared displacement/damage input.
The input syntax check passes. Execution has a1800-second cap on one observed
worker; this resource bound supplies no convergence verdict.

`moving-boundary-admissible-tests-controls-r2.json` verifies the solid/phase
test spaces and rejects fixed absolute fluid velocity, displacement used as
velocity, and a violation confined to one mobile phase. The original fixture
comparison against0.01 is preserved; its specified affine history actually
gives0.006, which the corrected fixture checks directly. This correction
changes no physical acceptance threshold.

The queued audit controller is
`.agent-runtime/audit-moving-localwell-water-t1-r1.py`. It waits on the exact
observed application launcher, with no restart on observation failure. A
completed application must pass transfer/stationarity, domain, constituent
and cell mass, nodal damage, actual moving-boundary mechanical work, fluid
work and endpoint-constraint reconstruction. The old clamped work diagnostic
remains a raw diagnostic. The new mechanical reader extends only the three
prescribed displacement components to construct its essential lift; free
exterior solid velocity stays in the admissible test. The fluid ledger checks
zero relative flow rather than zero absolute fluid velocity. The original
work, mass and domain gates remain mandatory. Storage partition follows only
after all eight checks pass. Until then, the pressure and growth comparison
is unqualified.

## Qualified first injection interval

`localwell-n48-moving-boundary-water-through0p1-r1` is an immutable snapshot
through0.1s. Its execution status is null, its original planned endpoint is1s,
and it is not restart-qualified. Capture verifies the live worker birth and
mapped library before and after copying a coherent NetCDF/CSV pair. The
applicable transfer, domain, complete mass, damage, mechanical work, fluid
work and endpoint-reconstruction checks pass. The original clamped-boundary
work diagnostic and exact no-load relative-force rejection remain preserved.
The no-load repeat uses its independently verified static force criterion;
the loaded interval passes the original relative damage criterion.

Snapshot readers locate the copied bound input without inventing an execution
command. An unused domain-wrapper prototype was archived after inspection
showed that the existing accepted-domain wrapper already suffices. The first
stationary-ledger snapshot adapter stopped at missing command metadata; the
corrected adapter uses the validated copied input. No physical formula or
acceptance threshold changes to resolve either metadata issue.

At the common0.1s state, both histories have added5.0e-10m2 of reference water
volume per unit width. Source-weighted water pressure is134.215kPa for the
clamped case and16.343kPa for the moving boundary, a factor8.2123. The latter
stores99.9940% of net added volume in domain expansion. The reference-volume
mean pressure is a different observable:118.119kPa versus6.646Pa. These means
must not be described as inlet pressures.

The half-damage reference tip advances only1.80nm and2.03nm from the respective
initial equilibria, compared with125um reference cells. Current tip mapping
allows the uniform vertical translation of the free body. The generalized
tip reader exactly reproduces all21 states of the original clamped history.
This pressure/storage comparison demonstrates a substantial confinement
effect but establishes neither resolved propagation nor the cause of the
remaining matched Wilson–Landis discrepancy.

The labeled diagnostic is
`build/reference-model/localwell-clamped-vs-moving-through0p1-r2.pdf`.
Its numerical record is
`validation/evidence/reference-model/localwell-clamped-vs-moving-through0p1-r2.json`.
The first render is preserved; the second only adds legend headroom, with
exactly identical numerical records. The diagnostic is not a manuscript
placement. The full1s injection and item9 remain outstanding.

## Terminal T1 budget and preserved accepted prefix

The application reached its declared1800-second cap with exit124 and seven
saved states through0.3s. Its original receipt and failed full-run audit owner
remain preserved. This is a bounded partial execution, not an unrestricted
nonconvergence result. The accepted0.1s snapshot retains its qualification.

`capped_accepted_history_snapshot.py` requires a terminal timeout receipt,
verified rank libraries and an unchanged coherent finite NetCDF/CSV pair.
Its snapshot exit status stays null, its source exit status is124, its
original planned endpoint remains1s and it is not restart-qualified.
`localwell-n48-moving-boundary-water-through0p3-r1` preserves those seven
accepted states. `audit_moving_localwell_snapshot.py` is applying the same
initialization, domain, mass, damage, moving-boundary work and endpoint
reconstruction checks to that closed data. Do not infer qualification from
the capture or start another application solely because observation expired.

The current diagnostic is
`build/reference-model/localwell-clamped-vs-moving-through0p1-r3.pdf`.
Only the footer changes from the second render: the full1s test is
incomplete. Every numerical comparison row is identical. The terminal
outcome is
`validation/evidence/reference-model/localwell-n48-moving-boundary-water-t1-r1-capped-outcome-r1.json`.

The seven-state terminal prefix later passes all applicable physical and
initialization checks; see
`localwell-n48-moving-boundary-water-through0p3-r1-audits-r1.json` and
`localwell-n48-moving-boundary-water-through0p3-r1-audit-pipeline-r1.json`.
The independent translated-tip measurement also completes. This evidence
does not turn the timeout into a completed1s calculation or qualify a
restart. A future continuation needs its actual native checkpoint and an
explicit initial-field comparison. Numerical and physical acceptance gates
remain unchanged.

## Qualified native replay and continuation, 10 December

The native overlap `localwell-n48-moving-native-overlap0p25-0p30-r1`
restarts the original checkpoint at 0.25 s and completes the next increment
with exit zero. Every represented field and pressure gauge agrees with the
qualified closed prefix at both saved stages; the largest absolute difference
is 7.35e-16 at the unchanged 5e-11 comparison threshold. Independent domain,
constituent and cell mass, damage, mechanical work, fluid work and endpoint
constraint checks pass. The fresh replay checkpoint at 0.3 s is qualified
for continuation. This qualification does not apply to an untested original
checkpoint or to the snapshot as a restart file.

Evidence is `localwell-n48-moving-native-overlap0p25-0p30-r1-native-qualified-r1.json`
in the reference-model evidence directory. The original parent exit124 and
incomplete full history remain recorded.

`localwell-n48-moving-water-native-to1-r1` continues from the qualified replay
checkpoint toward 1 s, with a declared 5400 s cap. Only time limits and native
input/output paths change. Material, source, boundary conditions, EG operators,
physical viscosity and compliance, and solver tolerances stay fixed. Its
captured initial fields and pressure gauge match the replay endpoint exactly;
see `localwell-n48-moving-water-native-to1-r1-initial-field-gate-r1.json`.
The owner checks the actual worker and library, and applies the complete
independent audit suite after successful completion. A live solve or a
converged increment does not qualify its later work balances. Resolved
propagation, approximately eight current elements against finer resolution,
and subsequent capillary gas–water propagation remain outstanding.


The accepted moving-water prefix now has six measured current-normal sections
at0.1s and0.3s, at reference distances125,250 and500um behind its own
half-damage tip. Candidate openings span4.07–6.75um, maximum actual current
normal chords127.14–128.31um and effective counts0.0320–0.0526. The
half-damage band spans159.89–172.80um separately. About91.30–94.45% of the
absolute relative-flux integral over the sampling window lies outside the
candidate. Signed relative and absolute volume fluxes are retained separately.
The8/16-order profile sampling differences are at most2.93e-11 in relativeL2;
this checks sampling of the saved field, not mesh convergence. Conditional
slit fluxes are recorded with unsatisfied assumptions, without calling their
difference a physical conductance error. No physical surfaces, resolved
propagation, verified opening range or eight-versus-finer result is established.
Evidence: `localwell-n48-moving-boundary-water-through0p3-r1-current-normal-sections-r1.json`.
All underlying velocity/flux profiles, full normal chords, strain, shear-heating
and flow localizations remain in its bound opening and flow receipts. No new
manuscript figure or canonical build change accompanies this diagnostic.


## Qualified continuation through 1 s

The continuation completes with exit zero, and its fourteen noninitial
intervals pass all independent physical ledgers. The qualified chain in
`localwell-moving-water-through1s-qualified-chain-r1.json` covers twenty-one
saved stages from 0 to 1 s, retaining both transfer gates and the original
timeout status. The final checkpoint is qualified for further work. Total
half-damage reference tip advance is only 38.49 nm on 125 um along-crack
cells. Resolved propagation and current-opening refinement are not established.
The source-pressure-minus-mean comparison is separately recorded in
`localwell-clamped-vs-moving-source-excess-r1.json`; it is not a crack-driving
pressure or a proof of arrest.


The maintained application now contains the exact qualified header and source
for `ADFluidFollowsSolidBC`, with equation and AD/FE traceability in
`moose_app/EQUATION_MAP.md` and `validation/theory_traceability.yml`. The CB
executable, application libraries and symlinks were preserved before the port.
No mapped library was rebuilt or changed. The isolated cohort's other
pressure-gradient operator changes remain separate. This source port does
not constitute a fresh maintained build or completion of the opening gate.


The frozen maintained-source build now succeeds, with every source file
unchanged and all protected executables/libraries retaining their hashes.
The new library passes all 14 fresh serial and two-rank boundary controls,
including 12 transient solves and two intentionally terminated Jacobian
probes. Their finite-difference action and cross-row tests retain the original
thresholds. Evidence is `maintained-boundary-source-build-r1-build-r1.json`
and `maintained-boundary-controls-r1.json`. The original CB binary paths stay
unchanged. This qualification adds no coupled fracture result and integrates
none of the other isolated pressure-gradient changes.
