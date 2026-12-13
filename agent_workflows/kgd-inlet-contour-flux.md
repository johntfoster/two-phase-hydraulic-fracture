# Physical flux around the KGD inlet

The startup comparison at normalized volume 0.01002 uses the independently
prepared, physically audited h=0.5 and h=0.2 states. Their common-core
relative flux-field difference is 62.606 percent. The existing spatial
diagnostic places 98.79 percent of the squared difference in X=0 through1.
These results motivate a separate measurement near the point inlet.

`diagnose_kgd_inlet_contour_flux.py` integrates the physical Piola relative
volume flux around reference quarter circles centered at the inlet. It
splits each arc at actual cell edges and compares eight- and sixteen-point
Gaussian rules. Linear and inverse-radius radial fields provide independent
quadrature controls. The actual fields and saved times are not interpolated
between meshes.

`KGD-startup-inlet-contour-flux-r1.json` records radii0.025 through1.6.
At radius0.025, flux divided by quarter injection is0.02018 on the coarse
mesh and0.12937 on the fine mesh. At radius1.6, the values are0.637811 and
0.634117; their relative integrated-flux difference is0.582557 percent.
The near-inlet measurement therefore depends strongly on the mesh. One
outer contour with a smaller difference does not establish convergence.

This is a physical-flux measurement on interior cuts. It does not include
the EG pressure-penalty contribution to numerical face transfer or the
enclosed fluid-storage change. Its source-normalized values are not local
mass defects and must not replace the independent cell ledgers. It also
does not identify physical crack surfaces or measure slit conductance.
All original mass, work and temporal-flux gates remain unchanged.

These observations alone do not establish a continuum singularity, explain
the pressure discrepancy, or qualify a different source regularization.
The matched Wilson--Landis source, near-crack spacing and flow correction
retain their recorded benchmark roles. Continue the full profile and
time/mesh studies before claiming recovery.
