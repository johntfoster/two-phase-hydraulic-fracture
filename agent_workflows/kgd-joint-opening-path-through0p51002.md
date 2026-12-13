# Qualified joint opening-path comparison through0.51002

The eta0.005 history now completes43 accepted states through normalized
injected volume0.51002. Its six original physical audits pass, and its
normalized accepted times match the eta0.01 baseline. No saved field is
interpolated. The reference mesh, kernels, facets, scalar equations, boundary
conditions and bounds match. Both use zero damaged-grain compliance and the
named Wilson–Landis shear with the published apparent-viscosity correction.

This is a joint limiting path. Porosity/sqrt(eta), B0/porosity, normalized
storage, Gc/eta^2, injection/eta^4, permeability/eta^3, cutoff-gap/eta and
time-scale*eta^3 are retained. Porosity, intrinsic mineral properties and the
absolute cutoff change with eta. The comparison isolates no finite-strain
error and establishes no convergence rate.

At0.51002, the relative reference-volume L2 differences are0.008924% for
pressure,0.143050% for displacement increments,0.012862% for relative volume
flux, and0.001628% for damage. The normalized inlet pressures are0.1236536214
and0.1236425960; the half-damage reference tip indicators are28.01954323 and
28.01938024. The full43-state field history, including larger early relative
differences, remains in the comparison and labeled standalone plot.

At that same injected volume, the Darcy-exponent8 published pressure curve
has digitized center0.1147952928 and line half-width0.0037800550. The two
endpoint discrepancies are+7.7166% and+7.7070%, respectively; both lie outside
the digitized stroke. Halving eta on this path changes the inlet pressure by
only-0.008916%. Thus this completed early comparison has not removed the
published-curve gap. It proves neither its cause nor agreement at the later
length75 target. Mesh, timestep, exterior and later-stage limit checks remain
outstanding; prioritize the active mesh and profile runs.

Evidence is `KGD-eta0p01-vs0p005-growth-through0p51002-r1.json`,
`KGD-eta0p01-vs0p005-observables-through0p51002-r1.json` and
`KGD-joint-opening-path-published-pressure-through0p51002-r1.json` in the
reference-model evidence directory. The three-panel PDF/PNG has been visually
inspected. It has no canonical manuscript placement yet.

A fresh predictor-enabled zero-advance decode of the actual final native
checkpoint0042 reproduces every saved solution/scalar group exactly. The
source remains a one-rank F79 checkpoint. Enabling the predictor here advances
no physical time and verifies no later increment. The pinned restart reader
checks equal MPI rank counts; do not disable that check to repartition this
state. Any future change in rank count requires a separately qualified state
transfer. Keep the existing source, audits and checkpoint immutable.
