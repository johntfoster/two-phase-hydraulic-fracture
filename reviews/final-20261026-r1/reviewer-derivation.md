# Independent simulated scientific review — derivation and source fidelity

## Identity, independence, and disposition

Snapshot: `c2a61dd3eb195abb62c93161cf079028088f35066a4b87820cf570df71a7bf19`.
Scientific input root: the assigned `final-20261026-r1/snapshot` only. This is a fresh independent simulated review, not journal peer review. I read the reviewer-isolation protocol, did not consult another review or vote, did not list the report directory, did not access a live scientific repository or sibling repository, and did not delegate. Frozen preparatory notes were treated as historical scientific inputs, not as reviewer decisions or present governing authority. No accidental cross-review exposure occurred.

**Overall readiness:** ready within the expressly stated scope: three-dimensional constitutive identities and a full-dynamic, positive-active-phase, one-dimensional plane-strain implementation of the C=0 illustrative energy. I found no required scientific correction. The result does not establish calibrated multidimensional crack propagation, disappearance/appearance, arbitrary reservoir action, global ellipticity, or a nonuniform unforced discrete-energy theorem.

**REQUIRED:** none.

**OPTIONAL:** D-08 below is a presentation enhancement, not an acceptance condition.

## D-01 — Frozen surface and nested provenance: verified

Before reading scientific material, SHA-256 of `MANIFEST.json` and the value in `SNAPSHOT_ID` both matched the assigned identity. All **127 listed payloads** matched. Separately: listed-but-missing **0**; hash mismatches **0**; present-but-unlisted **0**, excluding the expected self-referential metadata `MANIFEST.json` and `SNAPSHOT_ID`. Traversal pruned directories named `reviews`; no report entry required digest-only handling.

I subsequently checked **132 nested JSON digest declarations**, comprising:

- Parent provenance: 18 frozen parent files.
- Constitutive evidence: 6 source hashes.
- Figure record: input, script, and two output hashes (4).
- Homogeneous reference: its generator hash (1).
- Compiled evidence: 28 log/CSV bindings.
- Implementation binding: 22 source hashes and the framework patch hash (23).
- Compiled raw-evidence manifest: 44 entries.
- Material/bounds evidence: 8 log/CSV bindings.

All matched. Four additional parent-source digests printed in `references/notes/compressible-energy-compatibility-audit.md:55` also matched, giving **136 nested/local comparisons with zero issues**. No contradictory in-packet digest surface, declared byte-length field, nested supplement archive, or separate published-evidence manifest was present. The three executable/application-library/framework-library hashes in `validation/moose/evidence/implementation-binding.json:26` identify external build artifacts not shipped in this source packet; I did not claim to rehash them. `rebuild_required: true` and `SUPPLEMENT.md:43` disclose this boundary. The historical 945-file preservation statistic is not independently reproducible from this 127-file packet and is not needed for the candidate's numerical claims.

Exact consolidated verification command:

```sh
python3 /tmp/final-r1-derivation/audit.py
```

The reviewer-authored scratch script hashes manifest paths directly, builds the unlisted set with `os.walk` and explicit `reviews` pruning, resolves each nested source/log/CSV/figure/parent binding against this snapshot, checks note-local digests, compares complete replay records, reconstructs equation numbering in recursive input order, and recomputes the reported endpoint/MMS statistics from raw CSV/logs. Its integrity output was:

```text
MANIFEST c2a61dd3eb195abb62c93161cf079028088f35066a4b87820cf570df71a7bf19 payloads 127 missing [] mismatch [] unlisted []
nested JSON digest comparisons 132 issues []
including note-local digest comparisons 136 issues []
```

## D-02 — Parent specialization and transfer convention: coherent

I read the actual frozen parent `main.tex` and `defs.tex`, and the governing contexts in `material_mass.tex`, `virtual_power_derivation.tex`, `multicomponent_solids.tex`, and `pulled_back_solid_skeleton.tex`, rather than accepting the specialization note as evidence of fidelity. Particularly decisive contexts were:

- Parent material measures/current source, `material_mass.tex:100–178`.
- Parent positive recipient-storage insertion work and C1–C4, `virtual_power_derivation.tex:37–125`; conversion stationarity and momentum/tractions, `:1159–1353`.
- Parent true deformation and distension, `multicomponent_solids.tex:223–390`, and the actual scalar trace restriction, `:5856–5926`.
- Parent transfer recovery and reference normalization, `multicomponent_solids.tex:2828–2934`.
- Parent thermal balance, `multicomponent_solids.tex:963–1092`, reaction offset power `:3155–3198`, and interaction heating `:3981–4031`.
- Parent Piola relative mass flux and skeleton-reference balances, `pulled_back_solid_skeleton.tex:285–301,365–428`.

The manuscript preserves the phase-attached accumulated mass and the distinct skeleton-reference fluid mass. It does not turn the new cross-phase solid ratio into a parent within-phase component fraction. Its Eqs. (14)–(21), `sections/coupled_theory.tex:163–247`, retain the positive insertion coefficient and the selected parent's normalization. Substituting `mu_i = psi_i + pi_i/rho_i` into insertion stationarity gives `L_i = mu_i - psi_i + Delta_i`; choosing A as the reference then genuinely gives `D_S tau = |v_S|²/2`. The resulting fluid offset contains both relative transport and the negative half-relative-speed square. Replacing this with an older solid-free-energy tau law would be wrong; this candidate does not do so.

The capillary and intrinsic-fluid-density-power changes are identified as corrections, not falsely attributed as unchanged inherited equations. I found no source-fidelity obstruction in the restricted neutral, isothermal, elastic specialization.

## D-03 — Both fracture constructions and all important chains: verified

Locations: `sections/coupled_theory.tex:79–158`, Eqs. (8)–(13); `:194–228`, Eqs. (17)–(19); `:249–270`, Eqs. (22)–(23); reduced energy Eqs. (45)–(46).

Model I adds two constituent crack energies to one shared damage balance. It does not impose two independent damage equations on one unknown. Model II counts the common crack storage once as `Phi h`, with the common degradation applied to the mass-weighted solid skeleton energies. Neither the analogy to common-motion plastic power nor thermodynamics is claimed to determine the interpolation law.

The primitive chart correctly differentiates specific energies while holding transported weights fixed. In particular, differentiating `h/r_s` gives the negative crack-pressure contribution. The solid pressure multiplier includes the cross-phase `rho_s K_zeta Z_s`, while this contribution cancels from the fraction condition and remains in the mass potential. These distinctions are essential and are retained. The composition chain includes derivatives of degradation, toughness, and length; the pressure and mass chains are not inferred from an incomplete phase-local pressure formula.

I independently recovered `delta z = -F^{-T} delta F^T z`, hence the metric stress `-z tensor xi`, and the reference microstress `J F^{-1} xi`. The reduced Piola derivative includes the full off-equilibrium isotropic term and only becomes `J T F^{-T}` after fraction equilibrium. Scalar-distension compatibility uses the factor 1/3 and transports the gradient through both derivatives; it is not an assertion of unrestricted tensor-distension compatibility. The grain EOS is genuinely compressible, and imposing `a_s = J` at finite grain modulus is avoided.

As an additional independent scalar calculation, using the first printed nondiagonal matrix, `q=(0.23,-0.17,0.31)`, `d=0.21`, and `zeta=0.12`, I obtained:

```text
J = 1.18912
z = (0.19593481, -0.18960071, 0.31904770)
Model-II h = 0.10110863743227597
analytic h_zeta = 0.0324530296413047
centered scalar difference, step 1e-6 = 0.032453029631673846
```

This calculation used the printed scalar G and length laws directly, independently of the analytic derivative routine. The complete replay described below additionally checks all deformation/mass/fraction/damage/reference-gradient derivatives, action/reduced chart conversion, rotation covariance, and the tensor pressure-path correction.

## D-04 — Hamilton–d'Alembert, extensive thermodynamics, balances, and boundary scope: consistent

Locations: `sections/coupled_theory.tex:274–340`, Eqs. (24)–(28); `:345–484`, Eqs. (29)–(36); `:489–506`, Eqs. (37)–(40); weak forms (48)–(54).

The domain term in capillary variation yields the skeleton `+Q I` traction contribution. Together with the reversible fraction forces, the phase tensors sum to `sigma' - p_E I`. The reversible force resultant vanishes, but its relative-velocity power need not; both the free and kinetic ledgers retain it with opposite signs. The conservative kinetic mass-source term has the required factor 1/2. Total momentum retains `-sum c_i v_i` in its nonconservative form and eliminates it only after converting to conservative momentum storage.

The thermal first law uses conservative current-volume interfacial storage and matching `Q div v_S` power, fluid-following intrinsic-density rates, and skeleton-following fraction rates. Direct subtraction of the complete free-energy rate gives the displayed Coleman–Noll coefficient collection. Composition power is retained rather than silently absorbed into incompressibility. Internal energy and entropy are not identified with Helmholtz energy merely because temperature is fixed. Mechanical interaction heating has the parent's compensating sign.

The microforce signs give positive outward microtraction work and a dissipative `R dot d`; the damage cones impose irreversibility and the upper state bound. Summing free and kinetic identities gives the asserted closed-material energy result when external mechanical/microforce work is zero. A stationary homogeneous fixed-stretch box can have reaction and damage while satisfying every momentum row; its zero velocities are a genuine solution, not selective deletion of inertia.

The closed-boundary map/test restrictions avoid simultaneous independent normal fluid-traction and impermeability prescriptions. The final discussion does not claim this closes an arbitrary reservoir variational ensemble. The warning about dropping acceleration while retaining conversion-kinetic terms is mathematically appropriate. These qualifications are substantive parts of the accepted scope.

## D-05 — Strong/weak/object traceability and numerical evidence: sufficient for the stated witness

I traced `moose_app/EQUATION_MAP.md` to both C++ implementation files and the manuscript. The 18 rows comprise kinematics, total momentum, two full fluid momentum rows, four mass balances, four fraction rows, saturation closure, two algebraic fluid pressures, tau, damage, and reaction. The fluid acceleration and source momentum are retained. The material contains the mass-composition derivative, both length/toughness chains, and the current-gradient metric. Using total momentum plus two fluid momenta in place of an explicit skeleton momentum row is an equivalent continuum choice. The code does not claim general 3D fracture or phase disappearance.

After inspecting their complete scripts and imports, I replayed unchanged scratch copies. Only scratch permissions changed. The final successful command was:

```sh
bwrap --ro-bind / / --tmpfs /home \
  --ro-bind /home/jfoster/.local/lib/python3.10/site-packages /tmp/final-r1-derivation-deps \
  --setenv PYTHONPATH /tmp/final-r1-derivation-deps \
  --bind /tmp/final-r1-derivation /tmp/final-r1-derivation \
  --chdir /tmp/final-r1-derivation --unshare-net /bin/bash -c \
  'python3 validation/check_full_constitutive.py > /tmp/final-r1-derivation/replay-constitutive.json && python3 validation/homogeneous_reference.py > /tmp/final-r1-derivation/replay-homogeneous.json'
```

The read-only bind preserved numerical package dependencies; `/home` scientific sources were hidden and networking disabled. Earlier setup attempts stopped on immutable scratch-directory permissions, hidden NumPy dependencies, and a nonexistent read-only `/deps` mountpoint; none produced scientific results or changed scripts. Git discovery in the successful isolated replay emitted a `/dev/null` access diagnostic and was caught by the checker as `git_head=unavailable`. This is isolation metadata, not missing scientific input.

Results:

- **204/204 constitutive records reproduced exactly**, including complete check records, parameters, states, finite-difference settings, and all scientific source hashes. Maximum scaled error `5.566405739121372e-10`. Only timestamp, working directory and Git revision metadata changed.
- Homogeneous replay JSON matched the canonical JSON entirely, not just the endpoint or pass count. Thus both ODE endpoints, pressure/fractions, energy/mass defects, backward-Euler states, and all refinement orders reproduced.
- I also ran the same isolated prefix with `python3 validation/moose/generate_homogeneous.py && python3 validation/moose/generate_mms.py`. All four regenerated input decks were **byte-identical** to their frozen manifest hashes. The MMS generator differentiates its scalar energy with SymPy rather than importing the C++ material derivatives.

Independent recomputation from raw compiled CSVs/logs, excluding documented time-zero average placeholders, gave:

```text
max backward-Euler endpoint defect = 4.290784307720008e-15
max endpoint total mass defect = 4.3520742565306136e-14
max recorded PETSc relative Jacobian defect = 1.27483e-08
unloading damage, both models = 0.3
```

At 16 elements the displacement errors/orders were `1.6274569140977e-05 / 2.000006358090371` and `1.6274765043563e-05 / 2.0000067181654346`. Damage errors/orders were `1.0959607565113e-04 / 1.9993150462381324` and `1.0943029759079e-04 / 1.9994172031093025`. These support Table 2. Fluid mass errors were approximately `3.84e-8–4.02e-8` and `5.02e-8–5.26e-8`, with last orders `0.635–0.644` and `0.725–0.728`, respectively. The candid limitation at `sections/verification.tex:169–176` is therefore important and accurate.

I did not rebuild MOOSE or rerun the compiled solves. Compiled claims were audited through frozen raw artifacts, the independently replayed references, source examination, nested binding integrity, and regenerated loads. No binary field container was shipped, so there was no Exodus/HDF5 field-extrema claim to independently reconstruct. Manufactured forced tests and homogeneous energy decay were not promoted into evidence of an unforced nonuniform discrete theorem.

## D-06 — Rendered source correspondence and presentation: clean

Exact extraction commands, from the snapshot root:

```sh
pdftotext -layout build/main.pdf /tmp/final-r1-derivation/rendered.txt
pdftoppm -f 5 -singlefile -scale-to 1600 -png build/main.pdf /tmp/final-r1-derivation/page5
pdftoppm -f 13 -singlefile -scale-to 1600 -png build/main.pdf /tmp/final-r1-derivation/page13
```

I recursively expanded each manuscript `input` in its original position before counting numbered equation/align rows. This recovered **60 equations**, with all 60 label numbers matching `build/main.aux`. The actual PDF's printed equation tags run exactly **1 through 60**, monotonically without gaps. A line-ending prose reference to Eq. (8) was distinguished from a displayed equation tag; a naïve regex count of 61 is not a manuscript defect.

The bidirectional citation audit, including optional cite arguments, found **6 cited keys and 6 bibliography entries, no missing or uncited entry**. PDF `??` count was zero. The shipped build log contained no undefined-reference, missing-character, overfull-box, or LaTeX-warning matches. I visually inspected rendered pages 5 and 13: governing equations and the figure/caption were legible and not clipped. Figure 1 is first cited on page 12 and appears with its caption on page 13, not several pages later. Its plotted inputs/outputs are digest-bound, and its log–log curves and stated first-order guide agree with the frozen/replayed refinement records. This was not a fresh TeX build or exhaustive visual inspection of every page.

## D-07 — Readiness judgment

The source-specialization distinctions, complete material derivatives, capillary boundary/power corrections, transfer convention, and irreversible microforce law are mutually consistent. The proof and computational evidence are appropriately stratified: constitutive identities, local power, homogeneous coupled reference, compiled Jacobian/operator checks, and limited convergence evidence. No substantive overclaim requiring correction was found. The explicit active-phase, scalar-distension, C=0, dimensional, boundary, and calibration limits should remain intact in any subsequent release.

## D-08 — OPTIONAL presentation enhancement

`sections/coupled_theory.tex:163–247` and `:406–412`: a compact parent-equation-label crosswalk in the manuscript or a short reader-facing supplement would make the inherited/corrected/new distinctions easier to navigate. The frozen parent and existing specialization contract already make the audit possible; this is not a missing derivation or required revision.

## Final integrity and report check

After writing this report I reran the consolidated audit against the immutable source and reread this exact report. The manifest identity and all 127 payload hashes remained unchanged, with zero missing/mismatched/unlisted payloads. The report has one terminal verdict line and no other standalone verdict line. No snapshot content was edited.

ACCEPT
