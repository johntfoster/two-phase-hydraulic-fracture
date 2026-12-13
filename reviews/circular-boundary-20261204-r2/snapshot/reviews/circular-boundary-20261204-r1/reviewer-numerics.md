# Simulated numerical and source-fidelity review

Snapshot: `c8af4ad2ff9d07f92bb0c39ee236f31c72ab168a847119970408df2824366c9e`.
Scope: Appendix C6/C7 circular exterior and phase-normal boundary implementation,
parent phase weighting, and their targeted verification. This is an intermediate
simulated AI review, not final project or Wilson–Landis figure acceptance.

## Integrity

The SHA-256 of `manifest.json` equals the declared identifier. All 1,066 listed
payload files exist and match their hashes. All 17 entries in
`SOURCE_VERSIONS.json` resolve to archived files with the expected historical
hashes. I read only the frozen scientific content. No snapshot files were changed.

## Required changes

**NUM-R1 — Frozen executables cannot locate their framework data.**
Locations: `REVIEW_SCOPE.md:34–40`; the payload layout beneath
`.agent-runtime/loaded-exterior-cohort-r1/moose_app` and
`.agent-runtime/normal-flow-boundary-cohort-r3/moose_app`.

The frozen payload places MOOSE data at `snapshot/share/moose/data`, but its
executables are nested two directories deeper. I invoked the frozen loaded
executable with `--help`, explicitly preloading its frozen library and using the
snapshot as the working directory. It exited 1 before input parsing:

```
Failed to determine data file path for 'moose'. Paths searched:
installed: .../snapshot/.agent-runtime/loaded-exterior-cohort-r1/moose_app/../share/moose/data
in-tree: /tmp/moose/framework/src/base/../../data
```

The library was the supplied frozen copy; this is a packaging/resource-layout
failure, not an inferred equation defect. Freeze a new snapshot with data at the
actual executable-relative installed locations, or provide a verified replay
layout that copies the immutable executable/library/data into the correct
relationship outside the snapshot. Demonstrate startup and one representative
loaded input using the frozen library. Preserve this snapshot unchanged.

**NUM-R2 — Include the referenced build/dependency record.**
Location: `validation/reference_model/wilson_landis/LOADED_EXTERIOR.md:23–28`.

The runbook states that framework/conda versions are recorded in two app build
logs. The manifest contains only `build/main.log` among build logs; neither app
build log is included. External pinned dependencies are an explicit limitation,
but a reviewer still needs their recorded versions/revisions to reproduce this
candidate. Include the referenced logs and a concrete dependency record in the
next frozen supplement, or replace this statement with an accurate included
record. This does not require publishing private dependencies.

## Numerical and source assessment

The C++ exterior field row uses the polar measure only for the homogeneous
modal traction and the actual reference normal for remote nominal stress.
Its reciprocal scalar moment row subtracts the affine field at the actual
quadrature position. The modal self row supplies the negative `LD` block;
combined elimination produces the positive exterior perturbation energy.
The prescribed functions are obtained through each boundary object's function
interface, rather than shared function instances in the general user object.
The implementation matches the displayed C6 functional and power identity.

C7 uses separate DG0 lower-dimensional phase multipliers. The constraint is
assembled once, on component zero. Its flux is the reference pullback of relative
volume flux. The velocity row includes the intrinsic pressure lift and phase
fraction for intrinsic velocity tests. State-dependent deformation, fraction,
pressure and flux remain AD quantities. The manuscript correctly limits exact
impermeability to face means and reports pointwise normal-trace refinement.

I independently repeated the four scalar-energy phase-weight tangent checks
using the frozen source. Their maximum scaled discrepancy was
`1.8307370680759048e-8`, consistent with the receipt, including the case whose
actual reference masses differ from calibration masses. The parent intrinsic
stress weighting and Biot complement aggregation are retained explicitly.

I recalculated perturbation energies and the backward-Euler positive quadratic
from frozen modal CSV data for all three prescribed ramps. Energy values match
the receipts exactly at this precision. The maximum absolute discrepancy between
the independently calculated quadratic and the reported exterior backward-Euler
defect is `2.10e-17`. The saved process-library maps all identify the recorded
`b2bddf3b...` library. Serial/MPI coarse runs contain three saved states; the
half-step run contains five. The recorded combined work defects are at most
`9.49e-14`. All four phase omission controls exceed their unchanged detection
thresholds in every loaded ramp, including the half-step case.

The combined auditor correctly replaces the phase-only incomplete energy
subtotal with the energetic solid and exterior contributions. Its material
backward-Euler defect is a measured endpoint-conjugacy remainder, not an
independent proof of unconditional energy stability. The current wording
appropriately limits the claim to these finite-step ledgers. Physical heating,
signed numerical chemical work, exterior source work and finite-step defects
remain distinct. The independent chemical projection check is explicitly
state-specific.

Nine prescribed-pressure finite equilibrium cases establish the stated intact
pressure limit, mesh improvement and work consistency; they do not solve fluid
mass transport. The three coupled fixed-damage ramps address the additional
phase ledgers and exterior source power. The reported 4.93%/4.40% total-mode time
sensitivity prevents a temporal-accuracy claim. The manuscript and runbook retain
radius/mode/source-selection and growing-crack figure comparisons as open gates.
I found no demonstrated numerical equation or residual-sign defect in this scope.

## Optional note

**NUM-O1 — Use state-specific step counts in result metadata.**
Location: `validation/reference_model/wilson_landis/verify_prescribed_exterior_balance.py:79`.
The fixed limitation string says “Two accepted advances” even for the half-step
case with four advances. Generate the count from the saved records. This does
not affect any numerical result or current temporal qualification.

MINOR REVISION
