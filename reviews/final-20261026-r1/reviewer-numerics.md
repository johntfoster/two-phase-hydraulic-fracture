# Independent simulated scientific review — numerical verification and source fidelity

## Identity, independence and scope

Reviewer seat: **N**, fresh independent simulated scientific reviewer. Review date: 2026-10-26. Sole scientific input: the frozen `final-20261026-r1/snapshot` supplied for this seat. Declared and independently verified snapshot identifier:

`c2a61dd3eb195abb62c93161cf079028088f35066a4b87820cf570df71a7bf19`

I read the reviewer-isolation protocol and did not read, list or traverse any other review report, round, live scientific working tree or sibling project. I did not spawn another agent. Access outside the snapshot was confined to the required isolation instructions, installed computational dependencies, my own `/tmp/final-r1-numerics` scratch extraction, and this exact report path. The installed MOOSE framework was inspected as a dependency and mounted read-only for compilation and execution. No prior reviewer finding or verdict was consulted. Historical status statements within the supplied scientific documentation were not used as evidence of acceptance.

The reviewed claim is three-dimensional constitutive identities and a **full-dynamic, positive-active-phase, one-dimensional plane-strain C=0 elastic implementation**, for both shared-damage Models I and II. It is not calibrated multidimensional cracking, phase appearance, arbitrary reservoir action, or a nonuniform unforced discrete-energy theorem.

## Overall scientific assessment

The manuscript is scientifically ready within that expressly bounded scope. I found no required scientific correction. The energy derivatives, retained conversion momentum, reaction affinity, transported crack metric, and numerical claims agree with the shipped implementation and independently reconstructed evidence. This conclusion includes fresh execution, not only inspection of archived pass flags.

The evidence appropriately separates local constitutive checks, a homogeneous coupled reduction, forced spatial-operator verification, and physical validation. In particular, the manuscript does not promote the fluid-mass fixed-time-step sequence into a second-order spatial claim or the forced MMS into an unforced energy-decay result (`sections/verification.tex:169`, `:201`). The scalar-distension and constitutive qualifications also prevent an unsupported claim of unrestricted tensor distension or globally elliptic/calibrated fracture behavior (`sections/coupled_theory.tex:259`, `:528`).

## Required items

**None identified.**

## Optional comments

### N01 — OPTIONAL: separate reproduction from archival packaging

Location: `moose_app/README.md:31`, especially line 38; compare `SUPPLEMENT.md` under “Compiled MOOSE reproduction.”

The app README includes `package_evidence.py` in its reproduction command block, although the supplement correctly identifies it as a coordinator-only capture utility requiring the original audit layout and unnecessary for reproduction. Consider removing it from that block or clearly marking it optional/full-repository-only. I followed the supplement and did not run that packaging utility. The actual build and solve commands reproduce successfully; this is documentation streamlining, not a numerical defect.

### N02 — OPTIONAL: initialize future average-postprocessor output

Location: `validation/README.md:93`; `validation/moose/homogeneous_model1.i:242` and the corresponding Model II deck.

The explanation that time-zero average-postprocessor entries are placeholders is correct and sufficient to interpret the existing data. For a future evidence series, consider explicitly executing the average postprocessors at INITIAL so raw time-history readers need not exclude those entries. Preserve the current digest-bound raw records. I excluded the documented placeholder row, reconstructed the actual initial masses from the stated EOS and fractions, and verified the reported endpoint statistic. This is not evidence of a zero-mass initial physical state.

## Frozen-surface verification

I first hashed `MANIFEST.json`, then every listed payload file, and built the present-but-unlisted list with an `os.walk` that pruned directories named `reviews`. The first attempt used unavailable `python`; the successful command used `python3`. Result:

```text
MANIFEST SHA256 c2a61dd3eb195abb62c93161cf079028088f35066a4b87820cf570df71a7bf19
PAYLOAD 127
MISSING []
MISMATCH []
UNLISTED ['MANIFEST.json', 'SNAPSHOT_ID']
```

The two unlisted files are the intentional self-referential metadata exclusions. There were no report entries requiring digest-only handling.

For nested surfaces, the exact audit command was:

```bash
python3 /tmp/final-r1-numerics/.agent-runtime/audit_integrity.py
```

That reviewer-authored script reads the named JSON surfaces, resolves paths against their declared root, and directly compares SHA-256 of each shipped file; it does not rely on totals printed by a supplied validator. Its output was:

```text
top manifest checked 127 mismatches [] missing []
parent provenance checked 18 mismatches [] missing []
compiled nested manifest checked 44 mismatches [] missing []
implementation source binding checked 22 mismatches [] missing []
framework patch binding checked 1 mismatches [] missing []
constitutive sources checked 6 mismatches [] missing []
homogeneous source checked 1 mismatches [] missing []
figure provenance checked 4 mismatches [] missing []
per-run raw digests checked 36 mismatches [] missing []
```

The four explicit parent-source hashes in `references/notes/compressible-energy-compatibility-audit.md:56` agree with these same parent payloads. The prior-report hash mentioned at `references/notes/capillary-moving-domain-correction.md:58` is an unidentified historical report reference, not a shipped payload or a current evidence binding; I did not seek that report. The historical 945-file preservation summary and full-repository preservation assertions cannot be independently certified from this 127-file packet and are not used to support the new results. No embedded supplement archive, additional published-evidence validator, binary field container, or declared byte-length surface is present in this packet. The archived executable/application-library digests identify unshipped build products and explicitly require rebuilding, not a missing scientific source. I performed that rebuild.

External dependency checks were:

```bash
git -C /home/jfoster/.local/moose rev-parse HEAD
sha256sum /home/jfoster/.local/moose/framework/libmoose-opt.so.0
```

They returned framework commit `abafb58b67a6037c6723ffeb19647c84484466da` and library digest `021cd9c02b78c489bd2611bad14e52dad09bbd034c458fd6be73d8f89500f11a`, exactly as recorded in `validation/moose/evidence/implementation-binding.json`. The disclosed framework-local patch is digest-consistent. It concerns the premake check, not an application governing operator.

## Source-fidelity and equation-to-code assessment

I read the actual frozen parent `main.tex` and `defs.tex`, not only the specialization notes. Governing contexts inspected include the parent action/storage/insertion definitions and capillary variation (`references/parent-theory/sections/virtual_power_derivation.tex:31`, `:354`), insertion and phase momentum/tractions (`:1161`, `:1191`, `:1300`), solid mass/distension relations (`references/parent-theory/sections/multicomponent_solids.tex:224`), thermal first law (`:975`), transfer normalization (`:2780`), scalar restriction (`:5857`), and relative-flux/reference-mass balances (`references/parent-theory/sections/pulled_back_solid_skeleton.tex:11`, `:288`).

The candidate preserves transported phase mass, positive recipient-storage insertion work, and the selected parent's transfer normalization. Its Eq. (20) and Eq. (21) give `D_S tau = |v_S|²/2`; no incompatible additional free-energy term has been imported from a different tau convention. The fraction-pressure relation uses fixed transported weights, not a second differentiation of density weights. For Model II, the cross-phase mass-ratio derivative enters chemical potentials while cancelling from fraction equilibrium: candidate Eqs. (17)–(19), `sections/coupled_theory.tex:193`.

Both fracture constructions were checked. The phase-volume weighting gives `p_s* = r_s² w_s,r - h_s`, and the explicit `h_s/r_s` contribution cancels in the fixed-composition insertion potential, without deleting its pressure or composition effects. The Model II derivatives of degradation, toughness and length remain present. The transported spatial gradient produces `-z tensor xi` in effective stress and the full current-metric microstress; these terms are not replaced by a reference-metric constant Laplacian.

The two corrections to the frozen parent's energy accounting are stated, not silently passed off as an unchanged specialization: the moving-domain capillary boundary term, candidate Eq. (24), and the conservative interfacial/phase-following fluid-density power in Eq. (32). Directly combining the candidate's free-energy and kinetic ledgers gives Eq. (36). The conservative kinetic conversion contribution contains the required factor one-half, and `sum_i c_i=0` removes the common `tau_t` term, not `sum_i c_i v_i`. The continuous closed-boundary theorem, Eq. (54), is conditional on the stated mechanical, microtraction and impermeability conditions; no general open-reservoir ensemble is inferred. The paper also correctly explains why selectively deleting inertia does not preserve that same reacting energy theorem.

I compared `moose_app/EQUATION_MAP.md` against actual C++ operators, rather than accepting the map alone:

- `FourPhaseEnergy1D.C:49`–`:85` evaluates the barotropic storage, full reduced Piola derivative, chemical potentials, fraction derivatives, damage force and metric microstress of Eqs. (41), (42), (45), (46). In particular, `phi*(h-z*hz)` and `dc`/mass-ratio terms are present. Unqualified `pow` retains AD compatibility.
- `FourPhaseRow1D.C:43`–`:49` implements total momentum with all phase accelerations and `J sum c_i v_i`; rows 2–3 retain fluid relative advection and insertion momentum (`:51`).
- Rows 4–7 use reference flux `m_f(v_f-v_S)/J` and the appropriate weak-form sign (`:59`); rows 8–14 impose the fraction/volume/EOS algebraic system (`:63`).
- Tau, damage and reaction rows retain the normalized tau law, reference viscosity, microstress, and full kinetic offsets (`:67`–`:76`). The volume closure row is harmlessly scaled differently from the displayed continuum weak equation.
- The symbolic MMS generator differentiates its independently expressed complete scalar energy (`validation/moose/generate_mms.py:23`–`:47`) and includes forcing of all 18 rows. Its kinematics and algebraic rows are forced as well: it is an operator test, not an unforced physical solution. This matches the manuscript's explicit qualification.

## Fresh executions and reproducibility

I inspected the Python checkers, reference solver, compiled runners, generators, plotting script, build script and pinned setup helper before execution. The calculation scripts used here need no live original scientific files. Git-head lookup is optional metadata. I copied the snapshot unchanged to `/tmp/final-r1-numerics`, restored write permissions only in that copy, initialized its Git root as instructed, and linked its `.agent-runtime/moose` to the installed pinned framework. No scientific source/script adaptation was made.

The successful isolation wrapper was:

```bash
bwrap --ro-bind / / --dev /dev --proc /proc \
  --tmpfs /tmp --tmpfs /home --dir /home/jfoster \
  --ro-bind /home/jfoster/miniconda3 /home/jfoster/miniconda3 \
  --dir /home/jfoster/.local \
  --ro-bind /home/jfoster/.local/moose /home/jfoster/.local/moose \
  --ro-bind /home/jfoster/.local/moose /tmp/moose \
  --ro-bind /home/jfoster/.local/lib /home/jfoster/.local/lib \
  --bind /tmp/final-r1-numerics /tmp/final-r1-numerics \
  --chdir /tmp/final-r1-numerics /bin/bash -c '<commands below>'
```

Thus live scientific paths under `/home` and other `/tmp` work were hidden; the required Conda, Python packages and framework remained available read-only. Python versions matched the pinned local checks: NumPy 2.2.6, SciPy 1.15.3, SymPy 1.14.0, Matplotlib 3.10.8. The build helper verified the installed Conda/MPI/libMesh/framework environment.

Executed commands, with stdout preserved under `.agent-runtime`, were:

```bash
python3 validation/check_full_constitutive.py > .agent-runtime/constitutive-replay.json
python3 validation/homogeneous_reference.py --output .agent-runtime/homogeneous-replay.json > .agent-runtime/homogeneous.stdout
moose_app/build.sh > .agent-runtime/build-replay.log 2>&1
python3 validation/moose/run_checks.py > .agent-runtime/compiled-replay.stdout 2>&1
python3 validation/moose/check_material_and_bounds.py > .agent-runtime/material-replay.stdout 2>&1
python3 validation/moose/generate_homogeneous.py
python3 validation/moose/generate_mms.py
latexmk -lualatex -outdir=build main.tex > .agent-runtime/latex-replay.log 2>&1
```

All completed successfully. The initial sandbox attempt lacked writable `/dev/null`, then an initial compiled run exposed the prebuilt framework's embedded `/tmp/moose` data lookup. I preserved those failed logs and added a **read-only alias of the same required framework** at `/tmp/moose`; no scientific source was changed. This is a host prebuilt-dependency path accommodation, not evidence of a failed scientific test. The clean application build succeeded before the alias was needed, with only libtool moved-library warnings.

Full comparisons, not merely counts:

- All 204 constitutive check records, states, parameters, tolerances, categories and source-hash maps exactly equal the archived values. Only timestamp, scratch working directory and unavailable scratch Git HEAD differ.
- The complete homogeneous-reference JSON exactly equals the archived JSON.
- All compiled scientific summary records (`checks`, every homogeneous endpoint record, every manufactured observable record, scope flags) exactly equal the archived values.
- All 18 newly produced CSV files are byte-identical to the 18 frozen CSV files.
- All four material/bound scientific records exactly equal the archive.
- All eight generated homogeneous/MMS/material/unloading decks are byte-identical to the frozen decks.
- I compared complete logs as well. Differences are confined to root paths, current/build timestamps, initialization/execution seconds, MB counters and an initialization progress-dot count; numerical iteration/output content agrees.

The application executable/library were newly compiled, not supplied archive binaries. This is a clean application rebuild against the recorded prebuilt framework, not a clean rebuild of MOOSE or a cross-platform validation.

## Independently reconstructed numerical claims

The reviewer-authored command

```bash
python3 /tmp/final-r1-numerics/.agent-runtime/audit_raw.py
```

reads raw CSVs/logs, reconstructs masses, extent, errors and refinement orders, compares every archived homogeneous/manufactured record, and separately uses complex-step derivatives of a freshly expressed scalar plane-strain energy. It does not import the supplied constitutive gradient for that material check.

**Initial state.** From the printed parameters and EOS, I obtain reference masses `(0.8262, 1.0293750000000002, 0.25633333333333336, 0.4383125)` and total `2.5502208333333334`. These are compatible with the printed pressure/fractions and J=1.35. The reference energy is `0.46383083811388337` for both models at intact damage.

**Homogeneous solution.** Reconstructed/replayed Model I endpoint is extent `5.265197524434686e-5`, damage `0.08128061680180863`, pressure `0.19458545150166365`, final energy `0.45312841734199844`. Model II gives extent `8.840375377932132e-5`, damage `0.07729764131116375`, pressure `0.19482467598615485`, final energy `0.45373517559494225`. These reproduce all entries in `sections/verification.tex:105`–`:109`. Recomputing final-minus-initial energy plus stored integrated dissipation gives `9.787309851461146e-15` and `9.13852327144582e-15`; the stated maximum `9.8e-15` is correct. The reference mass defect and positivity assertions reproduce.

Recomputing `log2(error_N/error_2N)` gives Model I temporal orders `(1.1071781794, 1.0587705834, 1.0307917407)` and Model II `(1.1220744034, 1.0669564964, 1.0350818680)`. The figure script plots exactly those recorded endpoint errors versus time step; its input/script/output hashes are verified.

**Compiled homogeneous comparison.** Across all six archived and freshly repeated endpoints, the independently reconstructed largest backward-Euler state discrepancy is `4.290784307720008e-15`, and the largest total-reference-mass defect is `4.3520742565306136e-14`. These justify the manuscript's rounded `4.3e-15` and `4.4e-14`. Positive-time average fractions remain positive (smallest across these raw histories `0.20000106282955`); the time-zero placeholder rows were not treated as physical values.

**Spatial errors.** Direct raw CSV reconstruction gives displacement errors approximately `(2.6040e-4, 6.5099e-5, 1.6275e-5)` for both models, with last orders `2.00000636` and `2.00000672`. Damage errors are `(0.0017459343984041, 0.00043817621863728, 0.00010959607565113)` and `(0.0017439144489194, 0.00043754440246113, 0.00010943029759079)`, with last orders `1.99931505` and `1.99941720`. They agree with the printed table. I also recomputed every mass and fluid-pressure error/order record, not only the two displayed fields. Gas final errors are `3.84024525e-8` and `4.01786367e-8`; water final errors are `5.02041936e-8` and `5.25740752e-8`. Their last orders are approximately 0.64 and 0.73, respectively; the paper's restraint about their limiting behavior is warranted.

**Jacobian.** Full raw PETSc norm lists are `(1.26355e-8, 1.2654e-8)` for Model I and `(1.26425e-8, 1.27483e-8)` for Model II, reproduced exactly. Thus the printed `1.275e-8` maximum and `2e-6` acceptance tolerance are accurate.

**Material and bounds.** My separate complex-step calculation of the scalar energy at the two material quadrature points reconstructs energy, Piola stress, damage force, microstress, all four chemical potentials and all four fraction residuals. Maximum discrepancy against raw compiled integrals is `4.9960036108132044e-15` for both models, comfortably below `2e-11`. Both freshly repeated unloading solves retain damage exactly 0.3 at the reported precision, consistent with the `1e-12` bound-test tolerance. This supplements, rather than merely repeats, the provided analytic-gradient comparison.

**Constitutive check statistic.** Recomputing the maximum over the full archived/replayed check list gives scaled derivative error `5.566405739121372e-10`, agreeing with the printed `5.57e-10`. These finite differences and local power jets do not by themselves establish PDE stability or a nonuniform discrete-energy theorem.

## Rendered manuscript and final integrity

Commands used included:

```bash
pdftotext -layout build/main.pdf /tmp/final-r1-numerics/.agent-runtime/paper.txt
python3 /tmp/final-r1-numerics/.agent-runtime/audit_text.py
rg -n 'Warning|Overfull|Missing character|undefined' build/main.log
```

I expanded `main.tex` inputs in their actual order, counted numbered equation/align rows, and compared every equation label against the shipped auxiliary file: **60 equations, no label-number mismatches**. The printed equation tags run monotonically 1 through 60 with no gap. A naive line-end pattern also caught a prose cross-reference to Eq. (8); inspection identified and excluded that cross-reference rather than mistaking it for a second equation tag. Citation matching includes optional arguments: no unresolved citation keys and no uncited bibliography entries. The PDF has no `??`; the supplied and freshly rebuilt logs contain no warnings, overfull-box, missing-character or undefined-reference hits. The sole convergence figure is first cited on page 12 and captioned on page 13, not deferred several pages. The freshly built PDF's extracted text is identical to the frozen PDF text.

Before delivery I reran the manifest/payload checks and reread this exact report. The frozen manifest identity and all 127 payload hashes remain unchanged, with no missing or mismatched files. The only project file written was this report; scratch execution was confined to the writable `/tmp` copy. Acceptance below is limited to the stated scientific claims and the evidence actually inspected and executed, not to the explicitly excluded extensions.

ACCEPT
