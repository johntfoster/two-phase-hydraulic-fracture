# Simulated independent numerical-method review

This second round independently reviews the corrected parent EG/entropy-viscosity port and its active intrinsic
Brinkman numerical pressure/transport scale, source accounting and completed
verification. It is an intermediate scientific/implementation review. No
Wilson–Landis propagation or final-project acceptance is requested.

Controlling new numerical equations: sections/eg_discretization.tex; controlling
physical flow: sections/crack_flow.tex. The finite constituent law is unchanged;
its previously accepted intermediate baseline is immutable under
reviews/multiphase-implementation-20261203-r3 (outside this snapshot), ID
ab916bf55ecf55940fbbcd2de4dddefa513782952a01f40542ef8ce140947bc7.
Acceptance does not carry across scientific changes.

The source parent is pinned under references/sources/four-phase-eg-entropy-viscosity-20261203.
Its trapped-gas physics is not imported. This model retains two mobile fluids.
Gas EV appears in total and gas rows, preserving the separate water row.
The intrinsic Brinkman pressure matrix is a derived local numerical principal
symbol; no uniform stability theorem or maximum principle is claimed. Old
baseline face objects are retained in other intermediate fixtures. Production
core_flood.py and fracture_injection.py use the new numerical objects. Matched
legacy-flow transport and complete fixture migration remain pending.

Current evidence binds one unchanged app/library pair. Frozen runtime inputs,
logs, CSV/Exodus data and the actual app/library are included. The app has an
embedded DT_RPATH to the live library. Use the included replay_frozen.py
with --snapshot, --input (a relative manifest path), and --output-base
(a private ignored path outside the snapshot). It verifies every payload hash,
preloads the archived library on the actual executable and checks its dynamic
loader initialization path. LD_LIBRARY_PATH alone is insufficient. This
payload includes share/moose/data for the executable's runtime data lookup. Shared
MOOSE framework and conda dependencies remain external and unchanged; versions
are recorded in the included build log. No publication or portable release is
claimed. Python dependencies are NumPy, SciPy, netCDF4 and Matplotlib.

Check manifest.json (one directory above snapshot): its raw SHA256 is declared
in snapshot-id.txt. Re-hash every listed snapshot file. Review only this frozen
scientific state; report any verified defect regardless of acceptance votes.
Use stable IDs with paths/lines, separate required changes and optional notes,
and end with exactly ACCEPT, MINOR REVISION, MAJOR REVISION or REJECT. Reports
are simulated AI reviews. The supplemental t=1 case completed its application log and output, and passed the independent field/mass audit; its wrapper terminated with status143 before receipt writing, so the recovered metadata records unknown application exit status and explicit completion witnesses. The cleanly terminated twenty-step cases remain the primary fracture evidence. The detached t=8 loading run remains outside this frozen scope.
