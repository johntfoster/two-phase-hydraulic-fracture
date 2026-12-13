# Independent simulated AI review: implementation and numerical evidence

Snapshot: `91f8364755694f9d088bdf39553de7f1f853292a69d22312f7acd4944546fb20`.
Scope: the intermediate finite-grain-compliance review defined in `snapshot/REVIEW_SCOPE.md`, with emphasis on material implementation, local verification, confined flow and the four short direct-P0 prepared-crack comparisons. This is not full-project acceptance.

I read immutable snapshot inputs, sources and evidence only. I did not consult other reviewer reports or run MOOSE simulations. I rehashed all 963 manifest payloads: all exist and match. SHA256 of `manifest.json` equals both the declared identifier and `snapshot-id.txt`. I also independently checked 707 nested binding entries in the finite-grain-compliance and direct-P0 comparison receipts. All resolve to matching snapshot bytes, including the historical confined-cell auditor through `BINDING_RESOLUTIONS.json`.

Required corrections: none identified within this scope.

## N-01 — Material and equation consistency; satisfactory

Sources: `sections/constituent_extension.tex:21–43`; `sections/coupled_theory.tex:330–408`; `moose_app/src/materials/ADReferenceDamageEnergy.C:368–405`; `validation/reference_model/damaged_grain_reference.py:11–40`; `validation/reference_model/damaged_grain_field_reference.py:19–93`.

The implementation uses the amended coefficient `C=c0*(1-chi)+phi_s0*beta_s*chi`, with the original strain coefficient `x=(K/K_s)*(1-chi)`. Its logarithmic root, relaxed energy, stress, damage force and fraction gradients consistently use that coefficient. In particular, the damage force contains the required negative one-half squared effective mineral load times `C_d`; the spatial root derivative includes `C_d`, `x_d`, pressure and crack-gradient contributions. The fully damaged zero endpoint avoids dividing by C. The physical endpoint gives the reference pore-volume pressure tangent `phi_s0/K_s`, without a second pressure-storage object.

The scalar reference differentiates the unrelaxed potential at the independently bracketed stationary mineral volume, rather than importing compiled forces. The field reader uses a separate Lambert-W construction and is qualified against those scalar differences. The material receipt covers 16 zero/physical cases, including intact, partial, full, suction and nonuniform/three-dimensional states; its maximum scaled discrepancy is `4.90e-10`. This evidence supports the tested states and formulas.

## N-02 — Tangents and small storage increments; satisfactory

Sources: `ADReferenceDamageEnergy.C:35–85,322–346,375–392,439–450`; `validation/reference_model/verify_damaged_grain_jacobian.py:27–72`; `validation/evidence/reference-model/finite-grain-compliance-volume-jacobian-r2.json`; `finite-grain-compliance-storage-r1.json`; `finite-grain-compliance-limits-r2.json` in the same evidence directory.

The old-to-new mineral equation retains the exact change in C at nonzero old pressure/crack energy. The determinant increment, logarithmic increment and `expm1` mineral-volume increment are algebraically consistent with the endpoint mass difference. Gas and water rates use their separate saturation and density changes, with the reference pore-volume change included once.

The six assembled volume-tangent fixtures exercise displacement, pressure, saturation, enrichment and damage columns where damage is free; exact full damage deliberately fixes damage. Their maximum reported action discrepancy is `4.69e-7`, below the unchanged `2e-6` gate. The intentional nonzero diagnostic exits are accompanied by completion markers and are not represented as converged flow solutions. The 90-digit storage references use actual represented endpoints, include pressure changes near `1e-12`, damage changes from `1e-8` through `1e-12`, mixed changes and suction, and distinguish the exactly zero endpoint. The compliance-limit and pore-boundary probes retain inadmissible compression rejections.

I replayed `verify_damaged_grain_field_reference.py` in a fresh ignored scratch copy; it passed. This small replay does not substitute for the archived compiled tangent/storage evidence, which I audited without rerunning MOOSE.

## N-03 — Four confined cases; satisfactory

Sources: `validation/reference_model/verify_confined_grain_cell.py:24–105,170–200`; `validation/evidence/reference-model/finite-grain-compliance-confined-cell-audit-r1.json`; `sections/two_phase_grain_compliance_checks.tex:4–20`.

The zero and physical cases on one and two elements per axis bind the same observed f79 application library. Pressure and velocity are solved, with reservoir boundary terms; neither interior field is prescribed. The fixed-map, fully damaged, incompressible-water, zero-crack-density specialization admits the claimed affine isotropic velocity and vanishing deviatoric shear. Independent recomputation using the full-damage Lambert-W mineral root and saved CSV inflows recovers the volume-rate response: maximum physical-case error about `4.16e-15` in this recomputation, consistent with the reported `4.60e-15` bound. The one-versus-two Newton iteration observations are appropriately retained, including deterioration with physical compliance. This is a storage/boundary-flow fixture, not propagation evidence.

## N-04 — Matched prepared pairs and execution identity; satisfactory

Sources: `validation/reference_model/compare_compliant_solver.py:17–97`; the four `enrichment-jump-{water,gas-water}-n24-two-step-{zero,physical}-r1.json` execution receipts, bound preparation/flow decks, logs and Exodus outputs; `sections/two_phase_grain_compliance_checks.tex:22–74`.

The execution receipts contain observed rank-library records and all-rank verification for the supplied f79 library, whose supplied bytes match the declared SHA256. I independently normalized and compared both preparation and loading decks for each pair: they match after replacing only beta_s and the corresponding independently prepared state path. Each material starts with its own equilibrium and inventory.

Independent source-weighted pressure integration from the saved fields gives water pressures `137.923315530943` and `137.379274378641 kPa`, and gas–water pressures `0.882527031680` and `0.882511713422 kPa`. These reproduce the manuscript table and changes of approximately `-0.394452%` and `-0.00173573%`. Source quadrature integrates to one within `2e-15`. The logs support six/four and seven/four nonlinear/direct-linear iterations and the stated accepted time steps. The water zero case has one accepted quadratic backtrack; the physical water case has full steps. The comparison reader correctly leaves exact rejection counts unspecified when monitors do not support them. The paper claims empirical performance for these direct solves, not improved conditioning in general.

## N-05 — Jump precision, phase ledgers and work accounting; satisfactory

Sources: `validation/evidence/reference-model/EG-enrichment-pressure-jump-compiled-r2.json`; the four paired `-mass-r1`, `-mechanical-r1`, `-essential-work-r1`, `-fluid-work-r1` receipts; `validation/reference_model/verify_intrinsic_essential_work.py:20–65`; `audit_compliant_essential_work.py:24–39`; `verify_intrinsic_fluid_energy_ledger.py:185–220`; `sections/two_phase_grain_compliance_checks.tex:79–100`.

The compiled facet controls distinguish the direct P0 jump from cancellation-prone full-trace subtraction. Direct evaluation remains at approximately machine precision while the retained negative controls exceed the existing `2e-6` gate. Gas includes the capillary saturation enrichment in its jump. This is a precision repair with explicit controls, not a changed mass tolerance.

The coupled evidence retains separate gas and water ledgers. The maxima in the paper agree with the supplied receipts: water-only global/rate defects below `6.12e-16`/`7.05e-15`; capillary gas global/rate defects below `4.34e-19`/`3.03e-19`, and water below `1.17e-15`/`2.15e-16` in the verification units.

All four raw mechanical receipts remain failed on their exact-zero essential-increment flag. The corrected audits construct a homogeneous test using an explicit nodal boundary lift, retain the original fields and raw result, and separately bound the sum of absolute lift contributions at the original work gate. The largest relative lift bound in these four cases is approximately `2.26e-19`; the correction cannot explain away a material residual. The fluid audit consumes the corrected mechanical receipt and retains pressure-penalty, entropy, chemical-test projection, source projection and temporal chain remainders. The substantial nonzero temporal remainder is explicit; the small chemical mass-work residual is not described as an exact continuous-energy equality or energy-stability proof.

## N-06 — Limits of the conclusions; satisfactory, optional future extension

Sources: `sections/two_phase_grain_compliance_checks.tex:83–116,125–140`; paired admissibility receipts, particularly `enrichment-jump-gas-water-n24-two-step-physical-r1-admissibility-r1.json:66–68`; `sections/coupled_theory.tex:643–669`.

The admissibility evidence covers saved-state volume/facet quadrature and corners, and explicitly disclaims a polynomial positivity certificate. The manuscript consistently says sampled admissibility. Its physical-compliance restart/scaling discussion also preserves the observed third-step line-search failure and rejects an inference of solver robustness from positive storage. The prepared pressure tests and static opening candidates are explicitly separated from propagated-crack and opening-resolution verification.

Optional future work, not a condition of this intermediate acceptance: add targeted near-fold suction tangent tests if production trajectories approach the positive-tangent branch boundary. Current suction probes and sampled admissibility do not establish accuracy arbitrarily close to that fold, and the manuscript does not claim that they do.

The reviewed implementation and evidence support this intermediate finite-compliance milestone. Full Wilson–Landis figure recovery, developed KGD profiles, resolved physical-viscosity propagation and the final scientific/editorial acceptance sequence remain outstanding.

ACCEPT
