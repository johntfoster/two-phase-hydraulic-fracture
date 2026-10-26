# Independent simulated scientific review — numerical evidence and source fidelity

Review date: 2026-10-26. This is a simulated scientific review, not external journal peer review.

Candidate reviewed: immutable `snapshot/`, ID `fbee6048bce28393b52ab9a7cba1e275c59528ca1b2aa3949c331613d19198b1`. I did not inspect other review reports, the working manuscript, or acceptance counts. All source examinations were confined to this snapshot; executable numerical replay used a writable `/tmp` copy. The current `references/notes/constituent-scope-contract.md` controls interpretation of older notes.

## Overall assessment

The separate-solid formulation and numerical evidence are substantially ready. The manuscript uses distinct A/B fracture energies and constant constituent parameters with one damage field and common solid motion; its current numerical claims correctly select unchanged Model I/model=1. Historical Model II material remains identifiable and does not enter the current paper's reported tables or figure. I found no numerical or source-fidelity failure requiring a new PDE run. One small but factual statistic-label correction is required before accepting this frozen manuscript: an endpoint energy-ledger value is described as a maximum. Optional provenance/documentation improvements below do not change scientific readiness.

## Findings

### N-01 — REQUIRED, minor: identify the energy-ledger statistic as an endpoint value

**Locations:** `sections/verification.tex:92–95`, `validation/homogeneous_reference.py:98`, `:117–128`; `validation/evidence/constituent-scope.json`, `homogeneous.energy_ledger_defect` and `homogeneous.mass_defect`.

The manuscript says the “largest integrated energy-identity defect” is `9.8e-15`. The reference script computes only

`E(t=1) - E(t=0) + accumulated_dissipation(t=1)`

for this energy statistic. Model I replay reproduces `9.787309851461146e-15` exactly. It is not the maximum over the trajectory: evaluating the same integrated ledger at the accepted DOP853 nodes gives a maximum absolute value `1.029558382992235e-14` at `t=0.925358365078843`; 101 uniformly spaced dense-output points give `4.876654635666e-14` at `t=0.35`. These are all negligible numerical defects, and dense interpolation explains why its extremum need not equal an accepted-node extremum. The issue is the label, not the model or the accuracy.

**Required repair:** replace that phrase with “The endpoint integrated energy-identity defect is ...”. Preserve the existing data and calculations; there is no need to replace the number with a trajectory maximum or run new simulations.

**Mass statistic is different:** lines 117–118 explicitly maximize total-mass error over **101 uniformly spaced sampled reference states**, yielding `4.440892098500626e-16`. It is therefore not an endpoint-only statistic. For maximum precision, describe it as the “largest sampled total-mass defect”; do not relabel it endpoint. The separate compiled value in `sections/verification.tex:156` is already correctly called the largest **endpoint** total-reference-mass defect across the 20/40/80-step runs.

### N-02 — OPTIONAL: make the initial CSV placeholder explicit

**Locations:** `validation/moose/evidence/unloading1.csv:2`; `validation/moose/unloading_model1.i:77–78`, postprocessor block around line 307, output block around line 330; analogous homogeneous CSVs.

The `t=0` unloading CSV row contains zero for every postprocessor, including damage and all masses, whereas the input prescribes `d=0.3` and positive masses. It is an uncomputed initial-output placeholder, not a physical initial state: postprocessors have no explicit INITIAL execution while the output object emits INITIAL. All four positive-time unloading rows contain `d=0.3` exactly, supporting the stated no-healing claim. Initial state provenance is the deck, not the zero CSV row.

Optionally explain this in the supplement to prevent consumers interpreting it as an initial mass/damage defect. A future runner may explicitly execute these postprocessors initially, but changing old raw records or rerunning them is neither required nor appropriate for this scope revision.

### N-03 — OPTIONAL: remove residual ambiguity in supplement navigation

**Locations:** `SUPPLEMENT.md`, “Python and manuscript reproduction” and “Claimed scope”; `validation/summarize_constituent.py:47`.

The opening scope block correctly identifies `plot_constituent.py` and Model I. The later sentence saying “The shipped figure was generated ... by ... plot_homogeneous.py” refers to the preserved historical figure, not the current paper's figure. Clarify “historical figure” there. Likewise, the later Model I/II scope language could say explicitly that both are archived but only I is active. The opening block already prevents a substantive scope error.

The selection script correctly filters the current records but hard-codes the `82`/`37` subgroup counts. They are independently correct in this snapshot. Deriving/asserting each subgroup count would make future changes more robust; this is not necessary to validate the present selection.

## Integrity and provenance audit

- The SHA-256 of `MANIFEST.json` equals the prescribed ID and the text in `SNAPSHOT_ID`.
- All **134 listed payloads** exist and match their hashes. Actual payload file set equals manifest keys: **0 missing, 0 mismatched, 0 unlisted**, excluding the expected self-excluded `MANIFEST.json` and `SNAPSHOT_ID`.
- Verified the complete **18-file parent closure** against `provenance/parent-theory.json`, whose recorded controlling revision is `b0610a4f520de54bd164d345e6654a8b206ba376`.
- Checked **164 explicit nested path/hash bindings**, covering the raw-evidence manifest, numerical source hashes, application/generator/input hashes, compiled run log/CSV hashes, constituent selection bindings, parent closure, framework patch, and both original and constituent figure inputs/scripts/outputs.
- Swept every JSON in the snapshot for digest-valued entries: **171 nested digest occurrences**. The only digests without locally shipped matching bytes are the expressly external executable, application shared library, and MOOSE framework library recorded in `implementation-binding.json`. These are disclosed build provenance, not missing manifest payloads; they cannot be independently rehashed from this package. The exact application sources, inputs, recorded framework revision, local build patch, and logs are present and match.
- The framework patch only replaces the premake check command in `framework/moose.mk`; it does not change the governing application operator. I did not claim a fresh framework rebuild or reverify the external binaries.
- `preservation.json` records a larger historical import audit; I verified its packaged bytes but did not independently re-audit the absent imported tree. Likewise, provenance does not by itself establish correctness.

## Independent replay and recomputation

The scripts were read before execution. Replay used `/home/jfoster/miniconda3/envs/moose/bin/python` and a writable copy at `/tmp/separate-solids-evidence-3sl6cep6/snapshot`. No canonical evidence was overwritten.

1. `check_full_constitutive.py` passed and reproduced **all 204 historical check records exactly**, including names, errors, tolerances and pass flags. Runtime path/date/git metadata is not a scientific equality condition. Scratch has no Git repository, so the script's caught `git rev-parse` failure reports unavailable revision and does not affect the checks.
2. Independently counted **82 `I/` records + 37 shared `admissibility/`/`damage/` records = 119** applicable records, all passing. The remaining 85 Model II records are not current paper evidence. Maximum applicable scaled error is `5.566405739121372e-10`, supporting `5.57e-10` with perturbation `2e-6` and tolerance `3e-7`.
3. `homogeneous_reference.py` reproduced both archived result records exactly; only I is used below. `summarize_constituent.py` reproduced the current scope JSON exactly.
4. Current Model I endpoint at `t=1`: reaction extent `5.265197524434686e-05`, damage `0.08128061680180863`, equivalent pressure `0.19458545150166365`, initial energy `0.46383083811388337`, final energy `0.45312841734199844`. These round to the manuscript table. Integrated dissipation is `0.010702420771894722`; minimum phase fraction on the sampled trajectory is `0.19999999999999998`.
5. Independent BE endpoint errors for 20/40/80/160 steps are `3.260637123653951e-4`, `1.5135913122934472e-4`, `7.265858270865018e-5`, `3.556212375538061e-5`. Recomputed successive orders are `1.1071781794335471`, `1.0587705833651488`, `1.0307917406656286`, matching the text.
6. Regenerated the constituent figure in scratch and visually inspected the shipped PNG. Regenerated PNG bytes match exactly. Regenerated PDF differs only in `/CreationDate`; after normalizing that metadata field the PDF bytes match. Its four points are precisely the Model I BE errors, and the dashed line is a first-order comparison, not an additional simulation. Both historical figure output hashes also match their archived provenance.
7. Recomputed compiled homogeneous endpoint states directly from raw CSV masses and damage. Maximum independent-BE discrepancy is `1.2685707519166645e-15`; maximum endpoint mass defect is `2.353672812205332e-14`. These justify the paper's `1.3e-15` and `2.4e-14`. One nonmaximal 40-step mass-defect recomputation gives `6.661338147750939e-15` versus archived `6.217248937900877e-15` (a `4.44e-16` reduction-roundoff difference); it does not change the maximum or any scientific claim. Other state/error comparisons reproduce the recorded numbers.
8. Recomputed all eight reported Model I MMS error sequences/orders from raw CSVs. Displacement: `2.6039716249504e-4`, `6.5098563458661e-5`, `1.6274569140977e-5`; final order `2.000006358090371`. Damage: `1.7459343984041e-3`, `4.3817621863728e-4`, `1.0959607565113e-4`; final order `1.9993150462381324`. They round correctly to the manuscript table. Finest gas/water mass errors are `3.8402452508595e-8` and `5.0204193598546e-8`, with final orders `0.6440936251360919` and `0.7283180666591179`; the paper appropriately does not claim second-order fluid-mass convergence.
9. Parsed raw PETSc Jacobian log: `1.26355e-8`, `1.2654e-8`, consistent with the manuscript upper bound `1.266e-8` and tolerance `2e-6`.
10. Recomputed the independent two-point material probe from the scalar constitutive energy/derivatives at the shipped nonzero-gradient states. All archived per-property absolute defects reproduce exactly. The largest is `4.746203430272544e-15` for the B fraction residual, well below `2e-11`. Positive-time unloading outputs retain `d=0.3` exactly; the deck uses previous damage as lower bound, upper bound one, and PETSc VI.

## Equations, implementation and parent fidelity

The numerical constitutive operator corresponds to `eq:ct-constituent-energy`, `eq:ct-two-fracture-terms`, `eq:ct-damage-force`, and `eq:ct-reduced-scalar-derivatives`/`eq:ct-reduced-derivatives` in `sections/coupled_theory.tex`.

At fixed reference mass, fractions and reference gradient, the fracture storage is `J sum_s phi_s h_s`, not a mass-specific unweighted crack term. Differentiating gives the phase pressure correction `-h_s`; direct fracture insertion cancels between `h_s/bar(rho_s)` and `-h_s/bar(rho_s)`. This cancellation does not remove fracture from fraction equilibrium, stress or reaction through the equilibrated state. `FourPhaseEnergy1D.C:49–85` implements the corresponding density potential, `+h_s` fraction residual, metric stress `phi_s(h_s-z h_s,z)`, aggregated damage derivative, and microstress. With `model=1`, all composition-law derivatives vanish; no extra composition field or cross-phase material-parameter chain is active.

The three-dimensional reference-gradient derivative is `Xi_d=J F^{-1} xi_d`. Its 1D specialization is `sum_s phi_s h_s,z`, matching C++ line 74. The effective stress includes `-grad(d) tensor xi_d`; omitting it would change both the material probe and spatial damage/displacement operator. The scalar-distension and pressure-path correction tests include nonunit, nondiagonal deformation and nonzero gradient and discriminate the omitted metric chain. These are material tests, not 3D PDE evidence.

Parent source context was checked at `virtual_power_derivation.tex` labels `vp_principle`, `U_def`, `C1_def`/`C2_def`/`C4_def`, `primitive_gamma_derivatives`; `multicomponent_solids.tex` labels `MC_solid_distension_decomposition`, `MC_solid_true_mass_conservation`, `MC_phase_pressure_definitions`, `MC_volume_fraction_restrictions`, `MC_transfer_work_full_recovery`, and `MC_transfer_work_reference_normalization`. The candidate preserves the parent's measures and mass-specific normalization. Its scalar derivative macros expand to reference tangents rather than renaming them as a different parent transformed stress modulus. It explicitly declares its capillary-domain and fluid-following density-work corrections rather than silently attributing modified accounting to the parent.

`FourPhaseRow1D.C:39–79` agrees with the equation map: 18 rows retain total and fluid momentum, relative fluid advection, four mass balances, phase-fraction/EOS constraints, normalized `tau_t=v_S^2/2`, damage and reaction. The total acceleration row retains conversion momentum; the reaction affinity retains fluid kinetic transfer offsets. `generate_mms.py` constructs a scalar energy independently in SymPy and differentiates it for forces; the manufactured fields exercise all rows with nonzero relative motion, damage/transfer gradients and conversion. Its loads deliberately force the equations and are not evidence for an unforced energy theorem.

## Reproducible commands and limits

Executed, after copying the manifest-listed snapshot payloads to scratch:

```bash
cd /tmp/separate-solids-evidence-3sl6cep6/snapshot
/home/jfoster/miniconda3/envs/moose/bin/python validation/check_full_constitutive.py > /tmp/separate-solids-evidence-3sl6cep6/replay-constitutive.json
/home/jfoster/miniconda3/envs/moose/bin/python validation/homogeneous_reference.py --output /tmp/separate-solids-evidence-3sl6cep6/replay-homogeneous.json > /tmp/separate-solids-evidence-3sl6cep6/replay-homogeneous.stdout
/home/jfoster/miniconda3/envs/moose/bin/python validation/summarize_constituent.py > /tmp/separate-solids-evidence-3sl6cep6/replay-scope.json
/home/jfoster/miniconda3/envs/moose/bin/python validation/plot_constituent.py
/home/jfoster/miniconda3/envs/moose/bin/python /tmp/separate-solids-evidence-3sl6cep6/audit.py > /tmp/separate-solids-evidence-3sl6cep6/audit.txt
```

The independent scratch `audit.py` explicitly verifies nested path/hash mappings, compares all check records, recounts scope prefixes, parses CSV endpoints and Jacobian logs, recomputes logarithmic orders, and quadratures the material probe. Its output is preserved beside it in scratch. The trajectory statistic underlying N-01 is reproducible with:

```python
import numpy as np
from scipy.integrate import solve_ivp
import homogeneous_reference as h  # put validation/ on sys.path
s = solve_ivp(lambda t,y: h.rhs('I',t,y), [0,1], [0,0,0],
              method='DOP853', rtol=2e-11, atol=2e-13, dense_output=True)
e0 = h.state('I',0,0)['energy']
for t in (s.t, np.linspace(0,1,101)):
    y = s.sol(t)
    ledger = [h.state('I',*y[:2,i])['energy']-e0+y[2,i]
              for i in range(len(t))]
    print(max(abs(np.asarray(ledger))))
```

I did not rerun compiled PDE solves, rebuild MOOSE, or independently validate absent executable/library bytes. Those omissions are appropriate here because the narrowed manuscript uses the identical hash-bound model=1 operator, input decks and raw trajectories, which were checked against the current equations. Nor does this review assert existence, multidimensional crack-path prediction, arbitrary reservoir boundary correctness, phase disappearance, calibration, or a nonuniform unforced discrete-energy theorem; these are correctly outside the claims. The shipped build log reports a 16-page PDF and contains no matched undefined-reference/overfull/underfull warning; I did not perform a fresh full manuscript typesetting review.

Final integrity recheck: the immutable candidate still has the prescribed manifest ID, all 134 payload hashes match, and the payload set has no missing or unlisted files. Required change N-01 is a text-only description of an already verified statistic; it does not require any numerical-source or evidence alteration.

MINOR REVISION
