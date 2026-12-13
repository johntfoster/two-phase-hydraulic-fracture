# KGD injection-pressure observable

The final Wilson--Landis journal article identifies central injection in
Section4.4, journal page284, and labels Figure6 as injection pressure versus
injected volume. The inspected section does not prescribe a separate spatial
averaging footprint or supply the postprocessor implementation. The local
source geometry agrees with this description; exact equivalence of an
undocumented source postprocessor is not established.

The current quarter-domain inputs evaluate two `PointValue` postprocessors
at the reference origin. The plotted fluid pressure is their sum,

\[
p_h(0)=p_{\mathrm{CG}}(0)+p_{\mathrm{DG},K_0},
\]

where the origin belongs to one domain cell, denoted by K0. Symmetry holds
both displacement components at zero there, so the reference and current
injection locations coincide. The scalar constraint fixes only the mean DG
enrichment. It fixes the CG/P0 decomposition without imposing zero mean on
the physical sum.

`verify_kgd_inlet_pressure_observable.py` reconstructs the two components
directly from the saved origin node and unique source cell. Across162 saved
states in five completed, physically audited histories, both components and
their sum agree exactly with the reported values. These histories comprise
89 states of the toughness profile run through1.31002, 34 of the viscosity
run through0.51002, 13 of the broad fine run through0.05002, 17 of the smaller
opening run through0.15002 and9 of the compact fine run through0.04627.
The stored toughness and viscosity pressure-report arrays also equal the
reconstructed normalized pressure exactly.

The viscosity endpoint remains p/sigma0=0.3321571862. This audit detects no
missing enrichment term or incorrect source cell in that value. It changes
no plot, model or physical acceptance gate and establishes no cause for the
remaining published-curve discrepancy. Mesh, time, constitutive-limit and
exterior-domain qualification remain separate requirements.

The evidence is
`validation/evidence/reference-model/KGD-inlet-pressure-saved-field-observable-r1.json`.
It binds the final journal PDF, inspected extracted source text, actual run
inputs, saved fields, physical-audit summaries and plotted pressure reports.
