# Independent simulated AI review: exposition, notation and claims

Scope: intermediate numerical-method review of the immutable `snapshot/` in this round, as specified in `snapshot/REVIEW_SCOPE.md`. This is neither hydraulic-propagation acceptance nor final-project acceptance. No other reviewer reports or votes were consulted. No scientific files were changed.

## Snapshot integrity and review method

The raw SHA-256 of `manifest.json` is `09eb5ac7f7f28eec6b92fb350c9580d1d17242e462c10fab4f6047959893349c`, matching the declared identifier. I independently re-hashed all **318** listed snapshot files: zero missing files and zero mismatches.

I read the complete numerical subsection, its physical flow authority, verification and conclusion statements, the equation map, numerical verification guide, and the relevant evidence receipts and metric computation. I inspected rendered PDF pages 15–16 and 26–29, including all new numerical displays. These pages have readable displays, local symbol definitions and resolved references; no clipped equation or split bracket was observed. The frozen numerical runs were not independently rerun for this exposition review. Consequently, agreement of reported results with the receipts and audit algorithms is distinguished here from fresh execution verification.

## Required changes

None established in this review scope.

## Findings

- **EX3-01 — Numerical versus physical quantities are distinguished adequately.** `sections/eg_discretization.tex:147–208` derives a frozen principal-part numerical resistance, identifies its reference pressure weight and local transport sensitivity, and expressly separates these from the physical momentum law, its coefficient gradients, physical flux and viscous heating. `sections/crack_flow.tex`, particularly the rate potential and partial stress, supplies the physical viscosity and current-mixture-volume normalization. The numerical section specifies the isotropic permeability specialization locally at lines 23–26. The Darcy and zero-drag limits are stated with their respective positive-fraction assumptions, without a claimed coupled characteristic speed or uniform stability theorem.

- **EX3-02 — Reference measures and length scales are legible and consistent.** `sections/eg_discretization.tex:9–26,62–84,104–108,158–184` fixes the face orientation and jump convention, reference gradients and mass flux, intrinsic density versus mixture inventory, minimum reference pressure edge length `h_{E,p}`, its shared face minimum `h_e`, and the separate flow-direction entropy extent `h_E`. The pullback in the penalty mobility and transport scale is explicit. The distinct entropy penalty `gamma_nu` and the verification choice of both penalties equal to four are defined at lines 62–63.

- **EX3-03 — Both phase ledgers and source accounting are exposed.** `sections/eg_discretization.tex:29–65` places the identical gas artificial flux and its continuous-test adjoint term in both total-fluid and gas rows, so their difference retains the water row. Lines 67–114 specify the complete accepted-state inventory detector, facet detector, same-state entropy spread and coefficient freeze. Lines 210–225 distinguish the unchanged physical point evaluation from the cell-mean detector source and make interface ownership explicit. This is a clear two-mobile-fluid adaptation rather than an unqualified import of trapped-gas physics.

- **EX3-04 — Evidence labels match the actual metrics and scientific reach.** The core-flood `L^1` values in `sections/verification.tex:40–52` match `validation/evidence/reference-model/core-flood-eg-ev.json`. The implementation at `validation/reference_model/verify_core_flood.py:108–117` integrates the absolute error of the raw enriched linear field, split at reference fan/shock transitions; it does not substitute the separately reported cell-average error. The reported breakthrough, phase ledgers and coefficient errors agree with the receipt. Raw saturation excursions beyond the loading interval are disclosed and do not support a maximum-principle claim. Manufactured-solution convergence and the twenty-step fracture checks are labeled as verification, while propagation and figure comparisons remain pending at lines 54–75. The supplementary t=1 receipt preserves unknown application exit status, wrapper status 143 and explicit completion witnesses; the manuscript's primary fracture claims use the clean twenty-step cases.

- **EX3-05 — Production and intermediate baseline scope are not conflated.** `moose_app/EQUATION_MAP.md` explicitly labels `ADFractureEnrichmentFlux` as an intermediate baseline and maps the new centered flux, paired entropy operators and Brinkman sensor to manuscript equations. `validation/reference_model/EG_VERIFICATION.md` and `REVIEW_SCOPE.md` disclose pending fixture migration, matched-flow transport and longer/refined fracture loading. The constitutive limit is not presented as proof of Wilson–Landis figure agreement. The frozen replay instructions also disclose the embedded library path and external dependencies rather than claiming a portable release.

## Optional editorial notes

- **EX3-O1 — Make the full-field norm explicit in the manuscript sentence.** At `sections/verification.tex:42`, “saturation L1 errors” is mathematically appropriate and its full-field meaning is reproducible from the included metric definition and script. Adding “of the complete enriched field” would make that distinction visible without opening the supplement. This is optional because the present values and label are correct.

- **EX3-O2 — Name the physical-flux numerical approximation more precisely.** At `sections/eg_discretization.tex:11`, the displayed shared flux includes a pressure penalty. Calling it the “shared numerical phase-mass flux” would align the introduction directly with the subsequent numerical-work discussion. The surrounding text already distinguishes the physical mass flux from numerical stabilization, so this wording is not a scientific defect.

The numerical exposition and evidence claims are adequate for this intermediate scope. No demonstrated correctness, notation or evidence-labeling defect requires revision before the next authorized stage.

ACCEPT
