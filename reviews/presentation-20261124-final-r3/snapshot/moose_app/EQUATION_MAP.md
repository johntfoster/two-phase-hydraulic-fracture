# Equation-to-object map

The implemented branch is one-dimensional plane strain: F=diag(1+u_X,1,1),
J=F_11, with all velocities and gradients in the first direction. Every field
uses continuous first-order Lagrange elements on the skeleton reference interval.
The full dynamic fluid and total-momentum accelerations are retained. A and B
share v_S; g and w have separate velocities. This is a dimensional specialization
of the manuscript, not a three-dimensional implementation.

The 18 unknowns, in kernel row order, are u, v_S, v_g, v_w, m_A, m_B, m_g,
m_w, phi_A, phi_B, phi_g, phi_w, p_E, p_g, p_w, tau, d and r. The two fluid
pressures are auxiliary algebraic unknowns, so their gradients require no
second displacement or damage derivatives. One signed reaction extent rate r
uses mass-stoichiometric coefficients whose sum is zero.

| Object / row | Manuscript authority | Residual or constitutive role | Verification |
|---|---|---|---|
| `FourPhaseEnergy1D` material | `eq:ct-constituent-energy`, constitutive witness C=0 and reduced energy derivatives | Current intrinsic density m_i/(J phi_i), stored E0, P=E0,F, mu_i=E0,m_i, E0,phi/J+p_E, E0,d, E0,q. The active manuscript uses model=1 and separate constant Gc_A/Gc_B; the model=2 branch is historical. | Independent material quadrature probes; nonunit-J Python derivative checks; compiled full Jacobian. |
| `FourPhaseRow1D`, row 0 | Definition v_S=u_t | u_t-v_S | Dynamic manufactured solution. |
| Row 1 | `eq:ct-momentum`, conservative total-momentum sum | test[sum m_i a_i + J sum c_i v_i - sum m_i g]+test_X P. Conversion momentum is retained; sum c_i=0 removes the grad tau term, not sum c_i v_i. | All-row manufactured residual and Jacobian; finite-strain homogeneous reference. |
| Rows 2,3 | `eq:ct-momentum` fluid rows | m_f[v_f,t+(v_f-v_S)v_f,X/J-g]+phi_f p_f,X+J R_f(v_f-v_S)-J c_f(tau_X/J-v_f). | Nonzero-relative-velocity manufactured fields and Jacobian. |
| Rows 4–7 | `eq:ct-reference-mass` | test(m_i,t-J c_i)-test_X W_i; W_s=0 and W_f=m_f(v_f-v_S)/J. | Independent reacting reference, total mass, manufactured nonuniform transport. |
| Rows 8–11 | `eq:ct-fraction-equilibrium` | J(p_E-p_s^base+h_s) for solids; J(p_E-p_f+gamma_f) for fluids. | Material derivative comparison and coupled EOS solution. |
| Row 12 | `eq:ct-fraction-equilibrium` | sum phi_i-1 | All coupled checks. |
| Rows 13,14 | C=0 barotropic EOS | p_f-Kg_f(m_f/(J phi_f r0_f)-1) | Density/EOS derivative checks and coupled reference. |
| Row 15 | `eq:ct-tau` | tau_t-v_S²/2 | Manufactured dynamic test and full Jacobian. |
| Row 16 | `eq:ct-damage` | test(E0,d+beta d_t)+test_X E0,q, with beta>0 referential viscosity. Homogeneous physical decks apply d_old<=d<=1 through PETSc VI bounds. | Nonuniform current-gradient MMS, homogeneous evolution, unloading/no-healing tests. |
| Row 17 | `eq:ct-reaction` | r+k sum nu_i(mu_i+Delta_i), with Delta_s=0 and Delta_f=(v_f-v_S)(tau_X/J-v_S)-(v_f-v_S)²/2. | Nonzero reaction/relative-velocity manufactured test; homogeneous independent kinetic reference. |

The labels above identify equations in the manuscript rooted at `main.tex`.
The governing balances are in `sections/coupled_theory.tex`, and the reference
residuals are in `sections/reference_equations.tex`. The detailed energy formulas and numerical
parameters also appear in `validation/fracture_constitutive.py` and
`validation/moose/generate_mms.py`. The code uses the same C=0 illustrative
energy with identity stress-free and plastic maps; it does not implement the
nonzero density–strain coupling C, arbitrary constitutive energy plugins,
phase disappearance, independent constituent damage fields, or anisotropic
three-dimensional fracture.

The material computes thermodynamic quantities; the kernel consumes these
quantities to assemble the documented residual rows. All properties and coupled
rates remain AD-valued. Unqualified math functions preserve DualNumber ADL.
No legacy constant solid intrinsic-density material, legacy tau equation,
reference-metric fracture Laplacian or scalar-only Biot shortcut is used.

## Parent-notation revision (26 October 2026)

The manuscript now uses the parent notation; implementation identifiers remain
unchanged so the previously verified executable, inputs and numerical records
are preserved. In the code-level formulas above, `m_i` means the manuscript's
`J rho_xi`, `r_i` means intrinsic density `bar rho_xi`, `p_i` and `p_E` mean
`bar p_xi` and `bar p_E`, and `c_i` means mass-production rate `dot c_xi`.
`E0` is the explicit density `J (sum rho_xi psi_xi + phi gamma)`, and `mu_i`
is the neutral potential `hat mu_xi`. `zeta` is the evaluated ratio
`rho_B/(rho_A+rho_B)`, not a new manuscript field. `Delta_i` is the explicit
parent offset `D_xi tau/Dt - |v_xi|^2/2`. `R_f` is the parent drag tensor
`k_fS^{-1}`; reaction mobility `k` equals `K_(1)/theta` and code rate `r`
equals `r_(1)`. Code derivatives with respect to `zeta` vanish in active model=1.
Their nonzero model=2 implementation belongs only to the historical branch. Code `Ks` is the reference volumetric tangent
`bar rho_s0 (partial^2 psi_s / partial(log J)^2)|_0`, taken at fixed
isochoric deformation. This retains its mass-specific normalization rather than
identifying it with the parent transformed phase-stress modulus `K_s^star`.
Code `Kg` maps
to the reference-state value of the parent grain/fluid bulk modulus. Code
`mu` is the reference shear tangent of the parent specific energy. No numerical
model, parameter value or operator is changed by this notation revision. Historical audit notes retain their
original notation and hashes; current manuscript notation is authoritative.

## Boundary and discretization scope

The physical reference is an impermeable homogeneous box with fixed finite
stretch and zero phase velocities. The MMS prescribes exact Dirichlet values
and row loads on a forced continuum problem. It verifies operators, not a
reservoir-work ensemble. A free-traction/mass-inflow boundary treatment, shocks,
phase appearance and mesh-independent crack propagation are not verified.
There is no EG/DG stabilization in this first implementation. Global conservation
of the homogeneous closed case and smooth manufactured convergence do not imply
local conservation or stability for discontinuous transport.

The manufactured damage remains strictly interior and increasing, so its equality
row is appropriate; it is not a general physical input recipe. Physical loading
inputs must use the demonstrated lower-old-damage and upper-one bounds. Constant
positive drag is the selected dissipative closure. Full fluid inertia is solved,
so no algebraic conversion-shifted mobility inverse is taken in this app.
