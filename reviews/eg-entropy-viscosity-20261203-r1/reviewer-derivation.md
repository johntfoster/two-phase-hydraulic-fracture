# Independent derivation and correctness review

This is a simulated independent AI review of the intermediate scope in
`snapshot/REVIEW_SCOPE.md`. All scientific paths below refer to that immutable
snapshot. I did not read other reviewer reports or acceptance counts. This
verdict does not cover propagation, complete fixture migration, matched legacy
flow transport, or final-project acceptance.

## Integrity

The raw SHA-256 of the round's `manifest.json` is
`b97bdaa2a3fd5133dee485992da7680e71d51b51a192dc485d07b3757c4603b6`,
equal to the declared identifier. I independently re-hashed all 309 listed
snapshot files: no missing files or mismatches. The manifest is one directory
above `snapshot`, as specified by the scope document.

## Required changes

None identified in the reviewed scope.

## Derivation and implementation findings

**D-C01 — Conservative flux signs and phase pairing are consistent.**
Locations: `sections/eg_discretization.tex`, Eqs.
`active-eg-phase-flux`, `active-eg-paired-rows`, `active-eg-entropy-form`;
`moose_app/src/dgkernels/ADEGPhaseMassFlux.C:29`;
`moose_app/src/dgkernels/ADEGEntropyDiffusionFace.C:24`;
`validation/reference_model/core_flood.py:145` and
`validation/reference_model/fracture_injection.py:99`.

With the manuscript convention `[p]=p_plus-p_minus`, the outward minus-side
penalty is `c*(p_minus-p_plus)`. This is exactly the code's sign. Summing the
two element indicator equations cancels every shared face flux. Subtracting
the gas row from the total row cancels both gas physical flux and gas artificial
diffusion, leaving the water mass equation, including the measured scalar
constraint contributions. The production drivers assemble the identical gas
diffusion in both continuous rows and both enrichment rows. For the entropy
form, the code's minus sign multiplying `grad(test)*(S_minus-S_plus)` is the
manuscript's positive adjoint term multiplying `[S]`; the form is symmetric.
Continuous saturation traces cancel in the jump, so using the enrichment
jump is correct. Reservoir fluxes and their ledger use the same pressure
penalty and sign.

**D-C02 — Intrinsic Brinkman resistance and finite-deformation mobility are
correct for the stated local numerical construction.** Locations:
`sections/crack_flow.tex`, Eqs. `ct-flow-viscous-stress` and
`ct-flow-brinkman`; `sections/eg_discretization.tex:138–175`;
`moose_app/src/materials/ReferenceEGBrinkmanTransport.C:50–61`.

Independently, at constant coefficients,
`div(2 dev sym grad(v)) = Laplacian(v) + grad(div(v))/3`.
Dividing momentum by the phase fraction gives the velocity resistance
`mu*gS*(|k|^2 I + k tensor k/3)`. Substituting `v-vs=q/phi_f`
then gives the required `mu*gS/phi_f` multiplier in the flux resistance;
the Darcy part is `mu*gD/(kappa*kr)`. Thus no extra phase-fraction square
belongs in this numerical resistance. For the sampled reference directions,
`sum(k_i tensor k_i)=F^(-T) P F^(-1)/h^2`, matching the code's metric.
Pulling back the spatial pressure response and mass flux gives precisely
`J*rho_bar*F^(-1)*D^(-1)*F^(-T)`. This matrix is symmetric positive definite
in the stated positive-phase domain and has the claimed Darcy and zero-drag
limits. The reference-direction sampling is a numerical choice, explicitly
identified as such; it is not presented as the full momentum operator.

**D-C03 — Saturation response follows from differentiation of the same
resistance.** Locations: `sections/eg_discretization.tex:177–198`;
`moose_app/src/materials/ReferenceEGBrinkmanTransport.C:62–67`.

Let `D=d I+C/S`, where `d=mu*gD/(kappa*kr(S))` and `C` is fixed.
Then `D_S=-d*(log kr)_S I-(D-d I)/S`. At fixed driving pressure gradient,
`q_S=-D^(-1) D_S q`, hence
`q_S/phi=[I+d*D^(-1)*(S*(log kr)_S-1)]q/phi_f`.
The reference scale is `F^(-1)` times this expression, exactly as assembled.
The Darcy limit is `F^(-1)q*(log kr)_S/phi`; zero drag gives
`F^(-1)q/phi_f`. The code reconstructs spatial `q` from the negative
reference volume flux before applying this response. This avoids treating an
independent velocity unknown as a saturation-independent constitutive flux.

**D-C04 — Complete accepted-state detector and point source match the
declared method.** Locations: `sections/eg_discretization.tex:57–106,200–215`;
`moose_app/src/auxkernels/ReferenceEGEntropyViscosityAux.C:50–96`;
`moose_app/src/userobjects/ReferenceEGFluxJumpIndicator.C`;
`moose_app/src/postprocessors/ReferenceEGEntropySpread.C`;
`moose_app/src/userobjects/ReferenceEGPointMassSource.C` and
`moose_app/src/dirackernels/ReferenceEGPointMassInjection.C`.

The detector uses the complete backward-Euler reference inventory, a weighted
affine physical-flux divergence, the reference source with negative sign,
and the facet maximum. Its volume normalization includes the declared
porosity floor. Raw enriched saturation is retained outside the entropy
evaluation. Same-state spread and facet objects execute before the auxiliary
at `INITIAL TIMESTEP_END`; the real constant auxiliary is then frozen during
Newton. The minimum is taken pointwise before element averaging. This agrees
with the pinned numerical parent's `main.tex`, Eqs.
`liquid_detector_residual`, `liquid_detector_jump`, `entropy_residual`,
`nu_h`, and paired entropy forms, with explicit replacement of its trapped-gas
ledger by the two-mobile-fluid ledger. The common point owner is selected by
global minimum element ID and reused by the physical rows and detector;
integrating `Q/|E|` gives the prescribed source exactly while retaining the
physical Dirac test evaluation.

**D-C05 — Numerical pressure work is accounted for with the correct sign.**
Locations: `sections/eg_discretization.tex:172–175`;
`validation/reference_model/verify_brinkman_eg_mms.py`, `audit_faces`;
`validation/evidence/reference-model/brinkman-eg-mms.json`.

Testing the paired element mass residuals with phase pressure gives the
penalty contribution `c*(p_minus-p_plus)^2`, which is nonnegative. In the
single incompressible-fluid MMS with unit density and homogeneous velocity
boundary data, momentum work and mass work give
`body_power=drag_power+viscous_heating+numerical_pressure_work`.
This is the identity tested by the audit, rather than an identity that silently
omits pressure stabilization. I reran its frozen Exodus/CSV reconstruction
for all nine open/blend/Darcy meshes. Maximum element mass defects were below
`1.4e-14`; aggregate power defects were below `4.9e-13`. I also reran the
independent NumPy accepted-state sensor reconstruction on all three frozen
core floods: prepared-viscosity discrepancies were below `2.1e-15`.
These were data re-audits using the frozen audit routines, not fresh PDE
executions. The derivations above provide the independent sign and
normalization checks beyond those numerical routines.

## Optional notes and scope limits

**D-N01 — Retain the stated limits when using this acceptance.**
Location: `REVIEW_SCOPE.md`; `sections/eg_discretization.tex:193–198`.
The evidence supports the local principal-part scale, its limits, the specified
mixed PDE checks and Darcy transport refinement. It does not establish a
uniform stability theorem, a maximum principle, or fully coupled fracture
transport convergence. Those qualifications are already present and do not
require revision for this intermediate review.

ACCEPT
