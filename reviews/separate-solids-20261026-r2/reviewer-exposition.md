# Independent simulated review — exposition, notation, and claims

## Identity, authority, and isolation

Snapshot reviewed: `separate-solids-20261026-r2/snapshot`; identifier `8bb8f20293fb8382fe451520033bb41e9f90a118c362b03e3a252133f90ab67e`.

This is an independent simulated scientific review, not an external journal report. I read the supplied reviewer-isolation and exposition-notation-audit instructions. Scientific authority was the packaged exact parent TeX at revision `b0610a4f520de54bd164d345e6654a8b206ba376`, interpreted under `references/notes/constituent-scope-contract.md`. Historical Model II records are not current scientific authority. I did not access the live manuscript, other reviewers' reports, prior-round reports, external sources, or sibling repositories. I did not list any review-report directory. Traversal was restricted to the explicitly authorized snapshot, with `reviews` pruned. No agents were spawned. Scratch calculations and PDF rasterizations were written under `/tmp/r2-exposition-audit`; this report is my only non-scratch write. No snapshot file was modified.

## E-01 — Frozen-surface integrity: passed

Before scientific reading, Python `hashlib.sha256` checked the manifest, identifier, and every manifest entry. The exact initial command was a `python3 -` here-document with `p=Path(<snapshot>)`, `m=json.loads((p/'MANIFEST.json').read_text())`, and, for every `(k,v)`, comparison of `sha256((p/k).read_bytes()).hexdigest()` with `v`. An `os.walk(p)` pruned `reviews` before comparing all relative filenames with manifest keys; only `MANIFEST.json` and `SNAPSHOT_ID` were self-excluded. Output:

```
MANIFEST SHA256 8bb8f20293fb8382fe451520033bb41e9f90a118c362b03e3a252133f90ab67e
SNAPSHOT_ID      8bb8f20293fb8382fe451520033bb41e9f90a118c362b03e3a252133f90ab67e
Payloads: 134 mismatches: [] missing: [] unlisted: []
```

Thus the three defect counts are separately zero. No report-path digest-only exclusions were needed. A first attempted `python` invocation failed because that executable name was absent; `python3` performed the checks.

Command `python3 /tmp/r2-exposition-audit/digests.py` recursively checked all packaged JSON digest surfaces against their resolved shipped paths, not merely against the top-level manifest:

```
Embedded digest checks: 168 mismatches: 0 external rebuild-only binary records: 3
provenance/parent-theory.json 18
validation/evidence/constituent-figure.json 4
validation/evidence/constituent-scope.json 32
validation/evidence/full-constitutive-extended-2026-10-26.json 6
validation/evidence/homogeneous-figure.json 4
validation/evidence/homogeneous-reference.json 1
validation/moose/compiled-evidence.json 28
validation/moose/evidence/implementation-binding.json 23
validation/moose/evidence/manifest.json 44
validation/moose/material-bounds-evidence.json 8
```

The four parent hashes printed in `references/notes/compressible-energy-compatibility-audit.md:56` also match (4 checked, 0 mismatches). No byte-length declarations needing comparison or embedded binary supplement archives occur on these surfaces. The three binary hashes in implementation-binding identify the original application executable, application library, and external framework library: those binaries are not shipped, `rebuild_required` is true, and I did not access original host paths. The historical previous-report digest in `references/notes/capillary-moving-domain-correction.md:59` is not a declaration about a shipped file and was not followed. The `945/945` historical import-preservation count is archival provenance, not a current 134-payload packaging claim or a scientific verification count. These are explicit audit limitations, not silently passed checks.

## E-02 — Source, AUX, PDF, and citation consistency: passed

Command `python3 /tmp/r2-exposition-audit/audit.py` expanded `main.tex` inputs in place, in their actual order; `defs.tex` was handled as macro definitions, not a numbered section. It counted one tag per equation or numbered align row, with nonnumber/notag exclusions. Output:

```
REFS 12 LABELS 67 undefined set()
CITATIONS 7 6 BIB 6 undefined set() uncited set()
EQUATIONS 57 AUX discrepancies []
PDF tags [1, 2, ..., 57] monotone gapless True unresolved ?? 0
FIGURE PAGE 13 ... (Figure 1) ...
FIGURE PAGE 14 Figure 1: Time refinement ...
```

The citation matcher handles optional arguments and cite/citep/citet forms. All six bibliography entries are cited, all six distinct cited keys exist, and the rendered references have six resolved entries. All 12 source cross-reference occurrences resolve to source labels and the corresponding AUX entries. The 57 equation labels map identically to AUX numbers and printed tags. Unreferenced section/equation labels are allowed anchors, not missing references. Important validated anchors are energy partition (7), constituent energy (9), two fracture terms (10), microforce (11), phase pressures (16), scalar compatibility (21), conservative first law (30), reduced derivatives (43)–(44), weak momentum (48), and homogeneous reference (55)–(57).

PDF commands:

```
pdftotext -layout <snapshot>/build/main.pdf /tmp/r2-exposition-audit/main.txt
pdftoppm -scale-to 1200 -png <snapshot>/build/main.pdf /tmp/r2-exposition-audit/page
pdfinfo <snapshot>/build/main.pdf
rg -n 'Warning|Overfull|Underfull|Missing character|undefined' <snapshot>/build/main.log
```

`pdfinfo` reports 16 pages. I inspected rasterized pages 1–16 in four labeled contact sheets, including both tables, the figure, dense governing equations, and the bibliography. No visible clipping, missing glyphs, illegible equation tags, or unresolved references were found. The build-log search returned no matches. Figure 1 is first cited on page 13 and captioned on page 14: a one-page deferral, not a problematic several-page separation. I inspected the supplied rendered build, not a newly compiled manuscript.

## E-03 — Exhaustive notation and decoration audit: passed

The source-level census covers `main.tex` and all four included section files, with comments removed. It matches control words irrespective of braced versus single-token arguments, then parses their attached indices. It does not infer absence from a brace-only regex. Commands were `python3 /tmp/r2-exposition-audit/audit.py` and `python3 /tmp/r2-exposition-audit/notation.py`.

Raw occurrences, in file order **main / introduction / coupled_theory / verification / discussion**:

| Decoration/typeface | Counts by file | Total | Braced / braceless |
|---|---:|---:|---:|
| `bar` | 0 / 0 / 136 / 0 / 0 | 136 | 5 / 131 |
| `hat` | 0 / 0 / 8 / 2 / 0 | 10 | 0 / 10 |
| `dot` | 0 / 0 / 50 / 2 / 0 | 52 | 1 / 51 |
| `mathbf` | 0 / 0 / 321 / 2 / 0 | 323 | 0 / 323 |
| `boldsymbol` | 0 / 0 / 50 / 0 / 0 | 50 | 0 / 50 |
| `mathcal` | 0 / 0 / 104 / 0 / 0 | 104 | 0 / 104 |
| `mathfrak` | 0 / 0 / 7 / 0 / 0 | 7 | 0 / 7 |
| `rm` | 0 / 0 / 18 / 0 / 0 | 18 | declaration inside groups |
| `operatorname` | 0 / 0 / 3 / 2 / 0 | 5 | 5 / 0 |

`tilde`, `overline`, `underline`, `ddot`, and `mathrm` have zero direct occurrences. These are genuine absences; the braceless-positive counts above test the scanner. The unused `dd` definition contains `mathrm` but is not emitted by the manuscript.

Macro expansion matters: `shearmod` and `bulkmod` each occur three times, `grainmod` twelve times, `sder` fifteen times, `pder` thirteen times, and `refenergy` nine times. The first two contribute six additional barred densities; `sder` contributes fifteen additional calligraphic S instances. Thus emitted `bar` and `mathcal` totals are **142 and 119**, respectively; the other listed counts are unchanged. Reference-coefficient abbreviations expand to parent symbols, not new elastic-modulus symbols.

Semantic convention inventory and occurrence checks:

- **Bar:** intrinsic density is explicitly distinguished from partial density at `sections/coupled_theory.tex:23`; true solid deformation/Jacobian is defined at lines 55–68; pressure definitions are at 230–260; intrinsic specific volume at 804. Raw distribution: 70 density marks, 57 pressure marks, 5 true-deformation marks, 2 true-Jacobian marks, 2 specific-volume marks = 136. Expanded density count is 76. None of the 142 emitted uses conflicts with these contextual parent conventions. There is no asserted global rule that a bar means only density; the other explicitly defined meanings are not exceptions requiring removal.
- **Hat:** all 10 occurrences are neutral mass potentials, defined at lines 230–249. The neutral equality of chemical and nonelectrical potentials is explicit. No hatted deformation, fraction, or new pressure is introduced. Exceptions: 0/10.
- **Dot:** 32 current mass-production occurrences (`c_xi` 24, `c_s` 3, `c_f` 5), 1 phase-attached insertion-rate occurrence at line 194, and 19 damage-rate occurrences. The first convention is stated at lines 36–37; the damage material-rate convention is explicitly stated at line 391. None is silently treated as a reference current-volume source. Exceptions: 0/52.
- **Effective-stress prime:** exactly 17 mathematical stress-prime occurrences, all on `sigma_s`, including lines 284, 295, 321, 337, 354, 359, 398, 434, 465, 496, 512, 515, 537, 594, 672, 680, 735. The effective stress is defined by (20); no prime is used to denote damage differentiation. The two `t'` integration-dummy occurrences at `sections/verification.tex:69` and prose apostrophes are not stress decorations.
- **Roman superscript codes:** damage-dependent bulk energy `psi_s^{rm d}` occurs 10 times, defined at lines 88–95; actual microstress superscript `a` occurs 4 times at lines 437, 445, 476, 484, with its role defined at 444–445; parent interaction-energy superscript `int` occurs 3 times at 438, 448, 478. The remaining roman declaration is the insertion/damage work subscript at line 203. Exceptions: 0/18. Transpose/inverse decorations are algebraic operations, not state codes (9 `^T`, 10 `^{-T}`, 8 `^{-1}` in the unexpanded manuscript).
- **Zero indices and evaluation:** a balanced-token scan finds 54 literal terminal-zero subscript occurrences: `s0` 16, `f0` 7, `xi0` 4, `d0` 6, and plain `0` 21. The plain group contains reference-domain zeros and the reference evaluation, plus one integration lower limit at `sections/verification.tex:69`. Nested integral arguments are not counted a second time. Macros add 24 emitted zero indices/evaluations, giving 78. The single integration limit is not a reference-state symbol; no universal zero-decoration rule is asserted, so this is a contextual distinction, not a violation. The evaluation rule at `sections/coupled_theory.tex:136` specifies F=I, intrinsic reference density, d=0, zero damage gradient, fixed fractions; the fixed-isochoric volumetric path and fixed-other-components shear path at lines 140–142 resolve the elastic tangents. All reference-index uses are consistent.
- **Typeface and index conventions:** vector/tensor boldface (323 Roman plus 50 Greek), calligraphic sets/domains/insertion (104 direct), and Fraktur entropy (7) preserve the parent roles. Raw calligraphic uses are S 57, F 3, B 13, B0 19, Bxi0 2, Cxi 8, Cs 1, and the scalar test C 1. The last is explicitly identified as an arbitrary test, not an extra evolution field, at line 710. The phase summation dummy zeta is explicitly identified at line 224, not used as a new composition state. s/f/xi, A/B/g/w, S/F, reference X/current x, and current w/reference W fluxes are defined at lines 4–8, 24–50.

New physical symbols are phase-field associated: d, q_d, h_s, g_s, G_cs, ell_s, kappa_s, Y, xi_d/Xi_d, b_d, R, t_d/t_d0, eta_d/eta_d0, and the actual damage-power coefficient a_d. The inherited nonfracture quantities are not relabeled as a new mass variable, energy density, pressure family, reaction coefficient, or elastic modulus. In particular `K_s|_0` is consistent with the parent grain modulus (`references/parent-theory/sections/correspondence_to_other_theories.tex:838`), not the distinct transformed `K_s^star` (`.../multicomponent_solids.tex:6000`). The current tangent caveat at candidate lines 145–147 and 614–621 avoids claiming a constant tangent where the EOS does not have one. Exceptions or unresolved conventions found: **none**.

## E-04 — Scientific structure and strength of claims: passed

The central separate-constituent claim is genuinely in the equations, not only the prose. `sections/coupled_theory.tex:151` and 153 retain distinct phi_A G_cA and phi_B G_cB weights, with fixed constituent parameters and one shared d. The common motion, separate intrinsic compressibility, distinct gas/water phases, and mass balances remain at lines 4–69. The scalar damage force is the derivative of the sum and the spatial-gradient metric generates mechanical stress (lines 160–168 and 283–287). Phase-volume variation is not discarded: solid pressure contains `-h_s`, while the explicit crack terms cancel only in the mass potential before fraction equilibration (lines 230–259). This distinction is clearly stated and scientifically important.

Parent transfer-work normalization is retained in (18)–(19), consistent with `references/parent-theory/sections/multicomponent_solids.tex:2855` and 2877–2909. The nonzero fluid-following offset is not replaced by a zero-solid-velocity assumption in the governing system. The capillary moving-domain and fluid-following density-work corrections are explicitly distinguished from inherited parent accounting at candidate lines 451–459, not falsely represented as unchanged parent formulas. The closed material boundary and restrictions on relative normal variations are declared at lines 16–21 and revisited at 752–757. The local energy, kinetic conversion, and damage terms have consistent signs in the displayed free/kinetic/total identities. Positive drag alone is correctly not used to prove invertibility of the conversion-shifted relative-flow resistance (lines 631–633).

The theory is a finite-deformation, scalar-distension, four-phase specialization with a specified illustrative constitutive family. Constitutive checks support tested local derivatives and power identities, not existence/global ellipticity. The homogeneous zero-velocity solution is an exact spatially uniform reduction with a numerical temporal reference, not finite-element spatial verification. The compiled tests establish stated one-dimensional plane-strain implementation paths; manufactured forcing checks interior operators, not general open-reservoir boundaries or an unforced discrete-energy theorem. These limits are explicit at `sections/verification.tex:29`, 95–97, 120–121, 166–177, and 200–204, and `sections/discussion.tex:10`. I impose no new multidimensional, calibrated-mineral, or crack-path benchmark requirement on this scope.

## E-05 — Numerical claim audit: passed within the stated evidence scope

Command `python3 /tmp/r2-exposition-audit/numbers.py` independently counted selected check records, recomputed temporal norms/orders and energy arithmetic, reconstructed initial masses and endpoint energies from the printed constitutive parameters, and read raw compiled CSV/log values. It did not merely compare one summary with another.

- `sections/verification.tex:13`–23: the three nonunit, nondiagonal states, solid fractions 0.12/0.43/0.81, centered-difference step 2e-6 and tolerance 3e-7 are defined in `validation/check_full_constitutive.py:30`–45. The selected record count recomputes to **119 = 82 I/ + 37 shared**, all passed; maximum scaled error **5.566405739121372e-10**, matching 5.57e-10. The 85 Model II records are excluded.
- Lines 34–65: F=diag(1.35,1,1), density/modulus/shear/volumetric tuples, initial fractions, pressure 0.2, zero initial damage, constituent kappa/Gc/ell tuples, capillary coefficients 0.3/0.8, stoichiometry (-1,0.8,0,0.2), mobility 0.08, and viscosity 0.6 match `validation/homogeneous_reference.py:16`–42 and the Model I constitutive functions. Independently reconstructed initial reference masses are **(0.8262, 1.0293750000000002, 0.25633333333333336, 0.4383125)**, sum **2.5502208333333334**. Fractions sum to one and stoichiometric mass coefficients sum to zero.
- Lines 89–110: the source uses DOP853 with rtol 2e-11, atol 2e-13, and samples 101 reference states. Recorded extent **5.265197524434686e-5**, damage **0.08128061680180863**, and pressure **0.19458545150166365** round to Table 1. Recomputing energy directly from printed F, masses, densities, capillarity, and phase energies gives **0.4638308381138835** initially and **0.45312841734199844** at the endpoint. Independently recomputed solid pressures are **0.1945854515016634** and **0.19458545150166295**. All endpoint fractions are positive and sum to one. Using recorded integrated dissipation 0.010702420771894722 yields ledger defect **9.787309851461146e-15**. The 4.440892098500626e-16 trajectory mass defect is recorded in the reference output; I checked its algorithm and conservation algebra, but did not rerun the ODE trajectory in this seat.
- Lines 115–128 / Figure 1: state errors recalculated from recorded endpoints are **3.260637123653951e-4, 1.5135913122934472e-4, 7.265858270865018e-5, 3.556212375538061e-5** for 20/40/80/160 steps. Recomputed log2 ratios are **1.1071781794, 1.0587705834, 1.0307917407**. `plot_constituent.py` selects Model I only; the dashed slope uses 0.008 dt, correctly an illustrative first-order guide, not another solution. The rendered figure agrees with these coordinates.
- Lines 132–151: the documented 18-row unknown map is consistent with the retained quantities. The material comparison tolerance 2e-11 is in `validation/moose/check_material_and_bounds.py:28`; recorded Model I probe discrepancies are at most **4.746203430272544e-15**. Raw `jacobian1.log` prints **1.26355e-8** and **1.2654e-8**, consistent with the manuscript's upper bound 1.266e-8 and 2e-6 threshold.
- Lines 153–159: reading the final positive-time raw homogeneous CSV rows and reconstructing extent from A mass gives independent-BE discrepancies **1.2685707519166645e-15, 1.1102230246251565e-16, 3.9544241362335364e-16** and total-mass defects **2.353672812205332e-14, 6.217248937900877e-15, 3.552713678800501e-15**. These support the quoted bounds 1.3e-15 and 2.4e-14.
- Lines 170–190: the input specifies dt=0.001 and end time 0.01. Raw 4/8/16-element MMS CSV displacement errors are **2.6039716249504e-4, 6.5098563458661e-5, 1.6274569140977e-5**; damage errors **1.7459343984041e-3, 4.3817621863728e-4, 1.0959607565113e-4**. Last orders recompute to **2.0000063581** and **1.9993150462**, matching Table 2. Fine-grid gas/water errors **3.8402452508595e-8 / 5.0204193598546e-8** and last orders **0.6440936251 / 0.7283180667** support the explicit fluid-rate caveat; second-order fluid convergence is not claimed.
- Lines 193–198: `unloading_model1.i:78` prescribes initial damage 0.3; the recorded override ends the run at 0.1. All four positive-time CSV rows retain 0.3 exactly at printed precision. The 1e-12 tolerance is in the checker. The t=0 CSV row is an uncomputed postprocessor placeholder, as expressly documented in `SUPPLEMENT.md`; it was not treated as physical zero initial damage or evidence of spontaneous damage creation.

No Exodus/netCDF/HDF5 container is packaged in this snapshot, so no container-based field extrema claim was invented. Raw CSVs here are the archived solver postprocessor outputs, not substitutes for a shipped container. I did not rebuild MOOSE, rerun the full checker/ODE, or claim independent numerical reproduction of the recorded finite-difference trajectories. The verified results are integrity, source-to-evidence traceability, scalar reconstruction, raw-output comparison, and claim classification. Those limitations do not invalidate the limited claims printed in the manuscript.

## Required revisions and optional notes

**REQUIRED:** None found in this independent review.

**OPTIONAL E-06:** At `sections/verification.tex:6`, the generic reference to the accompanying validation directory could link the exact constituent-scope summary for faster navigation. This is a usability suggestion only: `SUPPLEMENT.md:3` already names Model I and the constituent selection, and the current manuscript's counts and single-branch figure are correct. No change is needed to the scientific scope or existing evidence.

## Overall readiness and final integrity

The manuscript is scientifically ready within its declared theory, constitutive-check, homogeneous-reference, and one-dimensional implementation scope. Separate A/B toughnesses are actually retained; shared motion/damage does not collapse their phase-volume contributions; gas and water remain distinct. Parent notation and the actual normalization of the elastic coefficients are retained. Numerical assertions are appropriately qualified, and no required exposition, notation, citation, rendering, provenance, or numerical-claim correction was identified.

Final recheck after writing this report: manifest SHA-256 remains `8bb8f20293fb8382fe451520033bb41e9f90a118c362b03e3a252133f90ab67e`; all 134 payload digests match, with 0 missing, 0 mismatched, and 0 present-but-unlisted files (the two metadata self-exclusions retained). This report was reread to confirm one terminal verdict line.

VERDICT: ACCEPT
