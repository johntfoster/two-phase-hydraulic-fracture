# Closed-core capillary redistribution

This verification specializes the active mass balances
`eq:ct-current-mass`, capillary pressure relation `eq:ct-capillary-chain`
and phase momentum `eq:ct-flow-brinkman`. It adds no application object or
constitutive branch. Use the same finite material as the intact core flood,
with explicit physical grain compliance beta_s=1/K_s, K_s=1e14,
reference solid fraction0.75, fixed quadratic displacement and zero damage.
Both fluid densities and viscosities are one. Capillary curvature c=0.2
gives p_g-p_w=c S_g. Each phase has constant unit permeability and relative
permeability. There is no external mass supply or phase conversion.

On the unit interval, prescribe zero phase flux at both ends. In the rigid,
incompressible-grain limit the total volume flux is zero. Darcy flow then
gives q_g=-(c/2) dS_g/dx and q_w=-q_g. The separate gas mass balance reduces
to dS_g/dt=D d2S_g/dx2 with D=c/(2 phi)=0.4 and phi=0.25. The independent
reference is S_g=0.5+0.1 cos(pi x) exp(-D pi2 t). The mean-free water pressure
is -(c/2)(S_g-0.5); gas pressure follows from capillarity. Compare pressure
after removing its spatial mean, since the limiting diffusion problem fixes
only its gradient. The finite material still determines its own pressure
and inventories. Its O(1/K_s) porosity change is retained in the numerical
mass ledgers and is not replaced by frozen porosity in the implementation.

The reference solution remains strictly between zero and one. Track the raw
CG1 plus P0 saturation traces. Pressure and saturation retain the parent
centered conservative EG method and accepted-state entropy-viscosity objects.
With constant mobilities, the Darcy transport-speed cap is zero, so prepared
entropy viscosity should be zero; this is a limit of the production method.
The gas pressure enrichment is pressure_cell+c*saturation_cell, while the
water pressure enrichment is pressure_cell. Both pressure penalties are
retained. Keep the separate phase storage rows, including the implicit mineral
root, and the decomposition gauges.

Check joint mesh/time refinement, reconstructed physical phase fluxes and
mean-free pressures, both global and cellwise mass balances, saturation and
pore admissibility, and capillary-energy decay. Reconstruct all shared facet
fluxes, including pressure penalties and accepted-state entropy diffusion.
Do not count agreement with the diffusion reference as verification of
compressible capillary transport, deformation, damage evolution or fracture
propagation. Add results to the active manuscript after these gates close.
