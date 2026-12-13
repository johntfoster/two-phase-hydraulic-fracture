# Independent simulated AI scientific review: numerical verification and source fidelity

Snapshot: `b62d74145387e07ceff87b6a03fccf299fad06626a50745c8d93f2c65e4ecc8e`.
Scope: `snapshot/REVIEW_SCOPE.md`, covering the conservative one-solid/gas/water
specialization and the evidence claimed for it. This decision does not accept
the unfinished application interface, complete hydraulic comparisons or
GOAL item 9.

I hashed the exact manifest bytes and obtained the declared snapshot identifier.
I rehashed all 148 listed payloads before review and again after the replays.
No file is missing and no hash differs. I read the immutable sources, supplied
evidence, governing flow and EG equations, verification text and conclusions.
I did not read prior or other reviewers' reports or acceptance counts.

## Required changes

None within this scope.

## Numerical findings

**N1 — Constitutive checks reproduce the finite law and its stated limit.**
`validation/reference_model/reduction/proof.py` passes all ten exact identities:
intact volumetric energy and mineral law, stationary mineral equation, intact
and damaged Biot/storage tangents, the scaled pressure potential, split
partition, spectral limit and undegraded compression. The independent
`reduction/check.py` replay passes finite intact response, compression split,
mineral stationarity, objectivity and scalar-distension compatibility.
At scales `1e-2`, `1e-3`, `1e-4`, its maximum energy errors are
`0.0516494`, `0.00519316`, `0.000519600`; maximum stress errors are
`0.146480`, `0.0145230`, `0.00145059`. Fluid-content errors decrease from
`0.00589622` to `0.000589157` to `0.0000589110`; damage-force and microstress
errors also decrease at the reported asymptotic rate. These checks support
the constitutive reduction in `sections/coupled_theory.tex`, not complete
hydraulic equivalence under arbitrary data or flow closures.

**N2 — Variable-fraction viscous work is checked against a separate variation.**
`validation/reference_model/reduction/verify_two_fluid_power.py` differentiates
the intrinsic velocity-gradient potential directly, then compares it with the
transformed flux residual of `sections/crack_flow.tex:141`–`:163`. Both the
gradient term and the lower-order reciprocal-fraction term are present. The
independent solid-rate variation and the aggregate heating identity at
`:169`–`:180` pass exactly. The test uses nonuniform fractions for both fluids,
three-dimensional deviatoric stress under planar fields, unequal viscosities
and a spatially varying shear weight. Quadrature at 8, 16 and 32 points checks
the integral identities and convergence. Omitting the fraction-gradient term
produces detectable integral errors; the stationary-solid control also detects
it. The conservative capillary free-power cancellation passes. These are
prescribed analytic-field checks, explicitly labeled as such; they do not
verify a coupled MOOSE solution, an opening or transport refinement.

**N3 — The plotted displacement observable and quantitative claims agree with
saved fields.** `sections/two_phase_small_opening_checks.tex:21`–`:43` correctly
calls the sampled quantity transverse displacement and the second panel a
difference of normalized displacement increments. I independently read the
three supplied Exodus and CSV pairs in a private runtime copy. The CSV probe
matches the nodal `u_y` at reference position `(0,2 ell0)` within `2e-14` after
scaling. At the final step the normalized probe values are approximately
`5.25886218e-5`, `5.13712932e-5`, `5.07625899e-5` for eta `1`, `1/2`, `1/4`.
The reconstructed maximum nodal displacement differences are
`3.555628322033326e-6` and `1.7772937475557106e-6`; damage differences are
`1.0381120282176859e-5` and `4.932961437220662e-6`, exactly matching the
supplied comparison receipt and the rounded manuscript values. I inspected
rendered Figure 1 on page 16: its titles, axes and caption are consistent.
It provides no two-sided physical-opening measurement, and none is claimed.

**N4 — The EG specialization retains conservative transport and prescribed
injection.** `sections/eg_discretization.tex:13`–`:16` uses one centered shared
phase flux with a pressure-jump penalty. The same gas entropy-diffusion term
appears in both rows at `:33`–`:39`, so their difference is the water balance.
The cell detector at `:71`–`:77` retains prescribed reference mass source
`f_g`, while chemical production is absent. The facet detector retains the
physical mass-flux jump and saturation jump; normalization and the viscosity
coefficient use the same accepted state and are frozen during the next solve
at `:104`–`:114`. The point-injection source and density-dependent volume-rate
tangent remain explicit. This is a source-level consistency check, not a fresh
production EG core-flood or application-kernel verification.

**N5 — The evidence limits remain explicit.**
`sections/two_phase_small_opening_checks.tex:18`–`:31` states that pressure is
prescribed, phase transport is not solved, and the short fixed-mesh prefixes
do not establish spatial convergence or propagation pressure.
`sections/verification.tex` separately leaves full KGD and all source-figure
comparisons unfinished, distinguishes numerical stabilization work from
physical heating, and states that physical-viscosity moving-opening
verification is outstanding. `sections/discussion.tex:17`–`:26` retains these
limits. The apparent-viscosity correction remains a named Wilson–Landis
comparison option, separate from the active intrinsic Newtonian closure.
No prescribed-field or short-prefix result is presented as satisfying item 9.

## Independent replay and artifact checks

All replay commands used the private writable copy
`.agent-runtime/one-solid-r2-numerics-replay`; no repository-root command was
used for a writing check. Only the copied power receipt was removed before
running its no-overwrite script. The following commands exited zero:

- `python3 validation/reference_model/reduction/proof.py`
- `python3 validation/reference_model/reduction/check.py`
- `python3 validation/reference_model/reduction/verify_two_fluid_power.py`
- `latexmk -lualatex -outdir=build main.tex`

The private-copy build has no undefined-reference, overfull-box or LaTeX
warning diagnostics. The snapshot was unchanged after all checks. Existing
root receipts, implementation sources, live inputs, mapped libraries and
other review reports were not modified.

## Optional notes

None needed for this scoped decision. Full-project implementation, matrix-flow,
KGD, moving-opening and final scientific acceptance remain separate gates.

ACCEPT
