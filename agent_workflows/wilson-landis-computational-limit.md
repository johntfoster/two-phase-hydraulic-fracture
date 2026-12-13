# Computational Wilson--Landis limit

The10December author clarification distinguishes the physical finite theory
from its matched small-strain benchmark. Wilson--Landis use a small-strain
poroelastic description and incompressible grains at full damage. The
physical finite theory retains grain compliance. Those physical finite cases
are not required to duplicate Wilson--Landis in every regime.

The computational recovery requirement applies to the matched small-strain
specialization of the same finite equations. The present benchmark sets
damaged-grain compliance to zero as specified in
`eq:ct-native-wl-kinematics` and the preceding specialization. It also retains
the matched fluid, capillary, mechanical, boundary and published-flow choices.
Use EG pressure and saturation where active and quadratic displacement.
The physical studies retain beta_s=1/K_s. Keep their evidence separate.

Measure deformation amplitude from the solution. An opening-scale input is
not by itself a strain measurement. The endpoint diagnostic in
`KGD-measured-small-strain-kinematics-r1.json` samples every bulk cell at the
three-by-three Gauss points and the reference corner/edge-center/center
points. These are18 evaluations per cell, with the shared center evaluated
twice. It records sampled norms of H=F-I, sym H and H^T H/2, the difference
between Green and infinitesimal strain. These sampled maxima are not
certified global continuous bounds.

At matched normalized volume0.51002, the eta0.01 and eta0.005 endpoints have
maximum sampled Frobenius norms of H equal to2.73810e-4 and1.36904e-4.
The maximum quadratic correction divided by the maximum linear strain is
0.013690% and0.006845%, respectively. At the qualified later coarse endpoint
2.51002, these quantities are4.73569e-4 and0.023678%.
All sampled cases use zero damaged-grain compliance. The first pair follows
the existing joint material limiting path; other parameters also change.
It establishes no isolated strain-refinement rate or coupled convergence.

The qualified complete coarse toughness history has a pressure difference of
+8.04% at its last accepted point inside the published abscissa range,
normalized volume 3.48779714. This remains unresolved benchmark evidence.
At the newer qualified fine endpoint, volume 0.2727430834960937,
p/sigma0 is 0.140353893, compared with the extracted published midpoint
0.142334743: -1.39168%, inside its graphical line width. The corresponding
all-cell sample gives maximum norm of H equal to 5.32885e-4 and a maximum
quadratic correction divided by maximum linear strain of 0.0266442%.
The evidence is `KGD-fine-through0p272743-qualified-pressure-and-kinematics-r1.json`.
The two observations are at different stages and establish no mesh-convergence
rate. Broad startup stroke footprints are graphical outlines, not resolved
point values for a full-history midpoint error.

These benchmark differences cannot simply be attributed to physical grain
compliance, which is zero in these comparisons. Small kinematic corrections
alone also establish no bound on nonlinear fracture-solution errors. Continue
the matched limit, mesh and timestep studies and retain the actual pressure
and profile discrepancies. A displacement-contour sensitivity diagnostic
changes neither the pressure/injection curve nor the original half-damage
target selection. No material parameter is fitted.

The measured kinematics and the separate elastic-compliance, contour and
damage-energy diagnostics are reference-model evidence. The canonical
manuscript has 76 pages and 16 figure placements. Its current binding is
`KGD-third-matched-mesh-r2-manuscript.json`; the r2 record corrects inherited
figure-count metadata, with the same PDF and scientific artifacts. This clarification leaves the full goal active and preserves all
original records.
