# Literature routing

## Wilson and Landis (2016), final journal article

Intake: 24 November 2026. Status: processed and indexed; proposed uses below
remain future work. Read the [source note](wilson-landis-2016-hydraulic-fracture.md)
for evidence, source version, page locators, and limitations.

- **Literature context → `sections/introduction.tex` and `sections/discussion.tex`:**
  candidate citation for thermodynamic phase-field hydraulic fracture and
  fluid flow through diffuse cracks. Verify each eventual sentence against
  sections 2–4 of the article. Suggested future citation key:
  `wilson2016hydraulic`; absent from `all.bib` at intake. Verified PDF metadata:
  Wilson, Zachary A., and Landis, Chad M.; title “Phase-field modeling of
  hydraulic fracture”; JMPS 96 (2016), 264–290;
  DOI `10.1016/j.jmps.2016.07.019`. Add the entry when a citation is introduced.
- **Thermodynamic comparison → `references/notes/source-specialization-contract.md`
  and `sections/coupled_theory.tex`:** compare source microtraction, microforce,
  reference measures, and pressure-energy work in sections 2.1–2.6. Before
  deriving or editing, read the exact controlling parent source and all includes,
  map normalizations and crack-variable orientation, and preserve separate
  solid A/B energies with one shared crack field. This intake makes no finding
  that the two theories have equivalent energy or transfer-work conventions.
- **Future crack-fluid closure → `references/notes/implementation-readiness.md`
  and `moose_app/`:** inspect the Darcy–Stokes transition in section 2.7 and
  mixed finite elements in section 3. Any adoption requires manuscript equations,
  admissible dissipation, gas/water-specific constitutive interpretation,
  consistent tangents, and equation-to-object traceability before code changes.
- **Benchmark candidates → `validation/verification-matrix.md` and
  `sections/verification.tex`:** parallel-plate flow, consolidation,
  pressurized-crack critical pressure, then KGD toughness/viscosity limits.
  Define the required reductions and boundary data first; obtain independent
  analytical references and run the new implementation. The paper's results
  and archived project runs do not verify new equations.
- **Numerical sensitivity → future validation recipes in `agent_workflows/`:**
  include aperture, mesh size, mesh orientation, element distortion, and
  regularization-length studies if diffuse-crack flow is implemented.
  Inspect Appendices A–C before considering viscosity scaling; the empirical
  orientation correction is specific to the source discretization.

No downstream manuscript or implementation edits are implied to be complete.
Historical source PDFs, provenance records, and review snapshots remain unchanged.

## Talha's derivation and codes: current 4fc2d1a; historical 1bec74b

Intake: 24 November 2026. Status: complete reference archives, copied derivation
PDFs, and local search index. See [source notes](talha-phase-field-fracture.md)
for exact revisions, access, assumptions, and verification limits.

- **Derivation comparison → `references/notes/source-specialization-contract.md`:**
  read the archived `phase_field_four_phase_paper/paper_overleaf/` root, macros,
  and all three appendices. Compare Hamilton and Coleman–Noll constructions
  against the controlling parent only after following its complete include tree.
  Retain the parent's mass measures, transfer work, and notation. The imported
  incompressible-grain identity requires a new compressible derivation.
- **Fracture constitutive comparison → `references/notes/constituent-scope-contract.md`:**
  audit `RDCSkeletonMaterial`, `RDCFractureToughnessMaterial`, and the microforce
  kernel. Keep the active separate A/B contributions to one shared crack field.
  The source's common composition-dependent toughness remains historical.
- **Fluid transport → `references/notes/implementation-readiness.md`:**
  inspect the current Brinkman objects, interaction power, and pressure-jump
  operators alongside Wilson–Landis. Distinguish the historical Poiseuille
  reduction from the current liquid viscous-stress extension. Map gas/water
  closures and thermodynamic restrictions before proposing implementation.
- **Code reuse → `moose_app/`:** consider application scaffolding, AD kinematics,
  conservative transport, bounded damage, and postprocessing only after each
  object traces to an active manuscript equation. Audit the input/object graph;
  the baseline and RDC README scopes differ. No imported object was promoted.
- **Verification → `validation/verification-matrix.md`:** use the archive's
  cracked-strip, consolidation, pressurized-crack, KGD, reaction-crack, and
  Brinkman cases as candidate recipes. Define the new model's reductions and
  independent reference solutions, then run fresh checks. Upstream results and
  reported Jacobian checks establish no new-model verification here.
- **Run recipes → `agent_workflows/`:** consult the earlier Phase 1 Python
  examples and current mobile-gas Buckley–Leverett material for possible
  independent checks. Audit scientific assumptions and dependencies before
  execution. Preserve imported license and attribution terms.

Both revisions remain immutable reference evidence. No manuscript, active code,
legacy source, old provenance, or review snapshot was changed by this intake.
