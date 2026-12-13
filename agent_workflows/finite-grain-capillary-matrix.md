# Closed-core capillary redistribution with finite grain compliance

This verification uses the active finite material at fixed deformation and
zero damage. All data are nondimensional. Retain the nearly incompressible
core's gas and water densities, viscosities, constant mobilities, initial
fields and closed boundaries. Change only K_s from 1e14 to 25 and its
physical compliance beta_s from 1e-14 to 0.04. Both fluids remain intrinsically
incompressible; this is finite mineral storage, not a compressible-fluid EOS
or physical-viscosity fracture test.

At F=I and zero damage, let z=log(bar J), phi=1-phi_s0*exp(z), and
C=(phi_s0-K/K_s)/K_s=0.0276. The active mineral equation gives
p_E=-phi_s0*z/(C*exp(z)). With gamma=c*S_g^2/2 and c=0.2,
p_w=p_E-c*S_g^2/2 and p_g=p_w+c*S_g. The mineral energy is
phi_s0^2*z^2/(2*C). Its sum with phi*gamma has chemical derivatives p_g and
p_w with respect to the two phase volumes. The reference advances total
pore volume and gas volume conservatively, using each phase's pressure
gradient and unit Darcy mobility. Both phase fluxes vanish at both ends.

`finite_grain_capillary_reference.py` uses independent cell-centered
finite-volume diffusion and sparse BDF time integration. The 128/256/512-cell
reference passes phase conservation and its semidiscrete work identity.
Adjacent finest-grid differences at t=0.2 are 3.51e-7 in saturation L1 and
3.91e-8 in pressure L2. A tighter-time replay changes saturation by at most
3.03e-10 and pressure by at most 5.02e-11. Complex-step energy derivatives
also recover both phase chemical potentials. These are numerical reference
checks, not an exact continuum solution or a fracture result.

Run the EG cases with fresh names and the verified finite-compliance app:

```sh
.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 \
  validation/reference_model/finite_grain_capillary_matrix.py \
  --name FRESH_NAME --cells 16 --app PATH_TO_VERIFIED_APP
```

Use 16, 32 and 64 cells with dt=0.2/N to t=0.2. The production method remains
centered CG1+P0 EG pressure and saturation, quadratic fixed displacement and
phase fluxes, and the parent frozen entropy-viscosity objects. Constant
mobilities make the transport-speed cap and frozen viscosity zero here.
The pressure penalties include the gas capillary enrichment.

`audit_finite_grain_capillary_matrix.py` compares saturation, absolute water
pressure, both phase fluxes and mean pressure with the independent reference.
It retains the existing mass and work tolerances, including the finite-grain
and capillary backward-Euler remainders. Separately run
`audit_capillary_matrix_material.py` for the scalar root, inventories, stored
energy, entropy detector and exact cell-load extrema for pore admissibility.
The latter auditor already supports finite K_s; its original source is
unchanged.

All three executed cases and both audits pass. The mean-pressure error drops
from 6.47e-6 to 1.16e-6. Unlike the incompressible-grain reference, the finite
storage fixes the pressure mean through the two closed inventories. This
joint mesh/time sequence does not isolate spatial order. The labeled figure
is `build/reference-model/finite-grain-capillary-matrix-comparison-r1.pdf`.
Paper inclusion and scientific review remain separate tasks. Items 9 and 10
still require their propagating physical-flow evidence.
