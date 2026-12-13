# Fresh final simulated C6/C7 review after three editorial checks

This final scoped round follows the repository's explicit fresh-review rule.
Read EDITORIAL/final-review-requirement.md and scientific-identity.json. Every
prior scientific payload file is byte-identical to the prior R2 candidate;
three editorial checks required no source edits. Validate all declared files
and the new manifest identifier independently. Review mathematics, code,
verification and claims afresh; no earlier acceptance vote carries here.

This is C6/C7 boundary acceptance only. Later working-tree fixed-crack,
prepared-crack and pressure-growth evidence is outside this snapshot and this
review. Do not read live scientific files or other reviewers' reports.
Write only your assigned final-round report outside the snapshot, use stable
comment IDs and source locations, separate required changes from optional
notes, and end with exactly ACCEPT, MINOR REVISION, MAJOR REVISION or REJECT.

# Simulated independent C6/C7 boundary review

Review scope: sections/reference_equations.tex, Appendix C6 circular elastic
exterior and prescribed uniform pressure/remote stress, and C7 relative-normal
phase-flow constraints. Include the explicit parent phase-volume weighting
and reference-to-intrinsic normalization, compiled implementation, independent
reference checks, and finite-material/coupled EG/entropy-viscosity evidence.
The finite constituent law and centered parent EG scheme are controlling context;
this is not a final whole-project or Wilson-Landis figure acceptance request.

Start with validation/reference_model/wilson_landis/LOADED_EXTERIOR.md,
moose_app/EQUATION_MAP.md, references/notes/exterior-mixture-weights.md, and the
five provenance/revision-20261203 boundary proofs. Primary nonzero physical
evidence comprises nine intact finite-material pressure patches and three
closed moving A/B/gas/water ramps. The patches prescribe pressure and do not
solve mass transport. The coupled ramps fix damage at0.35. Their final total
nonuniform displacement moments change4.93% and4.40% on time halving; temporal
accuracy is unresolved. No growing-crack/source-figure agreement is claimed.
Intact linear exterior response is a boundary approximation, not a substitute
small-strain interior material. Prescribed exterior pressure is independent
of the unknown interior pressure. Solution-dependent exterior data are outside
this implementation. Only retained modal moments receive exterior stiffness;
radius, geometry and modal convergence remain open. C7 enforces DG0 face means,
not pointwise zero relative normal velocity. Direct gas-water drag is deferred.

Binding receipts include immutable failed/retired diagnostics as provenance.
SOURCE_VERSIONS.json resolves historical expected hashes to archived copies;
never interpret a later working source as the producer of older receipts.
The old phase-only audit subtotal called backward_Euler_energy_defect_not_closed
omits solid work. The prescribed-exterior combined auditor explicitly replaces
that subtotal with the complete material and exterior ledger. Check this
distinction, source-work signs and negative controls independently.

The current loaded executable/library is frozen in
.agent-runtime/loaded-exterior-cohort-r1/moose_app; normal-flow baseline in
.agent-runtime/normal-flow-boundary-cohort-r3/moose_app. Do not modify either.
The executable has a working-tree RPATH: actual replay must explicitly preload
the frozen library and inspect loader maps, using validation/reference_model/wilson_landis/replay_boundary_snapshot.py and its runbook commands. The helper copies exact frozen binaries outside the snapshot, overrides the live mesh path with the frozen mesh, and uses a process-local loader constructor to prevent inherited preload from breaking parsed-material JIT. verify_boundary_replay.py independently audits the resulting saved fields and power. Historical R1 replay/JIT failure is included with its corrected R2 replay. Both app build/dependency logs are included.
MOOSE/conda libraries remain external pinned runtime dependencies, not a
portable or public release. Runtime data are included under share/moose/data and beside both nested cohorts. The prior round disposition is included; no prior votes carry over. Supplemental quarter-step and finer-mesh loaded ramps are new accuracy controls, not source-figure adoption.
Fresh reproduction outputs, if any, must be outside this read-only snapshot.

Verify the SHA256 of ../manifest.json equals ../snapshot-id.txt and re-hash
every listed payload file. Review scientific content only from this snapshot.
Use stable comment IDs and file/line locations. Separate required changes
from optional notes and end with one exact verdict: ACCEPT, MINOR REVISION,
MAJOR REVISION, or REJECT. These are simulated AI reviews. Write only your
assigned report outside snapshot; do not edit paper, evidence or other reports.
