# Talha's phase-field fracture derivation and code

Processed 24 November 2026. Status: preserved, indexed, and routed as historical
and related implementation evidence. This is source screening, not a correctness
review or a reproduction of the imported calculations.

## Source revisions and access

Repository: [s-tirmizi/phase_field_fracture](https://github.com/s-tirmizi/phase_field_fracture).
The current `main` HEAD was verified over SSH using the user's existing loaded
key: `4fc2d1ae3fa486ac0ce0416fa821cc99ba1f4a4b`. No authentication settings or
upstream files were changed. An initial unauthenticated HTTPS query failed;
the successful SSH query supersedes that access limitation.

The original imported revision, `1bec74ba2c2c790ddfaef2b7984ef52fce476841`, remains
preserved in `legacy/talha` and `provenance/talha-original.bundle`. The new HEAD
is two commits later: `ff50152` adds benchmarks and mobile-gas verification
material; `4fc2d1a` restores liquid viscous stress through a Brinkman treatment.
Do not apply these updates to the immutable legacy tree.

Complete reference snapshots:

- [Current archive and manifest](../sources/talha-phase-field-fracture-4fc2d1a/README.md):
  956 file blobs verified against their Git object identities; SHA-256 file
  manifest and path-level changes from the historical import are included.
- [Historical archive](../sources/talha-phase-field-fracture-1bec74b/README.md):
  all 945 files verified against `provenance/talha-import.json`.

The legacy working tree currently contains 930 matching files and 15 missing
files, with no byte mismatches among present files. These pre-existing omissions
were left unchanged. The historical archive includes verified originals for all
945 manifest entries. Existing provenance and review snapshots remain unchanged.
See the [current intake record](../../provenance/reference-intake-2026-11-24-talha-current.json)
and [historical intake record](../../provenance/reference-intake-2026-11-24-talha.json).

## Derivation documents

The current [reaction-driven cracking PDF](../pdfs/tirmizi-foster-hesse-2026-reaction-driven-cracking-attempt-4fc2d1a.pdf)
is the 46-page document stored at
`phase_field_four_phase_paper/paper_overleaf/main.pdf` in the current snapshot.
Its title is *Reaction-Driven Cracking in Partially Saturated Porous Media:
A Finite-Strain Phase-Field Formulation and Enriched Galerkin Discretization*,
with Syed Talha Tirmizi, John T. Foster, and Marc A. Hesse listed as authors.
The older [41-page PDF](../pdfs/tirmizi-foster-hesse-2026-reaction-driven-cracking-attempt-1bec74b.pdf)
is retained separately. These are repository manuscripts, not verified journal
publications. The saved PDFs were copied unchanged; no source-to-PDF rebuild
or synchronization check was performed.

For a source audit, begin with `paper_overleaf/main.tex` and `defs.tex`, then
follow `variational_principle_appendix.tex`, `coleman_noll_appendix.tex`, and
`biot_and_lefm_reduction_appendix.tex`. The current source adds a liquid Brinkman
law and discusses its relation to Wilson–Landis. Read the actual interaction
power, pressure work, and dissipative restrictions before judging equivalence.

The earlier [Phase 1 derivation PDF](../pdfs/talha-phase1-mixture-derivation-1bec74b.pdf)
has 37 pages. Its source is `phasefield_phase1/phasefield_mixture_derivation.tex`;
it depends on `three_phase_paper/defs.tex`. Companion Python files include
`degradation_functions.py`, `bar_1d_damage.py`, and `sent_2d_phasefield.py`.
The complete archive preserves these dependencies and generated figures.

## Code entry points and scope distinctions

`phasefield_moose_code/` contains the application scaffold, source and headers,
inputs, verification scripts, and saved results. Start with its root README,
then `src/rdc/README.md`; their scopes differ. The root describes a trapped-gas
baseline, while the RDC material describes a mobile-gas fracture extension.
Establish the selected input's registered objects and couplings before assigning
behavior to any executable.

The current snapshot adds `RDCBrinkmanMaterial`, `RDCBrinkmanMomentum`, and
pressure-jump objects under `src/rdc/` and `include/rdc/`. Relevant inputs include
`benchmarks/01_cracked_strip/`, `07_drained_center_crack/`,
`08_undrained_center_crack/`, `10_edge_crack_reactive/`,
`11_reaction_crack_saturated/`, and `12_brinkman_two_phase/`.
The last directory's README reports upstream runs and Jacobian checks;
those reports were not independently reproduced here.

Two material distinctions remain explicit in the current source:

- `src/material/PhaseDensitiesMaterial.C`, `computeQpProperties`, assigns
  constant input densities to both solids. The derivation also assumes
  incompressible minerals. The present project requires intrinsically
  compressible A and B and cannot inherit that kinematic reduction.
- `src/rdc/RDCFractureToughnessMaterial.C` constructs a composition-dependent
  common toughness and its derivatives. The active project formulation retains
  separate A/B degradation and fracture-energy contributions to one crack field.
  The imported closure remains historical and requires replacement and a fresh
  equation-level audit before reuse in the active implementation.

`codes_in_moose_fourphase/` is a collected code reference rather than a standalone
application. `raccoon/` carries external implementation material. Preserve root
and nested license texts, copyright headers, results, and source layout. The
root includes GPLv3 text; this intake does not relicense any imported content.

## Use and verification status

See [literature routing](literature-routing.md). The controlling parent snapshot
remains the scientific authority. Existing legacy screening is still useful,
but revision-specific observations about liquid viscous stress must distinguish
the old Poiseuille-only treatment from the newer Brinkman extension.

The three derivation PDFs are locally searchable through the pinned
`latex-research-ingest` workflow. Trailing form-feeds cause its page-segment
counts to exceed physical page counts by one; cite the physical PDF page and
revision. No imported scripts, builds, solvers, or verification suites were run.
