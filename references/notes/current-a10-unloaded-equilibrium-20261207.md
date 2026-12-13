# Current finite-material unloaded a10 crack

`current-circular-mechanical-preparation-a10-h0p5-R60-r1` completes with the
current finite energy and explicit beta_s=0. Its independent equilibrium gate
passes normalized displacement residual5.2604e-14, normalized modal residual
1.2838e-24, damage KKT/Gc5.1871e-15 and relative energy difference2.1791e-15.
The independent damage-row controls omitting local or gradient contributions
both give approximately0.0983, above the existing1e-4 gate. The seed is exact.

All saved volume, face and corner samples pass pore admissibility. Minimum
pore fraction is0.000999999826618416 and minimum J0.9999999998016567.
These are sampled checks, not global positivity certificates. Pressure is
exactly zero. This mechanical preparation solves no phase transport and does
not provide a critical pressure or a hydraulic-fracture result.

The native checkpoint manifest and its files are bound after execution. The
next fresh stage is
`circular-a10-sixpoint-energy-normalized-preparation-r1`, using this geometry
and material as its template. It declares the opening-control variables,
normalizes the damage row by reference Gc and uses six-point Gauss quadrature.
It starts a fresh equilibrium rather than retagging the earlier native state.
Its own recorded-quadrature equilibrium and domain audits precede loading.

The earlier archived a10 pressure peak fails sampled pore admissibility and
remains excluded from verified figure agreement. The new preparation does not
replace that failed evidence or establish Figure5 recovery. Pressure loading,
peak determination and spatial/domain/modal/load-step convergence remain open.
