# Intrinsic-flow fracture with a fixed-size injection region

The nonreacting clamped-fracture fixture uses the sole finite constituent
solid law, intrinsic Newtonian shear and parent EG/entropy viscosity. Its
reference mass source has the same support half-width 0.75 on each mesh;
the normalized source integrates to one. The initial gas saturation is zero
in the water family. These are separate active-closure tests, rather than
matched Wilson-Landis geometry or propagation comparisons.

All 8-, 16- and 32-cell-per-side water trajectories complete 320 steps at
dt=0.01 through time 3.2. Their independent audits reconstruct constituent
inventories and complete physical, pressure-penalty and entropy numerical
phase fluxes. The 32-cell global water mass defect is 3.94e-13 and its
maximum cell mass-rate defect is 4.99e-12. Its source occupies 64 cells,
with total integral 1.0000000000000004. All three runs use the same frozen
6a230aa application library and forcing schedule.

The final source-weighted water pressures are 0.02495427, 0.03084990 and
0.03155856. The adjacent increases are 23.63% and 2.30%. Mean pressure
changes by 0.2654% from 16 to 32 cells. Final maximum damage growth rises
from 0.05527570 to 0.05979020, an 8.17% change; the largest history
difference is 12.94% of the 16-cell peak. The displacement probe decreases
by 3.41% on the first refinement and increases by 1.00% on the next.
The pressure changes decrease, but these histories do not establish an
asymptotic order or a mesh-converged fracture response.

`finite-well-water-three-mesh-adjacent-changes.json` binds every trajectory,
field file and full mass audit. Its labeled four-panel PDF shows source
pressure, mean pressure, displacement and damage growth. Passing these
mass ledgers does not establish off-quadrature pore admissibility or
mechanical/flow convergence.

The matched 32-cell gas-water trajectory completes 320 steps through time
3.2 with exit code zero. A separate saved-field check bounds the complete
Q1+P0 gas saturation between 0.09562670 and 0.10062954 over every saved
cell. The compiled gas and water global inventory defects are 6.01e-13
and 3.70e-13; summing cell inventories reproduces the global reports within
1.25e-14. The source supplies reference masses 0.00319 and 0.02871 after
the first, source-free step. Both this case and its matched water case have
zero capillary curvature; the recorded input parameters control this comparison.
See `finite-well-gas-water-n32-saved-bounds-global-mass.json`.

This quick check does not reconstruct constitutive masses or numerical face
fluxes. The original scalar full element-flux audit remains live. A separate
batched full audit now passes, after reproducing five completed scalar audits
within8.89e-16. Its n32 gas-water constitutive mass defect is3.89e-16 and
maximum gas/water cell mass-rate defects are5.36e-12/1.12e-11.
The gas-water n16 trajectory
already completed and passed its independent full audit: global gas/water
defects are 4.29e-13/4.47e-13, and maximum cell mass-rate defects are
7.73e-12/6.95e-11. Its input hash matches the executed deck. Thus n8, n16
and n32 now form a fully mass-audited three-mesh assessment. The earlier
coarse gas-water plots remain separate evidence.

The new `finite-well-water-gas-three-mesh-comparison.json` binds all six
trajectories, independent full audits and field-derived observables. Gas-water
source pressure changes+23.67% then+2.42% on refinement; maximum damage
growth changes+1093.09% then+10.66%. Displacement is nonmonotonic. At n32,
adding gas reduces source pressure3.04%, mean pressure10.73%, displacement
1.81% and maximum damage growth4.54%. The last damage change due to mesh
refinement is larger than this gas effect. The comparison holds total
injected reference volume fixed; EOS actual injected volume is0.133% lower
with gas. Initial gas saturation and injected gas mass share both change to0.1.
These are finite-grid effects, not a mesh-converged gas or fracture conclusion.

The temporal study now holds the physical injection switch at0.01 while
halving dt from0.01 to0.005 on n16. The prepared decks retain every physical
and spatial input byte; only dt and its proportional minimum change. Thus
both schedules supply total reference mass0.0319 through time3.2. Halving
the switch time with dt would change the loading and invalidate this comparison.

A four-step two-fluid check through time0.02 passes the full constituent
and phase/cell mass audit. The correct gas inventory defect is3.87e-13;
using the former dt-based switch instead gives5.00e-6 and fails the old
auditor. Two complete n16 water/gas baseline audits are preserved within
8.89e-16. These checks are in
`finite-well-fixed-start-audit-verification.json`; the staged input differences
are in `finite-well-fixed-start-time-refinement-staging.json`.

The frozen time-study controller runs the n16 gas-water dt0.005 case first,
then the corresponding water case. It requires exit0, actual two-rank library
bindings and full phase/cell audits before comparing each result to its
dt0.01 baseline. The time-refinement result is pending; two time steps alone
will not establish an asymptotic temporal order.

All six completed dt0.01 trajectories also pass a separate all-saved-state
admissibility diagnostic. Each of321 states is sampled at nine volume,
twelve one-sided face and four corner points per cell. Minimum pore fractions
for water/gas-water are0.190202/0.190212 on n8,0.198122/0.198071 on n16,
and0.198524/0.198522 on n32. The smallest sampled deformation determinant
over all six cases is0.987901. Active fluid fractions and density ratios
remain positive; reconstructed saturation and damage retain their bounds.

At each sampling point and time, selected cells include independent scalar
Brent reconstructions. The maximum pore-fraction difference is1.12e-15;
reconstructed volume inventories agree with compiled phase masses within
4.45e-16. See `finite-well-six-cases-all-state-admissibility.json` and the
labeled margin histories in `finite-well-six-case-admissibility.pdf`.
These margins certify only the sampled spatial points, not the intervening
fields or fracture convergence. The selected-time scalar diagnostic remains
unchanged. A first staging attempt failed while formatting a masked-array
coordinate witness; its source and log are preserved separately. The numerical
diagnostic completed after converting coordinate arrays to ordinary arrays.
