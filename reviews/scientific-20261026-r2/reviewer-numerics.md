# Independent scientific review — numerical verification and source fidelity

Reviewer identity: fresh simulated reviewer, numerics seat; 2026-10-26. This is a substantive independent review, not a digest-only certification or an editorial review.

Snapshot: `reviews/scientific-20261026-r2/snapshot`, SHA-256 of `MANIFEST.json`:
`cb5322f777d0730cf4008588cb4c626c51209286b90b1a84cf62c9d690d77815`.

## Scope, independence, and overall readiness

I find the frozen manuscript scientifically ready within its expressly limited scope: three-dimensional constitutive identities and a compiled full-dynamic one-dimensional plane-strain, C=0, four-positive-phase witness for both shared-damage constructions. This is not an endorsement of calibrated fracture prediction, phase appearance, arbitrary constitutive families, general reservoir actions, or a multidimensional cracking implementation.

I read the specified reviewer-isolation protocol. Scientific inputs came only from the named immutable snapshot. I did not list the enclosing round, read another reviewer report, inspect another round, read live scientific files, or visit sibling projects. No agents were spawned. The only project write is this report. Scratch copies, generated evidence, and review scripts are under `/tmp/reviewer-numerics-r2`. External installed MOOSE, Conda, and TeX were used solely as toolchain dependencies. Their access did not provide external scientific inputs.

The frozen governing manuscript was distinguished from the expressly historical derivation notes. The controlling parent `main.tex`, `defs.tex`, and relevant governing includes were inspected directly, not inferred from a summary. Existing source-fidelity status statements were not treated as an independent proof.

## N-01 — REQUIRED items

None identified for the declared manuscript and implementation scope. The conclusions below distinguish checks actually executed from artifact/source inspection. Successful numerical checks are not being promoted to mathematical existence, stability, calibration, or physical validation.

## N-02 — Integrity and nested provenance: passed

First executed `python3 /tmp/reviewer-numerics-r2/verify.py`, which reads the manifest, hashes every listed payload, and traverses the snapshot with `reviews` pruned before enumeration. Its integrity output was:

```
manifest cb5322f777d0730cf4008588cb4c626c51209286b90b1a84cf62c9d690d77815
listed 127
mismatched []
missing []
unlisted ['MANIFEST.json', 'SNAPSHOT_ID']
digest-only []
```

The two unlisted files are the expected self-excluded metadata, not defects. There were no report-directory payloads requiring a digest-only exclusion.

A separate Python SHA-256 sweep checked 132 nested assertions: all 44 entries of `validation/moose/evidence/manifest.json`; 18 parent-source provenance entries; six full-constitutive source bindings; 22 implementation source bindings; the homogeneous generator hash; figure input, generator, and both output hashes; the framework patch hash; and both raw-log and CSV hashes for each of 18 compiled runs. Output: `Nested checks passed 132`. Four inline parent-source hashes in `references/notes/compressible-energy-compatibility-audit.md:55` also matched. The installed external framework library matched the recorded hash, and `git -C /home/jfoster/.local/moose rev-parse HEAD` returned the required `abafb58b67a6037c6723ffeb19647c84484466da`.

There were no contradictory shipped digest surfaces, embedded supplement archives, declared byte-length fields, or Exodus/HDF5/netCDF result containers in this packet. The historical executable and application-library hashes refer to deliberately unshipped products marked `rebuild_required`; I rebuilt rather than claiming those binaries were supplied. The legacy preservation counts are historical metadata, not independently replayable claims from this selected packet.

## N-03 — Source fidelity and scientific formulation: satisfactory

Specific source comparisons and checks:

- `references/parent-theory/sections/virtual_power_derivation.tex:70` defines transported mass storage, positive recipient-storage insertion work, and the phase-reference constraints. The candidate preserves those conventions in `sections/coupled_theory.tex:160`–242, equations (14)–(21). In particular, the action-density derivatives hold mass weights fixed; they are not derivatives of a second mass-weighted density. The reduced mass-coordinate derivatives are separately identified in equations (45)–(46).
- The parent transfer-work normalization and resulting `D_S tau = |v_S|^2/2` appear in `references/parent-theory/sections/multicomponent_solids.tex:2830`–2937. The candidate equation (21) uses this normalization, not an inherited alternative containing a solid free-energy term. Fluid kinetic offsets survive in the reaction affinity and the compiled row 17.
- The parent scalar-distension restriction is a trace condition (`references/parent-theory/sections/multicomponent_solids.tex:5856`–5943), not unrestricted tensor-distension equality. Candidate equations (4), (23), and (41) retain separate intrinsic compression and do not set `a_s=J` at finite grain modulus. The explicit energy is an admissible local illustrative family, not a claimed global stability theorem.
- Models I and II, equations (10)–(13), have one shared damage balance. Model II uses `(phi_A+phi_B)h`, not two copies of a common-solid fracture energy. The toughness, length, and degradation composition derivatives enter the mass potentials. Fraction-equilibrium cancellation of composition contributions does not erase their reaction power.
- Current-gradient storage produces both microstress and the metric term `-z tensor xi` in equation (22). It also produces the pressure-path tensor correction (55); a scalar-only Biot substitution would not be equivalent. The actual numerical material retains these chains.
- The capillary shape-derivative correction and conservative interfacial storage are explicit at `sections/coupled_theory.tex:272`–295 and 385–410, equations (24)–(25), (32). Comparison with the printed parent energy balance at `references/parent-theory/sections/multicomponent_solids.tex:975`–1080 confirms these are declared corrections, not falsely attributed verbatim parent formulas. Phase-following fluid intrinsic-density work, reversible fraction-interaction power, and the half-factor in conservative kinetic conversion are retained in equations (30)–(36).
- Full dynamics, positive drag, reaction dissipation, irreversible damage with an upper bound, and the closed-boundary energy balance are mutually consistent at the displayed level. The discarded-acceleration warning at `sections/coupled_theory.tex:711` correctly prevents interpreting a selectively truncated reacting Darcy system as the same energy theorem.

The code-to-equation map `moose_app/EQUATION_MAP.md:16` agrees with inspection of `moose_app/src/kernels/FourPhaseRow1D.C:46` and `moose_app/src/materials/FourPhaseEnergy1D.C:45`. The total-momentum row retains `J sum(c_i v_i)` and relative fluid advection. The material computes the complete reduced energy and its analytic derivatives using AD-valued quantities. Pressure auxiliaries avoid taking constitutive gradients twice. Multiplication/scaling of algebraic rows does not change the stated pointwise continuum constraints; it is not evidence of a general stable mixed discretization, which is not claimed.

## N-04 — Executed independent replay and scalar reconstruction: passed

I inspected the Python runners and generators before execution. The constitutive and homogeneous scripts have no required external scientific-source probe. Git revision discovery is metadata only. The packet was copied without changing source bytes, then made writable in scratch; its original read-only permissions initially prevented Git initialization. No scientific code was patched.

The isolated runner used this command prefix, with the final command substituted as listed below:

```bash
bwrap --ro-bind / / --dev /dev --proc /proc --tmpfs /home \
  --ro-bind /home/jfoster/miniconda3 /home/jfoster/miniconda3 \
  --ro-bind /home/jfoster/.local/moose /home/jfoster/.local/moose \
  --bind /tmp/reviewer-numerics-r2 /tmp/reviewer-numerics-r2 \
  --setenv TMPDIR /tmp/reviewer-numerics-r2/tmp \
  --chdir /tmp/reviewer-numerics-r2/packet COMMAND
```

The Python-only initial calls omitted the unnecessary framework bind. One initial constitutive call lacked `--dev /dev`, so optional Git metadata discovery emitted a `/dev/null` error and recorded revision unavailable; the scientific computation succeeded unchanged. Later commands supplied the device mount. This metadata difference is not a source or scientific-input defect.

Executed commands and outcomes:

1. `.../envs/moose/bin/python validation/check_full_constitutive.py`: 204/204 checks pass. Every complete check record, state, parameter record, finite-difference definition, and scientific source binding agrees exactly with frozen evidence. Maximum scaled derivative error: `5.566405739121372e-10`, against `3e-7`. This is reproduction of the complete result, not merely the pass total.
2. `.../envs/moose/bin/python validation/homogeneous_reference.py --output /tmp/reviewer-numerics-r2/homogeneous-replay.json`: the entire parsed JSON agrees exactly with `validation/evidence/homogeneous-reference.json`. This includes final fractions, pressure, accumulated dissipation, energy/mass defects, every backward-Euler endpoint and order, parameters, and source hash.
3. Independent reviewer scalar assembly (`.../envs/moose/bin/python /tmp/reviewer-numerics-r2/scalars.py`) reconstructed `J`, `F^{-T}q`, intrinsic densities, phase crack energies, and total scalar energy directly from all six recorded state/model combinations and printed laws. Jacobians were `1.18912`, `1.228528`, and `1.267896`. Energies for Model I were `2.7259923298497073`, `0.7292981934367316`, `2.016656678280419`; for Model II, `2.7234536690442255`, `0.7384811694410001`, `2.0422878534697917`. Maximum disagreement with the supplied scalar-energy implementation was `4.44e-16`.
4. Initialized only the scratch Git root, linked `.agent-runtime/moose` to the pinned installed framework, then ran unchanged `bash moose_app/build.sh`. Exit 0: application compiled and linked against the read-only prebuilt framework. An initial read-only `/tmp` jobserver warning was nonfatal; scratch `TMPDIR` was set for subsequent runs. No framework modifications occurred.
5. `.../envs/moose/bin/python validation/moose/run_checks.py`: exit 0, all 14 runs successful: six homogeneous, six spatial MMS, and two assembled-Jacobian runs.
6. `.../envs/moose/bin/python validation/moose/check_material_and_bounds.py`: exit 0, both compiled material probes and both active no-healing tests successful. Maximum material absolute defects were `4.746203430272544e-15` and `4.107825191113079e-15`; both unloading solutions retained damage `0.3` exactly.
7. Ran both unchanged input generators in scratch. The two homogeneous and two MMS deck hashes match the frozen decks exactly. The material/bounds runner also regenerated its four decks with exact frozen hash agreement. Thus all eight generated input decks agree, not just their selected parameters.

`python3 /tmp/reviewer-numerics-r2/compare_compiled.py` compared complete scientific summary structures and every cell of every raw CSV history, including all output fields and times. All 18 histories match numerically exactly (7,016 numeric cells). Homogeneous histories have 21, 41, and 81 rows per model; each MMS has 11; each Jacobian has two; material probes have one row and 31 columns; unloading has five rows. Other histories have 19 columns. Complete compiled `checks` and `manufactured` structures agree exactly; the 42 numerical entries in homogeneous summary records differ by at most `4.44e-16`, due to the independently recomputed Python reference. All material/bounds scientific records agree exactly. New paths, log hashes, and execution metadata naturally differ and were not mistaken for scientific discrepancies. The documented time-zero average placeholders were compared as records, not interpreted as physical zero-mass initial states.

## N-05 — Numerical claims and limitations: supported

The numerical values in `sections/verification.tex:19`–31 and 89–119 are supported by actual execution, not only stored evidence. Model I/II endpoint extent and damage are respectively `(5.265197524434686e-5, 0.08128061680180863)` and `(8.840375377932132e-5, 0.07729764131116375)`. Energy defects are `9.787309851461146e-15` and `9.13852327144582e-15`; maximum homogeneous reference mass defect is `4.440892098500626e-16`. Orders reproduce as `(1.107178,1.058771,1.030792)` and `(1.122074,1.066956,1.035082)`.

The compiled claims at `sections/verification.tex:143`–161 are supported: maximum assembled-Jacobian relative Frobenius discrepancy `1.27483e-8`; maximum independent-BE endpoint discrepancy `4.290784307720008e-15`; endpoint mass defect `4.3520742565306136e-14`. These are correctly rounded in the text.

For the spatial table (`sections/verification.tex:173`–198), raw CSV reconstruction gives final displacement orders `2.00000636` and `2.00000672`; damage orders `1.99931505` and `1.99941720`. The final gas-mass errors are `3.84024525e-8` and `4.01786367e-8`, with final orders about `0.6441` and `0.6350`. Water errors are `5.02041936e-8` and `5.25740752e-8`, with orders about `0.7283` and `0.7251`. The manuscript properly declines to infer second-order fluid-mass convergence or an identified limiting error from this fixed-time-step sequence.

MMS loads were inspected at `validation/moose/generate_mms.py:24`–58: they differentiate a scalar energy independently of the hand-coded material derivatives and exercise all 18 residual rows, including nonzero relative velocities, transfer gradient, damage gradient, reaction, and deformation. Forced algebraic and boundary data are not an unforced physical trajectory. The homogeneous test independently supplies the physical reaction/damage reduction, while the unloading test exercises an active lower bound. This triangulation is proportionate to the explicitly limited implementation claim.

## N-06 — Document and rendered-equation checks: passed

Source expansion in actual `main.tex` input order counted 60 numbered equations; all 60 label numbers agree with `build/main.aux`. `pdftotext -layout build/main.pdf /tmp/reviewer-numerics-r2/pdf.txt` confirms actual printed equation tags run monotonically 1–60. A prose line ending in the cross-reference `(8)` was excluded after direct inspection, rather than erroneously treating it as an extra equation. Both directions of the citation-key audit are clean: no missing bibliography keys and no uncited bibliography entries.

Executed `latexmk -lualatex -outdir=/tmp/reviewer-numerics-r2/latex-build main.tex` in scratch: exit 0, 15-page PDF. Frozen and rebuilt final logs have no unresolved references/citations, missing-character diagnostics, or overfull boxes; extracted frozen PDF has no `??`. Figure 1 is first cited on page 12 and appears on page 13, an acceptable one-page deferral. The figure manifest and source dataset hashes match. This was a source/text/build diagnostic audit, not a claim of exhaustive visual typography inspection.

## N-07 — OPTIONAL regression-harness strengthening

At `validation/moose/run_checks.py:42`–45, the spatial pass assertion requires the finest displacement/damage error to be less than one third of the coarsest error across two refinements. That is a useful smoke test but weaker than the observed near-second-order results. Consider also asserting a reasonable last-order interval for these two explicitly claimed fields, and retaining all-field raw-history comparisons in future regression checks. This would make a future degradation harder to miss; it does not invalidate the current exact raw-data reconstruction or the reported convergence. Do not add an unjustified second-order fluid-mass assertion.

## Limits and final integrity

No fresh-framework build, alternate architecture, arbitrary constitutive implementation, physical calibration, shock test, multidimensional crack propagation, phase disappearance, or nonuniform unforced discrete-energy test was performed. These remain explicitly outside the manuscript's verified claims. The supplied full-dynamic formulation and the tested 1D branch should not be extrapolated to those claims.

After writing this report, the same frozen-surface verifier is rerun and the report is checked for a single terminal verdict. The final check confirms the manifest and all 127 payload hashes remain unchanged, with zero mismatches or missing files and only the two expected self-excluded metadata files.

ACCEPT
