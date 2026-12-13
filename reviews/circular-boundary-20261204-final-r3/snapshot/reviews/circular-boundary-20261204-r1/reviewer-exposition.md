# Simulated independent review: exposition, notation and claims

Scope: C6/C7 circular exterior, prescribed pressure/remote stress, parent
phase-volume aggregation, normal-flow constraint and their supplied evidence.
This review does not assess whole-project completion or accept any
Wilson–Landis propagation comparison.

## Snapshot integrity

The SHA-256 of the raw `manifest.json` is
`c8af4ad2ff9d07f92bb0c39ee236f31c72ab168a847119970408df2824366c9e`,
equal to `snapshot-id.txt` and the assigned identifier. Independently
re-hashed all 1,066 listed files: zero missing files or mismatches. Also
verified all 17 historical source aliases against their stated SHA-256.
Scientific reading was restricted to the immutable snapshot. No scientific
source, snapshot or other review was changed or read outside that scope.

## Assessment

The manuscript now states the parent phase stress and Biot aggregation
explicitly in `sections/reference_equations.tex:494–542`. Intrinsic quantities,
actual fractions and calibration reference-mixture normalization are locally
defined. The cancellation of calibrated weights is explained without calling
an unweighted sum a general mixture rule. The geometric modal norm in current
Eq. (128) is distinct from these material properties.

The exterior approximation is appropriately restricted to an intact linear
reference tangent, while the interior retains the finite constitutive law.
Loaded amplitudes are explicitly displacement relative to the affine field
(`sections/reference_equations.tex:557–568`); the loaded functional, actual
reference normal and prescribed-load work terms are consistently distinguished
from perturbation energy and heating (`:570–624`). C7 states the DG0 face-mean
constraint, separate phases, pressure lift, natural tangential traction and
the need for pointwise normal-flow convergence (`:627–696`).

Inspected the included rendered manuscript pages 32–34 and the R3 two-panel
finite-pressure plot. Equations and captions are readable, the parent weights
are visible, and individual bracketed expressions stay on one rendered line.
The plot clearly labels pressure patches as prescribed-pressure mechanical
checks rather than mass-transport or fracture-propagation reproductions.

Independently checked the nine-case finite receipt and all three combined
coupled receipts. The latter contain 2, 2 and 4 accepted advances. Their
maximum combined balance defects are respectively 6.905e-14, 6.923e-14 and
9.487e-14. Both prescribed-load omission witnesses exceed the 2e-8 absolute
gate in each case. Documentation distinguishes the incomplete historical
phase-only subtotal from the complete material/exterior ledger and preserves
signed numerical work and finite-step defects. The reported 4.93%/4.40%
total-mode time sensitivity is explicitly unresolved. These limited results
are not presented as growing-crack or Wilson–Landis figure agreement.

## Required change

**BE-R1 — Make the frozen replay layout and dependencies executable as
documented.** Locations: `REVIEW_SCOPE.md:31–40`,
`validation/reference_model/replay_frozen.py:17–24`,
`validation/reference_model/wilson_landis/LOADED_EXTERIOR.md:23–34`, and
`.agent-runtime/reference-model/wilson-landis/circular-prescribed-exterior-n2-r1/flow.i:7`.

The included generic replay helper requires
`snapshot/moose_app/four_phase_fracture-opt` and its library, but this payload
stores executables only in the two nested `.agent-runtime` cohort paths.
Moreover, resource data are present at `snapshot/share/moose/data`, whereas
the nested executable searches its own `../share/moose/data`. A read-only
startup check of the frozen loaded executable with its frozen library
explicitly preloaded and `--help` exited 1 with:

```
Failed to determine data file path for 'moose'.
installed: snapshot/.agent-runtime/loaded-exterior-cohort-r1/moose_app/../share/moose/data
```

The error also reported `/tmp/moose/framework/src/base/../../data` as its
unavailable in-tree fallback. This reproduces the earlier archived missing-data
failure. No snapshot was modified to work around it.

Even after that path is fixed, the frozen flow input names the original live
working-tree mesh by absolute path; the helper does not replace this path
with the manifest-listed mesh. Its claim to replay the frozen scientific
input therefore remains dependent on mutable live data. Finally, the runbook
says framework/conda versions are recorded in two app build logs, but the only
manifest-listed build log is `build/main.log`, the LaTeX log.

Provide a concrete cohort-aware replay/staging command or helper in a new
snapshot. It must use matching executable/library/resource locations, load
the manifest-bound mesh rather than the live absolute mesh, write outputs
outside the immutable payload, verify the actual loaded library, and include
or explicitly identify the promised build/dependency records. Demonstrate
one loaded coupled replay and its relevant independent audit. Preserve this
snapshot and its receipts unchanged. This is a supplement/reproducibility
defect; the available evidence does not establish a defect in the boundary
equations.

## Optional note

**BE-N1 — Use case-specific advance counts.**
`validation/reference_model/wilson_landis/verify_prescribed_exterior_balance.py:79`
hardcodes “Two accepted advances” for every receipt. The half-step case has
four records/advances. Report the computed count or use “short accepted
trajectory.” The quantitative evidence and runbook already identify the
half-step case correctly.

MINOR REVISION
