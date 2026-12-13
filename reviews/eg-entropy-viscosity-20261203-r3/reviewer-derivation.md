# Independent simulated AI derivation and correctness review

Snapshot: `eg-entropy-viscosity-20261203-r3`.
Scope: the intermediate numerical-method and implementation scope in the frozen
`REVIEW_SCOPE.md`. This verdict does not establish propagation verification,
Wilson–Landis agreement, or final-project acceptance. No other reviewer report
or vote was consulted. No scientific source or frozen file was edited.

## Integrity and review method

The raw SHA-256 of `manifest.json` is
`09eb5ac7f7f28eec6b92fb350c9580d1d17242e462c10fab4f6047959893349c`,
matching the assigned identifier and `snapshot-id.txt`. All **318** listed
payload files exist and match their individual SHA-256 values.

I reviewed the complete frozen numerical formulation, its controlling physical
flow equations, active physical material, numerical objects, production input
generators, pinned parent numerical objects, equation map, verification drivers
and frozen evidence. I checked the parent mixture Darcy normalization against
`references/parent-theory/sections/pulled_back_solid_skeleton.tex`, including
`eq:standard_darcy_mass_flux_limit`. The established finite constituent law is
the baseline for this intermediate review, rather than a separately renewed
constitutive acceptance claim.

Independent algebra and a new NumPy reconstruction checked the nine archived
tensor cases against the frozen CSV values. I also reran the frozen Python
read-only reconstruction functions for all three core floods, nine mixed
manufactured-solution mass/power ledgers, and eight one/two-rank point-source
cases. These calls read the archived fields without launching replacement
simulations or rewriting evidence. The archived executable was separately
replayed for the deformed transport input through `replay_frozen.py`; it
returned zero and its loader log confirmed initialization of the archived
application library. Private review artifacts are under
`.agent-runtime/reviews/eg-r3-derivation/`.

The read-only finite-deformation field and phase-ledger reconstructions also
passed for both twenty-step fracture cases and the supplemental `t=1`
gas–water case. This verifies the archived data and recorded completion
witnesses without inferring a clean application exit status for the latter.

## Required findings

None. I found no demonstrated correctness defect requiring a change within
the declared intermediate scope.

## Checked conclusions

- **D-01 — Physical signs and reference measures.**
  `sections/crack_flow.tex`, equations `eq:ct-flow-rate-potential`,
  `eq:ct-flow-viscous-stress`, `eq:ct-flow-brinkman` and
  `eq:ct-flow-reference-weak`; `moose_app/src/materials/ADFractureFluidBalance.C`.
  Differentiating the current-volume potential gives the stated partial stress
  and drag. The pressure force has the phase-fraction factor required to
  recover the parent relative volume flux. The intrinsic shear gradient,
  fraction-gradient terms in relative-flux variables, reference flux
  `J F^{-1} q`, and viscous Piola pullback have the stated signs and measures.
  Physical viscous heating and numerical face work remain distinct.

- **D-02 — Brinkman symbol, pressure mobility and limits.**
  `sections/eg_discretization.tex:147–185`;
  `moose_app/src/materials/ReferenceEGBrinkmanTransport.C:46–61`.
  For three-dimensional deviatoric shear,
  `-div(2 mu dev sym grad v)` has symbol
  `mu (|k|^2 I + k tensor k/3)`. Dividing phase momentum by its fraction
  and substituting `q=phi_f(v_f-v_s)` gives the required shear resistance
  `mu g_S H/phi_f`. The implementation constructs exactly the sum over
  pulled-back reference directions and the stated
  `J rho_bar F^{-1} D^{-1} F^{-T}` mobility. The positive-definiteness argument,
  exact isotropic Darcy limit, finite open-region pressure scale, and
  fraction-linear open mobility are valid under the stated positive-storage
  assumptions. The pressure scale uses the minimum-edge `h_{E,p}`; the
  directional entropy extent `h_E` is separately defined and implemented.

- **D-03 — Transport differentiation and covariance.**
  `sections/eg_discretization.tex:187–208`;
  `moose_app/src/materials/ReferenceEGBrinkmanTransport.C:62–67`.
  Writing `D=A I+B`, with `A` the Darcy coefficient and `B` proportional to
  `1/S_g`, fixed-gradient differentiation gives
  `q_{,S}=D^{-1}(A (log k_rel)_{,S} I+B/S_g)q`.
  Using `D^{-1}B=I-A D^{-1}` and dividing by total porosity gives precisely
  the manuscript speed. It reduces to the logarithmic-permeability Darcy
  sensitivity and to reference relative intrinsic velocity at zero drag.
  Under a superposed spatial rotation, `H` and `D` transform covariantly;
  reference mobility and reference speed are invariant. All nine independent
  frozen tensor and held-gradient finite-difference reconstructions passed,
  including deformed, rotated, three-dimensional and dilute cases. The claim
  is appropriately limited to a local principal-part scale.

- **D-04 — Conservative pairing and face signs.**
  `sections/eg_discretization.tex:9–65`;
  `moose_app/src/dgkernels/ADEGPhaseMassFlux.C`,
  `ADEGEntropyDiffusionFace.C`, and
  `moose_app/src/kernels/ADEGEntropyDiffusion.C`.
  With the manuscript's plus-minus jump convention, the code's
  element-minus-neighbor pressure jump has the correct positive penalty
  sign. Each physical face flux is shared with opposite element signs.
  The entropy form contains volume, consistency, penalty and continuous-test
  adjoint terms with the SIP signs. Production decks assemble the same gas
  artificial mass operator on total and gas rows, so subtraction recovers
  the physical water row. Separate measured constraint multipliers are
  included in the element ledgers. Reservoir assembly and measurement use
  the same physical-plus-penalty outward mass flux.

- **D-05 — Complete detector and accepted-state freeze.**
  `sections/eg_discretization.tex:67–114`;
  `moose_app/src/auxkernels/ReferenceEGEntropyViscosityAux.C:48–96`,
  `ReferenceEGFluxJumpIndicator.C`, `ReferenceEGEntropySpread.C`;
  `validation/reference_model/core_flood.py:153–175` and
  `fracture_injection.py:89–105`.
  The detector uses the complete backward-Euler reference inventory,
  weighted affine physical-flux divergence, volume and point sources,
  both physical-flux and raw-saturation facet signals, and the stated
  porosity normalization. The normalization is the same accepted state's
  element-mean entropy range with its lower bound. Pre-auxiliary execution
  prepares spread and face indicators before the auxiliary coefficient;
  `INITIAL TIMESTEP_END` leaves the element coefficient fixed during the
  next Newton solve. Independent core-field reconstruction reproduces
  prepared viscosity, detector, cap and speed, and the frozen coefficient
  from the previous output state closes each new-step phase ledger.

- **D-06 — Pressure work and point injection.**
  `sections/eg_discretization.tex:182–225`;
  `moose_app/src/userobjects/ReferenceEGPointMassSource.C`,
  `moose_app/src/dirackernels/ReferenceEGPointMassInjection.C`;
  `validation/reference_model/verify_brinkman_eg_mms.py:67–98` and
  `verify_point_mass_source.py:36–64`.
  Testing the shared pressure penalty gives its nonnegative squared-jump
  contribution. Recomputed manufactured-solution ledgers include this work
  and pass in Darcy, mixed and open limits on all three meshes. Point-source
  ownership is selected once by minimum global containing-element ID and
  shared by the physical rows and detector. The detector alone receives
  `Q/|E|`; the physical residual retains point evaluation. All eight archived
  one/two-rank interior/face/vertex and omitted-source-control audits pass.

## Optional observations and limits

No optional change is requested for this snapshot. The documented remaining
intrinsic fracture transport refinement, longer loading, matched-flow
configuration, fixture migration and propagation comparisons remain subsequent
work. The decreasing core-flood errors verify the Darcy transport port; they
do not supply those additional results. Recorded saturation excursions outside
the initial/injected interval are reported explicitly, without a maximum
principle claim. The supplemental `t=1` run's recovered completion metadata
does not replace the cleanly terminated twenty-step primary evidence.

ACCEPT
