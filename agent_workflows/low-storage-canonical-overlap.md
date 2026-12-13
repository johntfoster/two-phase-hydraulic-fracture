# Canonical-library overlap for the low-storage viscosity benchmark

The long viscosity producer uses the F79 library and reference storage
9.9899375e-6. The older unused-gradient control used storage0.014256.
That earlier result cannot establish an ordinary advance on the current
material. Keep the original producer and its native files unchanged.

The new plan is
`validation/evidence/reference-model/KGD-low-storage-canonical-overlap0p51-r1-plan.json`.
Both the source history through volume0.51002 and the original reference history
through1.31002 have completed all six physical checks. Every variable and mask
of the34-state source is exactly preserved in the latter. Its next accepted
state, at volume0.5221170964431743, supplies an already qualified reference
for a one-step overlap. No second original-library solve is needed.

A real canonical-library zero-advance decode of source counter0033 passes
before the ordinary probe starts. The probe keeps one MPI rank and uses the
canonical library with unused fraction-gradient calculation disabled for the
named Wilson--Landis flow closure. Restoring those two optional input lines
and the original reference endpoint makes the entire input byte-identical to
the qualified reference. Material, boundary, row and nonlinear settings are
unchanged. The published apparent-viscosity correction and explicit zero
fully damaged grain compliance remain in the same finite solid law.

The conditional qualification requires:

1. Exactly one accepted advance to the reference's actual physical time,
   without an additional cutback step. Retain the original adaptive state.
2. Exact inherited fields and masks, and a maximum absolute difference below
   the existing5e-11 bound for all new physical fields, scalar modes and
   postprocessors. A numerical overlap alone does not qualify the probe.
3. All six physical checks at their unchanged gates, followed by exact native
   readback of the new canonical endpoint.

The ordinary probe has a3600-second cap and stops on a failed nonlinear
attempt. Its CPU10 shares a physical core with static preparation. Timings
therefore establish no isolated speed improvement. If the overlap and all
checks pass, qualification applies to this checkpoint and interval. Transfer
from a later live checkpoint still requires its own qualified overlap and
preservation of accepted progress. This experiment does not authorize changing
or stopping the live viscosity producer.

The owner is `.agent-runtime/queue-KGD-low-storage-canonical-overlap0p51-r1.py`.
Its state and final receipt distinguish execution, numerical overlap, physical
checks and native decoding. The canonical manuscript and figures remain
unchanged until a qualified result supports an update. The existing target
watcher continues to preserve the50 and75 length crossings from the original
producer; no duplicate watcher is started.
