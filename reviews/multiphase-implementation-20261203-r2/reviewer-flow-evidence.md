# Independent simulated AI review: flow and numerical evidence

Snapshot: `multiphase-implementation-20261203-r2/snapshot`.
Declared manifest SHA-256:
`9fc72fe1eb31eec185508293245a63d6bd3d62e88278819c77db589da955bc05`.

I independently hashed the manifest and all 139 listed payload files. The
manifest digest equals the declared identifier; every listed file is present
and its digest matches. I read the snapshot's AGENTS.md and GOAL.md and reviewed
the intermediate implementation in their stated scope. This is simulated AI
review, not journal acceptance. No snapshot file was changed.

## Required findings

None identified in this review scope.

## Technical assessment

**FE-01 — Intrinsic momentum and relative-flux reconstruction are consistent.**
Locations: `moose_app/src/materials/ADFractureFluidBalance.C:170–266`;
`sections/crack_flow.tex`, Eqs. `ct-flow-rate-potential`,
`ct-flow-viscous-stress`, and `ct-flow-reference-weak`.
The velocity form differentiates intrinsic velocity for shear while using
relative velocity for transport and drag. The reference mass flux is
`J F_inverse phi (v_f-v_s) rho_bar`, with the negative sign appropriate to
the volume test-gradient coefficient. In the smooth positive-fraction flux
form, the reconstructed intrinsic gradient includes both the skeleton
gradient and `-q tensor grad(phi)/phi^2`. The additional local viscous term
is the product-rule contribution from differentiating the test divided by
the fraction. Its sign and normalization are correct. The restrictions on
using this form across enriched fraction jumps are stated explicitly.

**FE-02 — The pressure-fraction face correction has the correct orientation
and assembly factor.** Locations:
`moose_app/src/dgkernels/ADFracturePressureFractionFace.C:27–40`;
`sections/reference_equations.tex`, Eqs.
`active-velocity-pressure-volume` and `active-velocity-pressure-face`.
With the normal directed from minus to plus, constant pressure leaves a
volume interface force `p [phi] v_test dot Cof(F) N`; the implemented face
term cancels it. Both contributions have the same sign and half the test
weight, correctly producing the continuous global test rather than a test
jump. The cofactor transpose and reference normal are correct. Its normal
trace is common for conforming displacement even when the full deformation
gradient jumps. An independent randomized calculation with 100 pairs of
deformation gradients sharing tangential columns gave a maximum
constant-pressure cancellation defect of `4.44e-16`. The recorded zero-flow
patch and the omitted-face negative control test the intended failure mode.

**FE-03 — The EG face transport is conservative, and the core-flood audit
measures actual cell balances.** Locations:
`moose_app/src/dgkernels/ADFractureEnrichmentFlux.C:28–36`;
`validation/reference_model/verify_core_flood.py:30–58`;
`validation/reference_model/core_flood.py`.
The shared normal volume flux uses the average reference flux and upwinds
intrinsic density. Equal-and-opposite face residuals conserve each phase.
The core audit reconstructs cell inventories from the computed material
masses, differences consecutive accepted inventories, and adds the actual
face fluxes, including the signed saturation penalty flux. The water
balance follows by subtracting the gas row from the total row, including
the opposite numerical-diffusion contribution. Thus the reported cell
defects are more than an inference from global conservation. This particular
test has unit intrinsic fluid densities and the rigid, incompressible
reduction; its conservation numbers do not establish the same measured
accuracy for arbitrary compressible, moving, discontinuous states.

**FE-04 — The independent references and reported convergence support their
stated scope.** Locations: `validation/reference_model/buckley_leverett.py`,
`fixed_channel.py`, `closed_box.py`, `verify_damage_history.py`, and
`verify_oblique_channel.py`; their evidence receipts; `sections/verification.tex`.
I independently executed the entropy-reference calculation from the frozen
sources: shock saturation `0.6753982139491725`, speed
`1.3902249038927932`, and breakthrough `0.7193080754055566`.
The recorded decreasing saturation and breakthrough errors therefore use
the stated entropy target. The slit references retain the active law's
linear phase-fraction factor, cubic aperture dependence, dilute limit, and
both pure-fluid limits. The variable-fraction fixture includes moving-solid
viscous work rather than comparing body power to heating alone. The oblique
cases are exact polynomial geometry patches with prescribed end velocities,
as disclosed, rather than curved diffuse-crack validation.

I also independently repeated the closed-box fixed-mass reconstruction and
energy differentiation using the frozen independent Python energy. The
maximum reference mass defect was `1.11e-16`; recombining its energy slope
with the recorded compiled power and heating gave `1.34414e-12` maximum
defect, consistent with the manuscript. The box is homogeneous with fixed
damage; the separate damage test checks homogeneous growth, current-volume
viscous resistance, and irreversible unloading against scalar minimization.
Neither is presented as coupled propagating-fracture verification.

**FE-05 — Aggregate work and closure distinctions are maintained.** Locations:
`moose_app/src/kernels/ADFractureMixtureMomentum.C:49–67`;
`ADFractureFluidBalance.C:238–266`; `sections/crack_flow.tex`.
Aggregate momentum adds both partial viscous Piolas and phase inertia/body
terms to the reversible aggregate stress. The intrinsic heating is
`2 g_S phi mu ||dev sym grad(v_f)||^2`, per current mixture volume; the
box multiplies it by J for reference integration. The explicitly selected
Wilson–Landis comparison instead uses the relative-flux gradient plus
`phi grad(v_s)`, comparison transport weights, and separately selected
apparent viscosity. It does not silently replace the solid material.
The frozen published excerpt provides the relevant comparison equations.
Thermal power checks here verify mechanical heating identities, not a
solved temperature equation.

## Optional notes and remaining evidence limits

**FE-O01 — Broaden interface coverage at the final verification stage.**
Locations: `validation/reference_model/verify_pressure_fraction_face.py` and
`closed_box.py`. The compiled discontinuous-fraction negative control uses
identity deformation, while the coupled Jacobian box is homogeneous.
A nontrivial conforming deformation with fraction jumps and varying pressure
would exercise the cofactor and pressure-average derivatives together.
The existing algebra and intermediate evidence are sufficient for the
present claim; this would strengthen future general coupled-flow claims.

**FE-O02 — Distinguish retained receipts from a replay of this snapshot.**
Location: `validation/evidence/reference-model/core-flood.json`.
The receipt records an earlier library digest and three source hashes
(`model.py`, `generate_material_probe.py`, `verify_material.py`) that differ
from the frozen files; the frozen core driver and entropy-reference hashes
match. Preserve this historical receipt and identify any final replay with
its own source and library digests. My checks above re-evaluated the
independent references and inspected the numerical audit; I did not rebuild
or rerun the compiled PDE application, whose raw Exodus outputs and binaries
are not included in this payload.

The pending Wilson–Landis propagation/figure comparisons and final review
gates are explicitly acknowledged in GOAL.md and the verification matrix.
They are outside this intermediate acceptance and remain open.

ACCEPT
