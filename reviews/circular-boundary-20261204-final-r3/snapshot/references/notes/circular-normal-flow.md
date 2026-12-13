# Candidate normal-flow constraint on the circular boundary

The circular mechanical boundary leaves a separate transport task. On a
material boundary, each fluid must have zero relative normal flux while
tangential motion remains free. Setting both Cartesian flux components
to zero would impose an additional tangential condition.

One candidate uses a scalar boundary multiplier for each mobile phase. With
the spatial relative volume flux \(\mathbf q_f=\phi_f(\mathbf v_f-\mathbf v_S)\)
and reference normal \(\mathbf N\), its instantaneous boundary functional is

\[
\mathscr C_f=\int_{\Gamma_0}\lambda_f JF^{-1}\mathbf q_f\cdot\mathbf N\,dA.
\]

At fixed constitutive state, the fluid-flux and multiplier rows are

\[
R_q=\int_{\Gamma_0}\lambda_f(JF^{-T}\mathbf N)\cdot\delta\mathbf q_f\,dA,\qquad R_\lambda=\int_{\Gamma_0}\delta\lambda_f JF^{-1}\mathbf q_f\cdot\mathbf N\,dA.
\]

The multiplier has pressure units. Its test space must include the phase
pressure trace to annihilate boundary pressure work. For the current EG
CG1-plus-P0 pressure and linear capillary-pressure difference, a discontinuous
linear trace space includes both water and gas pressure traces. Testing the
constraint with the multiplier itself removes reaction work, and testing
with the phase pressure removes pressure work. Geometry dependence remains
in the coupled Newton derivatives, even though the rate variation holds
the constitutive state fixed. The numerical exterior phase-mass flux must
separately be zero on both EG rows; interior centered fluxes retain their
equal/opposite cancellation. These are weak moment conditions, not a claim
that a finite-mesh flux is pointwise tangent everywhere.

Boundary elements and multiplier variables could occupy lower-dimensional
blocks of the same mesh. They must not be counted as additional bulk phase
cells. A different multiplier is needed for each fluid. This construction
adds no gas–water drag or physical storage and leaves A/B motion and damage
unchanged. It is a numerical boundary candidate, not an active theory branch.

The preliminary `verify_normal_trace_space.py` imposes a conditioning gate
on the row-normalized trace matrix. It passes at core subdivisions4 and8
but fails at16: minimum singular value0.03139 is below the selected0.05
threshold. That failure is retained in
`normal-trace-first-gate-failure-r1.json`. No MOOSE object was implemented.

The separate conditioning diagnostic keeps the failed gate unchanged.
Across subdivisions4,8,16,32, identity and finite affine deformation, the
matrix has full numerical row rank and its projected flux retains tangential
motion. Pressure/reaction work identities hold under the weak moments.
The minimum row-normalized singular value decreases approximately with mesh
size, from0.11682 to0.01588 in the identity case. These coefficient-space
singular values alone establish neither a uniform inf-sup bound in the
appropriate trace norms nor a defect in the continuum constraint. A justified
norm/stability assessment and independent review are needed before choosing
this multiplier pair. See `normal-trace-conditioning-diagnostic-r1.json`.

A replacement candidate uses a constant normal-reaction multiplier per face
and supplies the phase-pressure boundary term explicitly:

\[
R_q^{\Gamma}=\int_{\Gamma_0}(\bar p_f+\lambda_{f0})(JF^{-T}\mathbf N)\cdot\delta\mathbf q_f\,dA,\qquad R_\lambda=\int_{\Gamma_0}\delta\lambda_{f0}JF^{-1}\mathbf q_f\cdot\mathbf N\,dA.
\]

The pressure term cancels the boundary pressure work in the zero-exterior-flux
mass formulation. The multiplier constraint separately removes reaction work.
Thus the pressure trace need not belong to the constant multiplier space.
The multiplier approximates the remaining normal viscous reaction; tangential
traction remains natural. For intrinsic velocity variables, the corresponding
test coefficient carries the phase fraction. This is a proposed discrete
boundary treatment, not an additional physical resistance.

`verify_normal_flux_pressure_lift.py` tests this replacement on the same four
meshes and two finite-deformation states with the original0.05 conditioning
threshold. The minimum tested row-normalized singular value is0.94291.
Tangential motion remains free, pressure/mass boundary work cancels, and
reaction work vanishes. Omitting the pressure lift is a rejected negative
control. These boundary algebra tests do not establish a coupled inf-sup
theorem or phase-mass verification. See
`normal-flux-pressure-lift-reference-r1.json`.

The next boundary implementation must be traced in the active manuscript
and pass manufactured tangential-flow, deformed pullback, phase/cell mass,
pressure/reaction work, Jacobian and serial/MPI checks. The candidate above
does not yet authorize hydraulic adoption of the circular mesh.


The replacement is now traced in manuscript C.7,
`sec:active-normal-flow-boundary`, Eqs.(135)–(139), with the field,
constraint, pressure-work and reaction-work identities labeled separately.
`ADPhaseNoNormalFlow` compiles against the pinned framework. It consumes the
existing negative reference volume-flux property, assembles one field row per
Cartesian component, and assembles the complete multiplier row from component0
once. No source-figure input selects it.

The first compiled diagnostic stopped at material coverage on the new boundary
block. Supplying an inert diagnostic marker on that block passes setup, but
initial residual assembly crashes in libMesh's `FEMap::compute_single_point_map`
through `Assembly::reinitLowerDElem`. The standard all-side lower-mesh path
also exits with SIGSEGV. The captured stack precedes evaluation of the new
boundary residual. This locates the failure but does not establish its root
cause. Preserve `normal-flow-boundary-initial-failures-r1.json` and the archived
candidate. The compiled boundary gate remains failed; phase/cell conservation,
coupled-state Jacobian, MPI, combined exterior work and hydraulic adoption
remain pending. Do not change the scientific closure or relax a test to bypass
this mapping failure.


The mapping failure is now resolved. The finite material requests bulk damage
and displacement Hessians. The pinned lower-dimensional assembly later calls
`get_d2phi()` after the first lower-element reinitialization, contrary to the
libMesh prerequest assertion. A standalone quadratic-edge probe reproduces a
crash on the second mapping after that late request. Requesting the same data
before the first mapping passes both straight and curved cases. The material's
`initialSetup` now registers the lower FE data for the same damage and
displacement types when a lower-dimensional mesh exists. Volume constitutive
calculations and the pinned framework remain unchanged. The original failed
candidate is preserved in `normal-flow-boundary-cohort-r1`; corrected source
and libraries are frozen separately. General material history and active
storage/damage Jacobian regressions pass.

Three independently assembled fixed-state saddle systems pass for identity
and finite affine deformation, relative-volume-flux and intrinsic-velocity
variables. Maximum solution defect is 2.15e-15. A separate coupled-state
fixture uses Q2 displacement and CG1/P0 pressure and saturation. Its artificial
state anchors test derivatives; they are not phase-mass equations. Independent
CG1 pressure projection on the curved Q2 geometry is essential. The coupled
state and two-rank Jacobian defects are at most 1.21e-8; serial/MPI boundary
solutions differ by 1.07e-14.

For restricted CG1 fields on this mixed-dimensional output mesh, exported
values at boundary midside nodes can be averaged with an inactive lower block.
The resulting plotted midside values are not pressure, damage or saturation
degrees of freedom. The independent check therefore reconstructs CG1 fields
from their bulk corner values and verifies the projected FE state. Q2 fields
and bulk P0 fields retain their actual degrees of freedom. This distinction
explains the rejected intermediate state-anchor audit; it changes no input or
material law. Preserve all intermediate receipts and auditor source versions.

The closed pure-water test specializes the sole finite material to fixed
absent solids and gas, identity deformation and incompressible water. The
actual intrinsic flow and centered EG pressure equations are solved, with
zero exterior numerical mass flux and two verified zero-source pressure
gauges. Independent curved-cell and facet integration checks every cell and
CG mass row, intrinsic heating, body-force work, numerical pressure work and
boundary pressure/reaction work. The 20-, 80- and 320-cell states pass. Maximum
cell mass residual is 8.70e-13; all relative power defects are below 4.45e-15.
The 80-cell physical-flow two-rank replay passes the same ledgers and differs
from serial by at most 2.94e-14 over velocity, true pressure degrees of freedom,
cell pressure and boundary reactions.

The constraint is weak on each face. The normal-to-total boundary velocity
L2 ratio decreases from 9.884% to 1.484% to 0.1808% over the three meshes, while
mean normal-flux moments remain below 8.72e-15. Thus passing the face means
must not be described as pointwise impermeability on a coarse mesh. The
body-force power changes from 246.179 to 243.112 to 243.018; further accuracy
requirements must be tied to the hydraulic observable. The independent
refinement plot is `circular-water-boundary-trace-refinement-r1.pdf` under
`build/reference-model/wilson-landis/`.

Physical two-fluid transport, moving-solid phase/chemical work, combined
mechanical exterior work, relevant domain/mode convergence and scientific
acceptance remain required before source-figure adoption. The fixed-state
coupled Jacobian alone does not replace these physical checks. This test does
not establish a uniform coupled inf-sup theorem or a Wilson–Landis comparison.


The fixed-reference gas–water extension is verified in
`circular-gas-water-boundary-comparison-r2.json`. Both fluids remain present;
initial saturation is a nonuniform CG1 interpolation near 0.25. Gas and water
bulk moduli are 1 and 10, capillary curvature 0.1, and intrinsic viscosities 0.2
and 1 in the recorded code units. The finite material is specialized to absent
solids and identity deformation. Both phase momenta, separate reconstructed
mass storage, paired total/gas EG rows and frozen gas entropy diffusion are
active. A separate constant-fraction incompressible limit is included.

All phase cell/CG rows pass on 20 and 80 cells, with three coarse time steps
and a six-step refinement. The maximum cell residual over these checks is
1.45e-13 and both global inventories stay constant to2.85e-14. The independent
momentum-work defects are below8.8e-16. The complete-inventory cell/facet
entropy detector agrees within 2.9e-13 for nonuniform fractions. The transient
Jacobian defect is below 5.55e-9, including a solve with nonzero accepted-state
viscosity. Two-rank field differences are below 2.15e-13 after scaling.
The uniform incompressible water and gas velocities are 0.01 and 0.05 times
the separately verified unit-forcing pure-water velocity, respectively;
pressures and reactions recover the corresponding scaling. The maximum
field defect is 1.31e-15.

The first uniform-sensor reference used the stable PDE storage increment
inside the detector check. The pinned detector instead differences complete
reconstructed inventories. At exactly uniform saturation, those equivalent
real-arithmetic expressions differ at roundoff; the entropy normalization
floor amplifies the discrepancy. Correcting the independent detector
reference passes the original 2e-7 threshold on the unchanged saved states,
with error 1.24e-8. Every earlier failed receipt and source version is retained.
No physical coefficient, solver state, production object or gate was changed.

Four negative controls reject using the new viscosity in place of its frozen
accepted value, omitting the continuous-row adjoint, omitting pressure-fraction
face work, and omitting the exterior pressure lift. Their respective defects
are 0.0610 and 2.45e-4 in mass-rate residuals, and 5.88e-7 and 5.14e-4 in relative
work. The correct mass/work thresholds remain 3e-11 and 2e-8.

Finite-step chemical energy is reported separately from exact weak momentum
work. Endpoint chemical power minus stored-energy rate is the backward Euler
energy defect. Gas artificial-diffusion chemical work is signed numerical
work, not intrinsic viscous heating. At final time 0.03, halving the step
changes body-force power by 0.339%; refining 20 to 80 cells changes it by 0.172%.
These short checks do not establish final hydraulic-figure accuracy.
The boundary constraint still controls face means. Final normal-to-total
relative-volume-flux L2 ratios fall from about 3.56%/3.49% for gas/water to
0.961%/0.950% on the finer mesh; pointwise no-flow is not asserted.

The remaining boundary gates are moving-solid phase/chemical work, combined
interior/exterior mechanical work, source-specific convergence and independent
scientific acceptance. No current fracture-figure input selects this boundary.
