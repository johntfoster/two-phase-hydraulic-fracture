# Pressure coupling for circular opening continuation

The completed circular pressure prefix verifies a prescribed pressure function.
To trace a pressure peak through an opening-controlled branch, pressure becomes
an algebraic unknown. Keep the finite solid and exterior functional unchanged.
The exterior's pressure dependence must enter the continuation Jacobian.

For zero prescribed remote total stress, the existing plane-strain reference
solution is

\[
\mathbf u_\infty(\mathbf X,p)=\frac{Bp}{2(\lambda+G)}\mathbf X,
\qquad \lambda=K-\frac{2G}{3}.
\]

The modal residual of `eq:active-exterior-loaded-functional` is

\[
\mathbf R_a=\mathbf D\left(\int\mathbf H^T(\mathbf u-\mathbf u_\infty)\,d\ell_c-\mathbf L\mathbf a\right).
\]

Here D is the existing modal stiffness, L contains the existing mode norms,
and H contains the radial and tangential Fourier basis. The actual reference
face measure is corrected by
`dell_c = R (X dot N)/|X|^2 dS`. The pressure column is therefore

\[
\frac{\partial\mathbf R_a}{\partial p}
=-\mathbf D\int\mathbf H^T\frac{B\mathbf X}{2(\lambda+G)}\,d\ell_c.
\]

The field traction row has no explicit pressure column at fixed modal
amplitudes and zero remote total stress. Its displacement and modal coupling
remain those already implemented. The material stress and damage tangents
retain their own pressure columns.

Implement an optional coupled scalar pressure in `ADQuarterCircleExterior`.
Its AD value should multiply the unit-pressure far displacement in the modal
rows. The existing time-function option must retain its current behavior.
Propagate the scalar derivative through the custom modal residual and Jacobian
assembly; converting the coupled value to a plain real would omit this column.
Build a separate cohort and preserve every existing mapped library.

For preparation, declare the eventual pressure FE field and pressure-load
scalar from the start, with all spatial variables before the scalar variables.
The existing uniform-scalar-field kernel enforces spatially constant pressure.
During unloaded preparation, constrain that pressure to zero. During loading,
use the existing nodal-opening constraint instead, with its initial target
equal to the prepared opening. This keeps the native variable order intact
and preserves the initial equilibrium. The opening equation controls the
pressure parameter; it does not replace the constitutive pressure law or a
hydraulic transport equation.

Before a peak run, verify the analytical pressure column with finite
differences, including B=0 and nonzero B. Compare the scalar-controlled known
pressure path against the completed prescribed-function prefix with the same
mesh, state and material. Require exact native transfer, raw bounds, sampled
pores, mechanical/modal equilibrium, damage KKT and the existing pressure and
far-motion work gates. Test serial and MPI execution. Then run an opening
range spanning the peak, and refine load step, mesh, modes and domain.

This is an outstanding implementation step. The current prescribed-pressure
prefix does not establish an opening-controlled pressure maximum or complete
the Figure 5 comparison.
