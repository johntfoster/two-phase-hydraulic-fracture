# Point injection and flux norms

The reference balance in `eq:ct-reference-mass` and point loading in
`eq:active-eg-point-source` control this diagnostic. For the incompressible
single-water reduction, dividing the reference mass flux by the constant
intrinsic density gives the reference volume flux `J F^{-1} q_w`.
The benchmark injects at the corner of a reference quarter plane. The
straight symmetry sides are impermeable away from that point.

Let `Q>0` be the quarter-domain volume rate and `A(r)` the reference quarter
disk centered at the inlet. Integrating the mass balance gives

\[
\int_{\partial A(r)\text{, arc}} J\mathbf F^{-1}\mathbf q_w\cdot\mathbf n\,ds
=Q-\int_{A(r)}\partial_t(J\phi_w)\,dA.
\]

Assume the storage rate is locally integrable. For a finite backward-Euler
step this follows if both endpoint reference volume inventories are locally
integrable. The storage integral then tends to zero as `r` tends to zero.
Consequently there is a radius `r0` below which the arc flux is at least
`Q/2`. This is a conditional continuum statement; it does not assume that
the physical flux on an arbitrary finite-element interior contour already
equals the imposed point rate.

An arc of wedge angle `omega` has length `omega r`. Cauchy–Schwarz gives

\[
\int_{\partial A(r)\text{, arc}} |J\mathbf F^{-1}\mathbf q_w|^2\,ds
\geq \frac{Q^2}{4\omega r}.
\]

Integrating over radii yields

\[
\int_{A(r_0)\setminus A(\epsilon)} |J\mathbf F^{-1}\mathbf q_w|^2\,dA
\geq \frac{Q^2}{4\omega}\log\frac{r_0}{\epsilon}.
\]

Thus this reference flux has no finite full-domain continuum L2 norm. The
same conclusion transfers to the current relative volume flux if `F/J`
and its inverse are locally bounded. A singular deformation requires a
separate analysis. The result follows from mass balance, independently of
the Darcy or Brinkman constitutive law. The point source is a boundary
measure at the corner; the argument uses its weak load and the impermeable
straight sides, rather than treating it as an interior source in the open
quarter domain.

At finite EG resolution, cell conservation also includes numerical facet
transfer. The physical flux integrated on an interior arc need not carry
the entire point rate minus storage by itself. The continuum argument does
not prove that those numerical transfers have converged or disappeared.
They must remain in the discrete mass ledger.

`verify_point_inlet_flux_norm.py` checks the radial witness
`W_r=Q/(omega r)-c r/2`, whose regular storage rate is `c`. Log-radius
Gaussian quadrature agrees with an independent antiderivative. Its squared
norm increases by a nonzero constant for successive small-radius halvings.
This verifies the diagnostic formula, not a MOOSE flow solution.

The finite-element full-core flux differences remain recorded. A full-domain
continuum L2 error against this point-source flux would require a different
functional setting. Existing finite-mesh temporal checks remain meaningful
for that fixed discrete problem and are not waived. A norm on a fixed region
separated from the inlet, section-integrated fluxes, pressure, displacement,
crack profiles and the independent mass/work checks remain useful quantities.
No cutoff may be selected after observing which region passes.

The already recorded partition at X=1 supplies an additional diagnostic
without changing the mesh, source or norm data. On [1,40] by [0,4], the
matched-history flux L2 differences are 14.52% at normalized volume 0.02002
and 32.30% at 0.03002. These substantial exterior differences remain
unresolved. The theorem therefore does not establish that inlet singularity
explains the measured discrepancy, excuse the pressure/displacement errors,
or establish KGD convergence. No acceptance gate changes in this note.
