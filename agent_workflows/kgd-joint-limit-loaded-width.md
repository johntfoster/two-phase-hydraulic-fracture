# Loaded damage width on the joint small-opening path

Two completed, independently audited toughness runs share the same43 accepted
normalized stages through injected volume0.51002, mesh spacing0.5, damage
length2 and application library f79f04a. Both use zero damaged-grain compliance
and the published matched flow choices. The opening parameter changes from
0.01 to0.005. Porosity, storage and the aperture cutoff also change along this
joint path; the comparison does not isolate deformation amplitude.

The measured maximum displacement-gradient norm approximately halves from
2.73810e-4 to1.36904e-4. The new energy and profile postprocessing gives:

| Quantity at volume0.51002 | Opening parameter0.01 | Opening parameter0.005 |
| --- | ---: | ---: |
| Normalized inlet pressure |0.1236536214|0.1236425960|
| Half-damage tip |28.01954323|28.01938024|
| Whole fracture energy divided by nominal Gc times contour length |1.180517694|1.180521948|
| Middle-wake first off-axis damage |0.973142623|0.973143728|
| Middle-wake median tail offset |0.356122280|0.356084564|
| First deformed normal spacing |0.500051639|0.500025819|

Pressure changes by-0.0089163%, the tip by-0.00058172%, and the energy ratio
by+0.00036037%. The middle-wake tail offset changes by-0.0000377152 reference
length units. Tail offsets use the same reference-normal locations1,2,3,4,
normalized by each profile's actual center damage. Stations use each run's
own measured tip; their absolute x positions therefore differ slightly.
The energy is the reference-volume fracture component, integrated at3-by-3
and5-by-5 quadrature and checked against an independent affine control.
The line-spacing measurement is independent of damage-band width.

The loaded damage-width excess persists on this tested limiting path, despite
the smaller measured deformation. This favors testing mesh and loaded-profile
sensitivity before another opening-parameter reduction. It does not prove
that mesh spacing causes the width, establish isolated strain convergence,
or resolve the later8.31% pressure discrepancy. The pending corrected
same-history mesh comparison is an early-stage test; later matched growing
profiles are still required. No toughness, target, pressure curve or tolerance
has been fitted or altered.

Evidence:

- `validation/evidence/reference-model/KGD-joint-path-energy-through0p51002-r1.json`
- `validation/evidence/reference-model/KGD-joint-path-damage-width-through0p51002-r1.json`
- `validation/evidence/reference-model/KGD-measured-small-strain-kinematics-r1.json`

These are additional reference-model diagnostics. The canonical74-page paper
and its all-three-target r2 manifest remain unchanged. The full Wilson–Landis
agreement and physical-viscosity opening gates remain outstanding.
