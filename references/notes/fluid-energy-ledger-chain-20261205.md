# Local energy chain for the transient audit

The active manuscript defines the mass potentials in
`eq:ct-pressures-potentials`, the stored energy in `eq:ct-energy-partition`,
and the pressure-connected mineral root in `eq:ct-mineral-pressure-residual`.
The solid reference mass stays fixed. The implemented capillary example uses
`gamma = gamma_0 + c S_g^2/2` and the linear intrinsic fluid EOS from the
manuscript. This note describes an audit of those equations; it adds no
constitutive law.

Let `Psi_0` denote stored energy per reference mixture volume and let
`M_f = J rho_f` denote fluid mass per reference volume. After local volume
equilibrium, its differential has a mechanical part at fixed fluid masses
and a mass part. The latter is

$$
\sum_{f\in\{g,w\}}\hat\mu_f\,dM_f.
$$

For the implemented compressible EOS with reference intrinsic density
`bar rho_f0` and modulus `K_f`, the manuscript's mass potential becomes

$$
\hat\mu_f=\frac{K_f}{\bar\rho_{f0}}
\ln\left(1+\frac{\bar p_f}{K_f}\right).
$$

Its incompressible limit is `bar p_f / bar rho_f0`. Setting the fluid
compression energy to zero does not set this constrained mass potential
to zero. Gas and water use their own intrinsic pressures; capillary
equilibrium sets `bar p_g = bar p_w + c S_g`. The mechanical pressure
potential uses `bar p_E = bar p_w - gamma_0 + c S_g^2/2`.

`verify_fluid_energy_chain.py` differentiates the independent scalar
Helmholtz energy and both masses by five-point differences at two step
sizes. It compares their difference with the analytic mechanical
pressure-potential direction, holding `bar p_E` fixed in that partial
derivative. Seven cases cover compressible water, capillary two-fluid flow,
suction, full damage, incompressible water, two incompressible fluids and
pure gas. The maximum relative defect is 7.60e-10 against the predeclared
1e-7 local derivative tolerance. This is an independent scalar identity
check, not a completed transient FE energy balance.

## Remaining discrete ledger

A backward Euler mass increment differs from the endpoint material
directional derivative of mass. The stored-energy increment has its own
endpoint chain remainder. Retain both when assembling an energy balance;
do not infer energy decay from the local chain identity.

The nonlinear mass potentials generally lie outside the EG test space.
For example, applying a logarithm separately in each pressure-enriched
element does not produce a globally continuous nodal part plus a constant
cell part. A discrete audit must state the chosen EG test, retain its
projection discrepancy, and account for the centered facet mass flux,
pressure penalty and paired entropy diffusion. Retain chemical source
work and the corresponding boundary fluxes. The existing mechanical
weak-work check supplies an independently verified part of this balance;
the energy/source ledger in a propagating crack remains outstanding. The
short sealed-box balance is audited below.

## Implemented sealed-box balance audit

`verify_intrinsic_fluid_energy_ledger.py` now implements the balance on
completed one-solid intrinsic sealed-box runs with homogeneous fixed
displacement and no-slip phase velocities. It requires a separately passed
mechanical-work receipt with the same Exodus hash. It independently
reconstructs both masses, stored energy, fluxes, pressure mobilities and
the frozen entropy coefficients. The reconstructed energy is compared
with the compiled energy postprocessor.

At each endpoint, the EG test has a continuous nodal part obtained from the
EOS potential of the continuous pressure/saturation fields. A cell constant
corrects its mean to the quadrature mean of the exact potential. The test
is shared across all phase-mass rows with the production row pairing. The
water row is total mass minus gas mass, so the paired gas entropy flux
cancels from the water equation.

Define `A` as the audited mechanical pressure-potential rate, `P_rev` as
its reversible volume and fraction-facet pressure work, and `D_phys` as
Darcy, intrinsic shear and damage dissipation. Let `M_BE` and `E_BE` denote
backward Euler mass and stored-energy rates at the recorded quadrature.
The temporal and test-projection remainders are

$$
R_t=E_{BE}-A-\sum_f\int\hat\mu_f M_{f,BE}\,dV,
$$

$$
R_p=\sum_f\int(\hat\mu_f-\hat\mu_{f,h})M_{f,BE}\,dV.
$$

`R_t` retains the combined energy and mass endpoint chain remainder; the
implementation does not assume either remainder vanishes. Let `T` be the
volume integral of each reference mass flux dotted with the reference
gradient of its EG test. Let `F_h` contain the centered physical facet
flux and pressure penalty paired with the cell-test jump. Let `D_EV`
contain entropy volume, facet-flux and continuous-test adjoint work, and
let `G_h` contain the measured gauge-multiplier work. The prescribed inlet
mass source gives `S_h` with the EG test and `S` with the exact local mass
potential, using the same cell/point source weights. These are inlet work,
not reaction terms. The residuals are

$$
r_m=\sum_f\int\hat\mu_{f,h}M_{f,BE}\,dV-T+F_h+D_{EV}+G_h-S_h,
$$

$$
r_{mech}=A+D_{phys}+P_{rev}.
$$

The reported balance is consequently

$$
E_{BE}+D_{phys}-S+F_h+D_{EV}+G_h
=R_t+R_p+T-P_{rev}-(S-S_h)+r_{mech}+r_m.
$$

Exterior mass work is zero for these sealed, fixed-wall fixtures. The
reconstruction of this identity checks accounting. Independent agreement
with the compiled energy and small `r_m` and `r_mech` supply the numerical
checks. This identity is not an energy-decay theorem, and a successful
short-box audit does not establish an energy balance in a propagating
fracture. Refinement must quantify the reported remainders.
