# Conditional reconstruction of Wilson--Landis Figure 2

The journal PDF gives the Darcy indicator as `g_D(mu)=mu^n` in Eq. (2.62),
on PDF page 12, and states that Section 4.4 compares exponents 4, 6 and 8.
The Figure 2 caption, on PDF page 16, does not list its exponent or the
numerical material group that determines the critical stretch. The
existing manuscript figure uses the recorded reconstruction with exponent
4 and critical stretch 1.002. Its substantial nearly closed discrepancy
therefore depends on selected benchmark data as well as the flow operator.

A separate calculation tests positive exponents 1, 2 and 3 and fits the critical
stretch to the nearly closed digitized profile alone. The open profile
is held out. The exponent 2 candidate gives critical stretch
1.131976005728536. It retains mesh width 0.25, permeability 0.001, apertures
0.01 and 2, and the recorded damage profile, all in the existing normalized
strip units. The durable fitting script reproduces the initially frozen
cutoff exactly. The relative flux scale is the imposed pressure-gradient
scale, `-p_,y ell0^2 / mu_visc`; the standalone plot denotes this scale by
`q_*`. It is distinct from the integrated-flow scale proportional to
`ell0^3` in the aperture sweep.

Two fresh MOOSE solves use that exponent and cutoff in the existing named
Wilson--Landis benchmark flow option. They retain the sole finite solid
material with explicit zero damaged-grain compliance. Only the along-strip
relative-volume-flux momentum row is solved; deformation, damage, pressure
and saturation are prescribed. Gas is absent, and saturation has zero
gradient and jump. This test has no two-fluid mass transport or propagating
fracture.

The maximum relative difference from the independent quadratic strip
operator is 2.05e-13 in the point profile and 5.33e-15 in integrated flow,
against the unchanged 1e-8 gates. The maximum discrepancy normalized by
the published peak is 4.779% for the nearly closed fitted profile and 9.808%
for the open holdout. Their pointwise root-mean-square discrepancies,
normalized by the corresponding published peak, are 1.988% and 0.919%.
These are digitized-curve comparisons, not continuum error estimates.

This reconstruction does not identify the authors' actual inputs or verify
exact Figure 2 recovery. It shows that the earlier discrepancy is sensitive
to incompletely reported drag and cutoff parameters. No active physical
flow input, KGD input, canonical figure or original evidence is changed.

The source PDF is
`references/pdfs/wilson-landis-2016-phase-field-modeling-hydraulic-fracture-journal.pdf`.
The compiled checks and source bindings are recorded in
`provenance/WL-figure2-conditional-exponent2-reconstruction-20261207-r1.json`.
The separate labeled comparison is
`build/reference-model/explicit-grain-WL-figure2-exponent2-conditional-figure-r1.pdf`.
