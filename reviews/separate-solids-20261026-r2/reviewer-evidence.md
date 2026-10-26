# Independent simulated review — numerical evidence and source fidelity

Snapshot: `8bb8f20293fb8382fe451520033bb41e9f90a118c362b03e3a252133f90ab67e`.

## Assessment

The active Model I formulation and its numerical evidence are scientifically coherent within the declared scope: separate constant A/B fracture parameters, one shared motion and damage field, two compressible mobile fluids, three-dimensional material-point checks, and a one-dimensional plane-strain compiled operator. The manuscript appropriately distinguishes material differentiation, homogeneous reference integration, forced spatial operator verification, and physical validation. All numerical claims I checked are supported. I found one minor, readily corrected misdescription in the supplement; it does not require changing equations, numerical sources, raw outputs, or rerunning a PDE.

## REQUIRED

**N-01 — Correct the supplement's constitutive-scope description (minor).** At `SUPPLEMENT.md:107`, “zero-volumetric-elastic-coefficient constitutive example” is inconsistent with the actual example. The volumetric energy tangents are explicitly nonzero, `(2.6,1.8)`, at `sections/verification.tex:45`; the material retains `0.5*bulk[i]*log(F)^2` at `moose_app/src/materials/FourPhaseEnergy1D.C:66`. The manuscript energy at `sections/coupled_theory.tex:125` contains that same storage. What vanishes is the historical density–strain cross-coupling, not the volumetric elastic energy: `moose_app/EQUATION_MAP.md:33` explicitly states this distinction, and the historical witness definition at `references/notes/compressible-energy-compatibility-audit.md:119` distinguishes its positive volumetric coefficient from its independent coupling coefficient. Replace the phrase with “constitutive example with zero density–strain coupling” or simply “the stated constituent-specific constitutive example.” This is a documentation correction, not a numerical defect. The current manuscript and controlling constituent-scope contract, not the historical note, remain scientific authority.

## OPTIONAL

No additional changes are requested. In particular, multidimensional crack propagation, calibration, phase disappearance, open-reservoir variational treatment, and an unforced nonuniform discrete-energy theorem are expressly outside the claims; their absence is not a defect in this scoped contribution.

## Integrity and isolation

I read only the designated snapshot and the explicitly permitted reviewer-isolation protocol. I did not open or list another reviewer's report, a prior round, the live working tree, or an external scientific source. The parent theory used was the packaged exact TeX at revision `b0610a4f520de54bd164d345e6654a8b206ba376`, under the current `references/notes/constituent-scope-contract.md`. This is an independent simulated review, not external peer review.

The initial command `sha256sum <snapshot>/MANIFEST.json` and reading `SNAPSHOT_ID` both returned the declared identifier. An initial full-hash command using the unavailable unqualified `python` failed; I reran it with `/home/jfoster/miniconda3/envs/moose/bin/python`. The payload audit used `json.loads`, SHA-256 of every listed file, and an `os.walk` inventory pruning any `reviews` directory. Its result was:

```
payloads: 134
hash mismatches: 0
listed-but-missing: 0
present-but-unlisted: 0
```

`MANIFEST.json` and `SNAPSHOT_ID` were intentionally self-excluded. No digest-only reviewer-report exclusions were needed. I copied the snapshot to `/tmp/separate-r2-evidence-review` for calculations; no snapshot file was edited.

A recursive JSON digest audit (`/home/jfoster/miniconda3/envs/moose/bin/python /tmp/r2_evidence_audit.py`) resolved nested evidence paths, raw log/CSV records, input/source dictionaries, both figure manifests, the implementation source binding, its framework patch, and all 18 packaged parent-source records. Output:

```
nested_hashes 168
mismatches []
unresolved []
```

Three recorded binary hashes refer to the application executable, application library, and external MOOSE library, which are not shipped. These were identified explicitly rather than claimed verified; the supplement declares the source-only rebuild dependency. The external framework commit is recorded, not independently fetched or verified in this review. The historical `preservation.json` aggregate of 945 files is likewise a recorded upstream-import claim, not a claim that this 134-file packet contains or freshly verifies those files. No additional declared byte-length records needed checking.

## Reproduction commands and outcomes

After inspecting the scripts, I ran the unmodified Python material and ODE computations from the scratch copy with `/home` hidden. Both commands used this exact prefix:

```
bwrap --ro-bind / / --tmpfs /home --tmpfs /opt \
  --ro-bind /home/jfoster/miniconda3/envs/moose /opt/review-python \
  --bind /tmp/separate-r2-evidence-review /tmp/separate-r2-evidence-review \
  --chdir /tmp/separate-r2-evidence-review \
  --setenv PATH /opt/review-python/bin:/usr/bin:/bin \
  /opt/review-python/bin/python
```

The respective suffixes were:

```
validation/check_full_constitutive.py > /tmp/r2-evidence-constitutive.json
validation/homogeneous_reference.py > /tmp/r2-evidence-homogeneous.json
```

The first sandbox setup attempt omitted `--tmpfs /opt` and failed before executing Python; the corrected commands above both exited zero. Optional Git provenance was unavailable in the isolated constitutive replay (Git emitted a `/dev/null` permission diagnostic); this does not alter the scientific calculation. Timestamp, scratch working path, and Git metadata are not original-run provenance. No checker was patched. No compiled PDE was rebuilt or executed.

The audit compared complete constitutive `checks`, `parameters`, `states`, `finite_difference`, `source_sha256`, `scope`, `total`, and `passed` fields: all were exactly equal to the recorded evidence, not merely equal pass counts. Full replay produces all 204 historical records; selecting `I/`, `admissibility/`, and `damage/` yields exactly 119 applicable records, of which 82 are constituent-specific and 37 are shared. All 119 pass; maximum scaled error is `5.566405739121372e-10`. The shared admissibility guards are common pre-model validation, although the archived test invokes them through Model II; their inclusion in the shared count is justified by the code, not by adopting Model II's constitutive results.

The homogeneous replay's entire `results`, `parameters`, and `source_sha256` fields were also exactly equal. In scratch, I additionally ran:

```
/home/jfoster/miniconda3/envs/moose/bin/python validation/summarize_constituent.py > /tmp/r2-evidence-scope-replay.json
cmp validation/evidence/constituent-scope.json /tmp/r2-evidence-scope-replay.json
```

Both exited zero and `cmp` emitted nothing: the current selection artifact is byte-identical.

## Numerical checks against the raw records

The material/CSV recomputation was independently assembled in `/tmp/r2_evidence_audit.py`, rather than invoking the compiled runners. I inspected their definitions to use the correct reference masses, quadrature, endpoint convention, and observable normalization.

- **Homogeneous reference** (`sections/verification.tex:94`, `validation/homogeneous_reference.py:95`): time-one extent `5.265197524434686e-05`, damage `0.08128061680180863`, equivalent pressure `0.19458545150166365`; energies `0.46383083811388337` and `0.45312841734199844`. The integrated dissipation is `0.010702420771894722`, producing the stated endpoint ledger defect `9.787309851461146e-15`. The 101-state maximum mass defect is `4.440892098500626e-16`; minimum phase fraction is approximately `0.2`. All manuscript rounding is supported.
- **Independent backward Euler** (`sections/verification.tex:120`): endpoint state errors for 20/40/80/160 steps are `3.260637123653951e-4`, `1.5135913122934472e-4`, `7.265858270865018e-5`, and `3.556212375538061e-5`. Recomputed base-two error ratios give `1.1071781794`, `1.0587705834`, `1.0307917407`. The constituent-only plot selects these Model I data and was visually inspected; it has no active Model II curve.
- **Compiled homogeneous endpoints** (`sections/verification.tex:153`, raw `hom1n20.csv`, `hom1n40.csv`, `hom1n80.csv`): extent is reconstructed as `(M_A0-m_A)/1.35`, and damage is read from its physical endpoint. Maximum discrepancies from independent backward Euler are `1.2685707519166645e-15`, `1.1102230246251565e-16`, and `3.9544241362335364e-16`. The maximum endpoint mass defect is `2.353672812205332e-14`, supporting the printed bounds. Roundoff-level summation-order differences in an individual intermediate mass defect do not affect that maximum or any claim.
- **Spatial MMS** (`sections/verification.tex:177`): raw final CSV displacement errors are `2.6039716249504e-4`, `6.5098563458661e-5`, `1.6274569140977e-5`, with last order `2.0000063581`. Damage errors are `1.7459343984041e-3`, `4.3817621863728e-4`, `1.0959607565113e-4`, with last order `1.9993150462`. Gas/water final mass errors are `3.8402452508595e-8` and `5.0204193598546e-8`, with last orders `0.6440936251` and `0.7283180667`. The manuscript correctly does not call these fluid results second-order convergence. I also recomputed both solid-mass and both fluid-pressure error sequences from the CSVs and matched the selected evidence.
- **Jacobian** (`sections/verification.tex:149`): parsing the raw Model I PETSc log gives relative Frobenius discrepancies `1.26355e-08` and `1.2654e-08`, below `2e-6` and consistent with the conservative printed upper bound `1.266e-8`. This independently verifies the reported log values, not a newly assembled matrix.
- **Material probe** (`moose_app/src/materials/FourPhaseEnergy1D.C:41`, `validation/moose/check_material_and_bounds.py:25`): recomputing two-point quadrature for `d=0.2+0.1X`, `q=(0.1,0,0)`, fixed stretch 1.35 and the stated reference masses reproduces all 12 compiled energy, stress, mass-potential, damage, microstress, and fraction-residual comparisons. Maximum absolute discrepancy is `4.746203430272544e-15`, well below `2e-11`.
- **No healing** (`sections/verification.tex:202`): positive-time unloading CSV rows at `0.025,0.05,0.075,0.1` all retain damage `0.3`. The documented `t=0` postprocessor placeholders were not treated as physical initial states. Initial data are specified by the input deck.

## Equation/operator and parent-source assessment

The material energy in `moose_app/src/materials/FourPhaseEnergy1D.C:57` retains separate constant `G_A=0.7`, `G_B=1.1`, and lengths `0.18,0.27`. Its Model I composition derivatives vanish. Its crack term is `J phi_s h_s`, not a common-solid mass-weighted replacement. The reference stress retains `phi_s(h_s-z h_{s,z})`, the reference microstress is `phi_s h_{s,z}` in 1D, and the fraction residual includes `+h_s`. These are the reduced derivatives of manuscript equations (9), (10), (43), and (44), including the deformation-dependent gradient metric. The apparent direct fracture cancellation in the chemical potential does not suppress its fraction-equilibrium effect.

I checked the 18-row kernel against the manuscript and equation map. It retains distinct gas/water inertia and relative transport, source momentum in the total acceleration form, the transfer equation `tau_t=v_S^2/2`, and fluid kinetic offsets in reaction affinity. Its total-momentum row is the sum of phase equations, with mass-conserving source coefficients removing the common gradient-tau term but not the source-weighted velocities. The symbolic MMS generator differentiates the scalar energy independently of the material's hand-coded analytic derivatives. The MMS uses forced algebraic as well as differential rows, so it is properly described as an interior-operator test and not an unforced equilibrium or boundary-work proof. The volume-closure row is unscaled in the code as documented by the equation map; this does not expand the claimed discretization properties.

The packaged parent checks included its mass-weighted stored energy and positive insertion work (`references/parent-theory/sections/virtual_power_derivation.tex:65`), capillary derivative (`:465`), phase pressure/fraction restrictions (`references/parent-theory/sections/multicomponent_solids.tex:2310`, `:2440`), transfer-work recovery and reference normalization (`:2863`, `:2880`), and scalar-distension restriction (`:5911`). The candidate retains these normalization and measure distinctions. Its capillary moving-domain and phase-following fluid density-work corrections are identified as corrections, not silently attributed to the printed parent. The constitutive family is declared illustrative and supplies its own nonzero reference elastic tangents rather than misidentifying the parent's transformed stress modulus.

## Rendered-manuscript checks

I used `pdftotext -layout build/main.pdf /tmp/r2-evidence-paper.txt`, then `/home/jfoster/miniconda3/envs/moose/bin/python /tmp/r2_presentation_audit.py`. The script expanded `\\input` in source order, counted numbered equation/align rows, and checked labels against the supplied auxiliary file and printed PDF tags. Result: 57 numbered equations, 57 auxiliary labels, zero numbering mismatches, printed tags exactly `1..57`. Citation auditing with optional-argument support found six cited keys, no missing keys, and no uncited bibliography entries. The PDF contains no `??`. Searching `build/main.log` for warnings, missing characters, undefined references, and over/underfull boxes returned no matches. Figure 1 is first cited on page 13 and captioned on page 14; this is not a material float-delay problem.

## Limits and final integrity recheck

This review verifies the retained records, scientific source correspondence, Python reference calculations, and statistical extraction. It does not independently recreate the original compiled executable, rerun PETSc, establish existence or global ellipticity, certify arbitrary-platform builds, or infer physical validation. These limits match the manuscript's stated claims rather than requiring an enlarged study.

After writing this report, the immutable snapshot was rechecked against all manifest entries and its identifier: 134 payloads, zero mismatches, zero missing, zero unlisted, manifest digest still `8bb8f20293fb8382fe451520033bb41e9f90a118c362b03e3a252133f90ab67e`. The report was reread to verify a single terminal verdict.

MINOR REVISION
