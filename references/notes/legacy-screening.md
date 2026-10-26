# Legacy source screening — 2026-10-26

This is a focused source inventory, not a correctness review or new-model verification.

## Locations

The original repository is preserved under legacy/talha. Its
codes_in_moose_fourphase/EG_entropy_viscosity_code_reference.txt is a collected
code dump from ReactingMixtureMechanicsNov5-2025, branch four_phase; lines 1–7
identify that provenance. The standalone candidate application is
phasefield_moose_code, including src/rdc and include/rdc for fracture additions.
The parent-theory PDF carried by Talha is retained as a reference; the exact
current author-owned TeX snapshot is the controlling parent instead.

## Confirmed changes needed before reuse

1. phasefield_moose_code/src/material/PhaseDensitiesMaterial.C assigns both
   intrinsic solid densities to constant input values in computeQpProperties.
   This is an incompressible-solid material and cannot establish the requested
   compressible A/B storage and coupling.
2. phase_field_four_phase_paper/paper_overleaf/main.tex explicitly imposes
   incompressible minerals and true-volume Jacobian equal to one. The new work
   must retain the parent's compressible density/distention chain instead.
3. src/rdc/RDCSkeletonMaterial.C uses a common quadratic degradation, Lagrangian
   solid fractions and incompressible-material inputs. Each derivative must be
   remapped from the new constitutive state before adaptation; renaming constants
   or substituting densities is insufficient.
4. The application's README initially describes trapped gas, whereas the fracture
   manuscript describes mobile gas. Audit the executed input/object graph, not
   the top-level README, to establish each actual implementation path.
5. Old tau and enriched tau rows require a fresh parent-to-residual audit. The
   controlling parent's MC_transfer_work_reference_normalization and
   MC_admissible_conversion_component choose a different normalization from
   the older three-phase tau evolution. Preserve the action, transfer work and
   dissipation ledger together.

## Reuse candidates

Application registration/build scaffold; deformation-gradient AD utilities;
mesh/input infrastructure; conservative EG operators after consistency review;
bound-constrained damage setup; source/reference fracture cases; postprocessing
and independent derivative-check patterns. Imported results remain historical.
No source has yet been promoted to a verified compressible implementation.
