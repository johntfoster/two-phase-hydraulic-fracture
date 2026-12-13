# Independent simulated AI scientific review: constituent correctness

Scope: intermediate acceptance of the finite-deformation constituent damage law, pressure reconstruction, constitutive derivatives, and fixed-phase reductions. This report does not assess final propagation benchmarks or project completion. I read the frozen instructions, goal, author profile, main manuscript and its included sections, definitions, supplied finite-deformation reference source, constituent implementation, local derivative utility, independent scalar reference, and relevant numerical receipts. I did not consult other reviewer reports or acceptance counts. The immutable snapshot and source repositories were not edited.

## Snapshot verification

The SHA-256 of `manifest.json` is `9fc72fe1eb31eec185508293245a63d6bd3d62e88278819c77db589da955bc05`, exactly the declared identifier. I independently rehashed all 139 listed snapshot files: zero missing files and zero mismatches. All eleven source hashes recorded in `validation/evidence/reference-model/compiled-material.json` match their manifested snapshot files. Binary receipts have the additional inconsistency described in CON-R2-03; the binaries themselves are not included in this snapshot.

## Mathematical assessment and independent checks

The constituent energy retains the reference normalization. Actual reference mass multiplies the specific energy through `mass/(phi0*rho0)`; it does not replace the calibration fraction inside the mineral law. This distinction is consistently maintained for positive constituent masses. Separate constituent fracture energies and lengths enter the common damage coefficient and microstress with current solid-volume weights.

Writing `z=ln(r)`, `c=(phi0-K/Ks)(1-chi)/Ks`, `x=(K/Ks)(1-chi)`, and `P=pE+h`, the mineral residual is `phi0*z+c*P*exp(z)-x*ln(J)`. Its positive-tangent derivative is `D=phi0+c*P*r`. The production pressure-connected root bracket correctly uses the residual maximum under suction; its AD correction gives the first implicit derivative. Independent centered differences of the root with respect to `ln(J)`, pressure, and damage gave absolute defects of 2.90e-13, 2.30e-13, and 2.40e-13, respectively, at a nontrivial state including crack energy.

The eliminated penalty energy is `c*P^2*r^2/2`, but the forces must differentiate the uneliminated energy before substitution. The production Piola term `factor*x*P*r*F^{-T}` and damage terms `factor*(x_d*P*r*ln(J)-c_d*P^2*r^2/2)` do exactly this. The spatial-gradient stress, reference microstress, capillary reconstruction, and separate fluid masses agree with the displayed manuscript equations. The full-damage formulas use the constrained limit `r=1`, rather than evaluating a singular primal penalty.

I independently differentiated the smooth principal-log-stretch energies symbolically and reproduced the production spectral lift into deformation coordinates. Comparing all nine deformation directions and the damage direction with centered stress differences at repeated tensile stretches, mixed stretches, and a fully three-dimensional deformation gave a maximum absolute tangent defect of 2.90e-9. The divided-difference coefficient and repeated-eigenvalue limit have the correct factors. The zero-strain convention is a semismooth Hessian choice, as the source comments state.

The compiled material receipt contains twelve states with maximum scaled value defects below 2.87e-7, exact measured equivalent-solid and calibration-rescaling reductions, and source hashes matching the snapshot. The recorded volume Jacobian defects are 6.3508e-8 and 6.358e-8. These are inspected run receipts; I did not rebuild or rerun the MOOSE executable. The manuscript correctly limits the Wilson–Landis correspondence to the stated small-opening scaling and distinguishes it from finite-opening propagation agreement.

## Required changes

**CON-R2-01 — Implement the documented fixed-absent constituent limit while retaining calibration data.** Locations: `moose_app/src/materials/ADReferenceDamageEnergy.C:232–240`; `sections/coupled_theory.tex:464–466`; `sections/constituent_extension.tex`, paragraph following `eq:ct-constituent-energy`; `validation/reference_model/verify_material.py`, fixed-phase case definitions.

The manuscript explicitly says that setting a constituent's fixed reference mass to zero removes its contribution, while the constituent calibration data stay fixed. The implementation instead throws for every nonpositive actual mass whenever its calibration fraction is positive. The existing absent-solid test disables the calibration fraction itself, so it does not exercise this documented limit.

For example, retain default calibration data, take `mass_A=.8`, `mass_B=0`, `F=[[1.08,.04,0],[-.02,.98,0],[0,0,1]]`, `d=.35`, `q=(.1,-.07,0)`, `pw=.3`, and `S=.25`. The frozen scalar energy reference gives zero B fraction and finite reference energy 0.05423157738505083. At B mass 1e-10 the B fraction is 3.1643313937e-11 and the energy is 0.05423157738380878. Thus the mass-weighted energy has the stated regular fixed-absence limit, while production rejects its endpoint.

Support a fixed absent phase without changing its calibrated constitutive data, retaining rejection of negative masses and excluding phase appearance. Add compiled A-only and B-only witnesses with positive retained calibration data, and verify the force, storage, and flow-weight reductions. The absence policy for a phase fixed out of the calculation should be explicit; this request does not authorize crossing zero during evolution.

**CON-R2-02 — Correct the independent mineral-root bracket for admissible suction and verify that branch.** Location: `validation/reference_model/model.py:60`; `validation/reference_model/verify_material.py`, material cases.

The independent reference always calls Brent's method on `z in [-30,30]`. Under suction the residual eventually decreases, so both endpoints can be negative even when a valid pressure-connected root exists. With default Data, `F=I`, `d=.35`, `q=0`, `pw=-.3`, and `S=.25`, the equivalent pressure is -0.34375. Independently bracketing below the residual maximum gives `r_A=1.0061555511649856` and `r_B=1.0072231454421348`, with positive tangents 0.39754532674035964 and 0.297840844958882. Porosity is 0.29537083590136537 and both fluid density ratios are positive (0.9375 and 0.9625). Nevertheless, the frozen independent reference raises `ValueError: f(a) and f(b) must have different signs`.

Use a branch-aware independent bracket and add a compiled/reference suction comparison, with a separate check of the no-positive-tangent-root rejection. The production bracket is mathematically appropriate; the demonstrated failure is in its independent verification path.

**CON-R2-03 — Reconcile the binary binding of the compiled material evidence.** Locations: `validation/evidence/reference-model/compiled-material.json`, `library_sha256`; `validation/evidence/reference-model/compiled-material-artifacts.json`, `bound_artifacts` and `metadata_added_after_run`.

The suite's own run receipt records library SHA-256 `96c81855ec15a71d1c68e7bb8da6dee525bd501a8b8378ef19c032bb411b35e9`. The later artifact binding records `da95f67c596efefd858fb82f7295db5a918cea69e031fbfb757810f82e4a0ad6` for that same library path while binding the material-suite JSON. These receipts do not identify the same library bytes. The source hashes agree, so this discrepancy does not demonstrate a constitutive formula error, but the later metadata cannot establish which binary produced the suite. Preserve the old receipts and record the distinction explicitly, or generate a fresh suite and artifact binding from one exact executable/library pair. The revised round should bind the new witnesses requested above to that same pair.

## Optional notes

**CON-R2-O01 — Expand derivative witnesses when convenient.** Location: `validation/reference_model/check_local_hessian.cpp`. The standalone check verifies principal-coordinate derivatives; the assembled volume check covers one coupled two-dimensional state. A retained three-dimensional spectral-lift tangent witness, including repeated stretches, would make the independently checked transformation directly reproducible in the project suite. This is additional coverage, not a demonstrated transformation defect.

The required changes are localized fixed-phase behavior and verification/provenance corrections. I found no demonstrated error in the positive-mass constituent pressure, Piola, or damage equations within this scope. A revised immutable snapshot with these corrections is needed for acceptance.

MINOR REVISION
