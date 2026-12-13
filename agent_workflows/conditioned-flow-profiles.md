# Intrinsic profiles on very thin current cells

Use `measure_conditioned_compliant_flow_profiles.py` on closed, independently
audited explicit-compliance loading cases. Supply an opening receipt from
`measure_qualified_gradient_opening.py`, or a separately qualified older
opening on a well-resolved mesh. The opening receipt and execution must bind
the same Exodus file. This reader traces `ct-flow-relative-gradient`,
`ct-flow-viscous-dissipation` and `ct-flow-plate-limit` through the existing
intrinsic profile measurement. It changes no MOOSE object or saved field.

The reference/current inverse uses the already qualified affine conditioning.
Q2 derivatives first take differences within each tensor line and then combine
the lines. Q1 derivatives use edge differences. Both operations differentiate
the original finite-element polynomial; they avoid subtracting long-direction
contributions after division by a very small normal spacing. The original
section orders8/16, one-sided traces, flux integrals and localization measures
remain in force. A mesh or section-quadrature refinement is still required.

`conditioned-compliant-flow-reconstruction-r2` passes the existing16 analytic
controls at the unchanged2e-12 relative gate. These include zero/physical
grain compliance, partial/full damage, water/gas-water and two viscosity
scales, with enriched pressure and saturation. Eight additional90-digit
controls differentiate the actual rounded Q2 nodes and field values at four
normal half-heights from0.1 to1e-10. They independently reconstruct the full
damage mineral root with Lambert W, the current velocity gradients, phase
fluxes and Newtonian heating. Their maximum relative error is5.55e-16.

The first attempt centered a full derivative sum but still mixed its tensor
directions. Its thin-cell error reached1.56e-9 and failed the unchanged gate.
Its source, analytic output and failed receipt remain in
`.archive/20261206-conditioned-flow-reader-r1-failure/`. The tensor-line
correction was made in the reader alone. No integration tolerance was relaxed.

`conditioned-current-section-profiles-controls-r1` replays all original section
integration gates using the conditioned inverse: translated/rotated Poiseuille
slits at8/16/32cells, fraction sweep, moving-solid absolute flux, separate mass
flux, discontinuous fractions, two mobile phases and invalid-state rejection.
The historical r4 control correctly failed the binding check because its
section-module hash predates later localization additions; it remains unchanged.
The fresh control binds the current section source.

The complete conditioned reader also replays the recorded n24 water section
at two stations, over both the sampling window and candidate opening. Both
measurements bind exactly the same Exodus. Maximum peak-normalized differences
across phase samples and integrated fluxes are2.52e-14 under the unchanged
2e-12 gate. The comparison reports any historical source-binding differences;
it does not recertify the old baseline against current source bytes.

The reader requires positive fractions for every included mobile phase and
does not introduce clipping or phase appearance. Its uniform-slit conductance
is conditional: physical walls, stationary solid, uniform fractions, fully
open shear, negligible drag and fully developed no-slip flow must be checked
before using it as a physical prediction. Opening candidates, strain
localization, phase-flow localization and damage-band width remain distinct.
None of these controls establishes propagating crack flow or completes item9.
