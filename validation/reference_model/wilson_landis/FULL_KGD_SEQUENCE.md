# Full KGD comparisons and domain coverage

The local final-journal PDF was checked as rendered pages20 and21 (journal
pages283 and284). Figure6 covers full-crack injected volume per unit height
Qt/ell0^2 up to3.5 for toughness and6 for viscosity. Figure7 labels approximate
half-lengths25,50,75 and plots x/ell0 through100. Its ordinate is crack-surface
uy/ell0. Figure6 opening is the full jump Delta u/ell0; the factor of two must
be kept explicit when comparing symmetric upper-side traces. The near-crack
spacing in the Figure6 caption is ell0/5, and Figure7 uses Darcy exponent8.
The radical in the caption's toughness ratio is retained.

The radius30/core9 trajectory is a control. It cannot reproduce the complete
Figure7 profiles or the long Figure6 curves. Do not relabel its endpoint as
completion of the full KGD gate. The current finite material, quadratic
solid displacement, centered conservative EG mass transport and published
matched-flow correction remain the computational construction.

## Staged meshes

`stage_full_kgd_domains.py` creates geometry-checked candidate meshes and
preparation decks, plus loading templates explicitly marked nonexecutable
until verified preparation fields and inventories have been installed.
Receipt `full-kgd-domain-staging-r2.json` records:

| Core spacing | Radius | Bulk cells | Approximate nonlinear unknowns |
| --- | --- | --- | --- |
|0.5|160|7872|152552|
|0.2|160|26880|517796|
|0.2|320|26880|517796|

The Cartesian core extends to x=120 and y=4. All candidates have24 radial
layers and four nonzero even exterior modes. These dimensions are numerical
choices; the source does not report them. Positive reference Jacobians are
sampled with nine-point rules. Boundary coverage and shared midside ownership
pass, relative area error is at most5.35e-7, and relative outer-radius error
is at most2.47e-5. These are geometry checks, not coupled convergence.
The inviscid toughness estimate at volume3.5 is a=101.31, leaving18.69 in the
core. This estimate is not an upper bound for another constitutive or viscous
trajectory. Actual damage-tip and boundary effects must be checked.
The core height4 is only twice ell_s. Radial grading can underresolve the
remaining transverse damage tail. Reducing the Cartesian spacing alone does
not remove this error: extend the transverse core or refine the first outer
layers and quantify that sensitivity before adopting a source-profile error.

The preserved r1 staging receipt proposed a viscosity endpoint3.5. The r2
proposal corrects it to the rendered viscosity endpoint6. No solver result
was generated from either staging template. The full toughness run separately
uses its correct endpoint3.5.

## Execution and acceptance sequence

The four-rank entry `circular_kgd_mpi_bound.py` uses the unchanged circular
recipe and includes the generated mesh path in execution bindings. The first
MPI entry remains unchanged while its separate short trajectory is live.
Every run uses a fresh same-library preparation, unless the original exact
mesh/material/library reuse checks prove equivalence. Keep mapped libraries
and live producer source files unchanged.

The first full-range run is
`circular-kgd-full-toughness-h0p5-R160-eta0p01-mpi4-r1`, with comparison endpoint
3.5, maximum comparison step0.01, opening scale0.01 and the published apparent
viscosity correction. It is a coarse trajectory requiring independent initial
equilibrium, raw admissibility, initial transfer, cell/continuous mass and
combined interior/exterior work audits. Solver completion alone is insufficient.
Subsequent comparisons need source-spacing refinement, temporal accuracy and
radius/mode sensitivity. Preserve source normalization ambiguities and all
remaining calibration differences in quantitative reports.

Extract whole profiles at accepted bracketing stages near each own-tip length
25,50,75. Record the tip convention and injected-volume mismatch, and preserve
unavailable stages. Report the transverse location used to obtain each uy
trace. The symmetry-line uy is constrained to zero and is not the source
crack-surface observable. Existing y=2 inlet probes are explicitly offset
probes, not independently established crack-surface traces. Compare documented
off-center and extrapolated traces before adopting a surface-profile error.
Do not fit an opening to flow conductance or change the finite material to
make a profile agree.

The physical-viscosity opening study of GOAL item9 is a separate branch.
Its approximately eight-versus-finer actual deformed elements, independent
opening measurement and gas-water continuation remain outstanding. The
published correction stays in these matched Wilson-Landis comparisons.


## Qualified profile extraction

`extract_circular_kgd_profiles.py` requires completed-case mass, work and raw
admissibility receipts bound to the same saved fields. It records Q2 displacement
traces at explicit reference heights and checks the Cartesian lookup against
actual Q2 node values, including midsides. The completed short candidate control
has zero lookup/node discrepancy. All default25/50/75 targets are correctly
unavailable. A second check with an attained half-length selects the accepted
state in its recorded bracket, while target25 remains unavailable.

Tip histories use first seed-connected symmetry-line crossings at damage
0.25/0.5/0.75, using Q1 corner degrees of freedom. Target selection uses0.5
and the nearest accepted state in its bracket, with the mismatch and injected
volume retained. No state interpolation or extrapolation is used. Off-center
uy and increments are normalized by the opening scale. These traces do not
identify physical crack surfaces and are not source-profile agreement scores.

In the short control at comparison time2e-5, inlet uy at reference height0.5
is9.24495e-6, while height2 gives1.84710e-6. This demonstrates early-stage
sampling-location sensitivity, not a propagation discrepancy or proof that
either offset is the correct crack surface. The source-spacing and whole-profile
comparisons must resolve that observable before reporting quantitative agreement.

## Interruption and recovery

The tool interruption removed all formerly live application/wrapper handles.
Per-case interruption observations bind the stopped inputs, logs, saved outputs
and any native checkpoints, with unknown exit codes. They are not solver-failure
or successful-execution receipts. Full-range toughness r2 reuses its independently
qualified preparation and the exact same mesh bytes; its only deck difference
is the fresh mesh pathname. Physical four-point r2 is byte-identical to r1;
physical three-point debug r2 adds residual logging only.

The short candidate circular trajectory has a four-rank zero-step native
checkpoint probe. Every saved field matches parent frame21 exactly. The new
continuation starts at comparison time0.002133113329; source CSV output had
advanced to0.002516489328, so the later uncheckpointed segment is recomputed.
The original unknown exit status and artifacts remain unchanged. Exact zero-step
field continuity does not establish uninterrupted adaptive-history equivalence
or qualify the original prefix's full mass/work history. The new segment needs
its own terminal execution and mass/work/admissibility audits.


## Workspace failure and transverse-tail diagnostic

The restarted full-range coarse toughness r2 produced PETSc
FACTOR_OUTMEMORY in its first factorization, before accepting a loading step.
The subsequent NaN domain trials are not converged constitutive states. It was
explicitly stopped after this demonstrated linear-algebra failure; its terminal
exit1 receipt, operator stop and failed log remain intact. The workspace-r3
retry changes only MUMPS ICNTL(14) to400 percent. Reverse substitution recovers
the entire original deck exactly. No equation, preparation, geometry, material,
pressure scale or stopping tolerance changes. Successful factorization and
full coupled acceptance are still pending.

A prescribed-profile diagnostic quantifies the normal-tail issue before choosing
a fine mesh. On the actual x=0 vertex axes, interpolate d=exp(-y/ell_s) with
Q1 functions and integrate d_h^2/ell_s+ell_s*(d_h')^2 exactly per interval.
The analytic half-line integral is1-exp(-2R/ell_s). At R160, core height4,
relative interpolant energy excess is0.4380 percent for h0.5 and0.2232 percent
for h0.2. Proposed axes retaining h0.2 through height4, then grading by1.15
to height12 before the existing24 radial layers, reduce that diagnostic to
0.04373 percent. Proposed height8 gives0.04653 percent. These axes have not
yet been made into qualified 2D meshes. The calculation prescribes the damage
profile; it is not a minimized damage solution, an error bound for the coupled
problem, or physical-aperture resolution. Future nonuniform-axis profile lookup
must validate the actual mesh rather than assume uniform core cells.


## Qualified graded transverse core geometry

`graded_circular_core.py` constructs a conforming Q2 quarter disk with explicit
Cartesian axes. It retains uniform near-crack spacing through y=4, grades by
1.15 to y=12, then uses the existing24-layer polar ring. The uniform h.5,
core9-by4/R30 fixture is byte-identical to the original generator. The corrected
h.5 and h.2 candidates at R160 and R320 pass nine-point sampled positive
reference maps, complete boundary coverage, shared midside conformity and the
unchanged area/radius gates. Counts are10248 and35616 cells, respectively.

The first geometry trial is preserved as a failure: a multiply/divide roundoff
at ring parameter zero duplicated one h.2 core-interface midpoint, with y values
5.782053764062 and5.782053764063. Returning the exact existing core point at
that interface removes the duplicate without changing the conformity tolerance.
No old or live mesh generator is modified. The failed r1 source/receipt snapshot
and generated meshes remain intact; r2 provides the corrected geometry evidence.

The actual generated fine R160 mesh reproduces the proposed normal-axis
prescribed-energy excess0.0004373. This is prescribed damage interpolation,
not minimized damage, fluid flow or physical opening convergence. The new mesh
requires explicit core-axis metadata and nonuniform lookup in the later coupled
recipe and profile extractor. It has not replaced a live case or supplied a
new coupled acceptance. Retain the h.2 source spacing and published matched
flow correction in that later study.
