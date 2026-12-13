# Pressure transmission in the qualified moving-water control

The saved physical-water history through1s passes its recorded mass, domain
and work checks. It has negligible reference crack advance. The new pressure
probe reads its0.3–1s continuation without another coupled solve and retains
all CG1/P0 pressure traces at every reference element interface.

At1s, pressure at the source center is190.860kPa. Along the horizontal starter,
its trace mean is94.161kPa at0.125mm from the center,9.503kPa at0.25mm,
and-14.984kPa at0.5mm. At the right half-damage indicator,1.068551mm from the
source center, both traces are-2.696844kPa. The reference-volume mean pressure
is109.168Pa. Pressures use the input reference state. The indicator identifies
neither a physical crack face nor a stress-intensity factor.

Thus positive source pressure does not establish positive pore pressure at
the damage tip. The profile alone proves no cause of negligible growth and
sets no new fracture-onset acceptance threshold. Transient redistribution,
solid expansion, damage regularization and unresolved flow remain distinct
possible influences. Retain the pressure field and aggregate normal stress
when comparing future load or mesh changes.

For opening refinement, keep the physical loading and material data fixed
and compare these reference-line traces together with the required deformed
normal spacing, opening, transverse velocities and phase fluxes. The prepared
normal8/finer meshes still need their own equilibria and histories, and their
actual current opening must be measured. A changed pressure transmission on
refinement would prevent the coarse source pressure from selecting a
propagating load by itself. Propagation and the item9 resolution gate remain
outstanding. KGD forward verification remains the current solve priority.

The diagnostic is `localwell-moving-water-through1s-seed-pressure-r1.json`;
its standalone labeled figure is bound by
`localwell-moving-water-through1s-seed-pressure-figure-r1.json`. The raw trace
ranges and probe averages remain distinct. An affine reconstruction control
passes, and independently integrated reference mean pressure matches the
saved postprocessor. The figure has been visually inspected. It is not a
canonical manuscript figure and does not replace the existing flow evidence.

The source uses physical beta_s=1/K_s, water viscosity0.001Pa s, zero relative
flow at the moving exterior, and zero natural aggregate traction apart from
rigid-motion pins. Its original timeout and subsequent qualified transfers
remain recorded. The probe's first precondition failure arose from using a
`passed` key for the diagnostic normal-cone ledger. The corrected reader
checks that ledger's explicit criterion and the independently passed
mechanical report; no audit criterion or physical result changed.
