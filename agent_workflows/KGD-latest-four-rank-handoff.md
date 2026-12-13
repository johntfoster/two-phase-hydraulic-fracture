# Continue the latest accepted fine KGD state on four ranks

The ordinary canonical four-rank overlap is qualified in
`validation/evidence/reference-model/KGD-four-rank-overlap-r2-owner-execution.json`.
All six original physical checks and exact native readback pass. The solve
takes 1100.45 seconds, compared with 1947.15 seconds on two ranks at the same
accepted interval. Damage, displacement and total pressure agree near
roundoff. The maximum relative nodal flux differences are about 9.86e-9
and 4.28e-9. This is an implementation and performance control, not KGD mesh
or temporal convergence.

The original two-rank window reached its declared wall cap. Its 30 saved
states through normalized volume 0.2727430834960937 are now qualified by
`KGD-fine-third-window-prefix-r1-owner-execution.json`, including all six
physical checks and exact native readback. The unfinished increment is
excluded. Do not resume an older endpoint and discard accepted work.

The latest conversion is qualified in
`KGD-latest-four-rank-conversion-r1-owner-execution.json`. Its case is
`KGD-fine-latest-saved-state-n4-r1`. The generalized independent-field assessor
and selected-state extractor are now versions r2, each with a case argument.
Four initial non-DOF interpolated damage values differ by one ULP, at most
5.30e-23; all independent initial unknowns and all final field arrays are
exact. The strict output comparison remains failed and preserved. All six
physical checks and canonical native readback pass without changing tolerances
or the native rank-count guard.

The current ordinary forward owner is
`.agent-runtime/queue-KGD-latest-four-rank-forward-r1.py`, with driver
`validation/reference_model/wilson_landis/continue_converted_kgd_native_r1.py`.
It uses the canonical app, ordinary SimplePredictor and CPUs 0, 1, 5 and 7.
Its case is `KGD-fine-four-rank-forward-to0p51002-r1`, with a declared 14,400 s
wall cap. Verify its actual owner, child and rank birth identities before
recovery. Completion requires its own six physical checks and exact native
readback. A separate coarse continuation on CPUs 2 and 3 extends the exact
accepted schedule through 0.272743 for the next matched mesh comparison;
its owner is `queue-KGD-matched-mesh-through0p272743-r1.py`.

The converted native checkpoint has one replayed step and two saved output
states, even though the qualified source history contains 30 states. Recover
it with the canonical app and ordinary `SimplePredictor`. Remove the
temporary saved-target predictor parameters. Preserve the original physical
rows, nonlinear tolerances, pressure penalty, adaptive step cap and published
Wilson--Landis viscosity correction.

Exodus recovery restores its output counter and appends to an existing file.
Seed the renamed output from the actual two-state conversion output before
the first ordinary continuation. The positive I/O-only control is
`KGD-four-rank-recovery-append-control-r2-assessment.json`; it deliberately
disables the solve and is not a physical prediction. The first ordinary
four-rank attempt converged but failed at output because this seed was
missing; preserve that failed run. The corrected overlap follows the same
seeding practice as the existing native continuation driver.

Keep native output history distinct from a later assembled plotting history.
Do not seed a two-state native output counter with the full 30-state history:
that would misalign its timestep records. Preserve the actual native output
file and its counter mapping. Its initial-field audit must refer to the
selected loaded initial state, not the unloaded mechanical preparation.

For profile comparisons, explicitly retain the unloaded displacement
reference. The existing graded profile extractor subtracts its input file's
first state; that would subtract a loaded opening in a converted history.
The interface is now
`extract_graded_circular_kgd_profiles_r2.py --reference-case CASE
--reference-state 0`. `KGD-unloaded-profile-reference-controls-r1.json`
verifies every existing full-history result and the converted endpoint
profiles exactly. The negative loaded-reference control would bias comparison
uy by up to 0.00465173. Join pressure observations from
the qualified full prefix and new accepted continuation only at matching
shared states, with no field interpolation or duplicate timestamps. Such
plotting assembly does not replace physical audits of the new intervals.

The next production window remains normalized volume 0.51002, followed by
the later KGD targets. Its results still require the original physical
checks, native decoding and profile/reference verification. The physical
water and capillary gas--water opening gates remain separate; this benchmark
uses zero fully damaged grain compliance and the named legacy flow option.


The later-window owner is now
`.agent-runtime/queue-KGD-fine-later-four-rank-windows-r2.py`. It waits for the
current fine owner to pass all physical checks and exact native readback,
extracts profiles using the unloaded reference, then requests windows1.51002,
2.51002 and3.51002. Each window has a14,400s cap and its own six checks and
native decoding. It stops for inspection after any failed prerequisite or
advance; partial accepted work must be preserved and qualified before recovery.
The earlier idle r1 controller was replaced before any new application run,
with its record preserved. The existing fine and coarse solves were untouched.

The same-rank continuation driver is
`continue_partial_kgd_native_r2.py SOURCE --native-readback NAME
--unloaded-reference KGD-fine-third-window-accepted-prefix-r1 --name NAME
--comparison-end VALUE --cpus 0 1 5 7`. Without `--execute`, it prepares and
checks the input and archives the explicit native files. It preserves all
actual partial output records rather than assuming a zero-time start or
inferring a native counter from an assembled plotting history. Later end
sync tolerance uses the existing qualified max(old tolerance,16ULP of target)
rule; nonlinear and physical tolerances are unchanged. The input and coverage
controls are `KGD-partial-history-and-native-window-controls-r1.json`.

`compare_completed_kgd_observables_r2.py` requires the explicit unloaded
reference from the profile extraction and checks both endpoints of source
coverage. Reaching the published final volume does not make a loaded-start
partial history a complete pressure history. Keep its native output separate;
assemble pressure plots only from individually qualified contributors with
shared accepted states, without interpolating solution fields.

The separate bounded backtracking control is
`.agent-runtime/queue-KGD-late-line-order-control-r1.py`. Its source is the
qualified two-rank full prefix and it waits for the coarse owner to release
CPUs2/3. The declared plan is `KGD-late-line-order-control-r1-plan.json`.
It does not replace the baseline solver or revise the failed strict field
comparison. Physical checks and a matched accepted-history comparison remain
required before any interpretation of its endpoint or iteration count.


The first ordinary four-rank increment is now independently qualified through
volume0.29274308349609374. Its source converged in28 Newton updates and kept
running. `KGD-first-four-rank-accepted-state-snapshot-r1.json` binds the
immutable three-frame history and actual native counter0002.
`KGD-first-four-rank-prefix-qualification-r1-owner-execution.json` records the
zero-advance closure, all six original physical checks and a fresh exact
native readback. Do not interrupt or restart the original producer to reuse
this accepted interval. Its audit case is
`KGD-fine-four-rank-first-accepted-prefix-r1`.

`KGD-fine-qualified-pressure-history-through0p292743-r1.json` contains31
curated accepted pressure points from zero, assembled from the qualified
30-state full prefix and the three-state loaded prefix. The two shared
pressures match exactly. This JSON is an analysis artifact; the actual native
history still has three frames and counter0002. The reusable pressure-only
assembler is `join_qualified_kgd_pressure_histories_r1.py --reports NAMES
--name NAME`. It requires the same material/mesh/loading definitions and
exact shared accepted pressures, removes duplicates and performs no field
interpolation. Its append/overlap control is
`KGD-qualified-pressure-history-new-records-join-control-r1.json`.

The coarse history through0.272743 and all four matched mesh stages now pass
in `KGD-matched-mesh-through0p272743-r1-owner-execution.json` and
`KGD-four-stage-comparison-summary-r1-owner-execution.json`. Table19 on page72
of the76-page manuscript records the four stages; its binding is
`KGD-four-stage-matched-mesh-r1-manuscript.json`. All16 figure artifacts and
equation numbers are unchanged.

The late backtracking owner is now
`.agent-runtime/queue-KGD-late-line-order-control-r2.py`. The r1 attempt
stopped before launching MOOSE because an inherited generator required the
literal clock tolerance1e-10. The corrected driver retains the source's
already-qualified9.313225746154785e-10 tolerance and its16-ULP rule. The r2
application is running on CPUs2/3. Its plan is
`KGD-late-line-order-control-r2-plan.json`; the original strict field mismatch
remains failed and production is unchanged.
