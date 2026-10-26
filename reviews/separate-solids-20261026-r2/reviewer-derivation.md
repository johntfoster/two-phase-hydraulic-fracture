# Independent simulated scientific review — derivation seat

Snapshot: `8bb8f20293fb8382fe451520033bb41e9f90a118c362b03e3a252133f90ab67e`  
Review date: 26 October 2026  
Scope: theory and the explicitly stated one-dimensional implementation evidence; separate compressible A/B solids with separate constant constituent toughnesses, shared motion and damage, and separate gas/water phases. Model I is active; Model II is archived evidence, not an additional current claim.

## Isolation and integrity

I used only the assigned immutable snapshot for scientific sources, manuscript, implementation and evidence. I read the permitted reviewer-isolation protocol. I did not access other reviewers' reports, prior-round reports, sibling research repositories, or live scientific sources, and did not browse externally. Traversal was confined to the named snapshot. No other reviewer verdict informed this report. Scientific computations used an unchanged copy at `/tmp/derivation-r2-ds8qdjev/snapshot`; the frozen snapshot was not edited. The only output in the project is this assigned report.

Initial SHA-256 verification matched both the expected identifier and `SNAPSHOT_ID`. Every manifest payload was hashed before substantive reading: **134 payloads, 0 mismatched, 0 missing, 0 present-but-unlisted**. `MANIFEST.json` and `SNAPSHOT_ID` are the two intentional self-exclusions. This was performed with Python `hashlib.sha256` over every manifest key and a snapshot-only file traversal preserving dot-prefixed names.

Nested verification command: `python3 /tmp/derivation-r2-ds8qdjev/audit_hashes.py`. This independently resolves and hashes declared path/digest pairs, parent-closure entries, run log/CSV pairs, figure inputs/scripts/outputs, and the framework patch. Its final output was **168 nested digest checks, zero problems**:

- Parent provenance: 18.
- Constitutive report: 6; homogeneous reference: 1.
- Figure provenance: 4 each for the two retained figures.
- Current constituent-scope selection: 32.
- Compiled run records: 28; material/bounds records: 8.
- Packaged MOOSE evidence manifest: 44.
- Implementation binding, including framework patch: 23.

The executable, application library and framework-library fingerprints are historical build identities; those binaries are not shipped in this snapshot, so their bytes were not independently verified. `implementation-binding.json` explicitly requires rebuilding. The preservation record's historical aggregate 945/945 count is not a per-file manifest and was not treated as an independently reproduced inventory. Neither limitation undermines the separately verified shipped source/log/CSV binding.

## Scientific assessment

### D-01 — Constituent structure and source fidelity: checked, no required change

Locations: `sections/coupled_theory.tex:23`, `:55`, `:88`, `:116`, `:149`; equations (1)–(11). Authority: `references/notes/constituent-scope-contract.md`, and the packaged parent revision `b0610a4f520de54bd164d345e6654a8b206ba376`.

The model retains four separate phase masses and intrinsic densities. Shared skeleton motion does not collapse the A/B phase fractions or intrinsic compressibilities. The identities `J = a_s bar J_s` and `bar J_s bar rho_s = bar rho_s0` give `a_s = J bar rho_s/bar rho_s0`, not the incompressible shortcut `a_s=J`. Both mobile fluids remain compressible and have separate mass and momentum balances.

The actual fracture storage is the sum `phi_A h_A + phi_B h_B`, with separate `G_cA`, `G_cB`, lengths and degradation parameters. Differentiation gives exactly the aggregate damage force and microstress in (11). The single microforce equation therefore follows from one common damage field without asserting independent crack paths. This is the requested constituent-only specialization, not a composition-dependent effective-toughness substitution.

### D-02 — Primitive variation and transfer work: checked, no required change

Locations: `sections/coupled_theory.tex:176`, `:213`, `:229`, `:250`, `:258`; equations (12)–(19). Parent anchors: `references/parent-theory/sections/multicomponent_solids.tex:2310`, `:2440`, `:2863`, `:2880`, `:2906`.

At fixed transported mass weights, differentiating `psi_s = psi_s^d+h_s/bar rho_s` gives `bar p_s = bar rho_s^2 psi_s^d,bar rho_s-h_s`. The corresponding potential is `psi_s^d+bar rho_s psi_s^d,bar rho_s`: the explicit crack term cancels in the mass potential but remains in fraction/pressure equilibration. These are different effects, correctly distinguished in the manuscript. Fraction stationarity yields common solid/equivalent pressure and separate capillary fluid pressures.

The positive recipient insertion term is retained. The parent recovery `L_xi = hat mu_xi-psi_xi+D_xi tau/Dt-|v_xi|^2/2`, together with the stated reference-solid normalization, gives `D_S tau/Dt=|v_S|^2/2`. Expanding `v_f=v_S+(v_f-v_S)` verifies the displayed fluid-following kinetic offset. No obsolete solid-energy term has been inserted into the transfer-potential evolution.

### D-03 — Stress, scalar distension and capillary boundary correction: checked, no required change

Locations: `sections/coupled_theory.tex:282`, `:304`, `:319`, `:333`; equations (20)–(25). Parent scalar-distension anchor: `references/parent-theory/sections/multicomponent_solids.tex:5891` and `:5925`.

Holding the reference damage gradient fixed gives `delta z=-F^{-T}(delta F)^T z`. Its contribution to spatial stress is consequently `-z tensor xi_d`, with the sign and order used in (20). Transporting this same argument in both scalar-distension derivatives verifies (21); this is not a claim of general tensor-distension compatibility.

The capillary energy is homogeneous of degree one in fluid fractions. Its chain identity implies `sum_f phi_f grad gamma_f=0`. Thus summing the bulk phase momenta yields the total stress `sum_s sigma'_s-bar p_E I`. The capillary shape term in (22) supplies the corresponding missing boundary traction. The reversible fraction forces in the traction/divergence representation sum to zero, while their power is the nonzero relative-fluid fraction-gradient power retained in the text. The closed-boundary restriction and common-normal versus relative-tangential tests are explicitly specified, avoiding an unsupported general reservoir ensemble.

### D-04 — Extensive thermodynamics and total power: checked, no required change

Locations: `sections/coupled_theory.tex:379`, `:393`, `:408`, `:429`, `:451`, `:491`, `:506`, `:530`; equations (27)–(34).

I independently collected the density-rate terms using phase mass balance. For each fluid, `phi_f bar p_f D_f(log bar rho_f)` becomes the pressure-weighted source minus the phase dilatation and fraction-rate powers. Separating `D_f phi_f = D_S phi_f+(v_f-v_S) dot grad phi_f`, then applying fraction equilibrium, gives (32), including its negative reversible relative fraction-gradient term. Multiplying phase momentum by phase velocity gives the opposite term in (33); the two cancel in total power.

The conservative kinetic source is `dot c_xi(v_xi dot grad tau-|v_xi|^2/2)`, rather than a full negative squared-velocity source. Mass conservation removes the common partial-time derivative of tau, recovering the exact transfer offset in (34). Damage balance supplies external microforce/microtraction work minus `R dot d`. This verifies the local energy cancellation independently of accepting an entropy inequality by assertion.

The manuscript explicitly labels its conservative capillary-volume rate and fluid-following density-work corrections to the printed parent. These corrections agree with the transport identity, the variational tractions and the resulting local power balance. Entropy is not silently set to zero under isothermality, and the bath interpretation is distinguished from material impermeability.

### D-05 — Dissipation, weak forms and limits: checked, no required change

Locations: `sections/coupled_theory.tex:555`, `:646`, `:703`, `:726`, `:759`, `:777`, `:791`; equations (35)–(53).

Positive symmetric drag and the signed affinity law give the stated nonnegative quadratic dissipation. The damage normal cones have zero product with admissible rates almost everywhere and enforce irreversibility and the upper bound; initial nonnegative damage supplies the lower bound. Phase positivity and the separate nonsingularity condition for the shifted relative-flow resistance are acknowledged.

Direct differentiation of the constrained reference energy at fixed reference masses gives the fraction derivatives, potentials, microstress and deformation derivative in (43)–(44). In particular the pressure sum must remain unequilibrated until fraction stationarity is imposed; the manuscript does so. Integration by parts confirms mass-flux, momentum-fraction-force and microtraction signs in (46)–(51). The closed-boundary integral decay statement follows from the verified local total-energy identity.

The zero-damage, equal-constituent crack-energy, zero-capillarity and bounded-pressure incompressible limits are consistent. Differentiating the eliminated density at fixed pressure and reference damage gradient verifies the tensor pressure-path correction in (53). The warning against deleting kinetic energy while retaining reacting kinetic conversion powers is justified and materially limits the quasistatic claim.

### D-06 — Verification evidence and implementation scope: checked, no required change

Locations: `sections/verification.tex:10`, `:32`, `:134`; `moose_app/EQUATION_MAP.md`; `moose_app/src/kernels/FourPhaseRow1D.C:43`.

I inspected the unchanged constitutive checker and its dependencies before executing it. The first isolated attempt hid NumPy with the home directory and failed before calculation. The successful command restored only the installed Python dependency directory, not the live research sources:

```sh
bwrap --ro-bind / / --tmpfs /home \
  --ro-bind /home/jfoster/.local/lib/python3.10/site-packages /home/jfoster/.local/lib/python3.10/site-packages \
  --bind /tmp/derivation-r2-ds8qdjev /tmp/derivation-r2-ds8qdjev \
  --chdir /tmp/derivation-r2-ds8qdjev/snapshot -- /bin/bash -c \
  'python3 validation/check_full_constitutive.py > /tmp/derivation-r2-ds8qdjev/replayed.json'
```

Result: **204/204 passed**, including archived checks. Filtering out names beginning `II/` gives **119/119 active/shared checks**, maximum scaled error `5.566405739121372e-10`. Comparison with the frozen report found exact equality of complete check records, all states, parameters and source hashes, not merely pass counts. Only `created_utc`, `cwd` and `git_head` differ. The sandbox prevented the optional git metadata probe (stderr reports `/dev/null` permission denial); its recorded revision is unavailable. There was no scientific input substitution or checker modification.

An additional independently written calculation, `python3 /tmp/derivation-r2-ds8qdjev/independent_scalars.py`, evaluated the printed energy family and parameters directly, without importing the constitutive implementation. It obtained initial/final homogeneous energies `0.46383083811388326` and `0.45312841734199844`, an integrated ledger defect `9.90e-15` (roundoff-equivalent to the reported `9.8e-15`), and phase mass/source consistency within `2.18e-16`. Recomputed backward-Euler orders are `1.1071781794`, `1.0587705834`, `1.0307917407`. From the raw packaged Model I CSVs, the last displacement/damage spatial orders are `2.0000063581` and `1.9993150462`; gas/water mass orders are `0.6440936251` and `0.7283180667`. These support precisely the qualified claims printed in the manuscript.

The kernel retains the phase accelerations, reference fluid advection, mass-source momentum and transfer offsets. Its total-momentum row is an equivalent replacement for the summed-solid row when the two fluid rows and fraction constraints hold. The source map correctly describes the 18-field one-dimensional plane-strain specialization. I did not rebuild MOOSE or rerun compiled spatial trajectories. Source inspection, hash binding, logged runs and raw CSV recomputation support the stated evidence, not independent binary reproduction or multidimensional verification.

### D-07 — Source/rendered-document consistency: checked, no required change

Commands: `pdftotext -layout .../snapshot/build/main.pdf /tmp/derivation-r2-ds8qdjev/main.txt`; `python3 /tmp/derivation-r2-ds8qdjev/audit_document.py`; and `rg -n 'Warning|Overfull|Missing character|undefined' .../snapshot/build/main.log`.

The source audit expands inputs in root-file order and counts numbered equation/align rows. It obtains **57 equations**, matching PDF right-edge tags **1 through 57 without gaps**. Equation numbers used in this report therefore correspond to the rendered document. Citation checking, including optional arguments, found zero unresolved citation keys and zero uncited bibliography entries. PDF text contains zero `??`; the log search returned no matching warnings, overfull boxes, missing-character notices or undefined references. Figure 1 is first cited on PDF page 13 and captioned on page 14: no substantial deferral issue. This is a text/log check, not a full visual typography inspection.

## Required changes

None identified within the declared theory and one-dimensional evidence scope.

## Optional notes

No publication-blocking or discretionary repair is requested. Multidimensional crack-path verification, calibration, phase disappearance, tensile-only degradation, a general reservoir action, and an unforced nonuniform discrete energy estimate remain explicitly outside the present claims. The absence of those results is a limitation, not a defect against the assigned scope.

## Readiness and final integrity recheck

The theory is scientifically ready within its declared assumptions: its constituent energy, primitive stationarity, transported-gradient stress, source momentum, thermodynamic powers, weak forms and limits are mutually consistent and trace to the packaged parent with identified extensions/corrections. The implementation evidence is appropriately narrower than the theory and is not represented as physical validation.

The final manifest recheck matched `8bb8f20293fb8382fe451520033bb41e9f90a118c362b03e3a252133f90ab67e`; all 134 payload hashes remained unchanged, with zero missing files. A post-write reread checks that this report has one terminal verdict and the frozen manifest and payloads remain unchanged.

ACCEPT
