# Simulated independent numerical and source-fidelity review

Snapshot: `336a354846b4e0cb2d5ab7c3c59571e3769113abd308bd7b83428923bc2c3fdc`.
Scope: C6/C7 circular exterior and relative-normal phase boundary,
parent phase weighting, implementation, verification and frozen replay.
This is intermediate simulated AI review. It does not accept the complete
project or any Wilson–Landis propagation figure.

## Integrity and independent reproduction

I verified the raw manifest SHA-256 against the assigned identifier and
`snapshot-id.txt`. All 1,134 listed payload files are present and match their
hashes. All 24 historical source aliases match their recorded hashes.
Scientific reads were restricted to the immutable R2 payload. I did not
read other R2 reports or modify scientific sources.

I executed the frozen `replay_boundary_snapshot.py` against the frozen R2
two-step coupled prescribed-exterior input, with outputs in
`.agent-runtime/boundary-r2-numerics-independent-replay`. It completed with
exit0 and verified initialization of the copied frozen material library.
Its application and material-library hashes are respectively
`7ac436fb61aabde7950da0afb253c1204dbb400ac2e36f334ba610dfeaabf373`
and `b2bddf3b31902d868ddffbee0fd128187505707cca8469e7e2f35d7a88c26a38`.

I then ran the frozen `verify_boundary_replay.py` from a separate scratch
audit directory. All compared saved nodal, elemental, geometry, connectivity
and CSV arrays agree exactly with the frozen original. The independent
aggregate, phase, entropy-detector and combined work audits complete. The
maximum combined energy balance defect is `6.904990901973607e-14`, and the
maximum relative physical chemical-projection defect is
`2.5734019626607552e-12`. The four phase omission controls pass at their
original thresholds. These new receipts are under
`.agent-runtime/boundary-r2-numerics-independent-audit/validation/evidence/reference-model/`.

## Findings

**NUM2-D1 — The previous replay defects are resolved.**
Locations: `validation/reference_model/wilson_landis/replay_boundary_snapshot.py`,
`verify_boundary_replay.py`, `LOADED_EXTERIOR.md`, and the two frozen cohort
`share/moose/data` directories.

The helper verifies the full manifest, stages exact executable/library copies
outside the snapshot and supplies the executable-relative resource layout.
It explicitly overrides `Mesh/disk/file` with the manifest-bound mesh; the
original live absolute mesh reference is not used. A small recorded loader
constructor clears preload/debug environment variables after process loading,
allowing parsed-material JIT compiler children to use their normal environment.
This changes no application or material-library bytes. The fresh successful
coupled replay and exact field comparison demonstrate that the complete path
works. Both app build logs are present and record framework, libMesh, PETSc
and conda package information. External framework/conda dependencies remain
an explicit limitation. The earlier resource/JIT failures are preserved.

**NUM2-D2 — Boundary residuals and work are consistent.**
Locations: `moose_app/src/bcs/ADQuarterCircleExterior.C`,
`src/scalarkernels/ADQuarterCircleExteriorModes.C`,
`src/userobjects/QuarterCircleExteriorData.C`, and
`sections/reference_equations.tex`, C6.

The field row uses the homogeneous modal traction with the fixed polar
measure, and subtracts remote total nominal traction with the actual reference
normal. The scalar moment row subtracts the affine trace at the actual
reference quadrature point. Its displacement/amplitude blocks are reciprocal;
the scalar self row is the negative LD block. Condensation gives positive
perturbation energy. Prescribed functions are obtained through each boundary
object's thread-local function interface, rather than shared mutable function
instances in the data object. Prescribed data add no solution derivatives.

I independently recomputed the positive quadratic exterior backward-Euler
remainder from modal CSV data for coarse, half-step, quarter-step, finer-mesh
and recorded replay trajectories. Its maximum absolute difference from the
reported exterior remainder is `3.31e-17`. The recorded energy defects remain
below `9.49e-14`; omission of either affine-motion or remote-stress work exceeds
the unchanged `2e-8` gate. The combined auditor correctly excludes the older
phase-only subtotal that omits energetic solid work. Its measured material
endpoint-conjugacy remainder is not presented as a general stability theorem.

**NUM2-D3 — The phase-normal boundary retains the required state work.**
Locations: `moose_app/src/bcs/ADPhaseNoNormalFlow.C` and
`sections/reference_equations.tex`, C7.

The pressure lift and reaction act through J F^-T N; intrinsic velocity tests
carry the current phase fraction. The separate gas/water constraints use the
reference pullback of relative volume flux and are assembled once per face
through component zero. Deformation, fractions, pressure, relative flux and
reactions remain in the AD dependency path. The claim is correctly limited
to DG0 face means, with natural tangential flow; pointwise impermeability is
not inferred. Complete phase ledgers, accepted-state viscosity, current tensor
pressure penalty, fraction-face and adjoint work have independent checks and
omission witnesses. No direct gas–water drag has been introduced.

**NUM2-D4 — Weighting and accuracy claims remain appropriately scoped.**
Locations: `references/notes/exterior-mixture-weights.md`,
`sections/reference_equations.tex:500–542`, and
`validation/evidence/reference-model/circular-prescribed-exterior-further-refinement-r2.json`.

The parent phase-volume weights multiply intrinsic solid tangents. The
reference-mixture G/K calibration explains cancellation only at the matching
reference masses; the changed-mass check retains actual fractions. The intact
linear exterior is an approximation around the selected reference state,
while the interior uses the finite constitutive law.

I recomputed the supplemental total-mode sensitivity from the saved modal
data. The second time halving gives nonuniform changes of approximately
2.97% and2.61%; mesh refinement at the shared time step gives0.178% and0.856%.
The documentation explicitly leaves temporal accuracy, radius/mode convergence,
source exterior selection and growing-crack comparisons open. Fixed-pressure
patches and fixed-damage ramps are not described as hydraulic propagation
reproductions. The new receipt generator uses actual advance counts; older
receipts retain their archived producer and interpretation.

## Required changes

None for this scoped R2 snapshot.

## Optional notes

None requiring an edit for acceptance. Retain the existing limits on
fixed-damage verification, spatially uniform prescribed exterior data,
face-mean closure and unresolved hydraulic-figure convergence.

ACCEPT
