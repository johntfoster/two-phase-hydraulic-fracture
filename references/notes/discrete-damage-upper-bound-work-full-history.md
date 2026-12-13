# Upper-bound work across the growing-water history

This supplements `discrete-damage-upper-bound-work.md` with the complete
201-state snapshot. The independent nodal calculation covers all200 time
intervals. Nodal damage remains in[0,1] and its smallest saved increment is0.
No upper reaction has the wrong sign. Exactly four intervals have nonzero
upper endpoint reaction work. Each event introduces two distinct fully
damaged nodes, represented eight times among the adjacent element corners.

Adding the independently assembled upper endpoint work to the raw aggregate
work gives a largest normalized remainder of1.5771e-8, compared with the
unchanged2e-6 work tolerance. Omitting the reaction work or reversing its
sign fails that tolerance at all four events. The largest reported projected
damage residual is2.8186e-12; this is a measured unscaled nodal residual, not
a newly established nonlinear-convergence threshold.

The endpoint contribution integrates to9.5932e-4 J/m of out-of-plane length.
The physical Darcy, intrinsic-shear and damage-viscous dissipation integrates
to5.5822e-3 J/m over the same history. Their ratio is0.17185. Relative to the
damage-viscous contribution alone, the ratio is0.36293. The dimensional
energy scale is pressure times length squared, with1.2e9 Pa and1e-3 m.

The endpoint term therefore has a measurable magnitude. Keeping it in the
finite-step ledger explains the raw failure, but does not demonstrate that
its effect is small or converged. Time-step refinement through the four
events is required. The complete constrained-work acceptance must also
include sign/complementarity controls, the essential-boundary lift and the
fluid-energy reconstruction. Physical opening resolution remains unverified.

The quantitative receipt is
`validation/evidence/reference-model/physical-water-growth-full-history-damage-bound-work-summary-r1.json`.
It binds the complete independent nodal diagnostic and preserves the original
four failed raw work records. No accepted fields, constitutive choices or
work tolerances were changed.
