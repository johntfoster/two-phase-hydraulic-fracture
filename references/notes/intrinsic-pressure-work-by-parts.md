# Reversible pressure work without a volume fraction-gradient evaluation

This identity concerns the continuous intrinsic-velocity test in the active
Newtonian shear formulation. It retains the pressure terms in
`eq:ct-tractions` and their reference measures. It changes no constitutive
law, phase mass flux, entropy viscosity or physical shear potential.
The relative-volume-flux viscous test in `eq:ct-flow-relative-weak` retains
its fraction-gradient term.

Let the reference face normal point from the minus element to the plus
element. Write the jump as the minus value minus the plus value and use
braces for the arithmetic mean. The current fluid fraction is
\(\phi_f\), the intrinsic pressure is \(\bar p_f\), and
\(\delta\mathbf v_f\) is a continuous quadratic velocity test.
The cofactor is \(\operatorname{cof}\mathbf F=J\mathbf F^{-T}\).
Its normal trace is common to both sides of a conforming deformation map;
the normal derivative of that map may jump.

The existing volume pressure contribution is

\[
R_{f,\mathrm{vol}}^{p}=-\sum_K\int_K\bar p_f\operatorname{cof}\mathbf F:\nabla_X(\phi_f\delta\mathbf v_f)\,dV. \tag{1}
\]

Expanding the product gives the pressure part of the momentum-gradient
property and the reversible local fraction-gradient force in
`ADFractureFluidBalance`. The corresponding interface contribution in
`ADFracturePressureFractionFace` is

\[
R_{f,\mathrm{face}}^{p}=\sum_e\int_e\{\bar p_f\}[\phi_f]\operatorname{cof}\mathbf F\mathbf N\cdot\delta\mathbf v_f\,dA. \tag{2}
\]

The Piola identity and integration by parts give the alternative volume
contribution

\[
\widetilde R_{f,\mathrm{vol}}^{p}=\sum_K\int_K\phi_f\operatorname{cof}\mathbf F\nabla_X\bar p_f\cdot\delta\mathbf v_f\,dV. \tag{3}
\]

The element-boundary terms contain the jump of the product. The identity
\([\phi_f\bar p_f]=\{\bar p_f\}[\phi_f]+\{\phi_f\}[\bar p_f]\)
combines them with (2). The remaining interior-face and exterior terms are

\[
\widetilde R_{f,\mathrm{face}}^{p}=-\sum_e\int_e\{\phi_f\}[\bar p_f]\operatorname{cof}\mathbf F\mathbf N\cdot\delta\mathbf v_f\,dA, \tag{4}
\]

\[
\widetilde R_{f,\mathrm{ext}}^{p}=-\int_{\partial\mathcal B_0}\phi_f\bar p_f\operatorname{cof}\mathbf F\mathbf N\cdot\delta\mathbf v_f\,dA. \tag{5}
\]

Thus (1) plus (2) equals (3) plus (4) plus (5). Existing applied-traction
functionals remain in the residual. The explicit exterior term (5)
preserves the original partial traction
\((\boldsymbol\sigma_f^{\mathrm{visc}}-\phi_f\bar p_f\mathbf I)\mathbf n\).
It vanishes for tests fixed to zero on a no-slip exterior. A constraint on
the face-mean normal velocity alone does not generally remove it.

The prescribed-field check is
`validation/reference_model/verify_intrinsic_pressure_work_identity.py`.
Its receipt is
`validation/evidence/reference-model/intrinsic-phase-pressure-weak-work-identity-r1.json`.
It uses two quadrilateral cells, a finite tensor-Q2 map with a discontinuous
normal derivative, positive variable gas/water fractions and one enriched
saturation. Water pressure is CG1 plus a cell constant; gas pressure adds
the active linear capillary pressure. The velocity test has nonzero exterior
trace. The normal cofactor agrees across the interior face even though the
deformation gradient jumps. With two Gauss points per direction the maximum
work discrepancy is 3.51e-7; with six or twelve it is below 7e-18.
Omitting the original fraction-gradient term, either required face term or
the exterior term gives a nonzero defect. The check identifies the pressure
work only; it supplies no compiled Jacobian or coupled-flow acceptance.

Exact integration gives equivalent residuals and state derivatives.
Finite quadrature need not give bitwise equality for a nonpolynomial
fraction. A compiled comparison must retain the existing field, mass and
work gates and measure quadrature convergence where needed.

| Proposed implementation | Equation and dependency | Verification required before use |
| --- | --- | --- |
| Optional intrinsic-velocity pressure evaluation in `ADFractureFluidBalance` | Replace only the pressure part of its gradient and local properties by (3). Keep the intrinsic shear, drag, inertia and imposed mean-gradient contributions. | Volume residual and AD action checks, pure phases and coupled field/work parity. |
| Reference phase-pressure gradient property | Use the active capillary pressure relation; for its constant curvature, the gas gradient is the water gradient plus the curvature times the saturation gradient. | Both pressure and saturation derivative columns, including enrichments. |
| Interior pressure-jump momentum row | Equation (4), with a continuous test and common normal cofactor. Use the exact P0 pressure/capillary jump for the active quadratic capillary energy. | Face residual/Jacobian checks with variable fractions and jumps. |
| Exterior pressure-work row | Equation (5), retaining existing applied traction. | Nonzero boundary-test work and closed-wall controls. |

The existing fraction-gradient calculation switch may be disabled only
when all consumers of those properties have been removed from that case.
Its runtime consumer guard remains necessary. The active intrinsic
relative-flux form continues to require fraction gradients in its viscous
test and cannot use this intrinsic-velocity substitution directly.
Implementation and acceptance of these proposed rows remain outstanding.
