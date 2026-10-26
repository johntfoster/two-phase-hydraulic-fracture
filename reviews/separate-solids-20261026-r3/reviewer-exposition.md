# Independent simulated review — exposition, notation, and claims

Snapshot: `1708fe96a5e171840f77b4db5cd308efc985ffe10c852a818a0e1e08ff06da2c`  
Seat: exposition/notation; review date: 26 October 2026.

## Assessment and comments

The manuscript is ready within its explicitly stated theoretical and one-dimensional implementation scope. It consistently presents two separately compressible solids, their distinct degradation functions and constant toughnesses/lengths, one common motion and damage field, and separately compressible gas and water. It does not present an effective single-solid law as the governing theory. The explanation of current phase-volume weighting, transported mass weights, damage-gradient metric, insertion work, and the two identified corrections to the parent accounting is sufficiently explicit. The numerical discussion appropriately separates local constitutive checks, homogeneous time convergence, and forced compiled spatial verification.

### REQUIRED

None identified in this seat's review.

### OPTIONAL

**E1 — Identify which solid mass fraction indexes the derivative-test states.** At `sections/verification.tex:13`, “solid mass fractions (0.12, 0.43, 0.81)” could more precisely read “solid-B mass fractions within the solids.” The packaged states give these as `rho_B/(rho_A+rho_B)`, equivalently the ratio of the corresponding reference masses: see `validation/check_full_constitutive.py:43` and `validation/check_full_constitutive.py:45`. This is a wording clarification, not an error in the numerical results, and does not require introducing a new manuscript symbol.

## Isolation and limits

All scientific reads were from the assigned immutable snapshot. The only other document reads were the assigned `reviewer-isolation.md` and `exposition-notation-audit.md` protocols. I did not read live scientific sources, prior rounds, another review, sibling repositories, or external sources; I did not contact another agent. I listed the snapshot root only, not its enclosing review directory. No forbidden review-directory traversal or exposure occurred. Scratch scripts, extracted text, and page images were written in `/tmp`; the only project write was this report.

No compiled PDE run or build was performed. I inspected the existing raw CSV/log records, the controlling sources and input/generator paths, and independently recomputed the arithmetic below. I did not reproduce the entire DOP853 trajectory or every finite-difference derivative. The 101-state mass maximum remains a recorded homogeneous-reference result, with its generator and parameters checked; it is not represented here as an independently rerun trajectory. No Exodus/HDF5/netCDF field containers are in the 134-payload snapshot. Thus the reported spatial L2 errors were checked from the raw observable records, not independently reintegrated from stored nodal fields.

The historical Model II branch, historical derivation notes, and preservation metadata were not treated as authority over the current TeX and `references/notes/constituent-scope-contract.md`. The exact 18-file parent closure at revision `b0610a4f520de54bd164d345e6654a8b206ba376` was used for notation/source comparisons.

## Frozen-surface checks

Commands actually used for initial and final checks:

```text
python3 /tmp/exposition_audit.py
python3 /tmp/exposition_nested.py
```

The first script reads the explicit snapshot's manifest, SHA-256-hashes every listed path, and independently walks the snapshot with every directory named `reviews` pruned before traversal. It compares path strings without stripping leading dots. `MANIFEST.json` and `SNAPSHOT_ID` are the two explicit metadata exclusions. Initial and final output was:

```text
MANIFEST 1708fe96a5e171840f77b4db5cd308efc985ffe10c852a818a0e1e08ff06da2c
SNAPSHOT_ID 1708fe96a5e171840f77b4db5cd308efc985ffe10c852a818a0e1e08ff06da2c
payloads 134
mismatches []
missing []
unlisted []
digest_only []
```

The nested script recursively inventories all 64-hex digest declarations in the eleven JSON payloads, matches them to recomputed shipped bytes, and checks explicit path keys against their root/parent/MOOSE-relative resolution. The active-run log/CSV associations are also checked by the unchanged scope selector. Results, identical on the repeat pass:

| Digest surface | Verified shipped digest declarations | Mismatch / listed shipped input missing |
|---|---:|---|
| `provenance/parent-theory.json` | 18 | none |
| `validation/evidence/constituent-figure.json` | 4 | none |
| `validation/evidence/constituent-scope.json` | 32 | none |
| `validation/evidence/full-constitutive-extended-2026-10-26.json` | 6 | none |
| `validation/evidence/homogeneous-figure.json` | 4 | none |
| `validation/evidence/homogeneous-reference.json` | 1 | none |
| `validation/moose/compiled-evidence.json` | 28 | none |
| `validation/moose/evidence/implementation-binding.json` | 23 | none among shipped inputs |
| `validation/moose/evidence/manifest.json` | 44 | none |
| `validation/moose/evidence/preservation.json` | 0 | no digest declarations |
| `validation/moose/material-bounds-evidence.json` | 8 | none |

The three unmatched digest declarations are explicitly historical build-environment artifacts, not missing manifest payloads: `/executable_sha256` (`b9167820…325a6`), `/library_sha256` (`5059a8ca…78a85`), and `/framework_library_sha256` (`021cd9c0…f11a`) in `implementation-binding.json`. Their binaries are not shipped and were not read elsewhere. The record says `rebuild_required: true`; `SUPPLEMENT.md:67` onward explicitly describes the external framework/toolchain dependency. This bounds binary reproducibility, not the integrity of the shipped source/log/CSV evidence. No nested byte-length declarations or embedded archive manifests were present. The historical `preservation.json` count of 945 is not a claim that this smaller review packet contains 945 files, and was not independently reproduced.

After inspecting `validation/summarize_constituent.py` in full and confirming that its default mode only reads snapshot-relative files, I ran:

```text
python3 validation/summarize_constituent.py > /tmp/exposition-scope-recomputed.json
cmp validation/evidence/constituent-scope.json /tmp/exposition-scope-recomputed.json
```

`cmp` exited 0 with no output: the complete selected record, not merely its pass count, is byte-identical. No freshness probe or external scientific access occurs in this selector. No frozen report was modified.

## Complete notation and decoration audit

### Rules and contextual definitions

The audit covered `main.tex`, its actual input order (`defs.tex`, introduction, coupled theory, verification, discussion), and every occurrence in those sections. Parent notation is expressly retained at `sections/coupled_theory.tex:6`; its phase/component specialization is explained at lines 7–10. The controlling parent defines the common motion and thermal sets at `references/parent-theory/sections/multicomponent_solids.tex:26` and `:42`, the stress-prime convention at `:17`, and phase/skeleton rate distinctions at `:63`–`:102`.

The candidate's operative conventions are:

- Intrinsic versus partial densities and material rates: `sections/coupled_theory.tex:23`, `:32`, `:36`; phase-reference insertion versus current production: `:36`–`:47`.
- True deformation/distension and intrinsic reference constants: `:55`–`:69`; reference versus spatial damage gradients: `:71`–`:84`.
- Damage-qualified bulk specific energy and volume-specific fracture energy: `:89`–`:104`; separate `G_cs`, `ell_s`, and `g_s`: `:113`–`:116`.
- Reference evaluation `|_0` and the held-fixed paths for shear/volumetric energy derivatives: `:136`–`:147`.
- Neutral hatted mass potentials and the distinction from the unqualified parent potential: `:229`–`:249`.
- Effective stress and transported metric: `:282`–`:300`; current/reference microstress and microtraction: `:365`–`:374`.
- Damage dot follows the shared solid motion: `:392`; entropy and internal interaction energy: `:408`–`:449`; actual damage-power superscript `a`: `:444`–`:445`.
- Parent drag/reaction symbols and damage normal cones: `:555`–`:587`; parent current versus reference fluid bulk modulus: `:619`–`:622`.
- Independent reference mass is the product `J rho_xi`, not a canceled factor: `:647`–`:657`; all other derivative arguments are held fixed: `:678`; reference time derivatives: `:701`.

There is no asserted universal rule that every overbar denotes a density, every zero is a reference configuration, or every prime is a stress. The contextual distinctions above are important. They resolve every observed occurrence. New physical notation is damage/fracture notation; code-only abbreviations are translated in `moose_app/EQUATION_MAP.md:58` onward. The macros `shearmod`, `bulkmod`, and `grainmod` render existing energy derivatives or `K_s|_0`, not additional physical modulus symbols. In particular the specific-energy normalization is not silently replaced by the parent's transformed-stress `K_s^star`.

### Exhaustive counts

A balanced-brace/single-token scanner counted braced and brace-less command arguments; comments and prose apostrophes were excluded where appropriate. Source counts below exclude macro definitions as declarations, while the expanded column includes all their actual manuscript uses. The input-path underscore in `sections/coupled_theory` is not a mathematical subscript. Commands used were:

```text
python3 /tmp/exposition_tex.py
python3 /tmp/exposition_more.py
```

| Decoration/typeface | Explicit manuscript occurrences | Braced / brace-less | After custom-macro expansion |
|---|---:|---:|---:|
| `bar` | 136 | 5 / 131 | 142 (5 / 137) |
| `hat` | 10 | 0 / 10 | 10 |
| `dot` | 52 | 1 / 51 | 52 |
| `mathbf` | 323 | 0 / 323 | 323 |
| `boldsymbol` | 50 | 0 / 50 | 50 |
| `mathcal` | 104 | 0 / 104 | 119 |
| `mathfrak` | 7 | 0 / 7 | 7 |
| `rm` scope switches | 18 | 0 / 18 | 18 |
| mathematical prime marks | 19 | 17 stress + 2 integration-variable marks | 19 |
| subscript markers, including nested markers | 1067 | balanced braced/single-token parse | 1167 |
| superscript markers, including nested markers | 108 | balanced braced/single-token parse | 120 |
| `overline`, `widehat`, `tilde`, `widetilde`, `ddot`, `underline`, `bm`, `mathrm` | 0 each | 0 / 0 | 0 each |

The definition file additionally contains two literal `bar`, two `mathcal`, and one `mathrm` in macro bodies; these are definitions, not extra rendered occurrences. All custom macro use counts are: `grainmod` 12, `shearmod` 3, `bulkmod` 3, `sder` 15, `pder` 13, `refenergy` 9. Other custom abbreviations in `defs.tex` are unused. Thus the six actual shear/bulk coefficient uses add six density bars, six `s0` suffixes, and six evaluation subscripts; `grainmod` adds twelve evaluation subscripts; `sder` adds fifteen calligraphic-S instances. No low-count decoration resulted from ignoring brace-less macros.

Full decorated-base inventory:

- Expanded bars: `rho` 76, true-deformation `mathbf F` 5, true-volume `J` 2, pressure `p` 57, specific-volume `v` 2. Explicit density bars before expansion: 70. All comply with their locally defined meanings.
- Hats: `mu` 10, all neutral mass potentials. Locations: coupled theory lines 237, 238, 242, 247, 262, 266, 501, 663; verification lines 70, 84. No exceptions.
- Dots: production `c` 32, phase-attached insertion `mathcal C` 1, damage `d` 19. The insertion-dot occurrence is coupled theory line 193; the damage convention is explicitly stated at line 392. No rate-convention exceptions.
- `mathbf`: v 98, n 6, F 41, X 18, x 75, W 6, w 2, q 12, I 19, b 14, t 6, a 10, g 9, N 2, k 5. Vector/tensor typefaces are consistent; scalar tensor components such as `F_12` are correctly not bold.
- `boldsymbol`: chi 13, xi 15, sigma 17, Xi 5. All have the indicated motion/vector/tensor roles.
- `mathcal`, explicit: S 57, F 3, B 34, C 10; expanded S 72, others unchanged. These are phase sets, regions, and the parent's accumulated insertion, not an asserted universal set-only convention.
- `mathfrak`: entropy s 7. Roman scopes: d 10 (damage-dependent bulk qualifier), a 4 (actual damage microstress), int 3 (interaction energy), ins,d 1 (insertion/damage work). A single-token scanner alone returns the leading `i` for the last two roman scopes; the enclosing complete groups were checked, not misreported as four symbols named i.

Full explicit superscript payload inventory (108 total): `-1`:8; `1/3`:2; `-T`:10; `T`:9; `rm d`:10; `-2/3`:2; `2`:34; `-1/3`:1; `t_2`:2; `rm a`:4; `rm int`:3; `-10`:1; `-7`:1; `-6`:2; `t`:1; `-11`:2; `-13`:1; `-15`:2; `-16`:1; `-5`:3; `-8`:3; `-14`:1; `-4`:3; `-3`:1; `-12`:1. Expansion changes only the count of `2` to 46. Algebraic inverse/transpose/powers, time integration bounds, scientific-notation exponents, and named qualifiers were checked separately; no convention exceptions were found.

Full explicit subscript payload inventory (1067 total; tokens shown without their outer braces): `t`:12; `mathcal S`:51; `mathcal F`:1; `0`:21; `f`:167; `xi`:295; `mathbf X`:16; `mathbf x`:69; `m`:3; `xi(m)`:6; `(m)`:7; `s`:175; `s0`:16; `d`:45; `cs`:4; `cA`:5; `cB`:5; `A`:17; `B`:13; `12`:1; `s in {A,B}`:1; `xi0`:4; `t_1`:2; `1`:4; `2`:4; `4`:2; `mathcal B`:7; `mathcal B_{xi0}`:1; `rm ins,d`:1; `partial mathcal B`:4; `zeta`:15; `E`:24; `mathcal B(t)`:1; `d0`:6; `gamma`:6; `f mathcal S`:5; `[0,infty)`:1; `(-infty,1]`:1; `f0`:7; `g`:5; `w`:5; `mathcal B_0`:16; `partial mathcal B_0`:2; `A(1)`:1; `B(1)`:1; `g(1)`:1; `w(1)`:1; `(1)`:6; `xi(1)`:3; `,X`:1. Expansion changes `mathcal S` to 66, `0` to 39, `f` to 174, `xi` to 333, `s` to 188, `s0` to 22, and `12` to 4; all others are unchanged. These yield 1167.

### Complete contextual exceptions to naive decoration rules

These are not required corrections; they make the audit's treatment of all apparent exceptions explicit:

1. Of 142 expanded bars, 9 are neither density nor pressure: true `F` at coupled-theory lines 58, 68, 291, and twice at 293; true `J` twice at line 59; intrinsic specific `v` at lines 804 and 806. Equation (4) supplies the true-deformation relations; the specific-volume definition is explicit. All 9 comply with parent notation.
2. There are 54 explicit zero-bearing subscript tokens (`0`:21, `s0`:16, `xi0`:4, `d0`:6, `f0`:7), or 78 after expansion. Exactly one is a time integration lower bound rather than a reference/initial designation: `sections/verification.tex:69`, equation (55). Reference-surface traction `t_d0` occurs at coupled-theory lines 369, 374, 763, with its transformation stated at 374. Reference viscosity `eta_d0` occurs at verification lines 65, 72, 85 and is named as such. The remaining zero suffixes and evaluation bars have their stated reference/initial meanings; no unresolved occurrence remains.
3. Of 19 mathematical primes, 17 decorate the fixed-intrinsic-density effective solid stress; the other 2 decorate the dummy integration time `t'`, both at `sections/verification.tex:69`. These do not change the stress convention. The 12 remaining apostrophes in the manuscript are prose punctuation and are not mathematical decorations.

## Source, AUX, and rendered cross-checks

The source expansion was performed at each `input` location, then one number counted per `equation` or numbered `align` row. Nested `split`, `aligned`, and `gathered` rows were not incorrectly counted as new equations. The result has 57 numbered equations and 57 equation labels. Every source label number agrees with `build/main.aux`; the PDF's right-margin printed tags are exactly the monotonically increasing sequence 1 through 57, with no duplicate or gap.

Useful validated map anchors: measures (1), distension (4), constituent energy (9), separate crack energies (10), damage force (11), potentials (16), phase equilibrium (17), transfer rate (19), stress (20), capillary variation/tractions (22)/(23), momentum (24)/(25), microforce (26), entropy/first law (29)/(30), Coleman–Noll collection (31), dissipation (38), compatible family/fluid EOS (39)/(40), reduced-energy derivatives (43)/(44), weak damage (49), closed energy (52), tensor pressure path (53), and homogeneous laws (54)–(57). All source `ref`/`eqref` targets exist. Unreferenced equation labels are not an error.

Citation parsing included optional-argument forms. The six cited keys are exactly the six entries in `all.bib` and exactly the six resolved AUX bibliography keys: `parent2026`, `drumheller1980thermomechanical`, `drumheller2000`, `foster2025`, `bourdin2008`, `borden2016`. Missing cited keys: zero. Uncited bibliography entries: zero. Rendered unresolved `??`: zero. This is an internal citation-consistency check, not an external bibliographic fact-check.

Commands:

```text
pdftotext -layout build/main.pdf /tmp/exposition-main.txt
python3 /tmp/exposition_tex.py
pdfinfo build/main.pdf
rg -n 'undefined|Overfull|Underfull|Missing character|Warning' build/main.log
pdftoppm -png -scale-to 1050 build/main.pdf /tmp/exposition-page
```

Outputs: `Pages: 16`; equation/AUX mismatches `[]`; printed tags `1..57`; missing references `[]`; missing citations and uncited bibliography sets empty; `PDF_questionmarks 0`. The log search returned no matches. I visually inspected all sixteen rendered pages using four four-page contact sheets. Equations, captions, Greek glyphs, table rules, and the one active-branch plot were readable without visible clipping or collision. Figure 1 is first cited on page 13 and appears with its caption on page 14: one-page lag, not a several-page deferral. Table 1 likewise moves from its page-13 callout to page 14; Table 2 appears on page 15 with its discussion. No presentation correction is required.

## Numerical claims and their actual evidence strength

The independent arithmetic command was `python3 /tmp/exposition_numbers.py`, using only `json`, `csv`, `math`, and snapshot reads. It reconstructed the following from printed parameters and recorded raw endpoints, without importing the constitutive implementation:

- Constitutive checks: 82 `I/` records + 32 `damage/` + 5 `admissibility/` = 119 applicable, all marked passed. Maximum scaled error is `5.566405739121372e-10`, consistent with `5.57e-10` at `sections/verification.tex:22`. The finite-difference generator specifies relative perturbation `2e-6` and tolerance `3e-7`; the states reconstruct determinants `1.1891200000000002`, `1.228528`, `1.267896` and B-solid mass fractions `0.12`, `0.43`, `0.8099999999999999`.
- At J=1.35, the printed initial fractions, moduli and equivalent pressure reconstruct fluid pressures `0.7469135802469136`, `0.6580246913580248` and reference masses `[0.8262,1.0293750000000002,0.25633333333333336,0.4383125]`, total `2.5502208333333334`. These agree with the independent-reference data and Model I inputs. The shear/volumetric tangents `[1.4,0.9]`, `[2.6,1.8]`, degradation residuals `[.015,.025]`, toughnesses `[.7,1.1]`, lengths `[.18,.27]`, stoichiometry `[-1,.8,0,.2]`, reaction mobility `.08`, and reference viscosity `.6` agree across the printed formulation, reference script, and active constitutive branch.
- Direct evaluation of the printed energy with these masses gives initial reference energy `0.4638308381138835`. Using the recorded final extent, damage, and fractions gives `0.45312841734199844`. Both round to Table 1. Its final extent `5.265197524434686e-05`, damage `.08128061680180863`, and pressure `.19458545150166365` match the frozen Model I reference, not Model II.
- The recorded final-minus-initial energy plus integrated dissipation recomputes to `9.787309851461146e-15`. This verifies the published ledger arithmetic; it does not independently re-integrate dissipation. The 101-state generator and stated `DOP853` tolerances `2e-11`/`2e-13` are explicit at `validation/homogeneous_reference.py:91`–`:130`. The manuscript's `4.5e-16` mass bound safely covers recorded `4.440892098500626e-16`.
- Euclidean endpoint errors recomputed from the four backward-Euler endpoints are `[0.0003260637123653951,0.00015135913122934472,0.00007265858270865018,0.00003556212375538061]`. Their base-two refinement orders are `[1.1071781794335471,1.0587705833651488,1.0307917406656286]`. Figure 1 uses these Model I points; its dashed reference is the declared first-order line `.008*dt`, not a fitted second solution.
- From the raw compiled CSV endpoints, the 20/40/80-step maximum differences from independent backward Euler are `[1.2685707519166645e-15,1.1102230246251565e-16,3.9544241362335364e-16]`; endpoint total-mass defects are `[2.353672812205332e-14,6.217248937900877e-15,3.552713678800501e-15]`. This independently reproduces the printed upper bounds `1.3e-15` and `2.4e-14`. The uncomputed zero-time CSV postprocessor placeholders were not mistaken for physical initial masses.
- The raw `jacobian1.log:79` and `:84` give relative Frobenius discrepancies `1.26355e-08` and `1.2654e-08`, both below the printed conservative bound `1.266e-8` and the runner's `2e-6` tolerance. These are recorded assembled-Jacobian checks, not a newly executed Jacobian check.
- Raw displacement errors for 4/8/16 intervals are `[2.6039716249504e-4,6.5098563458661e-5,1.6274569140977e-5]`, orders `[2.000016115127083,2.0000063580903706]`. Damage errors are `[1.7459343984041e-3,4.3817621863728e-4,1.0959607565113e-4]`, orders `[1.9944162608431955,1.9993150462381324]`. These reproduce Table 2 rounding. Final gas/water mass errors are `3.8402452508595e-8`/`5.0204193598546e-8`, with last orders `.6440936251360919`/`.7283180666591179`. The manuscript correctly declines a second-order fluid-mass inference or a claimed cause for the plateau.
- The active material-probe record's largest absolute difference is `4.746203430272544e-15`, below its `2e-11` tolerance. Its independent two-point quadrature construction is explicit in `validation/moose/check_material_and_bounds.py:21`–`:29`; I inspected but did not rerun this compiled probe. Every positive-time raw unloading damage observation is exactly `0.3`, consistent with the stated `1e-12` no-healing test tolerance.

The 18-row implementation count matches the stated fields and the equation-to-object map. Spatial test timing (`dt=.001` to `.01`), meshes (4/8/16), and the homogeneous refinement sequence are tied to the shipped generators/decks and raw records. No manuscript number was found to require the archival branch.

The essential hedges bind where needed: local checks do not establish spatial existence/stability (`sections/verification.tex:28`); homogeneous conservation is not finite-element spatial verification (`:97`); MMS verifies forced interior operators, not a reservoir action or unforced energy decay (`:163`); fluid rates are not over-inferred (`:173`); the final paragraph excludes multidimensional crack paths, phase disappearance, calibration, physical validation, and a nonuniform discrete-energy theorem (`:199`). The positive-phase and closed-boundary assumptions also appear in the governing setting, not only in a late disclaimer. No additional multidimensional or calibration work is demanded for acceptance of this stated scope.

## Final integrity confirmation

The manifest and every payload were rehashed at the end with the same results as the initial pass: 134/134 matching; mismatches, listed-but-missing, and present-but-unlisted all empty. Nested shipped digest declarations likewise remain unchanged. The report was reread to verify a single terminal verdict line and no snapshot write.

ACCEPT
