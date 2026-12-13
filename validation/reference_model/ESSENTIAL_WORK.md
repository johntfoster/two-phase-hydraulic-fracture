# Essential-test work in the closed fracture fixture

The original mechanical audit requires exactly zero displacement increments
at every exterior displacement degree of freedom. Its failed results remain
unchanged. A tiny solved boundary-row error can violate that requirement even
when the integrated work residual is small. The additional audit evaluates
the actual work removed when constructing a homogeneous finite-element test.
It does not change the stored fields, constitutive law or solver tolerances.

The controlling equations are `eq:ct-total-momentum`,
`eq:active-constituent-piola`, `eq:ct-flow-reference-weak` and the centered
fraction-interface work implemented by `ADFracturePressureFractionFace`.
All integrals below use the same reference maps and quadrature as the run.

Let b be the continuous quadratic nodal extension of the solid backward-Euler
velocity at exterior nodes, with zero coefficients at every interior node.
The current specialization requires exactly zero exterior intrinsic phase
velocities and exactly zero prescribed seed-damage increments. Then the
admissible tests are

\[
z_s=v_s-b,\qquad z_f=v_f-v_s+b.
\]

These are homogeneous on every essential boundary. Linearity in the test
gives the following decomposition of the raw aggregate work residual:

\[
R_{\mathrm{free}}=R_{\mathrm{raw}}-C,
\qquad C=R_{\mathrm{mixture}}(b)+\sum_f R_f(-b).
\]

Write P_s for the solid pressure-potential Piola stress and
D_f=g_D mu_f/[kappa_f k_{rf}]. The volume contribution to C is

\[
C_V=\int_{B_0}P_s:\nabla_X b\,dV+
\sum_f\int_{B_0}J\bar p_f\operatorname{div}_x(\phi_f b)\,dV-
\sum_f\int_{B_0}JD_f\phi_f^2(v_f-v_s)\cdot b\,dV.
\]

The viscous terms cancel between mixture(b) and phase(-b). The pressure
divergence includes both phi_f div b and grad phi_f dot b. With each
interior reference normal pointing from left to right, the facet contribution
is

\[
C_\Gamma=\sum_{\Gamma,f}\int_\Gamma
\{\bar p_f\}[\phi_f]\{JF^{-T}\}n\cdot b\,dA.
\]

This sign follows by substituting -b into the negative centered fraction
force in the phase row. The scalar envelope derivative computes the material
term at fixed effective pressure, without differentiating relaxed mineral
volume independently. The saved-state fraction gradient is evaluated using
the independently verified implicit root derivative.

The additional audit requires every original work record and geometric/root
consistency check to pass. It applies the unchanged relative work gate2e-6
separately to |R_free| and to the sum of absolute material, pressure-volume,
pressure-facet and drag contributions in C, using the original work scale.
Thus boundary work cannot conceal an otherwise unacceptable power defect.
The raw exact-zero verdict and boundary increments are reported alongside
the new verdict. The damage bound remains enforced as before.

The fluid-energy ledger explicitly subtracts C from its balance and from
the mechanical residual in its decomposition. Temporal and chemical
projection remainders are retained. The zero-C path is checked against the
previously accepted coarse ledger; it must reproduce its numerical records.

`verify_essential_boundary_work_controls.py` checks the pressure divergence
identity against an independent boundary integral on two cells with variable
and discontinuous fractions. Missing-gradient, missing-facet and wrong-sign
controls fail. Separate controls check drag work, the intact drained finite
Piola stress, continuity and homogeneity of the nodal test, and exact zero
work when the boundary lift vanishes. These controls do not verify physical
opening resolution or crack propagation.
