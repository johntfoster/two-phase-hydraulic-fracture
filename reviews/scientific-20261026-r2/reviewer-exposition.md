# Independent scientific review — exposition, notation, and overall readiness

Snapshot: `cb5322f777d0730cf4008588cb4c626c51209286b90b1a84cf62c9d690d77815`.

## Overall assessment

The manuscript is scientifically ready within its stated scope. Both positive-four-phase fracture constructions are defined from an explicit stored energy, and the derivation consistently distinguishes current phase-volume fracture storage from mass-specific energy. The common-composition construction retains the necessary degradation, toughness, and length derivatives. The scalar-distension restriction, finite intrinsic compressibility, current crack-gradient metric, reaction insertion work, phase inertia, and damage irreversibility are treated coherently. I found no substantive mathematical, physical, or evidentiary defect requiring revision.

The appropriate scope is three-dimensional constitutive identities and a compiled full-dynamic one-dimensional plane-strain implementation of the C=0 illustrative witness. This is not a general three-dimensional fracture solver or a calibrated prediction of reactive cracking. The manuscript says so explicitly. Its numerical evidence supports its actual claims: constitutive derivatives and local power identities; a coupled homogeneous reaction–damage reference and time refinement; and forced compiled residual/Jacobian/spatial checks. It does not promote manufactured forcing into an unforced discrete-energy theorem, claim second-order fluid-mass convergence from the fixed-time-step sequence, or claim a complete open-reservoir variational ensemble. The excluded extensions are not grounds for withholding acceptance.

## Integrity and isolation

I used only the assigned frozen `snapshot` as scientific input. I did not read any sibling reviewer report, other review directory or snapshot, live manuscript, or live application source; I did not contact or spawn reviewers. The sole project write is this report. Scratch copies, extracted text, rendered pages, and replay results were confined to `/tmp/exposition-r2-cb5322`.

The SHA-256 of `MANIFEST.json` agrees with both the assigned identity and `SNAPSHOT_ID`. All 127 listed payloads match their hashes. There are no missing, mismatched, or unlisted payloads, with `MANIFEST.json` and `SNAPSHOT_ID` correctly self-excluded. A second nested audit checked 131 source/parent/evidence/run/figure digest relationships, with no mismatch. It covered the 18-file parent provenance binding, constitutive checker inputs, implementation source and input-deck bindings, the compiled evidence manifest, raw run-log/CSV bindings, the homogeneous script binding, and figure script/input/output bindings. External executable and framework hashes are recorded provenance, not independently rehashed binaries in this source packet; I do not claim a fresh MOOSE build or run.

## Scientific assessment

### Parent relationship and declared corrections

I read the preserved parent's actual `main.tex`, `defs.tex`, and relevant governing contexts in `material_mass.tex`, `virtual_power_derivation.tex`, `multicomponent_solids.tex`, and `pulled_back_solid_skeleton.tex`, rather than treating preparatory notes as the controlling theory. In particular, I compared the parent Hamilton statement and constraints, recipient-storage insertion work, phase-pressure and natural-traction relations, thermal first law, reference-solid transfer normalization, scalar-distension trace restriction, and relative-flow equation.

The new manuscript retains transported phase mass weights and the positive recipient insertion coefficient in (14)–(20). Its transfer normalization (21) agrees with the selected parent's `MC_admissible_conversion_component`; it is not the older, different solid-free-energy tau law. Cross-phase composition in (5)–(7) is correctly distinguished from within-phase composition, which is trivial for these pure phases. The off-constraint action derivatives in (17) and the on-mass-constraint energy derivatives in (46) are not conflated.

The deviations from the printed parent are explicit and scientifically consequential. The domain variation (24) gives the capillary contribution to aggregate skeleton traction; the paired conservative interfacial rate and reversible compression power appear in (29)–(33). The intrinsic-density pressure work follows each fluid, while fraction work follows the skeleton. The text identifies the otherwise omitted relative-density-advection power. These are declared corrections, not silent claims of exact reproduction of the printed parent. Their stated closed-material boundary scope is consistent with the weak test restrictions and energy ledger.

### Measures, derivatives, and constitutive consistency

Equations (1)–(8) consistently distinguish intrinsic density, partial density, common-reference mass, phase-attached insertion, and current versus reference crack gradients. In particular, `a_s=J` is not imposed at finite grain modulus. Equations (10)–(13) define one shared damage field for each model; the text correctly explains why this requires the sum of constituent microforces rather than two separately imposed damage equations.

The pressure term `-h_s`, cancellation of direct fixed-composition fracture insertion energy, and surviving composition potential in (18) are mutually consistent. Composition terms cancel from the fraction-equilibrium equations (19), not from chemical potentials. The metric stress in (22) and the transported gradient in the scalar trace identity (23) agree with differentiating at fixed reference crack gradient. The explicit family (41) is a valid compressible C=0 witness, not a proof for arbitrary tensor distension or arbitrary elastic energies. Its compression degradation and absence of a tensile split are disclosed. The tensor pressure-path term (55) is a genuine additional gradient-state chain and is not replaced by a scalar Biot coefficient.

### Variation, power, and boundaries

The reversible phase-fraction forces in (25) sum to zero but have nonzero relative-velocity power. That power is retained in (34) and cancels correctly against the kinetic balance (35). The conversion term has the conservative half-kinetic factor; it is not erroneously deleted merely because total converted mass sums to zero. Equations (36)–(40) give the expected nonnegative drag, reaction, and viscous damage dissipation under the stated closures. The caloric extension distinguishes isothermality from zero entropy, and the first-law/entropy discussion explains the role of the isothermal bath.

The damage microtraction sign and its reference/current surface measures in (28), (50), and (51) are consistent. Independent relative normal variations are excluded at an impermeable material boundary; their common normal component couples to aggregate traction. This avoids simultaneous arbitrary prescription of impermeability and independent fluid normal tractions. The closed-domain energy result (54) is properly conditioned on zero external work and gravity. The discussion of reacting quasistatic reduction correctly warns that merely deleting acceleration does not permit simply deleting kinetic energy while keeping kinetic conversion terms.

## Evidence strength and independent checks

Before executing them, I inspected the complete constitutive checker, its constitutive module, and the homogeneous reference script. I replayed the unchanged snapshot copies in scratch.

- Constitutive replay: 204/204 passes; the complete check records match the shipped evidence exactly. The largest scaled error is `5.566405739121372e-10`, consistent with the manuscript's rounding and tolerance. The suite exercises nonunit-J, nondiagonal states, composition chains, action/reduced-coordinate derivatives, frame indifference, scalar distension, and local equilibrated power identities with nonzero relative flow and reaction.
- Homogeneous replay: both complete result records match exactly. Model I/II damage endpoints are `0.08128061680180863` and `0.07729764131116375`; energy-ledger defects are `9.787309851461146e-15` and `9.13852327144582e-15`. Reported first-order refinement and mass defects agree with the evidence.
- Compiled evidence: I inspected the material and 18-row kernel, equation map, runner, and independent symbolic MMS construction. The implementation retains separate fluid velocities, advective accelerations, reaction momentum, pressure auxiliaries, and kinetic affinity offsets. All 14 recorded primary run exits are zero. I independently recovered the homogeneous endpoints and all recorded MMS error series from their raw CSVs; they match the summary records exactly. The raw Jacobian logs give maxima `1.2654e-08` and `1.27483e-08`. Both unloading CSVs retain damage `0.3`.

The application material computes the same phase-volume/current-metric energy derivatives used by the manuscript, including Model II composition chains. The forced MMS checks interior residual implementation; it does not establish physical admissibility of arbitrary forcing or a general reservoir boundary model. The manuscript and equation map maintain that distinction. The historical upstream preservation count is provenance only, not verification of the new governing equations.

## Equation, citation, and PDF audit

Before making any equation-reference assessment, I recursively expanded the candidate `main.tex` inputs in their actual order and reconstructed the numbered `equation`/`align` displays, including row counting. All 60 equation labels agree with the AUX numbers. The PDF displays the same sequence; equation (29), whose number is inline in extracted text, was also checked visually. There are no unresolved references or duplicate labels. The two table references and the figure reference resolve to their actual objects.

I audited citation commands with a parser that accepts optional arguments and compared cited keys, bibliography entries, AUX citations, and AUX bibliography assignments in both directions. All six manuscript bibliography entries are cited and resolved; no missing or uncited entry was found. The controlling parent citation identifies its preserved revision. This is an internal citation/coherence audit, not independent external verification of bibliographic metadata.

The shipped final LaTeX log has no warning, overfull/underfull box, undefined-reference/citation, duplicate-label, or missing-character diagnostic. After inspecting `.latexmkrc`, I rebuilt the unchanged source in scratch with LuaLaTeX/BibTeX via latexmk. The final rebuilt log is also clean. All 15 PDF pages have identical extracted text and identical rendered pixels to the supplied PDF. I visually inspected all pages, including dense constitutive and power equations, both tables, and the convergence plot. Equations are legible without clipping or number collision; table values and scientific notation are readable; plot axes, series labels, and the first-order guide are distinguishable. The figure's bound input is the homogeneous evidence, not the compiled spatial sequence.

## Stable comments

### E-01 — Optional: define the phase-carried scalar variation locally

Location: `sections/coupled_theory.tex`, subsection 4.1, equation (24), lines 273–279; PDF page 5.

`w_i=delta x_i` is defined locally, but `delta_f phi_f` is introduced without an explicit local sentence distinguishing the phase-carried increment from the fixed-spatial increment. The formula itself, the preserved parent, and the derivation note make the intended convention recoverable and correct. An optional sentence stating `delta phi_f|_x = delta_f phi_f - w_f dot grad phi_f` would make the presentation more self-contained. No change to the equation or result is required.

### E-02 — Optional: name the reaction index and mass normalization at first use

Location: `sections/coupled_theory.tex`, equations (2) and (38), lines 32–35 and 490–493; PDF pages 2 and 8.

The role of `r_m` and `nu_im` is inferable from the mass-source equation and later kinetic law, and the supplement explicitly calls the coefficients mass-stoichiometric. It would aid readers to state at first use that `m` labels reactions, `r_m` is a signed reaction extent rate, and the stoichiometric normalization is mass-based. This avoids momentary confusion with intrinsic density `r_i` and reference mass `m_i`. This is optional notation clarification, not a scientific correction.

## Required changes and disposition

No required changes. The two comments above are nonblocking self-containment improvements, not aesthetic demands or reasons to alter the declared scope. Acceptance concerns the supplied derivation and evidenced implementation branch, not excluded calibration, phase appearance, multidimensional crack propagation, or general reservoir action work.

Post-write control: this report was reread, and the snapshot manifest and all payload hashes were checked again without change.

ACCEPT
