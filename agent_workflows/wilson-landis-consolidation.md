# Current one-solid explicit-surface consolidation

Use `validation/reference_model/wilson_landis/consolidation_explicit_grain.py`
with the separately built finite-compliance app. It generates the preserved
`consolidation.py` input and reversibly changes only one-solid material vectors
and explicit beta_s=0. Damage and gas saturation are identically zero. The
solid law is the active finite material; no small-strain solid is substituted.
Pressure uses centered EG with its shared mass flux and pressure penalty;
displacement, skeleton velocity and relative water flux are quadratic. Since
the saturation gradient and jump vanish, all paired artificial saturation-
diffusion terms vanish. This benchmark does not verify the entropy detector
or saturation transport; the matrix core flood supplies that separate gate.

The calibration selects G=1, drained nu=.22, undrained nu_u=.26,
B=.45 and reference porosity=.1. The preserved recipe derives K, K_s and
positive water bulk modulus from those effective data. The water is explicitly
compressible. The source's incompressible caption and listed effective data
cannot all be imposed with positive reference porosity. Keep this assumption
visible in the manuscript and labeled comparison. The independent intact
storage identities are in `verify_storage_identity.py` and their recorded
source note. Journal Eqs4.6–4.7 and Figure4(c,d) supply the comparison.

The40-cell/12-step smoke execution passed with the observed f79 application
library and explicit zero compliance. Its independent
`verify_explicit_consolidation_fields.py` ledger uses a scalar Lambert mineral
root, actual saved Q2 displacement/flux and Q1+P0 pressure. It reconstructs
reference water inventory, cell and continuous mass rows, centered interior
pressure penalties and the reservoir boundary flux. The existing tolerances
remain1e-9 for compiled inventory,1e-8 for mass-rate rows and1e-7 for global
inventory. Volume quadrature and end samples remain sampled admissibility,
not a between-sample positivity certificate.

The smoke field receipt has maximum cell/continuous mass-rate defects
9.22e-16/8.99e-16, compiled inventory difference4.52e-13 and global defect
3.93e-14. Omitting the pressure-penalty flux yields7.10e-6, above the unchanged
mass-rate gate. Fresh100/40,200/80,400/160 cases run sequentially in
`explicit-grain-WL-consolidation-refinements-r1`. Each must pass actual
execution, its global inventory and the independent field ledger before
`plot_explicit_grain_consolidation.py` accepts it. The plot records separate
errors against the Biot series and digitized source strokes without fitting.
Joint refinement is not an isolated spatial convergence result. The diffuse-
surface curves in(c,d), full KGD profiles, propagation and physical opening
resolution remain separate completion conditions.


All three joint refinements subsequently passed actual library-bound execution
and the independent field gates. At400/160, maximum normalized settlement and
pressure errors against the series are.00296558/.00942156; source-curve
maximum differences are.00168459/.00279518. Across the three histories,
cell/continuous mass-row errors stay below1.24e-13, compiled inventory
differences below6.44e-13 and global defects below4.28e-8. The labeled
comparison is `explicit-grain-WL-figure04-explicit-labeled-r2.pdf` under
`build/reference-model/wilson-landis/`. The manuscript now includes the
method, storage assumptions, independent series, refinement table and plot.
The diffuse-surface curves in Figure4(c,d), isolated space/time convergence and fracture propagation remain
separate requirements. The density-ratio minimum in the field receipt includes
its reference value1 as a conservative baseline; pore/J minima are sampled
values for these compressive histories.
