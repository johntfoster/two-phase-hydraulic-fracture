# Mineral-root sensitivity in the growing-water work comparison

The complete scalar/batch comparison retains the same four physical failures,
but exceeds its separate 1e-10 reader-comparison gate. The largest difference
occurs at saved interval 192 of the immutable older growth history. It is
dominated by the centered pressure fraction-facet contribution.

`physical-water-growth-state192-root-sensitivity-r1.json` first reproduces the
original batch record exactly. It then keeps the batched geometry, interpolation,
quadrature and work assembly and substitutes the scalar auditor's Brent
mineral-root solve for vectorized bisection. Both solve the same increasing
pressure-connected logarithmic branch. The maximum mineral-volume difference
over the evaluation points is 1.7763568394002505e-15.

The fraction-facet power discrepancy falls from 5.0162349927583734e-18 to
3.917527381051139e-21. The total weak-work difference normalized by the scalar
work scale falls from 2.214881154022611e-10 to 8.698970593649107e-13. This
isolates mineral-root tolerance as the dominant contribution to the reader
disagreement at this interval. It does not identify a constitutive or kernel
defect. Both original work records remain well within the physical 2e-6 gate
at this interval; the earlier upper-damage events remain failed.

`audit_scalar_root_batched_mechanical.py` applies the same root substitution
to a complete history. It uses the original batch assembly without changing
the source reader, its physical gates, the source fields or the application.
Its separate 200-interval execution and comparison are recorded in the current
checkpoint. Full-history numerical qualification remains pending until the
comparison completes. Preserve the original failed reader comparison and both
original raw histories.
