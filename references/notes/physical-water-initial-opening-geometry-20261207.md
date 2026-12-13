# Initial current-opening geometry with finite mineral compliance

The source-free state of `physical-water-normal8-fluid-superlu-dist-r1`
has a primary opening candidate of 39.3801 nm at reference station 3.875.
The source-free nodal and cell fields were independently checked against the
initial state and are unchanged. This is a prepared equilibrium, not a stage
of propagation. The physical material uses K_s=30 GPa, beta_s=1/K_s and
water viscosity 0.001 Pa s. Its nondimensional beta_s is 0.04.

The opening is the normal difference between displacement traces fitted on
opposite sides and extrapolated to the same reference point. Eighteen choices
of polynomial degree, damage threshold and reference sampling window give
36.8989–40.3537 nm. Their range is 8.77% of the primary candidate. These
fits have not established physical-side identification or opening convergence.
The lip displacement probe is not used as aperture.

Exact deformed Q2 element chords intersecting the candidate opening have
lengths 5.4592–5.4628 nm. Eight cells intersect the interval; the opening divided
by the largest full chord is 7.2088. These are actual current spacings rather
than reference mesh counts. The source case name does not establish eight
resolved flow elements.

The positive excess normal-strain integral has a 5–95% span of 412.4004 nm.
The 63 cells with the largest positive contributions carry at least 90% of
that integral; this count need not describe a contiguous interval. The signed
excess-strain integral is 39.2693 nm, comprising positive 41.5957 nm and negative
−2.3264 nm contributions. Signed cancellation is retained. Current damage-band
widths at d=0.1, 0.5 and 0.9 are 439.6935, 133.9965 and 20.3802 micrometres.
These measures describe different aspects of the diffuse field.

The labeled figure has three panels: fit sensitivity, actual current chords,
and separate localization widths. Its CSV lists every opening candidate.
The plotting receipt verifies the source's input, field and method bindings.
The rendered PNG was inspected for labels and clipping.

Evidence:

- `validation/evidence/reference-model/physical-water-normal8-source-free-opening-geometry-r1.json`
- `validation/evidence/reference-model/physical-water-normal8-source-free-opening-geometry-labeled-r1.json`
- `build/reference-model/physical-water-normal8-source-free-opening-geometry-labeled-r1.pdf`

No loaded flow, velocity-profile convergence, phase-flux convergence or slit
conductance follows from this initial geometry diagnostic. The next gate is a
converged loaded step with complete independent mass and work audits. Item 9
then requires propagation stages, finer current-opening resolution, physical
viscosities and finite grain compliance, followed by capillary gas–water flow.
There is still no verified physical opening range or near-tip resolution limit.
