# Independent scientific review: exposition, notation, claims, and readiness

## Identity, scope, and independence

Reviewer seat: exposition-complete. Frozen snapshot: `scientific-20261026-r2/snapshot`. Declared and verified manifest SHA-256: `cb5322f777d0730cf4008588cb4c626c51209286b90b1a84cf62c9d690d77815`. This review assesses the actual `main.tex`, `defs.tex`, and four included sections, the actual frozen parent source and governing include contexts, and the frozen numerical evidence. It does not substitute preparatory notes for the candidate manuscript.

Scientific scope assessed: three-dimensional constitutive identities; the two shared-damage fracture constructions; and a full-dynamic, positive-active-phase, one-dimensional plane-strain implementation of the C=0 elastic witness. Acceptance here is not calibration, multidimensional crack prediction, arbitrary reservoir-boundary verification, phase-disappearance treatment, or an unforced nonuniform discrete-energy theorem.

I read the prescribed reviewer-isolation and exposition-notation-audit instructions. I did not inspect, list, glob, or read another report, another round, the live scientific working tree, or a sibling repository. No reviewer opinion or acceptance count was supplied or consulted. No subagent was used. All calculations used an unchanged scratch copy under `/tmp/exposition-r2-audit`; only this report was written in the project. A traversal for the initial inventory pruned directories named `reviews` before descending. There were no such report entries in the snapshot manifest and no accidental report exposure.

## Decision and actionable comments

**REQUIRED: none identified within the stated scope.** The derivation, claims, numerical values, and evidence distinctions are sufficiently coherent and supported for the present scientific manuscript.

- **E-01 — OPTIONAL, notation navigation.** `sections/coupled_theory.tex:19`, `:29`, `:45`, `:144`, `:328`, `:370`, `:399`, `:570` (equations 1–7, 12, 28, 31–33, 45–46): add a compact notation table collecting the density/mass measures, three distinct C symbols, reference measures, and current/reference gradient pair. The locally stated conventions are consistent, but a reader must currently assemble them across several sections. In particular, `r_i` is intrinsic density whereas mechanism-indexed `r_m` is a reaction rate, and the mass-specific `w_s` is distinct from bold virtual displacement `w_i`. These are disambiguated by index, typeface, and local definitions; they are not contradictions or failed conventions.
- **E-02 — OPTIONAL, final layout.** `main.tex:33` and rendered `build/main.pdf`, pages 14–15: the last bibliography item alone occupies page 15. A modest final pagination adjustment would make the delivery more polished. There is no clipped text, missing entry, or cross-reference failure. The one figure is only one page after its first citation, not objectionably deferred.

## Frozen-surface and provenance audit

The initial command was a Python 3 `hashlib.sha256` pass over every key in `MANIFEST.json`, followed by an `os.walk` inventory with `reviews` removed from `dirs[:]`. Paths were preserved literally, including `.agent` and `.latexmkrc`.

Observed output:

```text
MANIFEST_SHA256 cb5322f777d0730cf4008588cb4c626c51209286b90b1a84cf62c9d690d77815
listed 127 mismatch [] missing [] unlisted ['MANIFEST.json', 'SNAPSHOT_ID']
```

The two unlisted files are the explicitly self-excluded metadata, not defects. `SNAPSHOT_ID` agrees with the manifest hash. There were no digest-only report exclusions to process.

I additionally executed `python3 /tmp/exposition-r2-audit/audit.py`, which rehashed the declared nested surfaces rather than relying only on the outer manifest. Output:

```text
NESTED 132
parent provenance: 18
constitutive evidence source bindings: 6
implementation source bindings: 22
compiled evidence manifest: 44
individual run log/CSV bindings: 36
figure input/script/output bindings: 4
homogeneous script binding: 1
framework patch binding: 1
FAIL []
```

Thus the 18 frozen parent files, all source/input bindings, 18 archived runs, canonical homogeneous data, figure PDF/PNG, and framework patch agree byte-for-byte with their declarations. No nested conflicting digest was found. No declared payload byte-length field required a separate size comparison. No embedded supplement archive, additional published-evidence manifest, or binary HDF5/netCDF/Exodus container is present in this 127-file packet. Raw results here are CSV/log records, so I did not manufacture a container-field check from a derived CSV.

The executable, application library, and framework library hashes in `validation/moose/evidence/implementation-binding.json` are provenance of external build products, not claims that those binaries are shipped. The same file says `rebuild_required: true`, and `SUPPLEMENT.md:41` explicitly excludes a vendored toolchain. I did not read the external original paths or assert that a new compiled solve was performed. The historical `preservation.json` count is recorded provenance, not a fresh re-verification of an unshipped legacy repository.

## Source fidelity and governing derivation

I read the frozen parent `main.tex` and `defs.tex`, preserving its include context, and inspected the actual governing passages rather than accepting the candidate's notes as authority. Important checks were:

1. Parent `sections/virtual_power_derivation.tex:60`–`:120` defines current mass-weighted storage, C1/C2/C3/C4, and positive recipient insertion work `+(psi+L) delta C/J`. Candidate equations 14–20 retain that sign and transported-weight convention. Removing the pure-phase composition constraint is legitimate; replacing the fixed-weight partial by the derivative of total density-weighted storage would not be legitimate, and the manuscript explicitly prevents that error.
2. Parent `sections/multicomponent_solids.tex:345`–`:390` supplies true-density conservation and the distension/mass relations. Candidate equation 4 keeps `a_s=J r_s/r_s0`, rather than silently setting `a_s=J`. Parent scalar-distension context at `:5856`–`:5943` supports the scalar trace restriction used in equation 23; the candidate does not claim unrestricted tensor-distension compatibility.
3. Parent `sections/multicomponent_solids.tex:2827`–`:2915` supplies transfer-work recovery and the reference-solid normalization. Candidate equations 20–21 correctly retain `D_S tau=|v_S|^2/2` after the mass-potential Euler identity. An additional solid-free-energy contribution would be inconsistent with this particular recipient-storage convention. The candidate says so explicitly.
4. Parent `sections/multicomponent_solids.tex:978`–`:1092` shows the printed thermal balance with skeleton-following intrinsic-density work and interfacial rate. Candidate equations 24–25 and 29–36 identify, rather than conceal, the capillary moving-domain and phase-following fluid-density corrections. Parent `:3985`–`:4031` supports the mechanical interaction-energy supply identity. The changes are not falsely presented as a verbatim parent specialization.

Independently following the algebra gives the following consistency chain. At fixed transported mass, `H_ri=sum rho_j psi_j,ri`; hence `pi_i=r_i H_ri`. For Model II, the derivative of the cross-phase ratio contributes `K_zeta Z_s` to the mass potential and `rho_s K_zeta Z_s` to `pi_s`, but cancels from fraction stationarity. Differentiating `h_s/r_s` contributes `-h_s` to the intrinsic pressure and cancels its direct fixed-composition insertion energy. This recovers equations 17–19 without suppressing the nonzero composition chain.

At fixed reference crack gradient, `z=F^{-T}q` produces `-z tensor xi` in the effective stress. The crack energy is weighted by current **solid phase volume**, not by phase mass or full mixture volume. Model I sums two constituent powers into one damage balance; Model II differentiates both toughness and length as well as degradation. Equations 12–13 and 22 retain all three chains. The reduced-energy derivatives (46) correctly retain the off-equilibrium isotropic bracket; substitution of `T` is made only after fraction equilibrium.

For capillarity, degree-one homogeneity gives `sum phi_f gamma_f=Q`, so the displayed phase stresses sum to `sigma' - p_E I`, and the reversible fraction forces sum to zero while their power need not vanish. Multiplying the phase momenta by velocities leaves the conservative conversion term with one-half the velocity square. This reconciles equations 34–36 with the reaction affinity including `Delta_i`. The drag, kinetic-affinity, and viscous-damage terms are nonnegative under the stated closures; the normal-cone products vanish on admissible rates. The explicit caloric completion prevents conflating isothermality with zero entropy.

The boundary specification is important and adequately bounded: common normal motion, zero relative normal flux/variation, and compatible aggregate traction. The local bulk identities and forced manufactured tests are not asserted to derive arbitrary reservoir work. Likewise, the warning that a selectively quasistatic reacting reduction loses the full energy identity is mathematically substantive, not a missing verification task for this fully dynamic scope.

The implementation map and actual C++ agree for the advertised branch. `FourPhaseEnergy1D.C:39` onward evaluates the full reduced energy including the metric and composition chains. `FourPhaseRow1D.C:39` onward retains total and fluid momentum, relative advection, conversion momentum, the two pressure auxiliaries, transfer potential, and reaction affinity. Eighteen rows are accounted for. Row 1 uses an equivalent total-momentum combination rather than an independent second solid motion. The forced algebraic fraction equations in MMS need not represent equilibrium physical states; their scalar-energy residual is intentionally evaluated off constraint. This is clearly described as operator verification.

## Complete notation/convention audit

### Scope and parser

The scan expanded inputs in actual source order:

```text
main.tex -> defs.tex -> sections/introduction.tex ->
sections/coupled_theory.tex -> sections/verification.tex -> sections/discussion.tex
```

Comments were removed. A balanced-brace token scanner accepted both `\cmd{argument}` and brace-less control-word/single-token arguments; it separately scanned attached `_` and `^` payloads, including `{s0}`, `{0,phi_s}`, and nested groups. Every occurrence was inventoried with file and line in scratch. Counts are **source occurrences**, not an estimate from sampled rendered pages. The only included macro-definition contribution in the table is one `\mathrm{d}` in `defs.tex`; it is shown separately from the two manuscript-body `\mathrm d` uses.

### Per-decoration totals and convention exceptions

| Decoration/typeface | Count | Complete role inventory and exception result |
|---|---:|---|
| `\bar` | 8 | 1 intrinsic-density alias, 5 true-deformation F, 2 true Jacobian J; 5 braced and 3 brace-less. All agree with equation 4/parent true-map meaning; **0/8 exceptions**. |
| `\dot` | 20 | 17 damage rates, 1 accumulated insertion rate, 1 explicit alias to parent's dotted conversion-rate typography, 1 homogeneous reaction-extent rate; 1 braced and 19 brace-less. **0/20 exceptions** to their locally stated rate convention. |
| Mathematical literal prime | 13 | 11 effective-stress marks, 1 toughness derivative, 1 length derivative. Six prose apostrophes were explicitly excluded. **0/13 exceptions**; the two scalar primes differentiate the explicitly introduced functions of zeta. |
| `\mathbf` | 235 | 235 brace-less tensor/vector occurrences; payload counts below. **0/235 type/role exceptions**. |
| `\boldsymbol` | 39 | chi 6, xi 16, sigma 11, Xi 6, all brace-less. **0/39 exceptions**. |
| `\mathcal` | 24 | accumulated insertion C 4, entropy production S 2, dissipation D 6, reference energy E 12. **0/24 role exceptions**. |
| `\mathscr` | 14 | conservative transport operator C, all brace-less. Distinct from accumulated insertion and constraint C; **0/14 exceptions**. |
| `\mathrm` | 3 | two body differential d and one d in the macro definition. **0/3 exceptions**. |
| `\rm` declarations | 14 | actual-coefficient a 7, iso 3, prod 2, frac 1, ins,d 1. These are scoped text declarations, not single-letter accent arguments. **0/14 exceptions**. |
| `\operatorname` | 33 | Grad 7, div 18, Div 3, tr 2, dev 1, diag 2. **0/33 exceptions** to spatial/reference/operator meaning. |
| `\hat`, `\widehat`, `\tilde`, `\widetilde`, `\overline`, `\underline`, `\ddot`, explicit `\prime` | 0 each | Confirmed absent after a brace-less-capable scan, not inferred from a braced-only regex. |
| Subscript syntax | 1,034 | Includes nested indices and derivative/summation/integral payloads. 81 are zero-coded scalar/index payloads as detailed below. No blanket zero-means-reference-configuration rule is asserted, and no counterexample to a local rule was found. |
| Superscript syntax | 98 | All payloads classified below; **0/98 unresolved exceptions**. |

The 235 bold Roman payloads are: v 59; n 7; F 32; u 15; W 6; q 8; z 15; b 16; w 8; x 1; T 16; I 7; r 10; t 4; a 10; g 8; N 2; Q 3; R 5; P 3. In particular, bold r is reversible interaction force, not intrinsic density or reaction rate; bold Q is heat flux, not scalar capillary storage.

The 98 superscripts are: inverse `-1` 5; cube-root `1/3` 2; inverse transpose `-T` 6; transpose T 7; square 2 37; upper time bound `{t_2}` 2; pressure-star `*` 9; isochoric `-2/3` 1; scientific-notation exponents `-10` 1, `-7` 1, `-6` 2, `-11` 2, `-13` 1, `-15` 2, `-16` 1, `-5` 6, `-8` 3, `-14` 1, `-4` 6, `-3` 2, `-12` 1. Star is confined to the defined solid pressure, not an observer transformation.

The 81 zero-coded subscripts comprise standalone 0 (45), s0 (12), i0 (4), f0 (5), g0 (1), leading `0,argument` derivative payloads (8), and 0i (6). A nested integral payload such as `{V_0}` is not counted a second time as another zero mark; its inner `_0` is counted. These marks mean reference density/modulus, initial density, fixed/reference temperature, reference-domain or pulled-back quantity, and reference damage viscosity according to local definitions. `theta_0` and `mu_s0` are therefore not invented exceptions to an unstated universal configuration rule.

### Inventory of stated naming and derivative rules

The following local conventions were checked against the complete occurrence list:

- `coupled_theory.tex:4`–`:32`: phases A/B/g/w; common S motion; s and f ranges; intrinsic r versus partial rho versus pulled-back m; current conversion c versus accumulated calligraphic C; phase-following D_i; relative velocity u_f; fixed-X reference time derivative (`:42`). All comply.
- `:45`–`:71`: true barred solid map and scalar distension; intrinsic constant r_s0; extended-state partials before applying constraints; zeta is cross-phase, not within-phase composition; q is reference and z spatial gradient; Z_A/Z_B derivatives. All comply.
- `:76`–`:96`, `:139`–`:159`: specific psi, skeletal w, pressure-unit h, current-volume f and Q, scalar fluid porosity phi, solid fraction Phi, fluid saturation S_f, capillary gamma_f, and comma partials including composition/damage/gradient. All comply. Scalar-prime Gc and ell derivatives in equation 13 are of the displayed zeta functions.
- `:162`–`:226`: phase-attached V_i0/J_i/M_i, initial rho_i0, C1/C2/C4 constraint numbering, H fixed-weight partials, gamma_s=0, pi versus p-star versus p_E, and chemical-potential fixed arguments. All comply; p-star is not incorrectly replaced by pi/phi in Model II.
- `:229`–`:268`: L, Delta and tau normalization; effective sigma-prime; xi and Y; transported gradient in scalar-distension derivatives. The phasewise effective-stress mark in equation 23 inherits the explicitly read parent definition; it is not a pressure-eliminated double-prime stress.
- `:272`–`:337`: virtual bold w, constituent/aggregate T, reversible r, phase acceleration, summed solid source, reference Xi/R/b and microtraction t0. All current/reference measures comply.
- `:343`–`:433`: script C conservative rate, dotted d=D_Sd, caloric e/s/theta0, Q_u/Q_s, heat flux/supply Q_h/R_h, actual subscript a, interaction supplies H_i. All comply.
- `:485`–`:567`: positive drag R_f, mechanism affinity A_m/rate r_m/mobility k_m/stoichiometry nu_im, normal-cone N, state/rate bounds, viscosity eta_d, grain versus skeletal moduli, normalized density x_s, isochoric b, residual kappa, toughness and length. All comply.
- `:570`–`:685`: reduced E0 and held arguments; reference P, accelerations, scalar/vector tests, separate damage test vartheta_d, reference body/traction measures, closed energy. All comply.
- `verification.tex:63`–`:83`: accumulated extent a(t) is a homogeneous scalar, not phase-indexed distension a_s; eta0 is reference-volume viscosity; endpoint errors use the two stated nondimensional variables. All comply.

There is no manuscript-wide decoration rule left unresolved by an occurrence. A global notation table would improve navigation (E-01), not repair a mathematical inconsistency.

## Equations, citations, rendered PDF, and log

Command: `python3 /tmp/exposition-r2-audit/final_notation.py`, using actual input expansion before counting equation environments and numbered align rows. All **60** source equation numbers match `build/main.aux`. The rendered PDF independently contains numbered display tags **1 through 60 in order without a gap**. A first end-of-line regex also caught an inline reference `(8)` at the right margin on page 4; visual inspection identifies it as the prose “Substitution of (8)”, not a duplicate display tag. Excluding that specific inline reference makes the extracted display sequence exactly 1..60. No scientific finding was based on the preliminary false-positive sequence.

The validated map, compactly, is:

```text
1 measures; 2 current mass; 3 reference mass; 4 distension;
5 state; 6 composition rate; 7 gradient rate; 8 energy partition;
9 capillary chain; 10 Model I; 11 Model II; 12 composition force;
13 composition chain; 14 action; 15 constraints; 16 source work;
17 primitive variation; 18 pressures/potentials; 19 fraction equilibrium;
20 insertion; 21 tau; 22 stress/microstress; 23 scalar compatibility;
24 domain variation; 25 tractions; 26 momentum; 27 total momentum;
28 damage; 29 conservative rate; 30 raw rate; 31 entropy;
32 thermal first law; 33 Coleman–Noll; 34 free rate; 35 kinetic rate;
36 total energy; 37 drag; 38 reaction; 39 irreversibility; 40 dissipation;
41 compatible family; 42 fluid EOS; 43 verification laws; 44 relative flow;
45 reduced energy; 46 reduced derivatives; 47 reference acceleration;
48 mass weak; 49 fraction weak; 50 momentum weak; 51 damage weak;
52 tau weak; 53 kinematic weak; 54 closed energy; 55 tensor pressure path;
56 verification interpolation; 57 degradation/capillary;
58 box reaction; 59 box damage; 60 box energy.
```

Bidirectional citation scan accepts optional citation arguments: **6 cited keys, 6 bibliography entries, 0 missing keys, 0 uncited entries**. The 31 explicit ref/eqref uses resolve; there are no duplicate labels. External bibliographic fact-checking was not performed because scientific inputs were restricted to the frozen packet.

Commands: `pdftotext -layout build/main.pdf ...`, `pdftotext -bbox build/main.pdf ...`, and `pdftoppm -scale-to 900 -png build/main.pdf ...`, applied to the scratch copy. I visually inspected all 15 rendered pages in four contact sheets. No clipping, unreadable equation overlap, missing mathematical glyph, or unresolved `??` was observed. `build/main.log` contains no warning, undefined-reference warning, overfull box, or missing-character record. Figure 1 is cited on page 12 and captioned on page 13 (one-page delay). Table 1 is on its citation page 12; Table 2 follows its citation on page 14. E-02 is the only pagination suggestion.

## Reproduction and independently reconstructed numerical claims

After inspecting the scripts and imported modules, I ran them unchanged with `/home` hidden, network isolated, and only the scratch work writable. The installed NumPy/SciPy/SymPy dependency directory was mounted read-only at a scratch dependency path, not exposed as access to live scientific sources. The successful replay command was:

```bash
bwrap --ro-bind / / --tmpfs /home \
  --bind /tmp/exposition-r2-audit /tmp/exposition-r2-audit \
  --ro-bind /home/jfoster/.local/lib/python3.10/site-packages /tmp/exposition-r2-audit/deps \
  --setenv PYTHONPATH /tmp/exposition-r2-audit/deps \
  --chdir /tmp/exposition-r2-audit/snapshot --unshare-net \
  /bin/bash -c 'python3 validation/check_full_constitutive.py > /tmp/exposition-r2-audit/constitutive-replay.json && python3 validation/homogeneous_reference.py > /tmp/exposition-r2-audit/homogeneous-replay.json'
```

Outcome: exit 0; 204/204 checks; maximum scaled derivative error `5.566405739121372e-10`. Complete check records, source digests, states, parameters, finite-difference settings, and scope fields are identical to the frozen constitutive record. Only `created_utc`, `cwd`, and `git_head` differ. Git metadata is unavailable in this scratch extraction; an initial sandbox `/dev/null` permission diagnostic affected that optional query only. The homogeneous replay JSON is identical, including all endpoints, pressure/fractions, energy/mass defects, errors, orders, parameters, and source digest. No checker adaptation was made.

For transparency, preliminary startup attempts failed because `python` was not an installed alias (corrected to `python3`), hiding `/home` initially hid the scientific Python dependencies, and a first mount destination `/deps` did not exist on the read-only root. These were execution-environment failures, not scientific test failures. A first generator execution also encountered the copied snapshot's read-only file modes; `chmod -R u+w /tmp/exposition-r2-audit/snapshot` made only the scratch copy writable.

I then ran the same sandbox command with `--dev /dev` and the payload:

```bash
python3 validation/moose/generate_homogeneous.py && python3 validation/moose/generate_mms.py
```

Both homogeneous decks and both MMS decks regenerate **byte-identically** to their frozen manifest hashes. This also checks the full generated 18-row load maps, not just a successful exit. The symbolically differentiated MMS energy and source equations were read before execution. No full MOOSE rebuild or new compiled solve is claimed.

Independent scalar reconstruction command: `python3 /tmp/exposition-r2-audit/reconstruct_scalars.py`. This recomputed initial mass from the printed pressure relations, energies directly from the printed constitutive formulas, final pressure from the solid EOS, extent from raw mass, and convergence orders from raw endpoint errors. Important results:

- Three stated test matrices give J=`1.18912`, `1.228528`, `1.2678960000000001`; mass ratios give zeta=`0.12`, `0.43`, `0.8099999999999999`. The finite-difference relative step `2e-6` and tolerance `3e-7` match the script and evidence.
- Printed homogeneous parameters give initial masses `[0.8262, 1.0293750000000002, 0.25633333333333336, 0.4383125]`, total `2.5502208333333334`, solid W values `[0.2076476591076108, 0.13927753012409305]`, and initial energy `0.4638308381138835` for both models.
- Independently reconstructed final energies are `0.45312841734199844` and `0.4537351755949429`; recovered solid pressures are `0.1945854515016634` and `0.1948246759861539`. The replay gives final extents `5.265197524434686e-5`, `8.840375377932132e-5` and damage `0.08128061680180863`, `0.07729764131116375`. All round to Table 1.
- Integrated homogeneous energy defects are `9.787309851461146e-15` and `9.13852327144582e-15`; mass defect is `4.440892098500626e-16`. The reported upper rounded bounds are accurate. These are homogeneous-reference results, not spatial FE energy defects.
- Recomputing log2 successive endpoint-error ratios gives Model I orders `1.1071781794, 1.0587705834, 1.0307917407`, and Model II `1.1220744034, 1.0669564964, 1.0350818680`. Figure 1 draws these same four canonical points for each model and a declared first-order guide; its input/script/output hashes pass.
- Raw compiled homogeneous CSVs yield maximum independent-BE endpoint discrepancy `4.290784307720008e-15` and maximum endpoint total-mass defect `4.3520742565306136e-14`, supporting the manuscript's `4.3e-15` and `4.4e-14`. I excluded the documented time-zero postprocessor placeholders rather than treating them as physical zero masses.
- From raw spatial CSVs, Model I displacement errors are `[2.6039716249504e-4,6.5098563458661e-5,1.6274569140977e-5]`, last order `2.0000063581`; damage errors `[1.7459343984041e-3,4.3817621863728e-4,1.0959607565113e-4]`, last order `1.9993150462`. Model II gives displacement `[2.6040053934671e-4,6.5099363320282e-5,1.6274765043563e-5]`, last order `2.0000067182`, and damage `[1.7439144489194e-3,4.3754440246113e-4,1.0943029759079e-4]`, last order `1.9994172031`. Every Table 2 entry rounds correctly.
- Final gas-mass errors are `3.8402452508595e-8` and `4.0178636719605e-8`; water errors `5.0204193598546e-8` and `5.2574075211854e-8`. Their last orders are only `0.6441/0.6350` and `0.7283/0.7251`, respectively. The manuscript explicitly declines a second-order inference for these fields or a diagnosis of the limiting error (`verification.tex:169`–`:176`); that qualification is warranted.
- Raw Jacobian logs contain `[1.26355e-8,1.2654e-8]` and `[1.26425e-8,1.27483e-8]`, all below `2e-6` and consistent with the stated maximum `1.275e-8`.
- Reintegrating the 12 Python energy/derivative quantities at the two Gauss points against the archived compiled material CSVs gives maximum defects `4.746203430272544e-15` and `4.107825191113079e-15`, both below `2e-11`; all per-property defects match the stored records. Positive-time unloading CSVs contain only damage `0.3`, supporting the stated `1e-12` no-healing test.

The material checks, exact input regeneration, and archived-run reconstruction provide strong evidence for the asserted one-dimensional implementation paths. They are not substitutes for a new independent compiled execution, and I have not described them as one.

## Overall readiness assessment

The manuscript explains the distinct mass/volume and fixed-variable charts unusually carefully. Its principal contribution is a consistent energetic specialization and two constitutive fracture constructions, not a calibrated crack-growth prediction. The current-gradient metric stress, composition-dependent conversion power, recipient-storage convention, capillary moving-domain work, and kinetic insertion terms survive into both the analysis and the demonstrated implementation. Numerical strengths are accurately separated: local constitutive checks, a true homogeneous coupled reference, compiled material/Jacobian evidence, and forced spatial convergence. The stated limitations bind precisely where the evidence stops (`verification.tex:26`–`:29`, `:88`–`:93`, `:165`–`:176`, `:201`–`:205`; `discussion.tex:11`–`:18`). I found no unsupported expansion of those claims.

Final integrity check after writing: the frozen manifest retains the declared digest, all 127 payload hashes still match, no payload is missing, and the only unlisted files remain the two expected metadata files. This report was re-read at its exact assigned path and contains one final verdict line only.

ACCEPT
