# Current-material capillary compression box

`closed_box_compliance.py` replays the existing homogeneous box with explicit
zero or physical grain compliance on the frozen f79 application. It changes
only the `beta_s` input and independent scalar energy reader. The box keeps
its finite deformation, fixed damage0.35, separate gas/water masses,
capillary work, centered conservative EG pressure/saturation, accepted-state
entropy viscosity and quadratic displacement/velocity interpolation.

Run `--grain-compliance physical` or `zero` with `--jacobian`, optionally
`--relative-flux` and `--condense-solid-velocity`, under the verified Conda
environment. The wrapper fixes the application path and adds `FractureProblem`.
Use fresh names. The existing nonlinear, mass, power and coupled-Jacobian
gates remain unchanged. Observe and bind the actual application's library
mapping; requesting a particular executable or preload is not verification.

The eight completed `explicit-{physical,zero}-capillary-box-` cases cover
both fluid primaries and both solid-rate representations. The actual material
source hash matches the frozen cohort source. Each compliance initializes
its own gas and water inventories at the same prescribed initial pressure,
saturation and deformation. Those masses then remain fixed. Comparisons
between final pressures therefore use consistent but different inventories.

`verify_compliant_closed_fields.py` checks every saved nodal displacement,
pressure/saturation including DG0 enrichment, and phase rate against the
homogeneous fixed-mass reference. The displacement-derived rate is zero
at INITIAL before a time increment exists. Its intrinsic fluid initial rate
is also zero; after the first increment every representation has the same
affine solid velocity and zero relative phase flux.

`explicit-compliance-capillary-box-summary-r1` binds all eight executions and
the complete field audit. The largest field error is2.67e-15, phase-mass
defect3.53e-15, power defect6.77e-13 and relative coupled-Jacobian difference
5.90e-8. The solver is direct LU/MUMPS. These controls establish homogeneous
capillary storage and work, not pressure-block conditioning, spatial capillary
front transport, crack propagation or the opening-resolution range.
The current manuscript reports these results; pre-compliance records and
the previous paper remain preserved.
