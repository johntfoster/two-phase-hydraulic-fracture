# Figure 6 startup pressure footprint

The final journal PDF, page 20 (journal page 283), was inspected at rendered
resolution on 8 December 2026. Figure 6(a) plots the toughness-dominated
pressure history over injected volumes from zero to 3.5. Its blue startup
stroke is steep and broad on the scale of the first completed numerical
window, which ends at normalized volume 0.05002.

The preserved CSV stores a vertical midpoint and half-range of the filled
vector footprint. Near startup these are not resolved pressure point samples.
For example, at volume 0.01 the midpoint is 0.110297 and the half-range is
0.110314. At volume 0.03 they are 0.122633 and 0.122682. The footprint spans
almost the full plotted pressure range there. A difference from its midpoint
must not be interpreted as a measured pressure error of the finite model.
The interval is also a plotted footprint, not a statistical confidence band.

Preserve the CSV and all historical comparisons. The raw midpoint and
footprint-excess metrics in `compare_completed_kgd_observables.py` remain
available as extraction diagnostics. The initial-window midpoint score is
unqualified as a physical pressure-error score. This qualification does not
establish agreement: the independently evaluated inviscid KGD reference,
computed inlet pressure and later published curves remain separate tests.

`render_kgd_progress_r2.py` labels the source footprint explicitly and omits
its midpoint curve. The endpoint displacement traces compare the finite
calculation with the elastic reference at the same injected volume and the
same reference heights. They are not identified physical crack surfaces.
Missing half-length-25, 50 and 75 profiles remain explicit.

The source caption specifies crack-region spacing equal to one fifth of its
length unit. The current onset calculation uses one half of that unit.
Spatial convergence and computational recovery of the complete published
profiles remain outstanding. The source caption's square root and viscosity
normalizations retain the qualifications in the main Wilson–Landis note.

Evidence: `validation/evidence/reference-model/WL-figure6-startup-footprint-r1.json`.
The labeled standalone diagnostic is
`build/reference-model/wilson-landis/KGD-onset-progress-panels-r2.pdf`.
It does not replace any of the twelve canonical manuscript figure placements.
