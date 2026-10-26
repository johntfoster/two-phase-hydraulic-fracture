# Independent scientific review — derivation emphasis

## Identification and isolation

Frozen candidate: `snapshot/` in this review directory. Manifest SHA-256 and snapshot ID: `cb5322f777d0730cf4008588cb4c626c51209286b90b1a84cf62c9d690d77815`.

This is an independent simulated scientific assessment. Scientific inputs were restricted to that snapshot and unchanged copies of it under `/tmp/r2-derivation-99u36dgy/snapshot`. I did not read another reviewer report, another review directory/snapshot, or the live project manuscript/code. No reviewer was spawned. Runtime Python/NumPy/SciPy and TeX installations were used. The sole project write is this report; scratch outputs are under the stated /tmp directory. The archive contains historical notes and status assertions; I did not treat those assertions as independent evidence of acceptance.

I assessed the three-dimensional constitutive theory and the specified positive-active-phase, full-dynamic, one-dimensional plane-strain implementation of the C=0 energy witness. C=0 here denotes the constitutive witness, not zero reaction. Multidimensional PDE verification, calibration, phase appearance, and a general reservoir action are not prerequisites for the claims actually made.

## Overall assessment

The derivation is coherent and sufficiently complete for its expressly limited branch. Both shared-damage constructions derive pressure, conversion, mechanical, and damage forces from the same energy. The manuscript distinguishes action-coordinate derivatives from derivatives after mass-constraint elimination, retains the spatial crack metric, and makes its departures from the printed parent energy/traction accounting explicit. The conservative kinetic and free-energy identities close with the stated reaction and drag laws. The numerical evidence supports the reported local checks, homogeneous reduction, and smooth forced 1D operator examples without being promoted to physical validation or general PDE stability.

**Required revisions: none identified.** The comments below retain stable D-identifiers. D-01 through D-07 are substantive assessed/pass findings; D-08 is optional presentation advice, not a condition of acceptance.

## Detailed findings

### D-01 — Snapshot and nested evidence integrity: pass

Locations: `MANIFEST.json`, `SNAPSHOT_ID`, `provenance/parent-theory.json`, `validation/evidence/`, and `validation/moose/evidence/`.

Independent Python SHA-256 checks found exactly 127 payload entries, zero missing files, zero mismatches, and zero unlisted files after excluding only the manifest and ID themselves. The manifest digest equals both the supplied ID and the ID file.

Nested bindings also match: 18 frozen parent files; six constitutive scientific inputs; 22 implementation source/input/script files; all 44 entries of the compiled evidence manifest; the homogeneous script digest; four figure input/script/output bindings; and both raw-output hashes for each of 18 recorded compiled runs. The framework-local patch agrees with its recorded digest. External executable/framework-library hashes are provenance records, not binaries supplied by the packet: I have not independently revalidated those binaries or claimed a fresh compiled rebuild.

### D-02 — Parent fidelity, current mass, and insertion convention: pass

Locations: `sections/coupled_theory.tex`, Eqs. `ct-measures`–`ct-distension`, `ct-action`–`ct-insertion`, `ct-tau`; frozen parent `main.tex`, `defs.tex`, `sections/material_mass.tex`, `sections/virtual_power_derivation.tex`, `sections/multicomponent_solids.tex`, and `sections/pulled_back_solid_skeleton.tex`.

I read the actual frozen parent main/defs and the relevant governing passages, including the phase material constraints and current mass weights, kinetic/insertion variations, scalar-distension restrictions, first-law terms, transfer-reference normalization, and relative-flow pullback. The candidate uses the parent's transported mass `M_i = rho_i0 + C_i`, preserves the positive recipient-storage insertion work, and consequently obtains `D_S tau = |v_S|^2/2`. It does not import the incompatible older tau law with an extra solid free-energy term.

The two solids share motion but not intrinsic density or mass balance; all four phases remain compressible and positive. The identities `a_s = J r_s/r_s0` and `a_s phi_s r_s0 = m_s` follow from the stipulated true-volume relation. They do not silently impose `a_s=J` at finite grain modulus. Pure phases make the parent's within-phase normalization redundant; the new cross-phase composition ratio is correctly identified as a constitutive extension.

### D-03 — Fracture energy and primitive/reduced derivative chains: pass

Locations: `ct-model-I`, `ct-model-II`, `ct-composition-force`–`ct-composition-chain`, `ct-primitive-variation`–`ct-fraction-equilibrium`, and `ct-reduced-energy`–`ct-reduced-derivatives`.

Model I correctly sums constituent microforces into one damage balance, rather than imposing two independent balances on one field. Model II includes the degradation, toughness, and regularization-length derivatives with respect to the solid mass ratio. The weights are current phase volumes for crack storage, not initial solid fractions.

I checked the important cancellations and distinctions directly. Holding transported weights fixed gives `H_r = sum rho_j psi_j,r`, not a derivative of the full weighted density that counts mass twice. The solid multiplier includes `rho_s K_zeta Z_s`; the composition terms cancel from fraction equilibrium but remain in mass potentials. The explicit `h_s/r_s` term cancels from the fixed-composition insertion potential through its pressure derivative, while composition and pressure effects remain. In the reduced chart, the fraction derivative is `-J p_s*`, the mass derivative is `mu_i`, and the off-equilibrium deformation derivative includes the full pressure sum minus Q. Replacing that stress by its equilibrium form before fraction equilibrium would be wrong; the manuscript explicitly warns against it.

### D-04 — Metric, scalar distension, and pressure-path correction: pass

Locations: `ct-gradient-rate`, `ct-stress-microstress`, `ct-scalar-compatibility`, `ct-compatible-family`, `ct-tensor-pressure-path`; `validation/fracture_constitutive.py`.

The spatial gradient `z=F^{-T}q` generates the stress `-z tensor xi` and reference microstress `J F^{-1}xi`. Transporting that same argument through both extended scalar-distension derivatives is essential and is stated. The chosen energy family satisfies the scalar trace restriction without claiming unrestricted tensor-distension compatibility. The elastic, grain-compression, and fracture pieces have consistent measures and dimensions.

The fixed-pressure density-elimination chain retains the nonzero tensor proportional to `phi_s p_E z tensor h_s,z /(p_E+K_gs+h_s)`. A scalar-only Biot substitution would lose this term; neither the candidate derivation nor the implemented primitive chart does so. Positivity, residual stiffness, and the lack of a tensile-only split are explicitly stated. Thermodynamic admissibility is not confused with global ellipticity.

### D-05 — Capillary correction, first law, and dissipation: pass

Locations: `ct-domain-variation`–`ct-total-momentum`, `ct-conservative-rate`–`ct-total-energy`, and `ct-drag`–`ct-dissipation`.

For degree-one Q, the domain shape term supplies the additional aggregate skeleton traction Qn. The stated phase tractions sum to `sigma' - p_E I`, while the reversible fraction forces sum to zero. Their power generally does not vanish: retaining it is necessary to reconcile the free-energy and kinetic balances.

The conservative interfacial storage rate and matching Q div(v_S) term are paired explicitly. Fluid intrinsic-density work uses the phase-following derivative, while fraction work remains skeleton-following. The omitted advective density work that would arise from using the parent's printed skeleton derivative is correctly identified. These are disclosed corrections, not hidden claims that the printed parent already contains the new result.

Subtracting the displayed free-energy rate from the thermal first law gives the stated Coleman–Noll coefficients. The caloric extension and entropy balance do not set entropy to zero merely because the branch is isothermal. The damage resistance contributes R d_dot. Conservative kinetic transport gives the factor one-half in conversion power, and total mass conservation converts the kinetic source sum to `sum c_i Delta_i`. Consequently the affinity contains `mu_i+Delta_i`, and the specified drag/reaction/damage laws give the nonnegative dissipation used by the closed-system identity. The warning about an inconsistent reacting quasistatic truncation is justified.

### D-06 — Strong/weak equations and boundary scope: pass

Locations: `ct-reference-acceleration`, `ct-mass-weak`–`ct-closed-energy`, final scope paragraphs; `moose_app/EQUATION_MAP.md`; `FourPhaseRow1D.C` and `FourPhaseEnergy1D.C`.

The common-reference mass flux and fluid convective acceleration carry the correct F inverse. Integration by parts gives the displayed mass flux, traction, and outward microtraction signs. The closed-material boundary constrains relative normal tests, leaving common normal traction and admissible relative tangential slip; it does not prescribe independent incompatible fluid normal traction and impermeability data.

The 18-row code uses the equivalent total-momentum row plus the two fluid momentum rows, preserves fluid inertia/advection and conversion momentum, and includes both kinetic offsets in the reaction row. Pressure auxiliaries avoid introducing unrepresented second gradients. The material retains the non-equilibrium energy derivative and all composition/metric chains using AD-valued quantities. Damage bounds are used for the physical homogeneous/unloading decks; the increasing interior MMS damage justifies its equality row. The absence of general reservoir work, multidimensional crack propagation, and a nonuniform unforced discrete-energy theorem is accurately disclosed.

### D-07 — Verification claims, frozen PDF, and evidence limits: pass

Locations: `sections/verification.tex`; all current validation scripts and evidence; `build/main.pdf`; `figures/homogeneous-convergence.*`.

After inspecting the constitutive module/checker and homogeneous reference script, I ran unchanged copies. All 204 check records reproduce exactly, including their individual errors and source hashes. The maximum scaled error is 5.566405739121372e-10. Both complete homogeneous scientific result records also reproduce exactly, including the endpoint states, pressures, phase fractions, energy ledger, mass defect, and four-step-count backward-Euler refinement. The maximum homogeneous energy defect is 9.787309851461146e-15; the mass defect is 4.440892098500626e-16.

I inspected the material/kernel source, symbolic MMS generator, and compiled checker. Independent parsing of the archived CSVs reproduces every reported manufactured error/order and all six homogeneous endpoint states and mass defects. The raw Jacobian logs contain the four reported relative discrepancies, with maximum 1.27483e-8; the unloading CSVs retain damage 0.3 in both models. The material-probe summaries are hash-bound to their raw runs and independent reference comparison. I did not rerun compiled MOOSE; these are source and recorded-output checks, distinct from the independently executed Python replays.

The manuscript's limitation on fluid-mass spatial order is appropriate: the decreasing orders in the fixed-time-step sequence are not relabeled second-order convergence. Forced MMS is not represented as unforced energy decay or reservoir validation. Figure data and plot instructions match the recorded time-refinement claim; the shipped PNG was visually inspected.

A fresh LuaLaTeX/BibTeX build from the unchanged scratch sources succeeded (15 pages). Layout-preserving text extraction of the rebuilt PDF is byte-identical to extraction of the shipped PDF. The rebuilt log search found no warnings, overfull boxes, or undefined references. This verifies source/rendered-text correspondence, not just a PDF filename or digest.

### D-08 — Optional notation aid

Location: opening definitions and `ct-current-mass`, together with the later energetic and microforce notation.

A compact notation table could improve navigation through the two density measures, two reference settings, phase intrinsic-density symbol r_i versus reaction-rate symbol r_m, and reference/spatial crack gradients q/z. These quantities are currently defined adequately and the indices resolve the meanings. This is optional reader assistance, not a scientific defect or required revision.

## Commands and outcomes

All scientific replay commands used the unchanged /tmp snapshot copy. Principal commands were:

- Python `pathlib/json/hashlib` audit of all 127 manifest entries, set differences, manifest/ID equality, and the nested bindings enumerated in D-01: all passed.
- `python3 validation/check_full_constitutive.py > /tmp/r2-derivation-99u36dgy/constitutive.json`: exit 0, 204/204, complete check records identical. Its optional Git metadata probe reports that the scratch archive is not a Git repository and records the revision as unavailable; no scientific check failed.
- `python3 validation/homogeneous_reference.py --output /tmp/r2-derivation-99u36dgy/homogeneous.json`: exit 0, complete scientific results identical to the canonical record.
- Python `csv.DictReader` recalculation of all manufactured errors/orders and homogeneous endpoint/mass statistics, plus inspection of Jacobian and unloading records: zero discrepancies.
- `latexmk -g -lualatex -outdir=/tmp/r2-derivation-99u36dgy/rebuilt main.tex`: exit 0.
- `pdftotext -layout` on shipped and rebuilt PDFs, followed by `cmp`: exit 0, identical extracted text.
- Search of rebuilt log for warnings/overfull boxes/undefined references: no matches (the search command therefore returned 1, not a build failure).

An initial attempt to invoke `python` failed because that alias is absent; subsequent commands used `python3`. One orchestration-string syntax error occurred before a raw-record audit command executed; the corrected command completed as reported. Neither event changed scientific inputs or results.

After writing, this report was reread and the immutable manifest, ID, and all 127 payload hashes were checked again. They remain unchanged, with no missing, mismatched, or unlisted payloads.

ACCEPT
