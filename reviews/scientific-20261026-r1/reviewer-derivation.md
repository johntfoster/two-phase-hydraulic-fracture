# Independent scientific review — derivation emphasis

## Identity, isolation, and evidence boundary

Reviewed on 2026-10-26. The sole scientific input tree was the immutable snapshot at:

`/home/jfoster/projects/research/reactive_transport/four-phase-compressible-fracture/reviews/scientific-20261026-r1/snapshot`

Exact snapshot ID / SHA-256 of `MANIFEST.json`:

`1a2255f8d5a9cb5282194d64ba47b00993c6aa31bec2fd68d14acaad5c0ab935`

I did not inspect sibling reports, another snapshot, the live manuscript/application, or external scientific sources. I independently examined the frozen parent `main.tex`, `defs.tex`, and relevant governing includes, rather than treating the new manuscript's description of the parent as authority. Execution used an unchanged writable copy at `/tmp/derivation-r1-mmuq9wyr/snapshot`; no frozen payload was edited. This report is the only project output written by this reviewer.

All 127 manifest payload entries passed SHA-256 verification. No payload was missing or mismatched, and the recursive inventory contained no present-unlisted files after excluding `MANIFEST.json` and `SNAPSHOT_ID`. The latter equals the manifest digest. I also checked 132 nested hash bindings: parent provenance, constitutive sources, compiled application sources and input decks, evidence manifest entries, individual raw run CSV/log references, the figure's input/script/outputs, the homogeneous reference script, and the disclosed framework patch. All matched. The executable, application-library, and framework-library digests in `validation/moose/evidence/implementation-binding.json` are archival identifiers for external build products, not claims that those binaries are shipped. I did not substitute an external/live binary for the frozen source.

## Scope assessed

The assessed result is a three-dimensional constitutive formulation and its C=0, four-positive-pure-phase elastic witness, with a full-dynamic one-dimensional plane-strain compiled application. Models I and II each use one shared damage field. I did not require a three-dimensional PDE calculation, calibration, phase appearance/disappearance, a general open-reservoir ensemble, or an unforced nonuniform discrete-energy theorem: these are expressly excluded. Conversely, an algebra check alone would not have sufficed for the compiled numerical claims; I examined their actual archived outputs and implementation.

## Substantive derivation assessment

### Current measures, action, and insertion

The density distinction in `sections/coupled_theory.tex`, `eq:ct-measures`–`eq:ct-distension`, is consistent: intrinsic density is not partial density, and fluid mass per skeleton-reference volume is not a skeleton-carried material mass. The scalar-distension relation retains `a_s = J r_s/r_s0`, not the incompressible substitution `a_s = J`. The frozen parent defines the true-deformation split in `sections/multicomponent_solids.tex` and uses exactly this type of common-solid motion.

The current-density action and transported mass weights agree with the parent's `eq:T_def`, `eq:U_def`, `eq:C2_def`, `eq:C4_def` and recipient-storage insertion work in `references/parent-theory/sections/virtual_power_derivation.tex:60–123`. The distinction between rate `c_i` and accumulated insertion `C_i` is retained. In particular, positive recipient storage in insertion work cancels the corresponding action-storage variation; it cannot be omitted while retaining the printed transfer law.

The selected transfer normalization is faithful to the actual frozen parent's `eq:MC_transfer_work_reference_normalization` and `eq:MC_admissible_conversion_component` (`multicomponent_solids.tex:2830–2935`). It gives `D_S tau = |v_S|²/2`, not a legacy tau equation containing an additional solid free-energy term. The fluid offsets retain both relative-velocity coupling and the negative half-square term. This is essential to the later conversion-energy accounting.

### Both fracture energies and their derivative charts

Models I and II are genuinely distinguished at the constitutive level. Model I sums two phase-volume-weighted fracture stores and two degraded solid stores in one microforce balance. Model II uses shared composition-dependent degradation, toughness, and length. The cross-phase mass fraction is correctly not identified with a within-phase component fraction from the parent. Its homogeneous mass-ratio identity removes composition terms from fraction equilibrium, but not from insertion potentials.

In `eq:ct-composition-chain`, both the toughness derivative and the length derivative are retained, including the opposite sign of the local `d²/ell²` term. The degradation-composition derivative is also present. Thus a reaction-induced update of material coefficients is accounted for energetically rather than applied after differentiation.

The fixed-transported-weight action partials `H_r` and `H_phi` are not confused with derivatives of the full current energy density. The solid fracture pressure contribution is `-h_s`; explicit `h_s/r_s` cancels from the direct insertion potential, while pressure/composition effects remain. These statements agree with the reduced common-reference derivatives in `eq:ct-reduced-derivatives`. The reduced stress includes the full density/volume contribution before fraction equilibrium; replacing that contribution by `-p_E I` prematurely would be wrong, and the manuscript explicitly avoids doing so.

The metric derivative of `z = F^{-T} q` produces `-z tensor xi` in stress. The microstress is the phase-volume-weighted variable-coefficient quantity, not a constant Laplacian. The scalar-distension compatibility condition follows from the extended-state dependence on `a_s^(1/3) Fbar_s` when the gradient argument is transported in both derivatives. This is a scalar restriction, consistent with the frozen parent's `eq:MC_scalar_distension_stress_restriction` (`multicomponent_solids.tex:5857–5943`), not a purported proof for unrestricted tensor distension. The pressure-eliminated tensor path correction is also present; a scalar-only Biot shortcut would lose that chain.

### Capillary correction, entropy, and dynamic energy

The two departures from the printed parent are explicit and substantively justified. The current capillary integral has a moving skeleton boundary, so its shape derivative supplies the `Q n` traction contribution. The associated reversible force allocation gives zero total force but generally nonzero relative-motion power. Summing phase stresses at fraction equilibrium recovers `sigma' - p_E I`; the capillary storage has not simply vanished from individual phase work.

Fluid intrinsic-density work follows the fluid trajectory, whereas the fraction constraint is differentiated following the skeleton. Replacing the former by a skeleton-following density derivative would omit `sum phi_f p_f u_f dot grad(log r_f)`. The manuscript retains this term through its choice of rate, rather than adding an unrelated force. The frozen parent's skeleton-rate convention and the displayed capillary variation make the origin of the stated corrections identifiable.

The raw free-energy derivative, extensive thermal first law, and isothermal Coleman–Noll collection are mutually consistent in `eq:ct-raw-rate`–`eq:ct-coleman-noll`. Isothermality is not treated as zero entropy; a caloric extension and bath interpretation are supplied. The actual damage coefficient differs from the reversible energy derivative by the dissipative resistance. Substitution of pressure/fraction restrictions yields the free-energy ledger including reversible fraction-interaction power.

Multiplication of momentum by phase velocities gives the conservative kinetic source with the factor one-half, and its sum is the conversion offset power because total conversion mass is zero. Adding it to the free-energy ledger gives precisely the affinity `sum nu_i(mu_i + Delta_i)`, positive drag dissipation, and viscous damage dissipation. I find no missing conversion term or sign inconsistency in this chain. The explicit warning that deleting inertia alone does not produce a reacting quasistatic energy theorem is important and correct.

### Damage, strong/weak forms, and boundaries

The normal-cone inclusion enforces nonnegative damage rate and the upper state bound, with admissible initial damage supplying the lower state bound. Its work vanishes almost everywhere on admissible constrained evolution, leaving the stated viscous contribution. The compiled physical decks apply the previous damage as a lower bound and one as an upper bound; the interior manufactured equality problem is correctly distinguished from this constrained physical use.

The reference mass flux and acceleration include the proper relative transport. Integration-by-parts signs in mass, momentum, and damage weak forms agree with the strong equations. The common-normal/relative-normal boundary restriction is necessary for the stated closed material domain and avoids prescribing incompatible independent fluid pressure traction and impermeability. With no external mechanical/damage work, no gravity, and zero microtraction, the closed-boundary free-plus-kinetic energy result follows. It is not represented as a thermally insulated theorem or a general open-boundary action.

## Implementation and quantitative evidence

I inspected `FourPhaseEnergy1D.C`, `FourPhaseRow1D.C`, `EQUATION_MAP.md`, the independent scalar-energy reference, the SymPy manufactured-load generator, and the reproduction/checker scripts before execution. The material retains the phase-volume, current-gradient, composition, and mixed derivative chains. The kernel's total-momentum row retains conversion momentum; its two fluid rows retain fluid inertia, relative advection, and transfer-potential conversion. The 18-row map is consistent with the sources, including algebraic pressure auxiliaries and reaction rate. Off-equilibrium use of the full reduced energy derivative is intentional and visible.

Independent replay and archive recomputation established:

- The unchanged constitutive checker returns 204/204 passing records. Every complete check record is identical to the archived result, with maximum scaled error `5.566405739121372e-10`. These are actual-energy tests at nonunit, nondiagonal deformations, not merely polynomial surrogates.
- The unchanged homogeneous reference reproduces the entire archived JSON exactly. Energy-ledger defects are `9.787309851461146e-15` and `9.13852327144582e-15`; the maximum mass defect is `4.440892098500626e-16`. State endpoints, pressures, and first-order refinement reported in the manuscript agree.
- Recomputing the comparisons directly from archived compiled CSVs gives maximum independent-backward-Euler endpoint defect `4.290784307720008e-15` and mass defect `4.3520742565306136e-14`.
- Independent material quadrature against the archived probe outputs gives maximum absolute discrepancies `4.746203430272544e-15` and `4.107825191113079e-15`, within the stated `2e-11` tolerance.
- The raw Jacobian logs contain maximum relative Frobenius discrepancy `1.27483e-8`, supporting the rounded bound in the paper.
- The raw spatial CSVs give final displacement orders approximately `2.000006` and damage orders `1.999315`/`1.999417`. Gas/water mass orders decline on the fixed-time-step series, exactly as the manuscript qualifies. No uniform second-order claim for those fields is warranted or made.
- Both unloading records retain damage `0.3`. This verifies the demonstrated active lower-bound path, not every possible bound transition or arbitrary loading history.

I did not rebuild or rerun MOOSE. The compiled conclusions above are an independently checked assessment of digest-bound archived runs and shipped source, not a claim of fresh-platform compilation. The recorded prebuild-check patch is disclosed and does not alter an application governing operator. This limitation does not invalidate the appropriately scoped archived numerical claims.

A fresh LuaLaTeX/BibTeX/latexmk build from the writable copy completed. Its final log has no unresolved-reference or overfull-box warning. Extracted text of the rebuilt 15-page PDF is identical to the frozen `build/main.pdf` (37,050 characters). Figure data/script/output bindings also match. This supports source/PDF coherence; I do not claim a separate pixel-level visual comparison.

## Findings and disposition

No required scientific correction was identified within the assessed scope. The following are optional, nonblocking clarity improvements, not reasons to expand the numerical claims or replace the governing derivation.

**D-01 — Unify homogeneous-potential notation.** Location: `sections/verification.tex:72,85`, compared with `eq:ct-pressures-potentials` and `eq:ct-reaction`. The homogeneous equations use `hat mu_i`, while this manuscript defines and otherwise uses `mu_i`. The intended neutral potential is unambiguous from the zero-velocity specialization and the reference implementation, but replacing the hat notation with `mu_i`, or defining the equivalence, would remove an unnecessary ambiguity. This does not change any tested formula.

**D-02 — Label repository-only historical reproduction instructions.** Location: `validation/README.md:50–84` and the first two rows of `validation/verification-matrix.md`. The packet does not ship `check_fracture_contract.py`, `check_capillary_moving_domain.py`, `tools/restore_sources.py`, or the referenced historical result files. Those paths should be labeled as historical/full-repository resources, or omitted from archive-local instructions. This is not a missing manifest payload: the manifest is complete, the primary `SUPPLEMENT.md` reproduction path works, and the current complete-energy and compiled evidence actually used for the manuscript is present. No current quantitative conclusion depends on pretending those preliminary artifacts were independently replayed here.

The paper's principal achievement is a coherent energetic specialization with explicitly corrected parent power accounting, together with a narrowly and honestly verified dynamic implementation. Its limitations are material, but already stated at the strength supported by the evidence. Neither optional cleanup requires a new constitutive derivation or new numerical campaign.

ACCEPT
