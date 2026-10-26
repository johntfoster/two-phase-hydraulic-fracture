# Independent simulated scientific review — exposition, notation, and claims

## Identity, scope, and independence

Reviewer seat: E (fresh exposition/notation/claims reviewer). Date: 2026-10-26. This is a simulated scientific review, not a claim of external journal peer review.

Scientific input was exclusively the named frozen `snapshot/`, identified by manifest SHA-256 `c2a61dd3eb195abb62c93161cf079028088f35066a4b87820cf570df71a7bf19`. I read the reviewer-isolation and exposition-notation-audit instructions. I did not open, list, or traverse another review, another round, live scientific sources, or sibling repositories. No previous findings or verdicts were supplied or sought. The historical derivation notes explicitly shipped as scientific inputs were read where needed; their preparatory claims were not treated as acceptance evidence. No children were spawned. All scratch work was under `/tmp/exposition-r1`; the only project output is this report.

Scope assessed: three-dimensional constitutive identities for two shared-damage fracture constructions; complete dynamic thermodynamic and boundary accounting; and the positive-phase, one-dimensional plane-strain, C=0 computational witness. No calibrated three-dimensional cracking, phase disappearance, arbitrary reservoir action, or unforced nonuniform discrete-energy theorem is demanded or inferred.

## Readiness and findings

The manuscript is ready within that stated scope. Its energy partition, fixed-coordinate derivative explanations, source fidelity, numerical evidence categories, and explicit qualifications are sufficiently clear and mutually consistent. There are no REQUIRED revisions from this seat.

### OPTIONAL comments

- **E-01 — Consolidate two implicit definitions.** `sections/coupled_theory.tex:265`, Eq. (23), uses the constituent effective stress `sigma'_s` after Eq. (22) defined its sum; `sections/coupled_theory.tex:320`, Eq. (27), uses unindexed total density `rho`. A short sentence defining the constituent decomposition and `rho=sum_i rho_i` would improve standalone readability. Their intended meanings follow unambiguously from Eqs. (22), (26), and (27); I found no resulting error or contradiction. This is a nomenclature improvement, not an exception to a stated decoration rule.
- **E-02 — Disambiguate implementation terminology.** `sections/verification.tex:134–138` calls `pg,pw` pressure “auxiliaries.” The decks and 18-row kernel treat them as coupled algebraic variables, not MOOSE `AuxVariables`. “Algebraic pressure unknowns” would avoid that software-specific ambiguity. The surrounding statement already correctly counts their two residual rows.
- **E-03 — Identify a historical digest if retained for forensic use.** `references/notes/capillary-moving-domain-correction.md:58–59` quotes the prior report digest `a9f5c6b95bbe82f6200e3a0967b1a91574f728f3f8ef56ea112015c1a69195cf` without a shipped path/version whose bytes have that digest. No manifest payload has that hash. This is an unverifiable historical preservation claim, not a mismatch in the governing scientific files or current evidence. Naming its archived version, or explicitly marking it unshipped, would improve provenance hygiene. The current notes are correctly bound by the manifest and checker source hashes.

## 1. Frozen-surface and nested-digest audit

The first scientific operation read the manifest, hashed it, and compared `SNAPSHOT_ID`. A Python executable lookup initially failed because `python` is absent; all successful commands used `python3`.

Exact core procedure: `sha256((P/'MANIFEST.json').read_bytes())`; for every `path,hash` in its JSON mapping, compare `sha256((P/path).read_bytes())`; separately `os.walk(P)` with `dirs[:]=[d for d in dirs if d!='reviews']`, retaining literal dot-prefixed names and comparing every discovered relative file to the manifest keys. `P` is the snapshot path above. The reproducible audit command was `python3 /tmp/exposition-r1/audit.py`.

Observed output:

```
MANIFEST_SHA256 c2a61dd3eb195abb62c93161cf079028088f35066a4b87820cf570df71a7bf19
SNAPSHOT_ID     c2a61dd3eb195abb62c93161cf079028088f35066a4b87820cf570df71a7bf19
payloads 127
listed-but-missing []
hash mismatches []
present-but-unlisted []
```

`MANIFEST.json` and `SNAPSHOT_ID` are expected self-excluded metadata. There were no manifest entries requiring digest-only exclusion of reviewer reports. No report directory was traversed.

The nested sweep independently verified 132 JSON-declared path/digest pairs, all matching:

- Controlling parent provenance: 18 files, rooted at `references/parent-theory/`.
- Compiled evidence manifest: 44 files rooted at `validation/moose/`.
- Implementation binding: 22 source files and the framework patch.
- Full constitutive evidence: six scientific input/source digests.
- Homogeneous reference: its generator digest.
- Figure record: canonical input JSON, plot script, and both figure outputs.
- Per-run compiled and material/bounds records: all 36 log/CSV digests for 18 runs.

Additionally, all four parent file digests printed in `references/notes/compressible-energy-compatibility-audit.md:56–59` were recomputed and match: 136 resolvable nested declarations in total. No byte-length declarations or embedded supplement archives were present to check. The snapshot itself is the delivered supplement surface; there is no separate published archive validator in this payload.

Unavailable declarations, kept distinct from mismatches or listed-but-missing payloads: three executable/shared-library hashes in `validation/moose/evidence/implementation-binding.json` refer to build artifacts deliberately not shipped (`rebuild_required: true`); the historical prior-report hash in E-03 has no resolvable shipped target. Framework commit metadata is an identifier, not a file digest. The `preservation.json` claim of 945/945 upstream files is historical aggregate metadata, not a list of 945 present supplement files; I did not access that upstream import. No conflicting current digest surface was found.

## 2. Source fidelity and scientific exposition

I read the actual frozen parent `main.tex`, `defs.tex`, material-mass context, technical setting, and governing contexts in `virtual_power_derivation.tex` and `multicomponent_solids.tex`, not just the new specialization notes. In particular:

- The parent action and source work (`virtual_power_derivation.tex:30–119`) carry current mass weights and the positive recipient-storage insertion term. Candidate Eqs. (14)–(20) retain these, remove the redundant pure-phase component normalization, and do not differentiate the transported weights twice.
- Parent transfer-reference normalization and recovery (`multicomponent_solids.tex:2830–2938`) reduce to `D_S tau=|v_S|^2/2`, as in candidate Eq. (21). The candidate correctly warns against importing a different tau equation with an extra free-energy term into this source-work convention.
- The parent capillary coordinate variation (`virtual_power_derivation.tex:410–489`) and natural solid traction (`:1190–1239`) explain why the candidate explicitly adds the moving-skeleton-domain boundary contribution in Eq. (24). It does not claim that this term is already present in the printed parent traction.
- Parent thermal energy accounting (`multicomponent_solids.tex:900–1095`) provides the actual context for the candidate's two linked corrections in Eqs. (30)–(33): conservative interfacial storage and phase-following intrinsic-fluid density work. Those changes are identified as corrections, not disguised as a literal specialization.

The two fracture constructions are clearly distinguished. Model I has one shared damage balance from summed constituent forces, not two independent balances imposed on one field (`sections/coupled_theory.tex:103–117`, Eq. (10)). Model II uses the cross-phase mass ratio zeta and retains all degradation/toughness/length derivatives (`:121–158`, Eqs. (11)–(13)); no mixing law is represented as derived uniquely from thermodynamics. Phase-volume weighting explains the direct fracture insertion cancellation in Eq. (18) while leaving the pressure/composition contributions. The distinction between extended action coordinates and constrained reference-energy coordinates is explicit in Eqs. (17), (18), (45), and (46).

The stress-gradient metric, composition force, and microtraction are generated from the same energy. I independently checked the chains `z=F^{-T}q`, `D_S z=grad(dot d)-L_S^T z`, and `rho_A Z_A+rho_B Z_B=0`. They give the negative metric stress and cancellation of composition terms in the fraction equilibrium while retaining them in the chemical potentials. The scalar-distension restriction is expressly narrower than unrestricted tensor distension. The pressure-path correction in Eq. (55) has the correct positive sign: differentiating `1/r_s` along the fixed-pressure path with `h_s(F^{-T}q)` gives the displayed tensor term.

The dynamic thermodynamic derivation is complete at the formal continuum level claimed. Equations (29)–(36) retain conservative source-carried energy, reversible fraction-force power, relative phase transport, kinetic conversion offsets, and caloric completion. The reversible forces have zero sum but generally nonzero power; deleting the latter would invalidate the cancellation. Combining the free and kinetic rates gives the displayed `-sum c_i(mu_i+Delta_i)` reaction contribution and the factor one-half in conservative kinetic conversion. Drag, reaction, and normal-cone damage restrictions in Eqs. (37)–(40) give nonnegative dissipation; the normal-cone products vanish on admissible evolution. This is a formal smooth/active-domain result, not a well-posedness theorem.

The closed-material boundary is specified in `sections/coupled_theory.tex:13–17`, and the admissible common-normal/relative-tangential test space is repeated at `:653–658`. The aggregate mechanical traction, not an incompatible independent fluid normal traction, supplies common normal work. Microtraction signs in Eqs. (28), (51), and (54) agree. The isothermal bath is not mislabeled an adiabatic boundary. Open-boundary flux bookkeeping at `:722–730` does not claim an arbitrary reservoir action. The warning at `:714–720` correctly prevents a selectively truncated reacting quasistatic equation from inheriting the full dynamic decay law.

## 3. Complete notation and convention audit

### Scope and method

I recursively expanded each input at its position in `main.tex`, reading `defs.tex`, introduction, coupled theory, verification, and discussion. Counts below cover every lexical occurrence in all six manuscript input files, with comments removed. Macro definitions are counted once as source occurrences; unused macro expansion is not invented. A balanced-brace tokenizer accepts `command{argument}` and brace-less `command token`, including control-sequence tokens and nested sub/superscript payloads. This is particularly necessary because the manuscript predominantly uses brace-less bold notation. An occurrence inside a derivative-index group is still an occurrence; nested subscript sites are counted separately. Numerical exponents are included, not silently discarded.

The manuscript does not assert a universal “all bars mean intrinsic density,” “all zeros mean initial values,” or “all primes are derivatives” convention. It defines those marks locally. I tested the actual local rules, not stronger rules borrowed from a different manuscript.

### Inventory of stated rules and every exception

1. **Phase and index meanings:** A/B are distinct compressible solids sharing skeleton S; g/w are distinct mobile phases; i runs over four phases; s is A/B and f is g/w (`coupled_theory:4–6,19–43`). Mechanical sums combine solids while conversion sums retain their separate sources (`:462–464`); reaction index m is explicitly a reaction index (`:42–43`, Eq. (38)). No violation among the complete subscript census below. `r_m` as reaction progress and `r_i` as intrinsic density have different index domains; bold `r_i` is a reversible force, not scalar density.
2. **Measures and intrinsic notation:** `r_i=bar rho_i`, `rho_i=phi_i r_i`, `m_i=J rho_i` (`:19–28`, Eq. (1)); barred F/J are true-deformation quantities (`:46–56`, Eq. (4)). All eight bar occurrences comply: one `bar rho`, five `bar F`, two `bar J`. These are distinct explicitly defined objects, not exceptions.
3. **Reference/initial subscripts:** `r_s0` is a positive intrinsic material constant (`:54`); `rho_i0` is phase-reference initial partial density (`:164–166`); `Xi_0,R_0,b_0,t_0` and reference traction/forces carry the stated Piola/measure conversion (`:331–340,639–654`); `E_0` is reference-volume energy (`:574–580`); theta_0 is the fixed bath temperature (`:373–383`) and eta_0 is reference damage viscosity (`verification:68–74`). All occurrences comply with their local meanings. Zero is not globally declared an initial-time decoration, so temperature and reference-density constants are not exceptions.
4. **Rates:** `D_i=partial_t+v_i dot grad`, reference partial_t is at fixed X (`:29,43`), `dot d=D_S d` (`:353`), and accumulated insertion is `mathcal C_i`, with c_i explicitly used as the parent's dotted current-rate alias (`:30–32`). Twenty dot sites: 17 dot-d sites, one dot-a reaction-extent site, one dot-C insertion site, one explicitly identified parent dot-c alias. Zero violations. The homogeneous dot-a is ordinary time differentiation on a fixed homogeneous domain.
5. **Composition and gradients:** zeta is the cross-phase mass fraction, not a within-phase component fraction; q is reference Grad d and z is spatial gradient (`:58–72`). Phi is total solid fraction while lowercase phi is porosity (`:84–85,138`). All occurrences agree; every constituent is a pure component and no extra damage mass balance is introduced.
6. **Energy measures and derivatives:** psi is specific Helmholtz energy; h has pressure units; f+Q is current-volume storage (`:77–92`). Comma partials use stated held-fixed charts, notably zeta and transported mass (`:194–220,574–604`); prime derivatives of G_c and ell at `:149–150` mean composition derivatives. The 11 stress-prime sites denote the effective stress defined in Eq. (22), while the two scalar primes are the G_c and ell derivatives in Eq. (13). Total mathematical prime count is 13. An initial lexical count of 19 included six prose apostrophes (parent's/Hamilton--d'Alembert); those are not mathematical marks and were explicitly removed. Zero convention exceptions.
7. **Starred pressure and multipliers:** all nine superscript-star sites are p_s^* or its A/B forms, defined in Eq. (18); pi_s/phi_s is expressly distinguished from p_s^* in Model II (`:226–228`). No observer-star convention is asserted or used in the candidate.
8. **Actual coefficients:** roman subscript a denotes the pre-restriction actual power coefficient (`:400–401`). Seven roman-a tokens occur: six attached subscripts and one statement of the marker. Every actual sigma/xi occurrence complies; the separate scalar a_d is defined as the damage power coefficient and is not a roman-a subscript.
9. **Fonts and operators:** Latin bold marks vectors/tensors and Greek bold marks chi, xi, sigma, Xi; calligraphic C/E/S/D denote accumulated insertion/reference energy/entropy production/dissipation, while script C is the conservative skeleton rate operator. These are locally identified, not claimed as a universal alphabet taxonomy. All 235 Latin-bold and 39 Greek-bold sites were inventoried by argument; no scalar/vector mismatch was found. Operator typography distinguishes spatial div, reference Grad/Div, trace, deviator, and diag. No stated typeface rule is violated.
10. **Superscripts:** T/-T are transpose/inverse transpose, -1 is inverse or reciprocal according to the displayed argument, scalar powers and scientific exponents retain their standard meaning. The complete 98-site exponent payload census below includes all of them. No exception or unresolved use was found.

The overall result is **zero exceptions to the explicitly stated notation conventions**. The two implicit definitions noted in E-01 are disclosed separately rather than being mislabeled as violations.

### Per-decoration counts (all manuscript inputs)

| Decoration/typeface | Total |
|---|---:|
| `bar` | 8 |
| `overline` | 0 |
| `hat` | 0 |
| `widehat` | 0 |
| `tilde` | 0 |
| `widetilde` | 0 |
| `dot` | 20 |
| `ddot` | 0 |
| `mathbf` | 235 |
| `boldsymbol` | 39 |
| `bm` | 0 |
| `mathcal` | 24 |
| `mathscr` | 14 |
| `mathrm` | 3 |
| `rm` | 14 |
| `operatorname` | 33 |
| `underline` | 0 |

Per-file nonzero counts:

- `main.tex`: none.
- `defs.tex`: mathrm=1.
- `sections/introduction.tex`: none.
- `sections/coupled_theory.tex`: boldsymbol=39, mathbf=233, bar=8, operatorname=31, dot=17, mathcal=22, rm=14, mathscr=14.
- `sections/verification.tex`: mathbf=2, operatorname=2, dot=3, mathcal=2, mathrm=2.
- `sections/discussion.tex`: none.

Argument census for every bold/calligraphic/script/operator occurrence:

- `mathbf`: `v`=59, `n`=7, `F`=32, `u`=15, `W`=6, `q`=8, `z`=15, `b`=16, `w`=8, `x`=1, `T`=16, `I`=7, `r`=10, `t`=4, `a`=10, `g`=8, `N`=2, `Q`=3, `R`=5, `P`=3.
- `boldsymbol`: `\chi`=6, `\xi`=16, `\sigma`=11, `\Xi`=6.
- `mathcal`: `C`=4, `S`=2, `D`=6, `E`=12.
- `mathscr`: `C`=14.
- `operatorname`: `Grad`=7, `div`=18, `Div`=3, `tr`=2, `dev`=1, `diag`=2.

Roman declaration counts: actual `a` 7, isochoric `iso` 3, entropy `prod` 2, fracture `frac` 1, insertion/damage `ins,d` 1 (14 total). The three `mathrm` uses are differential d, including the macro definition. No hats, tildes, overlines, underlines, ddots, or bm invocations occur; direct source inspection confirms these are genuine zeros.

### Exhaustive subscript and superscript payload census

Total subscript sites: 1034. Every distinct payload and its count follows; nested payloads remain nested and a nested index has its own lexical site.

`t`: 12; `S`: 72; `0`: 45; `f`: 130; `i`: 313; `X`: 3; `m`: 13; `im`: 4; `s`: 148; `s0`: 12; `B`: 30; `A`: 28; `g`: 14; `w`: 8; `cs`: 2; `c`: 5; `\rm frac`: 1; `\zeta`: 14; `s,\zeta`: 2; `s,d`: 4; `s,\mathbf z`: 3; `,\zeta`: 3; `i0`: 4; `t_1`: 2; `1`: 4; `2`: 4; `4`: 2; `V`: 7; `V_{i0}`: 1; `\rm ins,d`: 1; `d`: 19; `\partial V`: 2; `r_i`: 5; `j`: 4; `j,r_i`: 1; `\phi_i`: 4; `j,\phi_i`: 1; `,r_i`: 1; `s,r_s`: 2; `f,r_f`: 1; `\phi_s`: 1; `E`: 16; `s,\mathbf F`: 2; `s,\bar{\mathbf F}_s`: 1; `s,a_s`: 2; `V(t)`: 1; `i=S,g,w`: 3; `u`: 4; `vi`: 2; `\theta`: 1; `\rm prod`: 2; `h`: 6; `\rm a`: 6; `i=A,B,g,w`: 1; `[0,\infty)`: 1; `(-\infty,1]`: 1; `\rm iso`: 3; `gs`: 8; `gf`: 3; `f0`: 5; `g0`: 1; `cA`: 1; `cB`: 1; `0,\phi_s`: 1; `0,\phi_f`: 1; `0,m_i`: 1; `0,d`: 1; `0,\mathbf q`: 1; `0,\mathbf F`: 1; `0,\phi_i`: 2; `V_0`: 11; `\partial V_0`: 3; `p`: 1; `0i`: 6; `\tau`: 1; `,X`: 1.

Total superscript sites: 98.

`-1`: 5; `1/3`: 2; `-T`: 6; `T`: 7; `2`: 37; `t_2`: 2; `*`: 9; `-2/3`: 1; `-10`: 1; `-7`: 1; `-6`: 2; `-11`: 2; `-13`: 1; `-15`: 2; `-16`: 1; `-5`: 6; `-8`: 3; `-14`: 1; `-4`: 6; `-3`: 2; `-12`: 1.

## 4. Equations, citations, and all rendered pages

Source expansion order was `main -> defs -> introduction -> coupled_theory -> verification -> discussion`. Numbering was reconstructed in this order, with one number per equation environment or numbered align row. All 60 equation labels matched the shipped auxiliary file.

The rendered PDF was independently checked with `pdftotext -layout build/main.pdf /tmp/exposition-r1/main.txt` and `pdftotext -bbox build/main.pdf /tmp/exposition-r1/main.html`. A naive end-of-line `(N)` scan returned 61 tokens: the extra `(8)` is the inline prose reference at page 4, y=509.003456 (“Substitution of (8) gives”), not an equation tag. Visual inspection and bounding-box position identified that false hit; after its removal the printed equation tags are exactly 1 through 60, monotonically and without gaps. This validates the source map below; it is not a numbering guess based on filenames.

Citation scan accepted `cite`, `citep`, `citet`, variants, and optional arguments. Six distinct cited keys and six bibliography entries were found; cited-but-missing = 0, bibliography-but-uncited = 0. Keys are `drumheller1980thermomechanical`, `drumheller2000`, `foster2025`, `bourdin2008`, `borden2016`, and `parent2026`. There are 31 source ref/eqref uses, no unresolved labels and no duplicate labels. The frozen parent citation identifies the controlling source revision and archive rather than implying a separately verified publication status.

I rendered and visually inspected every page (1–15), using `pdftoppm -scale-to 1150 -png build/main.pdf /tmp/exposition-r1/page` and five three-page contact sheets. All displayed equations, tables, captions, and references are legible; no clipped mathematical content or missing glyphs was apparent. The supplied log has no overfull/underfull box, missing-character, undefined-reference, or warning match. The extracted PDF has zero `??` strings. No fresh TeX compilation is claimed.

Figure 1 is first cited on page 12 and appears with its caption on page 13: one-page deferral, not a multi-page separation. Table 1 is cited and displayed on page 12; Table 2 is cited on page 13 and appears on page 14. Page 15 contains the tail of the bibliography; this is ordinary pagination, not a scientific defect.

Validated equation-label map (prefix `eq:` retained):

- (1) `eq:ct-measures`
- (2) `eq:ct-current-mass`
- (3) `eq:ct-reference-mass`
- (4) `eq:ct-distension`
- (5) `eq:ct-state`
- (6) `eq:ct-composition-rate`
- (7) `eq:ct-gradient-rate`
- (8) `eq:ct-energy-partition`
- (9) `eq:ct-capillary-chain`
- (10) `eq:ct-model-I`
- (11) `eq:ct-model-II`
- (12) `eq:ct-composition-force`
- (13) `eq:ct-composition-chain`
- (14) `eq:ct-action`
- (15) `eq:ct-constraints`
- (16) `eq:ct-source-work`
- (17) `eq:ct-primitive-variation`
- (18) `eq:ct-pressures-potentials`
- (19) `eq:ct-fraction-equilibrium`
- (20) `eq:ct-insertion`
- (21) `eq:ct-tau`
- (22) `eq:ct-stress-microstress`
- (23) `eq:ct-scalar-compatibility`
- (24) `eq:ct-domain-variation`
- (25) `eq:ct-tractions`
- (26) `eq:ct-momentum`
- (27) `eq:ct-total-momentum`
- (28) `eq:ct-damage`
- (29) `eq:ct-conservative-rate`
- (30) `eq:ct-raw-rate`
- (31) `eq:ct-entropy`
- (32) `eq:ct-thermal-first-law`
- (33) `eq:ct-coleman-noll`
- (34) `eq:ct-free-rate`
- (35) `eq:ct-kinetic-rate`
- (36) `eq:ct-total-energy`
- (37) `eq:ct-drag`
- (38) `eq:ct-reaction`
- (39) `eq:ct-irreversibility`
- (40) `eq:ct-dissipation`
- (41) `eq:ct-compatible-family`
- (42) `eq:ct-fluid-eos`
- (43) `eq:ct-verification-laws`
- (44) `eq:ct-relative-flow`
- (45) `eq:ct-reduced-energy`
- (46) `eq:ct-reduced-derivatives`
- (47) `eq:ct-reference-acceleration`
- (48) `eq:ct-mass-weak`
- (49) `eq:ct-fraction-weak`
- (50) `eq:ct-momentum-weak`
- (51) `eq:ct-damage-weak`
- (52) `eq:ct-tau-weak`
- (53) `eq:ct-kinematic-weak`
- (54) `eq:ct-closed-energy`
- (55) `eq:ct-tensor-pressure-path`
- (56) `eq:verification-interpolation`
- (57) `eq:verification-degradation-capillary`
- (58) `eq:verification-box-reaction`
- (59) `eq:verification-box-damage`
- (60) `eq:verification-box-energy`

## 5. Evidence reconstruction and claims audit

### Unchanged isolated replays

Scripts were read before execution: the constitutive checker, its energy implementation, independent homogeneous reference, MMS generator, plotting generator, and compiled runners/material checker. No checker patch or monkey-patching was used. I copied the frozen payload to `/tmp/exposition-r1/snapshot`; after discovering preserved read-only file modes when regenerating a deck, I made only this scratch copy owner-writable with `chmod -R u+w /tmp/exposition-r1/snapshot`.

The successful isolation command form was:

```bash
bwrap --ro-bind / / --tmpfs /home \
  --bind /tmp/exposition-r1 /tmp/exposition-r1 \
  --ro-bind /home/jfoster/.local/lib/python3.10/site-packages /tmp/exposition-r1/deps \
  --chdir /tmp/exposition-r1/snapshot \
  --setenv PYTHONPATH /tmp/exposition-r1/deps \
  --setenv PYTHONDONTWRITEBYTECODE 1 \
  python3 validation/check_full_constitutive.py > /tmp/exposition-r1/constitutive.json
```

The same command prefix ran `validation/homogeneous_reference.py > /tmp/exposition-r1/homogeneous.json` and `validation/moose/generate_mms.py`. `/home` was empty inside the sandbox; only Python dependency packages were re-exposed read-only at a scratch mountpoint. The writable scientific tree was the unchanged scratch copy. No live original scientific path was consulted. Earlier isolation setup attempts failed because NumPy had been hidden and then because a dependency mount target under read-only `/opt` did not exist; exposing dependency packages at the existing scratch mountpoint resolved this without changing the scientific code. The checker's optional git metadata probe emitted a `/dev/null` permission error and correctly reported git revision unavailable; its scientific calculation completed normally.

Outcomes:

- Constitutive checker exit 0: 204/204 pass, maximum scaled error `5.566405739121372e-10`. **All 204 complete check dictionaries were identical**, not only their pass count. Parameters, all state arrays, finite-difference settings, scientific source hashes, and scope records were identical. Only timestamp, working directory, and unavailable git revision differed.
- Homogeneous reference exit 0: the **entire JSON object was identical** to the frozen canonical record, including parameters, endpoints, all refinement rows, energy/mass defects, and source hash.
- MMS generator exit 0 after scratch write permissions were corrected: both regenerated input decks are byte-identical to the frozen decks. Model I SHA-256 `bd48d2639e1820e5d80bd0205e739bc3962f8110888d19dcdccfe9976e86db6f`; Model II `338d1afe2efd1a84d8c248e1d1be9231bef5b1e3410d808698b68f31ae40a737`. Thus the symbolic forcing and input mapping reproduce, not merely the reported convergence summary.

No fresh compiled MOOSE solve/build was attempted: the binary and framework distribution are intentionally outside this supplement, and accessing the live ones would break review isolation. The manuscript accurately calls this a source supplement requiring external toolchain dependencies. I instead reconstructed the compiled comparisons from the raw shipped CSVs/logs, checking the generating formulas and the material/kernel source. This distinction limits my claim to archived-run audit plus independent Python and generator replay.

### Printed numerical inputs and results

`sections/verification.tex:12–25`: the checker uses all three printed composition fractions, nonzero q, and nondiagonal deformations. Recomputing determinants from the stored/generated matrices gives `1.18912`, `1.228528`, and `1.2678960000000001`; composition is `m_B/(m_A+m_B)`, not a volume fraction. The reported `5.57e-10`, `3e-7` tolerance, and `2e-6` perturbation correctly describe the checker.

`sections/verification.tex:32–85`: the printed F, r0, grain/shear/bulk constants, initial fractions, pressure, degradation parameters, toughness/length laws, stoichiometry, reaction mobility, and reference damage viscosity agree with the generators. Direct substitution gives initial masses `(0.8262,1.0293750000000002,0.25633333333333336,0.4383125)`, total `2.5502208333333334`; elastic W values are approximately `(0.20764766,0.13927753)`. The initial state is pressure-compatible, not independently overprescribed. In the stationary homogeneous problem the kinetic offsets vanish physically rather than being dropped as a quasistatic approximation.

`sections/verification.tex:89–109`, Table 1, was independently regenerated:

| Quantity | Model I | Model II |
|---|---:|---:|
| Extent at t=1 | 5.265197524434686e-5 | 8.840375377932132e-5 |
| Damage | 0.08128061680180863 | 0.07729764131116375 |
| Equivalent pressure | 0.19458545150166365 | 0.19482467598615485 |
| Initial reference energy | 0.46383083811388337 | 0.46383083811388337 |
| Final reference energy | 0.45312841734199844 | 0.45373517559494225 |
| Integrated dissipation | 0.010702420771894722 | 0.010095662518950256 |
| Energy ledger defect | 9.787309851461146e-15 | 9.13852327144582e-15 |
| Maximum sampled mass defect | 4.440892098500626e-16 | 4.440892098500626e-16 |

The printed rounded values and conservative upper summaries agree. The reference samples have minimum fraction approximately 0.2, and final damage is far below one. The record tests positivity on its evaluated states, not a global theorem preventing phase disappearance.

`sections/verification.tex:114–127`, Figure 1: Euclidean endpoint errors recomputed from extent/damage pairs at 20/40/80/160 steps are Model I `(3.260637123653951e-4,1.5135913122934472e-4,7.265858270865018e-5,3.556212375538061e-5)` and Model II `(2.7175229496611056e-4,1.2485190339189492e-4,5.9594922339189344e-5,2.9081618163550087e-5)`. Base-two error-ratio orders are `(1.1071781794,1.0587705834,1.0307917407)` and `(1.1220744034,1.0669564964,1.0350818680)`. Every plotted data value comes from these canonical rows; the reference slope is the explicit `0.008*dt` line in the plot generator, not an independently fitted result. Input, script, PDF, and PNG hashes all match.

`sections/verification.tex:141–158`: the two-point Gauss material-probe reconstruction of all 12 reported integral quantities gives maximum absolute differences `4.746203430272544e-15` (I) and `4.107825191113079e-15` (II), below `2e-11`. Jacobian log ratios are I `(1.26355e-8,1.2654e-8)` and II `(1.26425e-8,1.27483e-8)`, below `2e-6` and consistent with the printed maximum `1.275e-8`. From raw homogeneous endpoints, the largest backward-Euler agreement defect is `4.290784307720008e-15`, and the largest total-reference-mass defect is `4.3520742565306136e-14`. These support the stated rounded `4.3e-15` and `4.4e-14`. I used prescribed initial mass, not the time-zero placeholder averages explicitly documented in `validation/README.md`.

`sections/verification.tex:169–189`, Table 2, reconstructs directly from the six raw MMS CSVs. All displayed error values round correctly. Last displacement orders are `2.0000063581` and `2.0000067182`; damage orders `1.9993150462` and `1.9994172031`. Gas endpoint errors at 16 elements are `3.8402452508595e-8` and `4.0178636719605e-8`; water errors are `5.0204193598546e-8` and `5.2574075211854e-8`. Their final orders are only approximately `0.644/0.635` and `0.728/0.725`. The paper expressly declines a second-order fluid-mass claim or attribution of the limiting error; that hedge is necessary and correctly placed. The fixed step `0.001`, terminal time `0.01`, meshes 4/8/16, and continuous linear elements match the decks.

`sections/verification.tex:194–199`: both raw unloading outputs retain damage exactly `0.3` in the reported CSV precision, consistent with the `1e-12` criterion. This tests the active no-healing bound on that held stress-free nonreacting example; it is not a general fracture-loading validation.

There are no HDF5, netCDF, or Exodus payloads in the 127-file manifest. Consequently there is no uninspected binary field container being silently replaced by an exported auxiliary. The shipped compiled evidence is raw logs/CSV postprocessor output; I do not claim full-field extrema unavailable from it.

### Strength of claims

The numerical evidence supports local constitutive/thermodynamic consistency at tested finite states, a genuinely coupled homogeneous reference, archived compiled material/Jacobian checks, forced 1D operator verification, first-order homogeneous time refinement, displacement/damage spatial refinement, and the specified bound test. It does not establish crack paths, calibrated mineral response, phase disappearance, nonlinear stability, a fresh arbitrary-platform build, or a nonuniform unforced discrete energy estimate. These exclusions are explicitly stated at `sections/verification.tex:25–29,95–96,165–176,201–205`, `sections/coupled_theory.tex:527–532,722–730`, and in the discussion. The formal continuum identity Eq. (54) is supported by the derivation; it is not presented as a numerical theorem proved by the MMS evidence. No quantitative claim in the candidate was found to outrun its stated evidence category.

## 6. Final integrity and execution limits

No scientific payload was edited. Scratch replay changed only scratch files; the final regenerated MMS decks match the immutable originals. After writing this report, I re-read this exact report path to check the single verdict line and rechecked the manifest digest, all 127 payload hashes, and the unlisted-file classification. Final results: manifest unchanged; 127/127 payloads match; zero missing, zero mismatched, zero unexpected unlisted files. Nested declarations were also rechecked, with the same declared unavailable historical/build artifacts noted above.

Limits are explicit: no independent external bibliographic lookup (scientific inputs were restricted to the snapshot), no fresh TeX build, no fresh MOOSE executable/toolchain replay, no full-field binary evidence because none is shipped, and no mathematical existence/stability proof. These do not undermine the narrower readiness recommendation.

ACCEPT
