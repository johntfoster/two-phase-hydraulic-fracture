# Current-material graded water balance checks

`prepared_verification_compliance.py` selects the original nondimensional
verification factory and the qualified P0 phase-pressure jump adapter.
It uses the frozen f79 application, centered EG/EV, quadratic displacement
and explicit `beta_s`. Both mechanical preparation and six loading steps
use the same material. The736-cell mesh, source, load schedule, quadrature
and nonlinear controls match the original graded fixture. Each compliance
has its own fresh equilibrium and initial fluid inventory.

The completed physical and zero cases are
`explicit-{physical,zero}-grain-graded-water-six-step-r1`. Here physical
compliance means1/K_s=1/3 in verification units. The viscosity0.2 is an
arbitrary verification value, not the physical water viscosity of item9.
No propagating-crack opening range follows from this fixture.

The verification factory stores its fluid EOS and capillarity in the input
and options, while the existing admissibility readers expect those values
in the material metadata. `verification_compliance_audit_view.py` derives
the missing fields from the captured input and the active material's zero
offset default. It preserves original receipts and output bytes, links the
same fields under an explicitly labeled audit-only name, and binds the
original execution. The identity control on an already complete physical
material record preserves every parameter, command and field byte.

Both cases pass exact source-free stationarity, exact essential boundary
and seed checks, every-saved-state sampled domain bounds, global/element
mass and aggregate mechanical/fluid work. Independent energy reconstruction
agrees with the compiled averages. `explicit-compliance-graded-water-summary-r1`
binds all results. Raw mechanical audits pass here; the qualified essential
lift also passes without relaxing either work gate. The active paper reports
separate columns for the two compliance choices. Its longer uniform-mesh
example and earlier section measurement remain explicitly zero-compliance.

These checks establish balance accuracy on this graded deforming mesh.
They establish neither a polynomial positivity certificate nor the physical
viscosity, side-identification, flow-localization or propagation gates of item9.
