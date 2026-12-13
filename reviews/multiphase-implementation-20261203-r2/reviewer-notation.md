# Independent simulated AI review: notation, source fidelity and traceability

Snapshot: `multiphase-implementation-20261203-r2`.
Review scope: the implemented constituent constitutive law and its intermediate discretization and verification evidence. This is not final acceptance of Wilson–Landis Figures 1–11, hydraulic propagation, or the full durable goal. No other reviewer report or vote was consulted. No source or snapshot file was changed.

## Integrity and sources

The SHA-256 of `manifest.json` is `9fc72fe1eb31eec185508293245a63d6bd3d62e88278819c77db589da955bc05`, exactly the declared identifier. All 139 listed files exist and their byte hashes match the manifest; there are no outer-manifest mismatches. I also checked all 17 entries in the local parent-theory provenance manifest against the pinned parent files, with no mismatch. This second check is contextual provenance, separate from the review snapshot identity.

I read the project instructions, GOAL, VISION, author profile, main/defs and all manuscript sections, bibliography, frozen pressure-coupling reference extracts and Wilson–Landis extract, active model contract, equation map, traceability YAML, verification matrix, runbook and numerical evidence. I inspected the principal constitutive and fluid/face implementation paths and the PDF layout text. I did not rerun the compiled PDE suites or perform a full raster-page visual audit; the numerical assessment here is evidence/claim consistency, not a replacement for independent numerical review.

## Assessment

The single-solid specialization preserves the pressure-coupling reference symbols `G`, `K`, `K_s`, `bar J`, `J^e`, `W_s`, `W'`, `W''` and `B`. The reference-mixture normalization `W_s = phi_s0*rho_bar_s0*psi_s`, pressure transform and mineral residual are consistent with the frozen reference source. Constituent material selection is stated locally in `sections/constituent_extension.tex:4`; actual reference mass and calibration fraction are explicitly distinguished. The separate A/B crack energies and shared damage field remain visible in the stored energy, crack force and stress.

The exact intact finite correspondence is distinguished from the small-opening damaged correspondence, including the scaling of fracture energy. The constrained full-damage endpoint and the suction-branch restriction are stated. The Wilson–Landis equations in the appendix are labeled comparison targets, and no second active solid constitutive law is presented. The active intrinsic Newtonian closure is distinguished from the matched flux-gradient benchmark closure and from stationary-slit limiting calculations.

The manuscript and implementation map agree on continuous quadratic displacement, CG1 plus elementwise DG0 pressure and saturation, reconstructed backward Euler phase masses, and continuous intrinsic fluid velocity for discontinuous reconstructed fractions. The new pressure-fraction face equation has a direct operator mapping and a suitably labeled constant-pressure patch and negative control. The reported core-flood errors, breakthrough times, phase conservation bounds, coupled-box bounds, and damage-history scope agree with their frozen receipts. The manuscript explicitly leaves propagation comparisons open. I found no confirmed scientific notation/normalization defect in these reviewed paths. The displayed expressions checked in source do not split a single bracketed expression using a rendered line break.

## Required change

**NT-R1 — Repair the stale material artifact binding in the next snapshot.** Location: `validation/evidence/reference-model/compiled-material-artifacts.json:3–6`, compared with `validation/evidence/reference-model/compiled-material.json` and its manifest entry. The artifact receipt binds the material evidence to SHA-256 `63c865945817f9209a57be3f934a9c9cc38ee011835fd30b221731b2bb965e5f`; the frozen material evidence actually hashes to `fe6b55a37dce4681902e1ddfbfb497df57695f59c442ff9b6626b78d1abcbb48`. The same receipt names library `da95f67c…`, whereas the material evidence names `96c81855…`. Thus this receipt cannot serve as the current binding between the expanded material suite, its executable/library, and the registry audit. The valid outer snapshot manifest does not resolve that internal contradiction. Preserve the old receipt with an explicit historical scope and provide a current, correctly bound receipt or an explicit provenance account supported by the actual run artifacts. Do not rewrite the immutable snapshot. This is a localized evidence-provenance correction; it does not itself demonstrate a constitutive error or invalidate the correctly hashed input files.

## Optional editorial notes

**NT-O1 — Update the summary of completed verification.** Locations: `main.tex:31–32`, `sections/discussion.tex:24–25`, and `sections/verification.tex:9–10`. These sentences still describe constituent material/conservation/spatial tests as required future work, while the verification section reports the completed intermediate tests. State which tests are established and retain the explicit unfinished propagation qualification. The present wording understates the evidence rather than claiming unearned benchmark success, so this is optional for this intermediate scientific review.

**NT-O2 — Remove an obsolete extension qualification.** Location: `sections/variational_details.tex:133–135`. “Tensile-only degradation require[s] further constitutive work” is inconsistent with the active tensile/compressive split already defined and implemented. Remove that item or identify the additional mechanism meant. The governing equations themselves clearly specify the active split.

The required change is limited to the internally inconsistent artifact receipt. Final benchmark and publication acceptance remain outside this report's scope.

MINOR REVISION
