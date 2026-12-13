# Compiled damage rows and the coarse growth history

The isolated `FractureResidualExportProblem` reproduces the four exact
unit-square Q1 reaction residuals0.0625 with zero measured error. It then
exports the damage row at prescribed saved fields, with automatic scaling
disabled and no Newton update. Separate Q2, Q1 and cell readers preserve the
incoming approximation orders. The backward-Euler viscous term uses the
actual preceding accepted field and time interval. This is a residual
diagnostic, not a native restart or a physical solution.

The source uses seventh-order quadrature and numeric block0 in its Exodus
file. The first saved-field import failed because it requested the original
input's block name. That failed receipt is preserved. Revision3 uses the
actual block identifier and matches the executed quadrature.

At saved indices45 and168, the largest field-import errors are1.164e-18 and
3.733e-18. The largest differences between compiled and independently
assembled nonprescribed damage rows are3.711e-20 and4.925e-20. At the two
flagged nodes the compiled residuals are-2.144992712013739e-13 and
2.818593120394955e-12. These confirm the independent force calculation;
changing the constitutive damage force is not indicated by these results.

The old coarse input declares the scalar pressure gauge before the spatial
damage field. It therefore retains the ordering implicated by the pinned
automatic-scaling indexing mechanism documented in
`agent_workflows/scalar-variable-order.md`. Its projected nonlinear norm
must not be treated as an independent check of the tighter unscaled nodal
force criterion. The default PETSc bound-distance tolerance also differs
from the stricter diagnostic classification. The complete cause and effect
of each local force tolerance still require their own numerical controls.

The superseded scalar-first producer was stopped after preserving302 accepted
states through normalized time32.03203125. All required bulk fields remain
finite and unmasked, and CSV/Exodus saved times agree within1e-12. The stopped
run retains its nonzero terminal exit and original input/checkpoint bindings.
The immutable201-state diagnostic snapshot and its raw failed work audits
are unchanged.

The replacement `physical-water-scalar-last-n24-growth-r1` restores only the
fully audited scalar-last checkpoint of
`solid-fluid-a11-water-n24-pivot0p0001-workspace125-mpi2-r1`, at normalized
time0.1. Its initial nodal and element fields match that checkpoint exactly.
It retains physical grain compliance, physical viscosities, centered EG,
quadratic displacement and the qualified solver controls. It adopts no
scalar-first growth fields. Subsequent phase/work and opening-resolution
acceptance remain outstanding.

The prepared event timestep inputs in
`physical-water-upper-bound-event-time-refinement-inputs-r1.json` select the
older closed time20 checkpoint and were not executed. Their intended source
is native checkpoint data; their status does not establish an actual field
transfer. They retain the old numerical ordering and are diagnostic templates
only. Prepare production timestep controls from a consistent scalar-last
native state. Do not reorder variables inside an existing scalar-first
checkpoint.
