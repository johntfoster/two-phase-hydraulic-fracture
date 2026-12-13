# Independent simulated implementation and traceability review

Scope: the constituent extension, pressure-based reconstruction, implementation contract, and local elastic derivative helper in this scientific snapshot. This is a simulated AI review; it is not acceptance of a completed MOOSE material or spatial verification suite.

## Snapshot integrity

The SHA-256 of `manifest.json` is `f567e850f1859d05469bc56dfce2add48350de4836b15d71991e02e3e16c93d6`, matching the supplied identifier. All 26 payload hashes match. The snapshot was read without modification. No other reviewer reports were consulted.

## Reproduced checks

Compiled the frozen `validation/reference_model/check_local_hessian.cpp` with `g++ -std=c++17 -O2`, using only the frozen `moose_app/include/utils` header and an executable under `.agent-runtime/review-multiphase-implementation/`. It passes with maximum local gradient defect `1.52585e-11` and local Hessian defect `3.57517e-10`.

Independently checked the penalty algebra symbolically: differentiating its logarithmic-volume penalty before substituting mineral equilibrium gives the displayed equilibrium penalty Piola coefficient and damage coefficient, with identically zero differences. Enumerating the equation labels cited by the implementation table finds one unresolved authority label, reported below.

## Assessment

The constituent energy divides each calibration reference energy by its own fixed `phi_s0*rho_bar_s0`, then weights the specific energy by the evolving reference phase mass. This preserves the distinction between calibration parameters and current amount of material. Varying the constituent volume at fixed reference mass cancels that mass from intrinsic pressure equilibrium. The displayed mineral residual, pressure-dependent penalty stress and damage force follow from the same energy. The spatial crack-gradient stress, current solid-volume fracture weight and referential microstress coefficient have consistent configurations.

The phase reconstruction and capillary relations correctly retain distinct gas and water masses. Separate backward Euler differences of reconstructed phase masses are specified, rather than a pressure-rate approximation that would discard damage, saturation or deformation storage. The map specifies CG1 plus elementwise DG0 pressure/saturation and continuous quadratic displacement and makes the conservative face discretization an explicit later verification obligation.

The single-solid construction retains the finite reference energy and primitive reference notation and has the stated Wilson–Landis small-opening constitutive limit. The manuscript does not claim that finite constitutive convergence proves exact propagation-curve agreement, and it discloses the distinct active intrinsic Newtonian flow closure and the constrained full-damage intrinsic-volume limit.

The helper evaluates the normalized finite spectral partition in principal logarithmic stretches. Its stable `expm1` form is algebraically the neo-Hookean isochoric term. The second-order local arithmetic correctly propagates energy gradients, mixed derivatives and Hessians on the smooth branches covered by the reproduced test. The squared signed-part convention at exactly zero assigns a symmetric semismooth Hessian, and the positive and negative selections sum to the exact unsplit Hessian. The near-rotation branch uses the leading quadratic constitutive limit only at a negligible strain threshold; it is a numerical limiting evaluation, not evidence for a separate selectable solid model.

The material and global spectral lift are planned, not present in this reviewed payload. The map and YAML explicitly say replacement is in progress, and old receipts are not used to claim verification of the new implementation.

## Required correction

**I1 — Unresolved controlling equation in the implementation map.** `moose_app/EQUATION_MAP.md:14` cites `eq:ct-flow-stress` for `ADFractureFluidBalance`. No such label exists in the snapshot. The actual partial viscous stress is labeled `eq:ct-flow-viscous-stress` in `sections/crack_flow.tex:102`. Replace the unresolved label with that existing authority and rerun the label audit. The physics equation itself is consistent; this is a narrow traceability correction required before treating the map as the implementation authority.

## Optional notes and future implementation obligations

**I-O1 — Distinguish helper and material derivative responsibilities.** The helper's actual input is principal logarithmic stretches, damage, G, K and degradation shape. It does not consume K_s or phi_s0 and does not itself implement the global spectral lift. The map's combined description can be made more precise by assigning the lift and mineral data to the material row, while retaining the current explicit in-progress status.

**I-O2 — Scope of the current derivative evidence.** The standalone test verifies local principal-coordinate derivatives, not the full F-to-stress tangent, eigenprojector divided differences, or repeated-stretch and spectral-switch behavior of a global material. The planned material checks must exercise those, implicit mineral-root derivatives, full phase-mass histories and zero-mass fixed-phase reductions before any implementation-complete claim. Endpoint damage derivatives should be checked one-sided where appropriate. This is already broadly captured in the planned checks and is not a defect in the limited present claim.

MINOR REVISION
