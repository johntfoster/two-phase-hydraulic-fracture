# Active model contract — two-phase scope amendment, 4 December 2026

The active paper has one compressible solid constituent, gas and water.
Use the revised finite-deformation pressure-coupling damage law identified in
GOAL.md, with the reference G, K, K_s, bar J, W_s, W', W'' and B notation.
Retain capillary pressure, separate fluid masses and one solid damage field.
Chemical source terms, conversion momentum and the common insertion potential
leave the active manuscript. The earlier A/B extension remains archived.

The specific solid energy is the reference-mixture energy divided by
phi_s0*rho_bar_s0. Current partial energy is weighted by actual partial solid
mass density. The solid reference mass is conserved. Intrinsic and partial
stresses retain their phase-volume conversion. Fluid pressures and capillary
work follow from the same stored energy.

The active manuscript now gives the specialized balances and weak forms.
Review them and their traceability before changing implementation interfaces. Existing single-solid tests use the same finite
material with the second solid slot fixed absent; that backend convention is
not an extra physical constituent in the refocused paper. Preserve frozen
libraries and live jobs. Older multi-solid tests require an explicit reduction
or fresh single-solid verification before adoption in the new paper.

Use centered conservative EG pressure and saturation with the pinned parent
entropy-viscosity method, quadratic displacement and intrinsic Newtonian shear.
A named source-matched flow option may be used for Wilson--Landis comparisons.
It does not introduce a second mechanical model. Prioritize full KGD profiles,
inlet pressure/injected volume and computational small-opening recovery of
all source figures. Incorporate verified results into the manuscript.

See agent_workflows/two-phase-refocus.md for current entry points and remaining
work. Archived reviews retain their original scope; the refocused manuscript
requires fresh scientific and editorial acceptance.
