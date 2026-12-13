# Qualified single-water timestep preflight

The original, half and quarter grids over45–45.5ms all pass native initial-field
equality, exact target times and their complete independent domain, mass,
nodal-force, mechanical and fluid-work checks. Their steps are0.5,0.25 and
0.125ms. The same copied state, physical mineral compliance, physical water
viscosity, mesh, loads and solver tolerances are retained.

Against the quarter-step history, maximum saved nondimensional coefficient
differences are1.73709e-8 and5.82342e-9 for the original and half grids. The
successive changes in the tip damage and integrated physical dissipation have
ratios1.99040 and1.99993. These are measured short-interval differences;
the quarter grid is a numerical reference, not an exact solution. The mean
water pressure changes by less than4.2e-5Pa between endpoints, which does not
provide an independent pressure-accuracy estimate.

Physical dissipation is8.1782843e-6,8.1785158e-6 and8.1786316e-6J/m. Every
upper-bound endpoint work is exactly zero. Lower-bound work has magnitude at
most6.0453e-34J/m and remains separate from physical heat. No new upper-damage
nodes occur, so this preflight cannot establish convergence of the finite-step
work at the later growth events.

`physical-water-scalar-last-native-three-grid-comparison-r1.json` binds all three
qualified histories. The PDF/PNG and CSV are bound by
`physical-water-scalar-last-native-three-grid-labeled-r1.json`. The rendered
figure was inspected. Its three labeled panels show saved coefficients, the
damage probe and integrated dissipation, all relative to the quarter-step
history. They establish no resolved opening or Wilson–Landis agreement.
