# Crack-flow review round 1

Three independent simulated AI reviews returned MINOR REVISION on snapshot
`b3b343d5c8e25e78698250294e490338a9ad44388bb7856c14d6a596b5be6bba`.

- CF-D04 and SRC-01. State the infinite fluid bulk modulus limit at bounded
  pressure, and use the source-free mass balance for the divergence constraint.
  Specify zero axial gravity in the parallel-plate calculation.
- CF-C01. Use a viscous qualifier on the fluid stress throughout the transport
  extension. The parent prime retains its meaning as a reversible stress.
- The flow limits refer to intact or fully damaged regions, and the
  permeability is identified as a spatial tensor. The text explains which
  part of the construction comes from Wilson and Landis and which part uses
  the constituent shear degradation.

The analytic checks cover stiffness normalization, variable-fraction virtual
work, summed momentum and kinetic power, and the single-fluid aperture law.
The existing numerical evidence concerns the drag-only model.
