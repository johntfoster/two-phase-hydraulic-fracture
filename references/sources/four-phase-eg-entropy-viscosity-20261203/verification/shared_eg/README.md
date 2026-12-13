> Historical shared-flux repair snapshot. The current adaptive detector and
> production settings are documented in `verification/adaptive_eg/README.md`.
> The dated runs described below are preserved as prior evidence.

# Shared conservative EG formulation

The active inputs in `examples/continuous_tau/` use the same two fluid mass
balances in every case: backward Euler on raw reference phase inventories,
one centered Darcy mass flux plus pressure-jump penalty on each interior
facet, the same pressure-reservoir mass flux on both rows, and paired
mass-scaled entropy diffusion. Pressure and saturation use Q1+P0; tau remains
continuous Q1. The pressure flux uses IIPG. The gravity benchmark retains an
explicit zero-sum storage correction and the linear-viscosity floor; these
are stabilization settings, not a different physical or facet flux.

The primary reference comparison is recorded in
`output/shared-eg-2026-11-04/reference-audit.md`. The closest two-phase
Lee–Wheeler construction uses an averaged phase flux plus pressure penalty
and reuses it in saturation. Their miscible-displacement construction
separately upwinds concentration. No one-sided saturation flux is active in
these inputs.

`implementation/` overlays the preserved source snapshot at
`output/continuous-tau-2026-11-04/implementation-source`:

- `EGReferencePhaseInventories` implements `eq:eg_inventory_storage` and
  initializes both stateful inventories directly from the prescribed fields
  and EOS. It supports the tested 2D plane-strain kinematics and rigid RZ
  reduction. It avoids relying on non-stateful upstream constitutive values
  during material initialization.
- `MMSConservativeSource` implements the product-rule conversion in
  `eq:mms_mass_source`, including the independently forced porosity and EOS
  equations. For spatial MMS it adds the exact BE inventory difference minus
  the exact continuous inventory rate. This verifies the production storage
  kernel while isolating spatial error; it is not a temporal convergence test.
- `EGTimeLumpingCorrection` adds an explicit constant `mass_scale` to the
  existing zero-sum row correction. The gravity liquid row uses rho_l=1000
  to express its correction in the same mass units as the pressure row.

The reused snapshot classes `EGConservativeMassBalance`,
`EGSharedLiquidFluxDG`, `EGPressurePenaltyBC`,
`SaturationEntropyDiffusion`, `SaturationEntropyDiffusionDG`, and
`EGSymmetryDG` implement the mass balances, facet/boundary fluxes, and paired
stabilization shown in the manuscript. Mean multipliers are measured in the
fluid ledgers. No implementation repository outside this manuscript checkout
is assumed.

Use the verified MOOSE environment, build the snapshot plus this overlay,
and pass the resulting directory to `tools/run_paper_examples.py` with
`--implementation`. The band/core face couplings require a MOOSE build with
128 AD derivative entries on this toolchain; a 64-entry build fails before
advancing them. The isolated local 128-entry framework and application are
under `.agent-runtime/moose-shared-eg` and
`.agent-runtime/shared-eg128-2026-11-04`. The runner freezes inputs, source,
executable and application libraries before running. New output directories
are required. `audit_mms_gas.py` independently checks the manufactured
cell-gas inventory increments using raw fields and exact-source increments.
