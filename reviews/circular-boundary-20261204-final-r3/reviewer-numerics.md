# Fresh final simulated numerical review — C6/C7

Snapshot: `1297c49ef07e3d1e05add4b305f2d8e92829e3517058662cb5dd5656dbd4652a`.
This is a fresh post-editorial review of the circular mechanical exterior,
phase-normal boundary and their frozen targeted evidence. It is not final
acceptance of the whole project, later fixed/prepared-crack calculations or
any Wilson–Landis figure reproduction.

## Integrity and editorial identity

Verified the raw manifest SHA-256 against the declared identifier and
`snapshot-id.txt`. All 1,146 listed payload files are present and match their
hashes. Independently verified the 1,133 unchanged prior payload entries in
`EDITORIAL/scientific-identity.json` and all 24 historical source aliases.
Rehashed the complete payload again after reproduction, with no mismatch.
The three editorial memos and invariant record establish no scientific source
edits; this fresh review satisfies the local rule regardless of that identity.
I read scientific content only from this snapshot and did not consult other
reviewers' reports or later working-tree science.

## Numerical and implementation assessment

**FN-1 — Conservative circular coupling is consistent.**
`moose_app/src/bcs/ADQuarterCircleExterior.C:42–116`,
`moose_app/src/scalarkernels/ADQuarterCircleExteriorModes.C:27–34`, and
`moose_app/src/userobjects/QuarterCircleExteriorData.C:75–129` implement the
same modal stiffness, analytic norms, mixed moment coupling and scalar self
row. The field row and modal row retain reciprocal displacement/amplitude
AD blocks. The polar reference-circle weight appears in modal moments and
modal restoring traction; prescribed remote nominal traction instead uses
the actual reference normal. Affine displacement is evaluated at the actual
reference quadrature point. Time functions belong to each boundary object's
function interface. Their prescribed status introduces no missing solution
Jacobian block. The selected intact linear exterior remains an explicit
boundary approximation around the finite interior law.

**FN-2 — Parent phase weighting and reference normalization agree.**
`sections/reference_equations.tex:500–542` and
`validation/reference_model/wilson_landis/exterior_phase_properties.py`
retain the parent's intrinsic-to-partial phase weights and aggregate Biot
complement. Calibration fractions normalize the input G/K, whereas actual
reference masses determine the physical weights. I repeated the three
composition tangent checks and the changed-reference-mass check against
the frozen independent scalar energy. The maximum scaled discrepancy was
`1.8307370680759048e-8`, below the stated `2e-6` gate. This supports the
reference-state specialization, not arbitrary prestressed homogenization.

**FN-3 — Impermeability and pressure lift retain the required state work.**
`moose_app/src/bcs/ADPhaseNoNormalFlow.C:53–131` implements the reference area
vector `J F^-T N`, the phase fraction for intrinsic velocity tests, and the
pressure-plus-reaction field row. The constraint uses the complete negative
reference relative-volume flux and is assembled once, on component zero.
Separate DG0 lower-dimensional multipliers serve the two phases. AD retains
state dependence of deformation, fraction, pressure and relative flux.
The frozen EG auditor reconstructs separate continuous and cell phase rows,
centered shared physical flux, tensor pressure penalty, accepted-state frozen
viscosity, paired diffusion and the complete entropy detector. Face-mean
impermeability is correctly distinguished from pointwise normal-flow closure.
No mesh-uniform stability or pointwise exactness theorem is inferred.

**FN-4 — Loaded exterior work and evidence scope are sound.**
`validation/reference_model/wilson_landis/verify_prescribed_exterior_balance.py:34–80`
retains affine-background motion and remote total-stress work independently.
I recomputed the positive quadratic backward-Euler modal remainder for all
advances in five frozen prescribed-ramp cases: coarse serial, coarse MPI,
half-step, quarter-step and finer mesh. The maximum absolute discrepancy
from the recorded exterior remainder was `3.31e-17`.
The incomplete historical phase-only energy subtotal is explicitly excluded
from the complete material/exterior ledger. Signed numerical chemical work,
physical heating and measured finite-step material remainders are kept
separate. This is not presented as an unconditional energy-stability theorem
or an exact EOS entropy identity for every EG state. The pressure patches
prescribe pressure and do not solve transport; the short coupled cases fix
damage. Temporal, radius, modal and source-specific adoption limits remain
explicit, including the supplemental approximately 3% last time-step changes.

## Fresh reproduction

Used the frozen `replay_boundary_snapshot.py` to stage the exact frozen app
and library in `.agent-runtime/boundary-final-r3-numerics-replay`. It verified
the full final manifest, overrode the original absolute mesh with the
manifest-bound mesh, provided the executable-relative resources, and verified
actual copied-library initialization. The process-local constructor prevents
application preload from contaminating parsed-material compiler children.
The copied application/library bytes remain identical. Replay exited zero.
The included app build logs identify the required external framework and
conda dependencies; a portable standalone release is not claimed.

Then ran the frozen `verify_boundary_replay.py` from an isolated scratch
working directory, `.agent-runtime/boundary-final-r3-numerics-audit`.
All saved nodal, elemental, mesh/time and CSV numeric fields match the frozen
original exactly: maximum scaled difference `0.0`. Fresh aggregate, phase and
complete combined audits all exit zero. The entropy-detector scaled error is
`1.913e-14`; aggregate power defect is `6.879e-14`; combined energy defect is
`6.905e-14`; relative chemical-projection discrepancy is `2.574e-12`.
The required phase omission controls and both prescribed-source omissions
pass their detection gates. Scratch outputs were written outside the snapshot.

## Required changes

None within this final scoped snapshot.

## Optional notes and retained limits

No optional edit is required. Preserve the current restrictions: selected
intact reference exterior, prescribed spatially uniform exterior data,
face-mean phase closure, state-specific chemical projection evidence, fixed
damage in the coupled verification, and unresolved hydraulic adoption and
accuracy studies. Acceptance here does not extend to new live-tree field
results or the full goal.

ACCEPT
