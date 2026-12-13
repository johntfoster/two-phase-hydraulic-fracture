# Finite KGD fluid inventory

The no-reaction, single-solid, single-incompressible-water fixture has
conserved reference solid mass `phi_s0 rho_s0`. Its current mineral volume
per reference volume is `phi_s0 bar J_s`. Saturation gives

\[
 J\phi_w=J-\phi_{s0}\bar J_s,
 \qquad
 \Delta(J\phi_w)=\Delta J-\phi_{s0}\Delta\bar J_s.
\]

The increments compare the actual initial and final states at the same
reference quadrature points. The initial mineral volume is reconstructed
from the finite energy, including the initial crack field. It is not replaced
by one. With incompressible water and unit intrinsic reference density, these
volume increments also equal the reference mass increments.

The clamped exterior and symmetry boundaries preserve total current volume.
Consequently, the whole-domain integral of `Delta J` vanishes while the
integrated mineral volume decreases by the injected water volume. Local
opening is compensated by deformation outside the crack. This identity does
not identify the mineral-volume change as a pressure-only storage mechanism:
the mineral law also contains the deformation and fracture-energy terms.

`validation/reference_model/wilson_landis/diagnose_kgd_inventory.py`
reconstructs both states independently, checks compiled element inventories,
checks the pointwise volume identity, and checks the injected volume. Regional
integrals use fixed masks of the initial interpolated damage. Thresholds
0.01, 0.1 and 0.5 describe different reference neighborhoods; they are not
measurements of a moving crack boundary. Signed regional changes can be
negative because fluid redistributes.

For the completed printed-stress viscosity case at full injected volume
0.01 and radius 40, the quarter-domain water-volume increase is
0.00249999999893. The total current-volume change is 4.35e-15, and the mineral
volume change is -0.00249999999892. The independently reconstructed cell
inventories agree with the compiled values within 9.89e-16. Outside the fixed
initial-damage neighborhood defined by damage at least 0.1, the signed
water-volume increment is 3.183e-5 of the injected quarter volume, or 0.00318%.
These measurements do not support attributing this viscosity case's pressure
discrepancy to a large distant-water inventory.
They do not exclude a mechanical effect of mineral compression or Biot
coupling: in the distant region, total-volume contraction and mineral-volume
contraction can nearly cancel in the water-volume increment.

The earlier uniform-pressure estimate in `kgd-intact-storage-scales.json`
remains a scale diagnostic for comparing storage and domain parameters. Its
assumptions do not describe the strongly nonuniform viscosity solution.
The toughness regime and larger-domain trajectories require their own
measured inventory partitions before assigning a cause to discrepancies.

The completed radius-400 viscosity preflight at full volume 0.001 also has
negligible distant added-water inventory. Outside the initial-damage 0.1
neighborhood, the increment is 4.555e-6 of injection, or 0.000455%.
Its domain-volume change is -1.44e-12 and its water-volume balance defect
is 5.55e-13. The radius-40 preflight at the same injected volume gives a
corresponding distant fraction of 5.854e-6. These cases have different
executable revisions and different refined-axis extents. They establish
the inventory partitions of their respective solutions; their difference
is not an isolated domain-size convergence measurement.

The completed printed-stress toughness preflight now supplies a contrasting
measurement at full injected volume 0.001 and radius 40. The increment
outside the initial-damage 0.1 neighborhood is 0.330483 of injection, or
33.0483%. The quarter-domain water increase is 0.000250000000489, while
the current-volume change is -3.92e-15. Independent cell inventories agree
with compiled values within 1.32e-15. Here the distant-water inventory is
substantial. A controlled lower-storage calibration, already checked at
material points, is being tested with the same finite law and flow closure.
Its coupled propagation result is pending; the early inventory does not
establish its effect on the full toughness trajectory.

Evidence is recorded in
`validation/evidence/reference-model/kgd-printed-viscosity-corner-R40-h0p5-mpi2-t0p01-inventory-partition.json`.
This is a finite-volume accounting diagnostic, not propagation convergence or
Wilson–Landis figure agreement.
