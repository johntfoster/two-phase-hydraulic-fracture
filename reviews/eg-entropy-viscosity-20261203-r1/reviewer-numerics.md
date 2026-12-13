# Independent numerical verification and source-fidelity review

This is a simulated independent AI review of the intermediate EG/entropy-viscosity scope in `snapshot/REVIEW_SCOPE.md`. It grants no final-project, propagation, Wilson–Landis, publication or portable-release acceptance. I read the frozen scientific state and did not read another reviewer's report or modify the snapshot.

## Snapshot and provenance

The raw SHA-256 of `manifest.json` is `b97bdaa2a3fd5133dee485992da7680e71d51b51a192dc485d07b3757c4603b6`, exactly the declared identifier. I independently hashed all 309 listed files: no missing files or mismatches. I also independently verified all 26 imported-parent hashes against `snapshot/provenance/four-phase-eg-entropy-viscosity-20261203.json`.

The frozen executable hashes to `7ac436fb61aabde7950da0afb253c1204dbb400ac2e36f334ba610dfeaabf373`; its frozen application library hashes to `468a33498e9caaabe18c235737eed496d68ef959c26e5861bd4021e7c91902b0`. These match the evidence receipts. The present live application library also has the latter digest. The replay limitation below therefore does not invalidate the recorded numerical results.

## Required change

**NUM-R1 — Correct and verify the local frozen-runtime replay recipe. Minor.** Location: `snapshot/REVIEW_SCOPE.md:24–31`, especially lines 26–28; frozen `moose_app/four_phase_fracture-opt` runtime metadata.

The prescribed `LD_LIBRARY_PATH` override does not select this executable's frozen library. `readelf -d` reports `DT_RPATH`, not `DT_RUNPATH`. Executing

```sh
LD_LIBRARY_PATH="$PWD/reviews/eg-entropy-viscosity-20261203-r1/snapshot/moose_app/lib" \
  ldd reviews/eg-entropy-viscosity-20261203-r1/snapshot/moose_app/four_phase_fracture-opt
```

still resolves `libfour_phase_fracture-opt.so.0` to the **live** repository's `moose_app/lib/libfour_phase_fracture-opt.so.0`. Thus the stated isolation instruction silently fails if the live library changes after freezing. Direct replay from the snapshot also stops before solving with “Failed to determine data file path for 'moose'”: the executable-relative `snapshot/share/moose/data` is absent and its compiled `/tmp/moose/...` fallback is absent.

Provide a tested local recipe that resolves the frozen application library and the external MOOSE data directory, writes outside the snapshot, and verifies the actually loaded library path. This does not require a portable release. One concrete successful remedy in this review was to copy the byte-identical executable into the private runtime's `moose_app/`, create the private sibling `share/moose/data` symlink to the existing external framework data, and set `LD_PRELOAD` to the absolute frozen application-library path **only in the executable's subprocess environment**. `LD_DEBUG=libs` then recorded `calling init` for the frozen application library, and the frozen vertex-point-source input ran successfully. Do not apply that preload globally to `ldd`, which is itself a shell script and fails under this preload in the present environment. An equivalent explicit-loader or private-copy RPATH solution is also acceptable after checking the resolved path.

Private replay evidence is under `.agent-runtime/reviews/eg-r1-numerics/point-replay.log` and `vertex.{csv,e}`. The corrective recipe should be frozen and independently checked in the next snapshot; preserve this snapshot unchanged.

## Numerical findings and reproduced evidence

**NUM-V1 — Parent numerical port and phase pairing are consistent in the reviewed scope.** Locations: `snapshot/sections/eg_discretization.tex`; imported parent `EGSharedLiquidFluxDG.C`, `SaturationEntropyDiffusionDG.C`, `EGSymmetryDG.C`, adaptive `EntropyViscosityAux.C`, `EGFluxJumpIndicator.C` and `EGEntropySpread.C`; active corresponding `moose_app/src/` objects; `validation/reference_model/core_flood.py` and `fracture_injection.py`.

The centered physical reference mass flux and positive pressure-jump term have the parent signs after translating the manuscript's plus-minus jump convention. The entropy face object includes both consistency/penalty flux and the continuous-test adjoint contribution. It is assembled on the continuous and constant-enrichment tests in both total and gas rows. Gas artificial mass flux cancels on subtracting gas from total, leaving the separate water balance. Intrinsic phase-density factors multiply the mass diffusion consistently. The complete accepted inventory difference, weighted affine physical-flux fit, point-source mean, physical facet jump, raw enriched saturation jump, same-state entropy spread and directional viscosity cap are present. The production decks schedule spread/facet evaluation before the accepted-state auxiliary update and retain the resulting coefficient through the next Newton solve. The independent core ledger uses the previous saved coefficient, providing a direct timing check. The trapped-gas closure and independent upwind experiment are not imported into these production transport rows.

**NUM-V2 — Core flood evidence reproduces its stated convergence and conservation.** Locations: `snapshot/validation/reference_model/verify_core_flood.py`, `buckley_leverett.py`, `validation/evidence/reference-model/core-flood-eg-ev.json`, corresponding frozen CSV/Exodus files.

I reran the read-only `audit` on all three frozen cases, including the independent sensor reconstruction and both phase ledgers. The cell-average saturation errors reproduce `0.0510088649`, `0.0282652487`, `0.0154447548` on 16/32/64 cells. Breakthrough approaches the analytic `0.7193080754`; pressure errors also decrease. The reference is an independently solved Buckley–Leverett tangent construction with the same permeability floor and prescribed flux, in the declared rigid/incompressible reduction. The mineral porosity correction used in reconstruction is explicitly negligible at the selected bulk modulus. Maximum global phase defects are below `3.7e-14`; maximum elemental phase-rate defects are below `1e-11`. Reconstruction checks include the reservoir pressure penalty and frozen entropy face flux.

The raw range `0.02919–0.91019` is correctly disclosed as exceeding the initial/injected interval `0.1–0.9`, while remaining physically admissible. The reported error is a weighted error of cell averages rather than the spatial L1 norm of the full discontinuous field; that diagnostic still supports the stated decreasing-error observation. The evidence supports the reported refinement sequence, not a maximum principle.

**NUM-V3 — Numerical Brinkman scale and mixed PDE checks are proportionate.** Locations: `snapshot/moose_app/src/materials/ReferenceEGBrinkmanTransport.C`; `validation/reference_model/verify_brinkman_transport.py`, `verify_brinkman_eg_mms.py`; corresponding frozen data.

I independently reran the nine frozen property-probe comparisons against the Python Fourier-rate Hessian and held-gradient finite difference. Darcy, open, dilute, pure, mixed, element-size, deformed, three-dimensional and rotated cases pass their assertions. The symbol retains the three-dimensional deviatoric factor in plane strain. The pullback and mass-density normalization are correct, Darcy mobility is recovered, the zero-drag weight is finite, and the fraction-linear open limit is recovered. These tests verify the stated local response scale, not a complete-system characteristic or uniform stability theorem.

I also reran all nine frozen MMS face/power audits. Q2 velocity and EG pressure errors decrease through the Stokes, mixed and Darcy limits. Maximum element mass residual is below `1.4e-14`; aggregate power defect is below `4.9e-13`. The independent face work uses the actual numerical pressure penalty and is nonnegative. The manufactured forcing and homogeneous velocity boundary traces are consistent with the chosen divergence-free solution and constant physical flow weights. Constitutive variable-coefficient fracture physics is appropriately outside this MMS scope.

**NUM-V4 — Point-source ownership, coupled tangent and short fracture ledgers are supported.** Locations: `snapshot/moose_app/src/userobjects/ReferenceEGPointMassSource.C`, `dirackernels/ReferenceEGPointMassInjection.C`, entropy auxiliary; `validation/reference_model/verify_point_mass_source.py`, `verify_eg_transport_jacobian.py`, `verify_fracture_transport.py`.

I reran all eight frozen point-source audits on one/two-rank data. Interior, interface and vertex ownership select the smallest containing global element ID; the phase row and detector share its rate. The omitted-source control removes only the detector signal. Global inventory defects stay below `3.4e-16` and sensor reconstruction defects below `1.1e-14`. The fresh private vertex solve, using the frozen input and frozen library with the corrected runtime setup described in NUM-R1, reproduces these values and source total `2`.

The frozen coupled Jacobian log contains all five recorded finite-difference Frobenius defects, `2.04e-8–2.14e-8`. The fixture deliberately uses tensile initial strain, held damage, nonzero enrichment and prepared viscosity; this supports its scoped smooth-state tangent claim and does not certify behavior at the constitutive split switch.

I reran both full frozen fracture ledger audits, including independent finite-deformation constituent inventory reconstruction and the physical/pressure/entropy face terms. Water-only global defect is `7.81e-13`. Gas/water global defects are `3.11e-11` and `1.03e-11`, with maximum element phase-rate defect `1.57e-9`. The raw gas saturation remains admissible. These are short sealed/clamped smoke cases, as stated. They establish neither propagation convergence nor long gas-loading robustness.

## Optional note

**NUM-O1 — Retain the present restrictions in later claims.** Locations: `snapshot/validation/reference_model/EG_VERIFICATION.md`, `snapshot/sections/verification.tex:39–78`. The repeated startup overshoot outside the prescribed saturation interval, finite sequence of core meshes, local nature of the Brinkman scale, short fracture duration, held-damage Jacobian fixture and pending matched-flow migration are useful limits on interpretation. They are already disclosed and are not additional requirements for this intermediate numerical scope.

No scientific correctness defect was demonstrated in the reviewed operators or reproduced evidence. The required change concerns the stated local replay instructions and can be resolved without changing the scientific results.

MINOR REVISION
