# Confined fully damaged water cell: verified local coupled check

This local GOAL item10 test passes in
`finite-grain-compliance-confined-cell-r3.json`, with the bound reanalysis in
`finite-grain-compliance-confined-cell-audit-r1.json`. Prepared crack comparisons
and item9 remain outstanding.
Trace `eq:ct-full-damage-compressible-root`, `eq:ct-reference-mass`,
`eq:ct-flow-viscous-stress`, `eq:ct-flow-reference-weak` and
`eq:active-eg-reservoir-flux`. Use the separate finite-compliance app; do not
modify the old mapped cohorts or reuse their implicit-zero inputs silently.

## Analytic specialization

Use a unit reference cube, fixed skeleton F=I, fixed damage1, Gcs0,
incompressible water of reference density1, gas fixed absent, capillary energy0.
Set G3, K8, Ks8/.3, phi_s0.8 in consistent material pressure units. Test explicit
beta_s0 and1/Ks in the same material, on1 and2 HEX20 cells per axis. Use quadratic
serendipity
intrinsic water velocity and CG1/P0 EG pressure, with the centered conservative
physical flux, shared pressure penalty and representation gauge. Saturation is
fixed0, so its entropy diffusion is the zero single-water specialization.

Choose reservoir pressure p_R(t)=.01t, dt.1, end.2. Initialize each material
independently at the exact zero-load equilibrium p0, vf0, r1, phi.2. The reference
mineral root is log(r)+beta_s*p_R*r=0. The predicted pore volume is phi=1-.8r.
For backward Euler the analytic intrinsic velocity is v_f=a(x,y,z), with

    a_n=-(phi_n-phi_(n-1))/(3*phi_n*dt).

Its spatial strain rate is aI, so its three-dimensional deviatoric Newtonian
stress and physical shear heating vanish. Darcy drag is zero at full damage.
The analytic field is independent of viscosity. Start with viscosity1 in the
material verification units; this is not the item9 physical-viscosity gate.
Use matched viscosity and all solver controls for the two compliance choices.

## Boundary and pressure representation

On x0 constrain vx0; on y0 constrain vy0; on z0 constrain vz0. These symmetry
conditions remove rigid translations and rotations while admitting a(x,y,z).
The three opposite faces are reservoirs. Apply the partial pressure traction
-phi_current*p_R*n using the current AD material fraction, never a lagged Aux
projection. For this identity-map cube, existing ADMatNeumannBC on each
component's positive face, with value=-1 and an ADParsedMaterial property
phi_current*load, supplies the positive weak residual. The prescribed load may
be an auxiliary constant field updated by FunctionAux. This face-specific
specialization is not a general deforming-surface traction implementation.

Add ADEGPhaseReservoirMassFlux to BOTH CG and P0 mass rows on all three
reservoir faces, using the same p_R and Brinkman mobility. Add the existing
intrinsic pressure-fraction facet term for each velocity component and centered
internal EG mass flux. The low symmetry faces have zero physical mass flux.
Enforce zero mean pressure_cell with the existing scalar representation gauge;
reservoir traction fixes the physical absolute pressure.

## Independent outputs and acceptance

Integrate fracture_volume_gradient_w's positive-face components with existing
ADSideIntegralMaterialProperty. Their sum is physical incoming volume rate,
since this property is the negative reference volume flux and outward normals
on these faces are positive coordinate vectors. Separately use
ReferenceEGReservoirOutflow for numerical boundary mass flux including its
pressure penalty. Never identify those two fluxes without checking the penalty.

Compare accumulated physical supplied volume with the independent change in
1-.8r. Check the numerical mass balance, all pressure traces and Q2 nodal
velocities against the uniform-pressure/affine-velocity solution. Record
positive porosity, actual library maps and iteration/time-cut histories.
Use existing mass1e-10 and pressure1e-8 gates; relative physical-volume/profile
checks2e-6 and zero-case absolute1e-12. Refine time/space if a numerical reference
or discretization error prevents these gates; preserve any failed results.

For the work check, endpoint reservoir power is p_R*(phi_n-phi_old)/dt and
viscous heating is zero. Compare this with physical boundary pressure work.
Report the signed backward-Euler stored-energy remainder separately: endpoint
power minus (U_n-U_old)/dt, where the grain energy is evaluated independently
from the unrelaxed scalar energy at its root. Do not call that remainder
physical dissipation or demand that the stored-energy secant equal endpoint
power. Coupled crack and gas-water pressure-solver comparisons remain later gates.

## Executed evidence and limitations

Run `validation/reference_model/verify_confined_grain_cell.py` with explicit
`--name` and the isolated finite-compliance `--app`. The four cases pass the
unchanged gates above. Maximum pressure error is3.38e-15, physical boundary
volume-rate error4.60e-15 and numerical phase-mass defect1.17e-15. At pressure
.002, physical compliance gives pore volume .20005999325089974; the zero
choice retains .2. Accepted times are0,.1,.2 with no time-step cuts. Direct
LU/MUMPS needs two nonlinear/linear iterations per physical step versus one
for the zero control. This local comparison does not show solver improvement.
Line-search rejections were not separately instrumented.

The first run preserved a saved-field name-decoder failure after a successful
solve. The HEX27 refined case then exceeded the pinned128-entry AD derivative
container on internal faces. HEX20 keeps quadratic geometry, displacement and
velocity, represents the same exact affine solution and fits that container.
Both failures and executed source revisions are retained. The bound reanalysis
also corrects a diagnostic text filter that had matched 'cut' inside 'execute';
it does not repeat or change any solve. No framework library was rebuilt.
