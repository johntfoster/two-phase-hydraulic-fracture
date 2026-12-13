# Viscosity-regime fifty-length profile qualification

The existing watcher preserved the first crossing of reference damage
half-length50 in the original low-storage viscosity producer. The lower
accepted state has half-length49.89570499 at normalized volume2.10385965;
the upper has half-length50.12159744 at volume2.11883776. The immutable
bracket is
`validation/evidence/reference-model/KGD-viscosity-target50-bracket-snapshot-r1.json`.
It contains129 saved states and initially preserved the lower native counter0127.

The upper native counter0128 was then preserved separately while its actual
producer and MPI rank were confirmed live. The archived full history ends at
that upper state and agrees exactly with the current producer's prefix.
The accepted step's convergence witness and actual loaded library are bound
in `KGD-viscosity-target50-upper-native-snapshot-r1.json` in the evidence
directory. No producer was stopped or modified.

A real same-rank zero-advance closure of the saved native checkpoint succeeds
and retains every archived variable and mask exactly. Its successful exit is
separate from the still unfinished producer. This closure alone does not
independently decode the native fields into a fresh final-only output.
That separate readback remains a mandatory stage of qualification.

The owner `.agent-runtime/queue-KGD-viscosity-target50-prefix-qualification-r1.py`
now runs all six physical checks on all129 accepted states, then fresh exact
native readback, profile extraction, viscosity-regime observables and a labeled
profile render. It uses CPU11 and leaves the original producer's CPU6 unchanged.
The new input-level reduction check confirms single water, default zero gas
saturation and saturation jump/gradient, EG pressure, quadratic displacement,
explicit zero fully damaged grain compliance and the named published flow
correction. This is the matched benchmark, not physical-viscosity opening
verification.

Extract the nearest actual accepted state for each available target. The50
profile will normally select the lower49.8957 state because it is closer to50;
report that actual half-length. No states are interpolated. The upper state
establishes that the target has been bracketed, and the complete physical
checks cover both states. The75 profile remains unavailable.

Do not change the canonical paper or its figures until all six checks and
fresh native readback pass. Inspect the new labeled render, then replace the
viscosity-profile figure and its quantitative text with the qualified25/50
results. Keep reference-height displacement traces distinct from physical
crack surfaces and opening. Retain the old figure, source evidence and immutable
paper snapshot. This new milestone supplies no spatial/time convergence rate
or full Wilson--Landis agreement by itself.
