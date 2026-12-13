# Independent simulated AI review — exposition, notation and claims

Snapshot: `eg-entropy-viscosity-20261203-r2`.
Declared raw manifest SHA-256: `4aa978e3cb3969330482aeb4a0daf4a59208a2a2a6d18d369145ff5ca963300e`.
The independently computed raw digest matches. All 318 manifest entries were independently re-hashed against the frozen snapshot: zero missing files and zero mismatches.

This is an independent simulated review of the intermediate numerical extension described in `snapshot/REVIEW_SCOPE.md`, not final project or hydraulic-propagation acceptance. I read no other reviewer reports or votes and edited no scientific source. Locations below are relative to `snapshot/`.

## Assessment

The revised numerical explanation is substantially clear. The separate gas artificial mass flux appears in both total-fluid and gas rows, leaving the water row by subtraction. The accepted-state timing and same-state entropy normalization are stated explicitly. Dynamic viscosity is defined in `sections/crack_flow.tex`; the numerical examples explicitly specialize the physical permeability to an isotropic scalar times relative permeability. The current/reference density and mass-flux conventions agree with the parent solid-reference definitions: intrinsic density is distinguished from partial density, and the reference mass flux is `J F^{-1} w_f`. The constituent section explicitly selects material data separately while retaining the reference symbols and calibration normalization.

The Brinkman pressure scale is described as an element-scale numerical principal-symbol approximation with frozen coefficients. The text distinguishes it from the full physical momentum operator and physical viscous heating. Its Darcy and open limits, deformation pullback and held-gradient transport response are explained. The point-source paragraph clearly separates the physical point evaluation from the element-mean detector source and states deterministic ownership at interfaces and vertices.

The reported new core-flood numbers agree with `validation/evidence/reference-model/core-flood-eg-ev.json`. In particular, 0.05376/0.03028/0.01701 are full enriched-field L1 errors: `verify_core_flood.py:108–115` computes the distinct cell-average metric and integrates the absolute reconstructed linear-field error separately, splitting the entropy-solution transitions. The saturation overshoot beyond the initial/injected interval is disclosed, and no maximum principle is claimed. The Brinkman manufactured-solution convergence and the short fracture mass/Jacobian statements agree with the supplied receipts. The twenty-step gas–water numbers are distinct from the supplemental t=1 case, whose unknown application exit status and wrapper termination are explicitly disclosed in the review scope and receipt.

`validation/reference_model/EG_VERIFICATION.md`, `validation/README.md` and `moose_app/EQUATION_MAP.md` distinguish the production core-flood/fracture operators from the remaining intermediate baseline and matched-flow migration. The manuscript limits the fracture evidence to short assembled transport/storage checks and leaves propagation and longer-loading convergence open. Those limits are appropriate for this intermediate review. I did not independently rerun the entire numerical suite or re-review the previously accepted finite constitutive baseline; the numerical evidence assessment here checks claim-to-artifact consistency and the relevant formulas/code.

I inspected rendered manuscript pages 16–17 and 26–29 from the frozen PDF. The new numerical displays, the point-source definition, references and verification prose are readable without visible clipping or broken delimiters. The frozen main build log contains no undefined-reference or overfull-box warning.

## Required changes

**EXP-R2-01 — Distinguish the two element lengths and specify the reservoir length.** Locations: `sections/eg_discretization.tex:98–105,129–135,155–165` (rendered Eqs. 108, 110 and 111). The entropy coefficient defines `h_E` as the extent along the transport scale, whereas the Brinkman matrix later defines the same symbol as the minimum reference edge length. The reservoir equation between those definitions uses `h_E` without qualifying which length is intended. Its implementation in `moose_app/src/bcs/ADEGPhaseReservoirMassFlux.C:25–28` explicitly uses `hmin()`. The two lengths differ on a nonsquare element and can even differ on a square for an oblique transport direction. Use distinct locally defined symbols, or equally explicit qualified notation, for the directional entropy length and minimum-edge pressure/resistance length, and make Eq. 110 match its intended implementation. This is a local manuscript clarification; the supplied one-dimensional flood evidence is not invalidated.

**EXP-R2-02 — Define the entropy penalty parameter locally.** Location: `sections/eg_discretization.tex:41–50` (rendered Eq. 103). `gamma_nu` appears in the entropy face flux but is never identified in the manuscript. Add a local definition identifying it as the positive dimensionless entropy interior-penalty parameter, distinct from the pressure penalty. The frozen core-flood driver supplies `penalty: 4` to this object (`validation/reference_model/core_flood.py:175`); state the value used for the reported checks, or point directly to the recorded parameter specification. This completes the local definition of the new numerical quantities without changing the method.

## Optional notes

None beyond the required local notation clarifications above. No demonstrated constitutive or numerical correctness defect was found within this exposition review's scope.

MINOR REVISION
