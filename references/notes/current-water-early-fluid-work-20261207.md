# Current physical-water early history: fluid-energy work

The qualified cached fluid reader completes all 30 intervals of
`physical-water-scalar-last-n24-early-snapshot-r1`, spanning 0.001 to 0.016 s.
`physical-water-scalar-last-n24-early-cached-fluid-work-r1.json` passes the
unchanged 2e-6 phase-mass-work gate. The maximum relative defect is
3.4375768886663785e-13. The independent reference's volume-average energy
differs from the compiled energy by at most 1.207021949837378e-20, below the
existing 1e-11 absolute gate.

`physical-water-scalar-last-n24-early-cached-fluid-constraint-work-r1.json`
also passes. Maximum relative reconstruction defect after explicit constraint
accounting is 1.4465998649275075e-14 against 1e-11. Physical heating is unchanged.
The nodal and constrained mechanical ledgers pass independently. No new upper
damage node occurs in these 30 intervals, so this history does not qualify
finite-step work at a first arrival at full damage.

Together with the previously recorded sampled-domain, centered-EG separate
phase mass, nodal force, mechanical and essential-boundary tests, this completes
the early immutable-history audit using the cached reader. Its six-history
qualification and independent root provenance are recorded in
`agent_workflows/cached-fluid-work-audit.md`. The original scalar reader has
also completed and passes the complete history. The separate
`physical-water-scalar-last-n24-early-fluid-reader-comparison-r1.json` passes
the unchanged 1e-10 scalar/cached comparison gate. Both endpoint-work
postprocessors complete successfully.

The source scalar-last water simulation remains live and has advanced beyond
this captured interval. No acceptance extends automatically to later states.
The refined physical-water simulation has reached its first fluid-block
factorization without accepting a loaded timestep. Growth, native-consistent
time refinement, actual current-opening resolution and capillary gas--water
propagation remain outstanding. Retain physical mineral compliance and physical
viscosities for these studies; retain zero compliance and the published
viscosity correction for matched Wilson--Landis figures. Items 9 and 10 are
not complete.
