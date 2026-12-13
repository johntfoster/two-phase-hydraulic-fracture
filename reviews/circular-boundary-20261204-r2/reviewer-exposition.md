# Simulated independent exposition, notation and claims review — R2

Snapshot: `336a354846b4e0cb2d5ab7c3c59571e3769113abd308bd7b83428923bc2c3fdc`.
This review covers C6/C7 circular exterior and phase-normal boundaries,
parent volume weighting, and the supplied targeted evidence and replay
supplement. It is not acceptance of the full project or any Wilson–Landis
propagation figure.

## Integrity and independence

Computed SHA-256 of the raw manifest and confirmed equality with the
assigned identifier and `snapshot-id.txt`. Rehashed all1,134 listed files:
zero missing files or mismatches. All24 historical source aliases resolve
to files with the expected hashes. Scientific reading was confined to this
immutable snapshot. No manuscript, snapshot or other reviewer report was
read outside that scope or modified. The included prior disposition was
reviewed as response context; no previous acceptance was carried forward.

## Findings

**EX2-1 — Parent phase weighting and normalization are explicit.**
`sections/reference_equations.tex:494–542` states the parent intrinsic-to-
partial stress sum and aggregate Biot complement. Intrinsic quantities and
phase fractions are defined locally. The calibrated reference-mixture G/K
normalization explains the cancellation of fractions in that restricted
representation while retaining the physical phase weights. The text says
to use actual fractions for changed masses and appropriate tangents for
other reference states. The geometric modal norm in Eq.(128) is distinct
from these material properties. No additional independent mixture rule is
introduced in this section.

**EX2-2 — Exterior and phase-boundary claims remain limited to the equations
and evidence supplied.** `sections/reference_equations.tex:390–695`
identifies the intact constant-tangent exterior as a boundary approximation;
the finite constituent law stays active in the interior. Modal displacement
relative to the prescribed affine field, actual reference quadrature points,
actual-normal remote traction and polar modal integration weights are
distinguished. Perturbation energy and prescribed-load power are separate
from heating. The loaded field work has the affine-motion and remote-stress
terms with consistent signs. C7 states face-mean impermeability, pressure
lift, separate gas/water multipliers and natural tangential motion. It does
not infer pointwise closure or coupled stability from boundary algebra.

`validation/reference_model/wilson_landis/LOADED_EXTERIOR.md:36–92,126–138`
correctly distinguishes nine prescribed-pressure finite mechanical patches
from coupled phase-mass transport, and distinguishes finite-to-linear limits
from source-figure reproduction. Primary and supplementary time controls
remain sensitivity measurements. The second halving changes total
nonuniform moments2.97%/2.61%; the20-to80-cell change at shared dt is
0.178%/0.856%. These numbers do not support a completed temporal, radius,
mode or growing-crack convergence claim, and none is made.

**EX2-3 — The R1 replay/dependency defect is resolved in this candidate.**
`validation/reference_model/wilson_landis/replay_boundary_snapshot.py:21–84`
verifies manifest entries, stages exact executable/library bytes outside
the snapshot, provides the executable-relative resource directory, and
explicitly selects the manifest-bound mesh instead of the original live
absolute path. Its loader log tests initialization of the copied frozen
library. The process-local constructor clears preload variables before
compiler children start; its source, compiler command/version and hashes
are recorded. The failed earlier JIT replay is preserved separately.

I independently invoked the R2 frozen loaded executable with its frozen
library explicitly preloaded and `--help`: exit0, no missing-resource error.
I verified the included corrected coupled replay receipt/log digest and
confirmed the replay executable and material library hashes exactly equal
the frozen app/library. Its command selects the R1 manifest-bound mesh,
consistent with that replay's declared R1 snapshot. The present R2 helper
accepts a new snapshot argument rather than hardcoding that historical path.
Both app build logs are now manifest-listed and contain conda package,
framework revision, compiler environment and compilation records. The
runbook gives concrete nested-cohort commands and retains the external
framework/conda dependency limitation.

I independently compared the original and replayed Exodus data: all26
selected nodal/elemental/time/coordinate/connectivity arrays match exactly.
Every CSV column also matches exactly. The independently audited replay
combined work defect is6.905e-14. Its affine-motion and remote-stress
omission defects exceed the unchanged2e-8 gate. The supplemental quarter-
step and finer-mesh audit receipts pass, with eight and four advances and
combined work defects6.195e-14 and7.555e-14. The new receipt producer computes
advance counts; old receipts and historical producers remain preserved.

## Required changes

None within this scoped R2 candidate.

## Optional notes

None affecting this verdict. Retain the existing distinction between strong
ledger agreement and unresolved time/mode/radius/source-geometry accuracy.
Future whole-project acceptance must assess the complete requested figures
and evolving-damage studies independently of this boundary review.

ACCEPT
