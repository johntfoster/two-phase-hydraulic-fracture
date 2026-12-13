# Wheeler numerical methods for the finite-deformation implementation

John's 4 December steering authorizes borrowing numerical ideas while retaining
the active finite-deformation constituent law. This note selects numerical
references; it does not replace the constitutive, capillary or shear closure.

Lee and Wheeler, *Enriched Galerkin methods for two-phase flow in porous media
with capillary pressure*, JCP367 (2018),65–86,
[DOI](https://doi.org/10.1016/j.jcp.2018.03.031), is available as the original
[arXiv preprint](../pdfs/lee-wheeler-2018-two-phase-eg-arxiv.pdf). Section3.2.1
constructs a locally conservative pressure flux reused by transport.
Section3.3.1, Eqs.(51)–(58), limits entropy-residual viscosity by a first-order
transport viscosity and includes element and face information. Section3.4
uses an entropy-based refinement indicator. These support the EG/entropy
family already selected here. The paper's IMPES and IIPG choices do not make
its complete algorithm identical to our finite-deformation, fully implicit
parent-EG implementation. Its numerical constants are not universal bounds.

Lee, Mikelić, Wheeler and Wick, *Phase-field modeling of proppant-filled
fractures in a poroelastic medium*, CMAME312 (2016),509–541,
[DOI](https://doi.org/10.1016/j.cma.2016.02.008), has an accessible
[author report](https://www.oden.utexas.edu/media/reports/2016/1603.pdf).
Algorithm2 and Section4.3 on report page20 (PDF page21) combine fixed-stress
flow/mechanics iterations, a coupled displacement/crack solve, a primal-dual
active set for irreversibility, and backtracking. These passages were read
in full through the web tool; direct local retrieval failed certificate-chain
validation. The 2018 two-phase fracture article, DOI10.1137/17M1145239,
is metadata-verified but its detailed algorithms remain unverified here.

The first candidate experiment is a flow/mechanics block preconditioner or
converged nonlinear split using our existing residuals and material tangents.
Any stabilizing coupling must follow the active finite law; copying a
small-strain Biot coefficient would change the problem. Compare against the
monolithic solution and both phase/cell ledgers at identical tolerances.
This is an implementation inference, not an established convergence result.

The second candidate is refinement around the crack and transport front.
Before adopting changing meshes, verify conservative transfer of phase masses,
CG/P0 fields, damage irreversibility and accepted-state entropy history.
Uniform fixed-mesh evidence remains the baseline. At the time of this source
intake, neither candidate was active. Retain quadratic displacement, parent centered EG/entropy viscosity,
intrinsic shear and separate gas/water balances throughout these experiments.

Source bytes and access limits are recorded in
`provenance/revision-20261203/wheeler-numerical-source-intake.json`. No
manuscript constitutive equations or running application libraries changed.

## Split-control status, 9 December 2026

The flow/mechanics split is now implemented as a separately compiled solver
control. This is distinct from the pressure/saturation IMPES split in the
2018 paper: saturation is constant in the single-water KGD control. Neither
split changes the finite-deformation constitutive law.

The completed full-mesh startup comparison is recorded in
`validation/evidence/reference-model/damage-projected-split-full-mesh-field-comparison-r1.json`.
The direct and accelerated split histories both passed their complete six-check
physical suites. The split's final original coupled residual was
5.63399e-14. Saved-field comparisons passed the stated absolute-plus-relative
criterion. The direct solve took 1271.90 seconds and the split 2038.52 seconds;
the startup test therefore demonstrated no speed benefit. These are observed
single-run costs, not isolated scaling measurements.

A separate loaded-crack comparison starts from the audited state at normalized
time 0.31002 and attempts an advance to 0.32002. The coupled control completed
that advance and passed all six physical checks. The two-block split converged
its first flow solve, then rejected its first mechanics Newton line search,
with no accepted mechanics update or physical advance. Both actual initial
field transfers passed. The recorded outcome is
`validation/evidence/reference-model/KGD-loaded-growth-split-outcome-r1.json`;
its preparation and acceptance requirements are in
`agent_workflows/lee-wheeler-growth-control.md`.

A subsequent three-block control separates flow, displacement and damage.
The small control passes the physical audits and agrees with the coupled
fields to a maximum absolute difference of 9.78384e-14. In the loaded control,
all three first-pass subsolves converge, but the original combined residual
is 0.0369629 against the unchanged 1e-12 target. The second displacement solve
is still iterating at the declared 900-second diagnostic limit; no physical
advance is accepted. This limit establishes neither unrestricted convergence
failure nor a speed benefit. See
`validation/evidence/reference-model/KGD-loaded-three-block-split-r2.json`
and `agent_workflows/three-block-split-outcome.md`.

These are numerical adaptations using the active finite material, not an
implementation claim for either complete published Lee--Wheeler algorithm.
Production KGD trajectories still use the coupled solver. Pressure/saturation
splitting has not been qualified for the active capillary gas--water fracture
model. Preserve the failed and capped records; another split experiment
requires a specific new discriminating hypothesis.

## Saturation traces in the displacement example

The 2018 two-phase paper uses continuous polynomials enriched with one
constant per cell (Section 2). In Section 3.3.1, Eq. (50) multiplies the
saturation jump by the face average of the viscosity times a finite penalty
divided by the face length. Example 3 is a homogeneous channel with zero
capillary pressure. Its pressure and saturation penalties are both 100.
Figure 8 shows a saturation field on an adaptive mesh and a line cut at
fixed transverse coordinate. The authors report a front without spurious
oscillations. They do not report two-sided raw trace differences. The companion
miscible transport paper also retains a finite jump term in Eq. (26). Its
transported variable is concentration. Both articles support penalizing a
jump, while equality of the two traces requires a separate constraint.
[Two-phase transport, Eqs. (49)–(51) and Section 4.3](https://arxiv.org/pdf/1709.01644)
and [miscible transport, Eq. (26)](https://arxiv.org/pdf/1610.07121).

For the present unit-density core experiment, choose a zero-mean cellwise
constant multiplier. Its jump supplies a shared interior flux correction.
Testing the saturation-jump equation with the enrichment itself shows that
the enrichment is constant over the connected core, and the existing gauge
sets this constant to zero. The original cell mass equations then determine
the multiplier flux. This constrained core variant is our construction.
The unconstrained parent results are retained for comparison.

A related flux construction by Odsæter,
Wheeler, Kvamsdal and Larson adds a conservative correction obtained from
a weighted face problem. They apply it to flux postprocessing. Here the
multiplier enters the saturation solve and its cell phase balances.
[Odsæter et al., Section 3](https://arxiv.org/pdf/1605.04076).

## Damage extrapolation in the published fracture algorithm

The 9 December source recheck identifies a further distinction from the
completed split controls. In the 2016 author report, Section 3.2, PDF page 17
(printed page 16), the paragraph before Formulation 5 extrapolates the crack
field from earlier time levels to avoid an indefinite Hessian. Formulation 5
uses this extrapolated field in the displacement equation, while the current
crack field remains in its own variational inequality. The following page
explicitly notes the loss of several crack-variable tangent terms because
of this time lag. Algorithm 2 and Section 4.3, PDF page 21, combine the
flow/elasticity-crack iteration with primal-dual active-set Newton and
backtracking. The completed controls do not test that full combination.

This distinction leaves a specific published numerical ingredient untested;
it does not establish that extrapolation will improve the active model.
Putting extrapolated damage into the active momentum residual changes its
time-discrete problem. Such a candidate would require its own time-refinement
and original-equation defect evidence, rather than agreement with a modified
residual alone. Using lagged damage only to approximate the tangent or
preconditioner, while evaluating and converging the original residual and
damage complementarity, is a separate solver adaptation. It could preserve
the accepted discrete equations, but its convergence and cost remain untested.
No new solver experiment or production residual change follows from this
source recheck. Existing coupled KGD continuations remain the forward work.

Source: [2016 author report, Sections 3.2 and 4.2--4.3](https://www.oden.utexas.edu/media/reports/2016/1603.pdf).


## Which split addresses the current KGD cost

The 2018 Lee--Wheeler algorithm in Sections 3.1.1--3.1.2 separates pressure
from saturation: sequential IMPES uses extrapolated saturation, while the
iterative variant repeats pressure and saturation updates. This is distinct
from the 2016 fracture algorithm's pressure versus displacement/damage split.
The current single-water KGD inputs have no gas-saturation or saturation-
enrichment unknown. The active material gives each omitted coupling the
constant value zero; water saturation is its complement. There is no
saturation nonlinear block to remove in these KGD inputs. Implementing the
2018 pressure/saturation split alone therefore does not remove their present
mechanics/damage coupling. This is a statement about the block structure,
not a measured runtime prediction. Pressure/saturation splitting remains a
possible later two-fluid experiment with its own capillary, density-weighted
mass, accepted-state entropy and timestep checks.

The later tangent-only fracture diagnostic has also completed. It preserves
the original residual and removes displacement/damage tangent entries, but
its loaded mechanics solve fails after one accepted Newton update and no
physical advance. The source and outcome records are
`KGD-assembled-damage-tangent-omission-analytic-r2.json` and
`KGD-loaded-tangent-omission-advance-r1.json` in the reference-model evidence
directory. This supersedes the earlier statement that this particular
approximate-tangent adaptation remains untested. The complete published
fixed-stress, extrapolated-damage and active-set combination remains untested.
Its time-extrapolated momentum residual is not obtained by deleting a
Jacobian block. Any finite-deformation adaptation must state that temporal
approximation and check its error before adoption.

Source: [2018 preprint, Sections 3.1.1--3.1.2](https://arxiv.org/pdf/1709.01644)
and [2016 author report, Sections 3.2 and 4.3](https://www.oden.utexas.edu/media/reports/2016/1603.pdf).
