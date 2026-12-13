# Viscosity damage-row scaling control

The completed `WL-viscosity-next-interval-energy-scale-r1` changes the damage-row
multiplier from10000 to106666.66666666667 for a native continuation from load
time1000 to1013.4654208. The material, published viscosity correction, nonlinear
tolerances and native source state retain their recorded bindings. The endpoint
common damage, sampled domain, precise-volume mass and weak-work checks pass.
The common inactive damage residual is9.3172e-13 against1e-12. This endpoint
check does not qualify every inherited damage frame.

The changed scaling requires13 Newton updates. The original scaling solves the
same first loaded step in6 updates in
`circular-explicit-grain-full-viscosity-h0p5-R160-eta0p01-audited-serial-r2`.
The latter run is still live. Its process birth and mapped material library
were verified, and its completed first-step log prefix was copied and bound
separately. The comparison concerns iteration counts, not controlled wall time
or strict equality of the two final fields.

The larger damage-row multiplier therefore supplies no observed improvement for
this viscosity step and remains unadopted. Its qualified toughness use retains
its own scope. This is a numerical scaling comparison at beta_s=0, separate from
the physical-versus-zero mineral-compliance comparisons required by item10.
No full Wilson--Landis curve agreement or physical opening range is inferred.

Proof: `provenance/viscosity-energy-row-control-deterioration-20261207-r1.json`.
