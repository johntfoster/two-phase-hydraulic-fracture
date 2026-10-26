# Independent exposition, notation, and claims review

Snapshot: `fbee6048bce28393b52ab9a7cba1b2aa3949c331613d19198b1`.
Role: simulated scientific reviewer, independent exposition/notation/claim-scope assessment. This is not an external human peer review.

## Integrity, independence, and authority

The SHA-256 of MANIFEST.json equals the assigned snapshot ID. All 134 payload files exist and match; there are no unlisted payloads. Only the expressly self-excluded metadata files MANIFEST.json and SNAPSHOT_ID are additional. The 18 exact parent files also independently match provenance/parent-theory.json and its declared revision b0610a4f520de54bd164d345e6654a8b206ba376.

I inspected only this snapshot for scientific evidence. Before substantive review, I read the workspace SOUL.md, USER.md, TASKS.md, THEORY.md and CODE.md under the session instructions. These administrative/historical references were exposure outside the snapshot, not governing scientific sources; in particular their historical incompressible three-phase equations and task descriptions were not used to judge this manuscript. I did not inspect another review, seek another verdict, or inspect the live manuscript. The first integrity command used unavailable `python`; it was immediately repeated successfully with `python3`. Snapshot checks preceded substantive scientific assessment. No snapshot file was changed; only /tmp audit/render artifacts and this report were written.

The controlling scope is references/notes/constituent-scope-contract.md: separate A/B energies and toughnesses, shared motion and shared d, compressible A/B/g/w, parent notation retained, new physical notation limited to damage/fracture. Historical Model II code and evidence are intentionally archival. Neither calibration nor a three-dimensional PDE solver is an acceptance condition.

## Overall assessment

The manuscript is scientifically readable and ready within its stated scope. Equations (7), (9)–(11) make the constituent separation explicit: current-volume weights phi_A and phi_B multiply distinct G_cA and G_cB terms, while the microforce and microstress are aggregate derivatives for one d. No common-composition competing model or independent second crack field survives in the active manuscript. The equal-parameter limiting case in sections/coupled_theory.tex:793–799 is a valid limit of the retained model, not resurrection of the removed alternative.

The derivation distinguishes transported mass weights, partial and intrinsic densities, current and reference gradients, phase-following and skeleton-following rates, and pressure/fraction equilibrium. The crack-gradient metric term appears in stress (20), reference derivatives (44), and the pressure-path correction (53). The two departures from printed parent energy accounting are explicitly disclosed at sections/coupled_theory.tex:452–461 rather than silently presented as inherited results. The finite-compressibility assumption is maintained; a_s=J is used only as an incompressible limit. The warning against deleting kinetic energy while retaining kinetic conversion terms is appropriately scoped.

The homogeneous, constitutive, and compiled spatial claims are differentiated. Manufactured forcing is not represented as unforced physical validation or an energy-decay theorem. The manuscript expressly limits the compiled claim to one-dimensional plane strain, and its fluid-mass convergence description does not claim an unsupported order. The full constitutive family degrades compression as well as tension, explicitly disclosed at sections/coupled_theory.tex:602–607. There is no need to add calibration or crack-path prediction to support the claims actually made.

## Required items

None identified in this exposition/notation/claim-scope audit. This finding is not a claim that all simulations were independently rerun or that a general existence/stability theorem has been proved.

## Optional improvements (stable IDs)

- **E-01 — Clarify two residual supplement sentences.** SUPPLEMENT.md:56–57 says “the shipped figure” comes from plot_homogeneous.py, although the active Figure 1 is constituent-convergence.pdf, correctly identified with plot_constituent.py in SUPPLEMENT.md:12–15. SUPPLEMENT.md:96–102 also says “the stated Model I/II shared damage field” in its scope paragraph. Identify the first as the archival figure and describe the second as archival implementation capability versus Model I paper claims. The opening scope contract already disambiguates both, so these are documentary polish, not scientific blockers or requests to remove archival bytes.
- **E-02 — Make parent corrections easier to locate.** sections/coupled_theory.tex:452–461 identifies the corrections clearly, but adding the exact parent equation labels or section identifiers to the nearby discussion would shorten a reader's source comparison. The frozen contract already supplies the mapping; no governing equation change is requested.
- **E-03 — Tighten the float layout if desired.** Figure 1 and Table 1 occupy a dedicated page 14 with substantial white space. The figure follows its discussion on page 13, remains legible, has the correct constituent-only legend and caption, and is not misplaced. This is purely typesetting polish.

## Parent notation and definition inventory

The following are the stated/inherited conventions actually relevant to this manuscript; parent-local conventions that belong only to averaging, electrostatics, plasticity, or multicomponent diffusion are not imposed on absent variables.

1. Phase indices xi/zeta, s in {A,B}, f in {g,w}, and calligraphic S/F are retained. Component superscripts are suppressed explicitly because every phase is pure (coupled_theory:4–10; parent material_mass:33–42 and multicomponent_solids:20–36). Bold Latin/Greek symbols represent the existing vector/tensor fields, with bold xi_d/Xi_d added for damage microstress.
2. rho is partial density; bar-rho is intrinsic density. Bar-F and bar-J denote true solid deformation measures; bar-p is intrinsic/equivalent pressure; bar-v is intrinsic specific volume. These are different established uses of a bar, not a universal “intrinsic scalar only” rule. Parent comparison: material_mass density definitions, multicomponent_solids:229–242, 2290–2310, and 4588–4667. Candidate definitions: coupled_theory:23–69, 229–257, 801–815.
3. hat-mu denotes the neutral/chemical mass potential, with mu=hat-mu on this neutral branch (coupled_theory:237–249; parent multicomponent_solids:587–613). The parent material_mass:305–307 also uses hats for local unaveraged fields in an averaging subsection; that local convention does not replace its independently defined hat-mu convention. No averaged/local hat fields appear here.
4. Ordinary dots on c/C retain insertion-rate semantics; material rates are written explicitly with D_xi or D_S. The damage shorthand dot-d is explicitly defined as D_S d/Dt (coupled_theory:396), consistent with damage following the common solid motion. Parent multicomponent_solids:69–100 distinguishes ordinary/heavy dots, but explicit derivative notation here removes ambiguity. There is no heavy-dot macro or unannounced fluid/skeleton-rate switch.
5. A prime on bold sigma denotes effective stress, not a time derivative. Uppercase W and lowercase w retain reference/current mass-flux meanings (coupled_theory:44–51; parent pulled_back_solid_skeleton:288–300). Uppercase X and lowercase x indicate reference/current coordinates. Superscripts T, -T and -1 mean transpose, inverse transpose and inverse.
6. Subscript 0 retains reference/initial meanings; evaluation |0 is specified locally with fixed fractions (coupled_theory:136–147). Reference grain/fluid tangents are K_s|0 and K_f|0; the parent K_s/K_f usage is in correspondence_to_other_theories:811–838. The elastic shear/volume parameters are written as reference derivatives rather than relabeled moduli. They are not new material symbols. The specific versus volume-energy normalization is preserved.
7. Roman d labels the damage-dependent bulk energy; roman a labels actual damage power coefficients; roman int is the inherited interaction-energy suffix. The sole roman ins,d is a source-work label. Fraktur s is entropy, not the solid index; calligraphic C is accumulated material insertion, not the current rate c-dot.
8. The introduced physical symbols are phase-field associated: d, q_d, psi_s^d, h_s, g_s, G_cs, ell_s, kappa_s, Y, xi_d/Xi_d, b_d/R/t_d/t_d0, a_d/xi_d^a, eta_d/eta_d0, and the normal-cone damage constraint. Generic normal-cone notation is defined by its role. The generic Upsilon used in the transport identity already occurs in parent virtual_power_derivation:210–246. No new mass, pressure, reaction-extent, or modulus alias is introduced. Extent is described by the integral of r_(1), not a new composition variable.

### Exhaustive decoration census

Method: traverse main.tex, defs.tex and its four included section files; remove TeX comments; parse each decoration's next balanced braced argument or single unbraced token. Counts below cover every occurrence, not a representative sample. Macro-body source occurrences are counted once in the literal census. A second census expands all manuscript macros and excludes macro definitions to give the rendered-use count. Thus unbraced forms such as bar-rho and boldsymbol-sigma are included. There are no additional included manuscript sections.

| Decoration | Literal source count | Expanded-use count | Complete operand breakdown (literal) |
|---|---:|---:|---|
| bar | 138 | 142 | rho 72; bold F 5; J 2; p 57; v 2 |
| hat | 10 | 10 | mu 10 |
| dot | 52 | 52 | c 32; calligraphic C 1; d 19 |
| mathbf | 323 | 323 | v 98; n 6; F 41; X 18; x 75; W 6; w 2; q 12; I 19; b 14; t 6; a 10; g 9; N 2; k 5 |
| boldsymbol | 50 | 50 | chi 13; xi 15; sigma 17; Xi 5 |
| mathcal | 106 | 119 | S 59; F 3; B 34; C 10 |
| mathfrak | 7 | 7 | s 7 |
| mathrm | 1 | 0 | differential d in unused dd macro |
| rm | 18 | 18 | d 10; a 4; int 3; ins,d 1 |
| effective-stress apostrophe prime | 17 | 17 | sigma_s prime 17 |
| overline, widehat, tilde, widetilde, ddot, bm, command-prime, star | 0 each | 0 each | none |

In expanded text, the bar-rho count is 76 (all other bar operands unchanged); calligraphic S is 72 (all other calligraphic operands unchanged). The differences arise only from the six shear/volume tangent macro uses and fifteen explicit skeleton-rate macro uses, after removing the definition bodies and unused skeleton alias. The shorthand source-use counts are refenergy 9, sder 15, pder 13, grainmod 12, shearmod 3 and bulkmod 3. dd, skeleton, phases, solids, fluids and bulkenergy are unused. They do not add physical notation. The capitalized operator definitions are also harmless unused definitions.

All 17 effective-stress primes were checked; the distinct mathematical t-prime is the dummy time variable in verification:69. Prose apostrophes were excluded. Expanded superscripts contain 9 transposes, 10 inverse transposes and 8 inverses, with no inconsistent typography. The 18 reference-evaluation bars are 12 grain/fluid modulus uses plus six elastic-tangent uses. All reference-zero conventions are retained; there are no superscript component-alpha remnants.

No unjustified decoration exceptions were found. The multiple established bar uses, chemical hat, damage rate, and mathematical dummy-variable prime are explicitly distinguished above rather than incorrectly flagged by a global typography rule.

## Cross-reference, bibliography and compiled-document audit

All 67 source labels occur exactly once and have exactly matching AUX entries: 57 equations, seven labeled sections, two tables, and one figure. All 12 source reference occurrences resolve. The nine equation-reference occurrences map as follows: ct-gradient-rate→(6), ct-stress-microstress→(20), ct-thermal-first-law→(30), ct-scalar-compatibility→(21), ct-insertion→(18), ct-constituent-energy→(9), ct-compatible-family→(39), verification-box-reaction→(55), verification-box-damage→(56). Their surrounding prose points to the intended result. Every equation number (1)–(57) was independently found in PDF text on its AUX-designated page; none is missing. The other references are Table 1, Figure 1, and Table 2.

Citation audit in both directions: parent2026 is cited twice; drumheller1980thermomechanical, drumheller2000, foster2025, bourdin2008, and borden2016 are cited once each. Those six keys exactly equal the bibliography entries, AUX citation keys, and AUX bibcite keys. There are zero missing, duplicate, or uncited bibliography keys. All six numbered references appear on page 16. This was a frozen-source/key/usage audit, not an external bibliographic database verification.

The LuaLaTeX log contains no missing-character, undefined-reference, undefined-citation, multiply-defined-label, overfull-box, or underfull-box warning. I rendered and visually inspected all 16 pages, including full-resolution pages 3 and 14. No clipped equation, missing glyph, overlapping label, or cropped figure was observed. A PDF text-bounds scan found no text block outside the page and no replacement glyph. Figure 1 is on page 14, after its first discussion on page 13; its caption describes time refinement, its solid line is the retained separate-A/B result, and its dashed guide is first-order scaling. Table 1 is on page 14 and Table 2 on page 15, both correctly referenced and captioned.

## Numerical claim and old-model scope audit

The active source states 119 checks, specifically 82 constituent plus 37 shared checks, matching validation/evidence/constituent-scope.json. It does not claim all 204 historical checks as current scope. The maximum 5.57e-10 derivative error is the rounded 5.566405739121372e-10 retained value. Table 1 values agree with the Model I records: extent 5.265197524434686e-5, d=0.08128061680180863, pressure 0.19458545150166365, initial/final reference energies 0.46383083811388337/0.45312841734199844. The rounded energy/mass defects and orders 1.107, 1.059, 1.031 match the retained record.

The quoted Jacobian bound 1.266e-8 bounds the two retained values 1.26355e-8 and 1.2654e-8. The BE endpoint agreement and mass-defect bounds 1.3e-15 and 2.4e-14 agree with the retained maxima. Table 2 matches Model I displacement and damage errors and last orders 2.000 and 1.999. The fluid-mass caveat matches the decreasing observed orders in that record. Material-probe tolerance and nonhealing damage 0.3 likewise match the Model I evidence. This audit checked reported values against digest-bound evidence; it did not rerun compiled simulations.

A search of the active TeX closure found no Model II/common-solid/composition-dependent alternative and no residual 204-check scope claim. Historical artifacts are separately identified in SUPPLEMENT.md and are intentionally preserved; their presence is not a scientific defect. Optional E-01 concerns only two local explanatory sentences.

## Complete source-location ledger for decoration audit

The compact ledger below records every literal occurrence location, grouped by decoration and operand. Repeated line numbers indicate multiple occurrences on that line. It is included to make the census reproducible and expose exceptions rather than relying on selected examples.

### bar

- `\rho`: `defs.tex`:18,19; `sections/coupled_theory.tex`:23,26,59,59,60,60,61,62,66,68,93,94,95,122,125,127,128,128,129,129,137,137,191,217,218,232,233,234,234,238,242,243,244,245,399,399,400,400,435,435,456,457,459,469,471,472,593,593,595,595,611,612,612,613,613,614,614,615,620,620,621,621,622,622,650,798,798,803,803,804.
- `\mathbf F`: `sections/coupled_theory.tex`:58,68,291,293,293.
- `J`: `sections/coupled_theory.tex`:59,59.
- `p`: `sections/coupled_theory.tex`:232,234,235,236,238,249,252,252,252,253,253,254,257,257,322,323,327,328,330,338,341,354,359,399,400,458,496,499,500,512,514,515,518,519,537,539,593,614,621,635,661,662,673,673,680,682,688,720,735,739,744,747,803,806,807,810,811.
- `v`: `sections/coupled_theory.tex`:804,806.

### hat

- `\mu`: `sections/coupled_theory.tex`:237,238,242,247,262,266,501,663; `sections/verification.tex`:70,84.

### dot

- `c`: `sections/coupled_theory.tex`:36,40,41,44,46,340,343,355,387,396,402,420,432,438,477,494,501,510,522,527,528,534,542,564,574,633,636,708,732,743,785,820.
- `\mathcal C`: `sections/coupled_theory.tex`:193.
- `d`: `sections/coupled_theory.tex`:392,401,401,437,437,476,477,502,502,539,540,542,566,566,574,579,785; `sections/verification.tex`:72,85.

### mathbf

- `v`: `sections/coupled_theory.tex`:18,18,34,35,39,50,50,81,184,260,263,269,271,272,272,273,274,274,330,330,340,343,347,355,356,357,357,383,385,385,397,398,404,422,433,434,439,448,454,458,458,468,495,498,499,500,500,509,510,513,514,517,518,519,519,520,521,522,523,528,533,534,535,538,539,540,541,558,558,573,575,575,576,576,634,634,636,687,687,687,692,693,694,695,696,696,732,743,766,769,782,784,820,825,826,826,828,829.
- `n`: `sections/coupled_theory.tex`:18,311,317,322,323,826.
- `F`: `sections/coupled_theory.tex`:28,28,47,58,58,68,74,93,124,124,137,141,142,285,285,289,291,293,293,366,466,466,596,596,651,654,657,671,674,680,695,732,736,738,743,744,747,806,806; `sections/verification.tex`:35,132.
- `X`: `sections/coupled_theory.tex`:28,44,45,46,73,270,368,695,699,709,732,737,739,739,743,745,747,762.
- `x`: `sections/coupled_theory.tex`:34,35,39,74,79,80,81,81,94,110,110,131,138,152,154,166,273,286,309,309,327,327,328,331,337,338,340,341,343,353,357,358,372,383,384,397,398,401,404,422,423,433,434,437,439,440,445,454,459,467,468,476,495,498,499,500,502,511,517,518,519,522,535,536,598,635,636,651,726,741,745,746,748,808,809.
- `W`: `sections/coupled_theory.tex`:46,47,709,710,711,711.
- `w`: `sections/coupled_theory.tex`:47,50.
- `q`: `sections/coupled_theory.tex`:73,74,289,423,428,440,547,651,655,665,793,811.
- `I`: `sections/coupled_theory.tex`:137,322,322,354,359,496,497,512,513,515,516,537,538,597,633,673,680,735,736.
- `b`: `sections/coupled_theory.tex`:198,199,339,342,448,520,541,557,559,559,573,731,742,784.
- `t`: `sections/coupled_theory.tex`:320,323,740,748,828,829.
- `a`: `sections/coupled_theory.tex`:336,341,347,352,635,693,694,731,742,817.
- `g`: `sections/coupled_theory.tex`:339,342,355,359,521,540,635,731,742.
- `N`: `sections/coupled_theory.tex`:369,710.
- `k`: `sections/coupled_theory.tex`:557,560,560,576,633.

### boldsymbol

- `\chi`: `sections/coupled_theory.tex`:9,16,28,311,686,692,726,730,737,738,740,768,769.
- `\xi`: `sections/coupled_theory.tex`:165,286,366,372,401,437,445,467,476,476,484,484,502,539,598.
- `\sigma`: `sections/coupled_theory.tex`:284,295,321,337,354,359,398,434,465,496,512,515,537,594,672,680,735.
- `\Xi`: `sections/coupled_theory.tex`:366,368,369,665,762.

### mathcal

- `S`: `defs.tex`:8,14; `sections/coupled_theory.tex`:6,13,18,35,35,50,81,269,272,273,274,330,336,340,383,385,392,397,398,404,422,433,434,439,454,456,458,468,495,498,500,513,517,519,535,538,557,558,560,560,575,576,576,633,634,636,687,692,693,693,696,731,732,766,769,826,828.
- `F`: `sections/coupled_theory.tex`:6,13,343.
- `B`: `sections/coupled_theory.tex`:16,16,178,184,185,188,189,192,202,204,205,307,308,310,649,707,709,710,719,721,730,734,738,740,741,744,746,748,761,763,765,768,781,784.
- `C`: `sections/coupled_theory.tex`:37,62,177,190,193,203,703,707,709,710.

### mathfrak

- `s`: `sections/coupled_theory.tex`:409,410,413,419,420,421,422.

### mathrm

- `d`: `defs.tex`:2.

### rm

- `declaration`: `sections/coupled_theory.tex`:89,93,97,122,163,201,233,242,243,285,437,438,445,448,466,476,478,484.

## Closing integrity check

At report completion, MANIFEST SHA-256 remains `fbee6048bce28393b52ab9a7cba1e275c59528ca1b2aa3949c331613d19198b1`; all 134 payload hashes were rechecked, with 0 missing/mismatched files. No additional scientific-source exposure occurred.

ACCEPT
