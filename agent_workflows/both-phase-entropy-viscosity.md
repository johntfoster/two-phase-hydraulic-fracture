# Both-phase entropy viscosity

The 7 December 2026 user amendment is completion item 11 in GOAL.md. The
section on conservative enriched Galerkin transport in
`sections/eg_discretization.tex` defines the numerical flux and each mass row.
The shared generator is `validation/reference_model/phase_entropy.py`.

Use one reconstructed gas saturation and its water complement. Form each
accepted-state coefficient with its own reference inventory, actual phase
source, physical flux, facet detector, wave speed and linear cap. The shared
coefficient is the maximum of the two cell means. Both use the same entropy
spread. In the gas row the diffusion operator uses gas density. In the total
row the same operator on gas saturation uses the signed difference of gas
and water densities. Linearity gives the sum of the two phase operators,
including arithmetic facet averages, jump penalties and adjoints. The
water row recovered by subtraction has diffusion on water saturation.

In a new two-fluid Exodus file, `entropy_viscosity_g` and
`entropy_viscosity_w` hold the phase estimates. The next solve uses their
saved maximum `entropy_viscosity`. Keep all three fields in checkpoints.
The unsuffixed residual, cap and speed diagnostics refer to gas. The
corresponding water diagnostics end in `_w`. A replay that copies a saved
input or restarts from a legacy coefficient requires a fresh two-phase
initialization and history. Check the generated input, both phase-specific
source names, and the signed density in both continuous and enrichment
pressure tests.

The phase-label exchange and smooth-pulse experiments are recorded in
`validation/evidence/reference-model/core-flood-phase-allocation-r1.json`.
They used pressure and entropy penalties of four. The pulse had second-order
saturation convergence on the 16, 32 and 64 cell grids. The 32-cell flood
had a larger whole-profile error with the shared coefficient than with
gas-only diffusion. Retain the comparison when reporting the amendment.

The companion session owns the core-flood figure and generators. Native goal
thread `01a2335f-bc15-7743-918e-46f6358f4841` owns the other figure families,
unequal-density mass and work checks, capillary runs and endpoint verification.
Use fresh names and preserve historical receipts. Reconcile the figure list
against the files included by the current manuscript before final review.

For the unit-density Buckley–Leverett verification with exact saturation
continuity, run the following commands from the repository root with the
MOOSE Python environment. Use a fresh name for each run.

```sh
python validation/reference_model/verify_continuous_core_flood.py --app moose_app/four_phase_fracture-opt --name continuous-core-flood-r1
python validation/reference_model/plot_explicit_grain_core_flood.py --name continuous-core-flood-r1 --smooth-evidence validation/evidence/reference-model/continuous-core-flood-r1.json
```

The first command audits the raw one-sided saturation traces and each cell's
two corrected mass fluxes at every saved time. It also runs the smooth pulse
at the same three resolutions. The fracture and capillary-matrix generators
continue to use the parent unconstrained formulation.
