# Moving-solid curved EG balances

The active finite A/B law, both intrinsically compressible fluids and the
conservative circular mechanical exterior are solved together on one mesh.
This note extends the fixed-reference gas/water boundary verification in
`circular-normal-flow.md`. It uses the saved coupled states from
`circular_moving_two_fluid.py`; it introduces no constitutive or compiled
residual change. Damage remains fixed at 0.35. Pressure and saturation are
CG1/P0 enriched Galerkin, and displacement and intrinsic velocities are Q2.

The independent auditor reconstructs the current fractions from separate
scalar mineral roots and the finite fluid EOS. For each fluid it forms
`W_f = J F^{-1} phi_f rho_f (v_f-v_S)`, in reference mass units. The
skeleton velocity is the accepted displacement difference divided by the
time step. The deformation-dependent intrinsic Brinkman pressure mobility
is reconstructed from its full tensor symbol. The centered face flux and
pressure penalty are evaluated from both traces, with opposite element
signs. The shared gas entropy flux appears in both total and gas rows;
subtracting them leaves the separate water equation.

The checks include every continuous and cell mass row, global phase masses,
physical shared-face cancellation and the face-mean normal relative volume
flux. They retain the original 3e-11 absolute mass-row gate. Element masses
are compared with compiled volume averages and global postprocessors.
The raw CG/P0 saturation and phase densities remain admissible.

The complete cell/facet entropy detector is reconstructed at each saved
state. The directional transport speed uses the current deformation,
relative fluid velocity and intrinsic Brinkman response. The residual is
normalized by `J rho_g max(pore_fraction,1e-3)` and the same-state entropy
spread. The detector differences reconstructed inventories. The PDE storage
check uses a separate stable product increment. Each solve is audited with
the viscosity prepared at the preceding accepted state. The detector gate
remains 2e-7; its coefficient is not adjusted from the observed solution.

For phase momentum, the continuous test is `v_f-v_S`. Intrinsic shear work
is its full reference heating minus viscous stress power on the skeleton.
Darcy heating is `J g_D mu_f phi_f^2 |v_f-v_S|^2` for unit permeability.
The pressure work retains the volume fraction gradient, the enriched
fraction-face contribution, boundary pressure lift and normal reaction.
Fractions are differentiated along the independent local polynomial state,
including nonuniform deformation. The relative weak-work gate is 2e-8.

Four negative controls omit the accepted-state freeze, the continuous
entropy adjoint, pressure-fraction face work and boundary pressure lifting.
The serial and two-rank coarse cases reject all four omissions at the
original thresholds. These witnesses establish why the terms must be kept;
their magnitudes are reported separately from the positive residual gates.

The combined finite-step energy ledger uses the independent aggregate work
receipt for energetic solid power and exterior energy. It includes physical
intrinsic/Darcy heating, signed pressure-penalty and entropy chemical work,
and the measured backward Euler material and exterior defects. The material
defect is `P_s:grad_X(v_S) + sum(mu_f Mdot_f) - Edot_BE`, with
`mu_f=K_f/rho_f0 log(1+pbar_f/K_f)`. The physical EOS chemical test generally
lies outside the EG test space, so its projection defect is reported and
checked for these small coupled states. No exact nonlinear entropy identity
for every EG state is inferred.

The first phase-only receipt includes an unclosed thermal subtotal named
`backward_Euler_energy_defect_not_closed`. It omits energetic solid power
and is not a material energy defect. The combined balance driver excludes
that subtotal and records the complete expression above. The preliminary
receipt and its source remain unchanged for provenance.

The baseline serial and MPI cases, 80/320-cell cases and two time
refinements pass the positive local balances. At 320 cells the omitted
continuous-adjoint signal is 2.69e-12, below the unchanged 3e-11 mass gate.
The first requirement that this omission fail at every resolution therefore
stops. That failed log is retained. The final fine-mesh receipt explicitly
binds the coarse omission witness, which exceeds the original threshold;
the fine-mesh positive mass, detector and work gates are unchanged. These are curved
verification loads over time 0.02, with a fixed four-mode exterior and no
fracture growth. Mode count, outer radius, source loading and final
scientific acceptance remain open. The initial identity-state classical
finite difference mismatch remains recorded separately from the later
smooth-state tangent checks.


Across these six runs, the maximum cell and continuous mass residuals are
6.61e-13 and 2.23e-13. The maximum independent sensor error is 5.05e-9,
relative phase weak-work error is 2.03e-13, and combined absolute energy
balance defect is 1.18e-13. The physical chemical-test projection defect is
below 2.63e-10 relative to the recorded physical power scale. These are
implementation checks for the short fixed-damage disk; they do not establish
a general discrete EOS entropy inequality.

The mesh sequence has 20/80/320 cells at time step 0.01. The nonuniform radial
mode changes by 0.00721% from 80 to 320 cells; the tangential mode changes by
0.1026%. Circle geometry changes together with the finite element mesh.
The time sequence has 2/4/8 accepted advances over the same duration 0.02 on
20 cells. From time step 0.005 to 0.0025, radial and tangential nonuniform
amplitudes change by 2.72% and 4.01%; reference heating changes by 3.57%.
Mean water-pressure change varies by 0.000494%. Thus pressure alone does not
establish temporal accuracy of the mechanical shape or heating. The
three-level differences remain measured controls, not a demonstrated
asymptotic limit. See `circular-moving-mesh-time-controls-r2.json` and its
standalone labeled PDF; these pages remain separate from the published
Wilson–Landis figure dossier.

From the verified environment, use fresh names for all outputs:

```sh
python3 validation/reference_model/wilson_landis/verify_circular_moving_balance.py CASE --aggregate AGGREGATE_RECEIPT_NAME --name BALANCE_NAME
python3 validation/reference_model/wilson_landis/verify_circular_moving_refined_balance.py FINE_CASE --aggregate FINE_AGGREGATE_RECEIPT_NAME --control-reference COARSE_PHASE_RECEIPT_NAME --name FINE_BALANCE_NAME
```

The first command requires all four omission witnesses on that case. The
second requires a byte-bound, passing coarse witness at those same
thresholds and reports the fine-case omission signals separately. Both use
identical positive mass, sensor, phase-work and combined-energy tolerances.
