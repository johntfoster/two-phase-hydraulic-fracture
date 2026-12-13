# Queued quarter-step control and qualified-history comparison

`.agent-runtime/queue-water-native-quarter-and-comparison-r1.py` waits for
the complete half-step qualification. It verifies its bound evidence before
launching the existing bounded controller for
`physical-water-scalar-last-native-time-grid-factor4-r1`. The quarter-step
entry checks both the original-grid and half-step qualifications. The same
copied native state, physical compliance, viscosities, mesh and solver
tolerances are retained.

The quarter-step audit consumer reads the newly recorded producer PID and
process birth time. It requires actual execution success, native initial-field
equality, every planned target and the full independent history gates. The
queue checks the actual half/quarter consumer identities while waiting. Missing
or failed prerequisites stop the sequence for inspection. No missing job is
automatically restarted. Available-memory and disk floors are checked before
the quarter-step launch; the existing bounded controller then monitors memory.

Only after all three histories qualify does the queue run
`compare_captured_water_time_grids.py`, producing
`physical-water-scalar-last-native-three-grid-comparison-r1.json`. This reports
field differences, mean water pressure, the displacement probe, phase mass,
endpoint constraint work and physical dissipation. The displacement probe is
not aperture. Constraint work remains separate from heating. The integration
units control uses constant powers and establishes no physical convergence.

The interval4.5–4.55 is a short preflight with no new upper-bound damage event
in the original grid. A completed comparison is not a convergence verdict.
The time20 qualification and subsequent actual growth-event refinement remain
separate, as do the physical water/gas–water opening studies and full
Wilson–Landis comparisons in GOAL.md.
