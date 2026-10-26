# Independent simulated scientific review — numerical evidence seat

Snapshot: `1708fe96a5e171840f77b4db5cd308efc985ffe10c852a818a0e1e08ff06da2c`

## Recommendation and scope

The manuscript is ready within its expressly limited scope: a theoretical separate-solid fracture extension with local constitutive verification, an independently integrated homogeneous reduction, and recorded compiled one-dimensional plane-strain operator evidence. I found no required scientific or evidence correction. This is not a recommendation that the implementation is a multidimensional fracture predictor or a calibrated material model.

The scientific authority used was the packaged candidate TeX, the exact parent source closure, and `references/notes/constituent-scope-contract.md:1`. Separate A/B fracture contributions, separate gas/water phases, common skeleton motion, and one common damage field are consistently retained. Model I is the active branch. Model II artifacts are archival and were not counted toward the paper's active results.

## Isolation statement

I read scientific material only inside the named frozen snapshot or an unchanged-content scratch copy at `/tmp/r3-evidence-review`. I also read the explicitly permitted reviewer-isolation protocol. I did not read live project sources, prior-round reports, other reviewers' work, external sources, or other agents. I did not list the round's report directory or sibling rounds. Snapshot traversal pruned directories named `reviews`; the manifest contains no reviewer-report payload requiring a digest-only exclusion. No accidental report exposure occurred.

All execution was in `/tmp`; the only project write was this report. No compiled PDE, MOOSE build, or compiled checker was rerun. The Python checker was inspected first: its only repository probe is `git rev-parse HEAD` in its own root, which became unavailable in the non-Git scratch copy. It has no absolute live scientific-input probe. No source adaptation or monkey-patching was needed. Scratch copies initially inherited read-only file modes, so input-generator attempts failed with `PermissionError`; making only the scratch tree user-writable allowed successful unchanged-script replay. This was not a scientific failure or a frozen-source change.

## Integrity and provenance

**N1 — SATISFIED: frozen and nested provenance.** Locations: `MANIFEST.json:1`, `SNAPSHOT_ID:1`, `provenance/parent-theory.json:1`, `validation/moose/evidence/manifest.json:1`, `validation/moose/evidence/implementation-binding.json:1`, `validation/evidence/constituent-scope.json:1`, and both `validation/evidence/*-figure.json:1` records.

Initial and final commands:

```text
python3 /tmp/r3-evidence-integrity.py
python3 /tmp/r3-evidence-nested.py
```

The first independently hashes the manifest and every listed payload, then walks the snapshot with report directories pruned to compare present paths against manifest keys. It excludes only `MANIFEST.json` and `SNAPSHOT_ID` from the unlisted classification. Output at both boundaries:

```text
manifest_sha256: 1708fe96a5e171840f77b4db5cd308efc985ffe10c852a818a0e1e08ff06da2c
expected_manifest_matches: true
SNAPSHOT_ID_matches: true
payload_count: 134
hash_mismatches: []
listed_but_missing: []
present_but_unlisted: []
self_excluded_metadata: [MANIFEST.json, SNAPSHOT_ID]
```

The second checks the compiled evidence manifest, implementation source binding and framework patch, constitutive sources, scope input/source/raw maps, every per-run CSV/log binding (including archival Model II), the 18 parent files, both figure input/script/output records, the homogeneous source hash, and four parent hashes printed in the compatibility audit. Output:

```text
nested digest references 168 mismatches [] missing []
```

The snapshot has no embedded supplement archive or declared byte-length fields requiring another container/size audit. No binary simulation container is shipped; the raw numerical artifacts here are CSVs and logs, not exported substitutes for a shipped Exodus/HDF5 field container.

Explicit provenance limitations: `implementation-binding.json` also records application-executable, application-library and framework-library hashes whose binaries are not shipped; these are historical identifiers, not independently rehashed executable evidence. `SUPPLEMENT.md:65` explicitly requires an external framework and rebuild. The preserved 945-file import count in `validation/moose/evidence/preservation.json:1` is a historical preservation assertion, not a claim that this 134-file packet contains 945 files. The prior-report digest mentioned at `references/notes/capillary-moving-domain-correction.md:58` has no corresponding report payload and was not independently verifiable; I did not seek the excluded report. These are outside the current scientific payload's missing-file classification. The packaged framework patch changes the premake precheck, not an application equation. No stale digest contradicting shipped bytes was found.

## Scientific and numerical assessment

**N2 — SATISFIED: the 119-check claim is correctly delimited and reproducible.** Locations: `sections/verification.tex:10`, `validation/check_full_constitutive.py:39`, `validation/check_full_constitutive.py:130`, `validation/check_full_constitutive.py:201`, `validation/summarize_constituent.py:19`.

Commands, with working directory `/tmp/r3-evidence-review`:

```text
/home/jfoster/miniconda3/envs/moose/bin/python validation/check_full_constitutive.py > /tmp/r3-evidence-constitutive.json
python3 validation/summarize_constituent.py > /tmp/r3-evidence-summary.json
```

The entire 204-record constitutive array reproduced exactly, not merely its pass count. States, parameters, finite-difference settings and scientific source hashes also match. Differences are confined to timestamp, working directory, unavailable Git revision, Python version and NumPy version. Selecting Model I plus shared admissibility/damage records gives 82 + 37 = 119 applicable checks, all passing, with maximum scaled error `5.566405739121372e-10`, correctly printed as `5.57e-10`. The scope summary reproduces byte-for-byte.

The checks differentiate the actual scalar energy at three nondiagonal nonunit-J states, including independent mass/fraction and gradient arguments. They also exercise fixed-transported-weight action derivatives, frame transformations, scalar distension, nonzero metric contributions and the tensor pressure-path correction. The relative-flow power check uses equilibrated pressures and fractions, nonzero relative motion, conversion and damage, rather than substituting an arbitrary inconsistent pressure state. The 37 shared checks are bounds/admissibility checks, not 37 additional independent PDE validations; the manuscript does not claim otherwise. The five rejection cases call the common validation path via the archival model argument; inspection confirms that validation is model-independent.

**N3 — SATISFIED: homogeneous solution and energy/mass statistics.** Locations: `sections/verification.tex:33`, `sections/verification.tex:89`, `sections/verification.tex:115`, `validation/homogeneous_reference.py:41`, `validation/homogeneous_reference.py:91`, `validation/evidence/homogeneous-reference.json:1`.

Command:

```text
/home/jfoster/miniconda3/envs/moose/bin/python validation/homogeneous_reference.py > /tmp/r3-evidence-homogeneous.json
```

The complete homogeneous JSON record reproduced exactly. The active result is extent `5.265197524434686e-05`, damage `0.08128061680180863`, pressure `0.19458545150166365`, initial energy `0.46383083811388337`, final energy `0.45312841734199844`, and integrated dissipation `0.010702420771894722`. Recombining the last three gives the reported `9.787309851461146e-15` energy-ledger defect. The reference mass defect is `4.440892098500626e-16`; the minimum sampled fraction is approximately 0.2. The 20/40/80/160-step endpoint errors give orders `1.1071781794`, `1.0587705834`, `1.0307917407`. Table 1 and the first-order statement are supported.

The reduction is compatible with the declared fixed homogeneous deformation and zero velocities. It is not evidence for spatial convergence. Its reaction extent can reverse sign in rate during evolution; the signed reversible kinetic law allows that, and no monotonic-extent claim is made. A positive final extent is consistent with the recorded trajectory.

**N4 — SATISFIED: recorded compiled statistics agree with raw outputs.** Locations: `sections/verification.tex:145`, `sections/verification.tex:153`, `sections/verification.tex:170`, `sections/verification.tex:193`, `validation/moose/evidence/material1.csv:2`, the final records of `hom1n20.csv:22`, `hom1n40.csv:42`, `hom1n80.csv:82`, and `mms1n4.csv:12`, `mms1n8.csv:12`, `mms1n16.csv:12`.

Command:

```text
/home/jfoster/miniconda3/envs/moose/bin/python /tmp/r3-evidence-raw.py
```

This reviewer-written scratch calculation reads the original CSV values, extracts Jacobian discrepancies from the original log, reconstructs initial masses from the printed EOS/parameters, and evaluates the material quadrature directly from the printed energy. It does not import the supplied material derivative functions or run the compiled solver.

Reconstructed initial reference masses are `[0.8262, 1.0293750000000002, 0.25633333333333336, 0.4383125]`. Compiled-versus-independent backward-Euler endpoint maximum defects for 20/40/80 steps are respectively `1.2685707519166645e-15`, `1.1102230246251565e-16`, and `3.9544241362335364e-16`. Maximum endpoint total-mass defect is `2.353672812205332e-14`, supporting the printed `2.4e-14`. The middle run differs from its stored defect by about one floating-point summation ulp in my independently ordered arithmetic; this does not affect the maximum or any conclusion.

Raw manufactured errors and last orders are:

- Displacement: `2.6039716249504e-4`, `6.5098563458661e-5`, `1.6274569140977e-5`; last order `2.0000063581`.
- Damage: `1.7459343984041e-3`, `4.3817621863728e-4`, `1.0959607565113e-4`; last order `1.9993150462`.
- Gas mass: final error `3.8402452508595e-8`, last order `0.6440936251`.
- Water mass: final error `5.0204193598546e-8`, last order `0.7283180667`.

These support Table 2 and the explicitly cautious fluid-mass discussion. They do not justify a second-order fluid-mass assertion or identify the limiting error mechanism, neither of which is claimed.

The raw Jacobian log contains discrepancies `1.26355e-8` and `1.2654e-8`, both below the printed upper bound `1.266e-8` and test tolerance `2e-6`.

At the two Gauss points with `d=0.2+0.1X`, my independent quadrature gives energy `0.500420997296837`, Piola component `0.2523637871104484`, damage force `0.5408688674223588`, and microstress `0.0083`. All twelve material probe quantities, including four chemical potentials and four fraction residuals, agree with raw CSV values within `3.677613769070831e-15`, far below `2e-11`. In particular the metric contribution and both constituent fracture weights are present.

The unloading CSV has four positive-time states, all with damage exactly 0.3. I excluded ordinary time-zero postprocessor placeholders as instructed by `validation/README.md:114` and `SUPPLEMENT.md:96`; the material probe is different because its named probe postprocessors explicitly execute at INITIAL. Logs contain the expected converged-step markers: 20/40/80 for homogeneous runs, 10 each for MMS runs, one Jacobian run step, and four unloading steps. No `DIVERGED`, `ERROR` or `Exception` marker was found in these active raw logs. The material-only run correctly has zero solved timesteps.

**N5 — SATISFIED: equations, implementation and generated test inputs align.** Locations: `sections/coupled_theory.tex:120`, `sections/coupled_theory.tex:230`, `sections/coupled_theory.tex:333`, `sections/coupled_theory.tex:639`, `moose_app/src/materials/FourPhaseEnergy1D.C:47`, `moose_app/src/kernels/FourPhaseRow1D.C:39`, `validation/moose/generate_mms.py:23`, `moose_app/EQUATION_MAP.md:16`.

The material's active branch uses distinct constant toughness/length/degradation values, separate solid masses and fractions, `z=d_X/F`, and phase-volume crack storage. Its deformation derivative includes both volume and metric terms; mass potentials cancel the explicit `h/rho` insertion term while fraction residuals retain the fracture pressure. These agree with Eqs. (9), (16), (43) and (44). Gas and water retain separate density/pressure and velocity paths.

The 18-row kernel retains total conversion momentum, fluid advection/inertia, separate fluid mass fluxes, fraction restrictions, fluid pressure auxiliaries, the normalized transfer-potential rate, aggregate damage microforce, and fluid kinetic conversion offsets. Parent `multicomponent_solids.tex:2854` and `:2870` support the retained transfer recovery/normalization; the candidate explicitly identifies its additional capillary/thermal power corrections rather than silently treating them as verbatim parent equations. I found no constitutive/source mismatch in the numerical paths reviewed.

SymPy constructs the MMS loads by differentiating the complete scalar energy, independently of the hand-coded material derivatives. The forcing deliberately exercises off-equilibrium algebraic rows and nonzero relative velocities; it is an operator test, not an unforced physical trajectory. Prescribed MMS boundary values do not certify a reservoir work ensemble. The manuscript clearly distinguishes these matters at `sections/verification.tex:161` and `:200`.

Commands in the writable scratch tree:

```text
/home/jfoster/miniconda3/envs/moose/bin/python validation/moose/generate_homogeneous.py
/home/jfoster/miniconda3/envs/moose/bin/python validation/moose/generate_mms.py
```

Both exit successfully after the scratch mode correction. Hash comparisons show all four regenerated homogeneous/MMS decks, active and archival, byte-identical to their manifest-bound originals. No numerical operator was altered to obtain agreement.

## Rendered presentation

**N6 — SATISFIED: equation, citation and figure consistency.** Locations: `main.tex:29`, `sections/verification.tex:122`, `build/main.pdf`, `build/main.log`, `build/main.aux`, `all.bib`.

Command:

```text
pdftotext -layout build/main.pdf /tmp/r3-evidence-paper.txt
```

I recursively expanded `\input` at its source position, counted numbered equation/align rows, and compared all label numbers against the packaged auxiliary file. There are 57 numbered equations and 57 equation labels; the source map equals the auxiliary map. Extracted printed equation tags are monotonically 1 through 57 with no gaps. All six source citation keys exist in the bibliography and all six bibliography entries are cited. The 16-page PDF has no `??`; its log has no warnings, undefined references, missing-character messages or overfull boxes. Figure 1 is first cited on page 13 and appears on page 14, an ordinary one-page float placement. Visual inspection of the constituent convergence PNG confirms the single active-model curve, appropriate axes, legend and first-order guide. Its input/script/output digest chain is verified above.

## Required revisions

None identified.

## Optional revisions

None requested. Future multidimensional implementation, calibrated crack-path studies, phase appearance/disappearance and nonuniform unforced discrete energy analysis would expand the work, but they are explicitly outside its current claims and are not conditions of this recommendation.

## Review limitations and final integrity

This is an independent simulated review, not an external journal referee report. I reproduced Python material-point and homogeneous calculations, generated decks, and derived statistics from recorded compiled outputs. I did not independently rebuild or rerun the compiled application, establish a multidimensional PDE result, verify the historical executable binaries, or certify physical calibration. Digest consistency establishes packet integrity, not independent proof of the original run's execution history. The narrow numerical evidence nevertheless supports what the manuscript actually claims.

After writing this report, I reread this exact report path, checked that its terminal verdict occurs exactly once, reran the 134-payload frozen-surface audit and the 168-reference nested audit, and confirmed the unchanged snapshot ID and empty mismatch/missing/unlisted classes.

ACCEPT
