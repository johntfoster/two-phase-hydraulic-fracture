# Fresh final simulated review: exposition, notation and claims

Scope: C6/C7 circular mechanical exterior, prescribed pressure and remote
stress, parent phase-volume aggregation, phase-normal boundary and the
associated frozen verification supplement. This is a scoped simulated AI
review, not acceptance of the whole project or hydraulic propagation figures.

## Integrity and editorial evidence

The SHA-256 of the raw manifest is
`1297c49ef07e3d1e05add4b305f2d8e92829e3517058662cb5dd5656dbd4652a`,
equal to the declared identifier and `snapshot-id.txt`. Independently
rehashed all 1,146 payload files: no missing files or mismatches. Verified
all 24 historical source aliases. The scientific-identity record matches
all 1,133 prior payload files other than the review-scope document.

Independently checked the editorial invariants against the frozen source:
all 87 declared scientific source files match, as do the PDF and six build-log
and page-image records. Recomputed structural token counts and the digit-literal
multiset; both match the recorded invariants. Read all three editorial memos,
their dispositions and the explicit fresh-final requirement. This review is
fresh despite the absence of scientific edits; no earlier verdict was used
as evidence of correctness.

Scientific reading was confined to the supplied snapshot. I inspected the
frozen rendered pages 32–34. No source, evidence, snapshot or other review
report was read from the live scientific tree or modified.

## Findings

**EX-F1 — Physical purpose and mixture normalization are clear.**
`sections/reference_equations.tex:393–408,494–542` states the role of the
intact exterior before its modal construction and preserves the finite
constituent law in the interior. The parent's intrinsic-to-partial stress
weighting and Biot aggregation are explicit and cited. I checked them against
the frozen parent at `eq:MC_partial_cauchy_volume_fraction` and
`eq:MC_solid_biot_rollup_coefficient`. Physical phase fractions remain visible;
the cancellation applies only to the stated calibration reference-mixture
normalization. Actual fractions, intrinsic tangents and calibrated data are
distinguished locally. Rendered Eq. (128) is a geometric modal norm; the
material weights are visible in Eqs. (135)–(137).

**EX-F2 — The loaded displacement frame and work terms are explicit.**
`sections/reference_equations.tex:544–624` defines the affine particular
strain and displacement before the relative moments. The amplitudes describe
the decaying displacement relative to that affine field. The actual reference
normal and polar moment measure have separate roles. The loaded functional
and field work distinguish perturbation energy, affine-background motion and
remote-stress work. The text expressly explains why nonzero pressure with
zero remote total stress produces expansion. Prescribed exterior data are
distinguished from unknown interior pressure and from viscous heating.

**EX-F3 — C7 limits the boundary claim appropriately.**
`sections/reference_equations.tex:627–696` introduces relative flux, pulled-back
area vector and facewise normal reaction near their first use. The intrinsic
velocity test acquires its phase fraction explicitly. The pressure lift and
reaction-work identities explain why a pressure trace need not lie in the
constant multiplier space. The exact claim concerns face means; pointwise
impermeability and coupled stability remain verification questions. Separate
gas/water constraints and both EG mass rows are identified without claiming
new dissipation, storage or gas–water drag.

**EX-F4 — Quantitative evidence is accurately restricted.**
The nine finite pressure patches are described as prescribed-pressure mechanical
checks, with no phase-mass solve. Their maximum recorded relative virtual-work
defect is 5.64e-10. The three primary coupled ramps have separate phase and
combined power evidence; the maximum combined defect is 9.49e-14. Independent
inspection of their records confirms that each imposed-data omission exceeds
the unchanged 2e-8 absolute gate. The supplemental quarter-step and finer-mesh
ramps also retain both omission witnesses. Their smaller sensitivity does not
become a temporal-accuracy or source-figure claim. The historical incomplete
phase-only energy subtotal is explicitly distinguished from the complete
material/exterior ledger. Signed numerical work and finite-step remainders
are not called physical heating or a general stability theorem.

**EX-F5 — Replay instructions resolve the earlier packaging limitations.**
`validation/reference_model/wilson_landis/LOADED_EXTERIOR.md` and
`replay_boundary_snapshot.py` provide concrete manifest-bound staging,
executable-relative resources, mesh override, process-local preload and loader
initialization verification. Both referenced app build/dependency logs are
included. External framework/conda requirements and the lack of a portable
public release are stated. The frozen replay receipt reports exact saved-field
agreement and a fresh combined balance defect of 6.91e-14. This exposition
review inspected the implementation and records rather than claiming a new
application replay.

Rendered equations and adjacent definitions are legible. Individual bracketed
expressions remain on one rendered line. Radius, retained-mode, geometry,
source-loading and growing-crack qualifications are retained. New working-tree
fixed/prepared-crack results were outside this review and supplied no basis
for the verdict.

## Required changes

None within the declared C6/C7 scope.

## Optional notes

No optional prose change is needed for this verdict. Preserve the current
reference-state and prescribed-loading restrictions when extending the
boundary or presenting source-figure comparisons. Whole-project final
acceptance remains a separate requirement.

ACCEPT
