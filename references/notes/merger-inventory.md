# Actual compressible-water inventory in the merger prefixes

Mesh refinement can now retain a fixed seed half-width through
`merger.py --seed-half-width`. The original default is half the mesh
spacing, so earlier h=2/h=1 comparisons change both mesh and seed geometry.
The new staged h=2,1,0.5 inputs retain half-width1, the same initial damage
function, prescribed seed sets, physical coefficients and balance operators.
All eight earlier default decks and parameter sets remain unchanged.
The source's finite/zero seed-width equivalence and convergence remain
separate questions. Tip diagnostic points still move with spacing and
must not be treated as common physical probes in a refinement comparison.
See `merger-fixed-seed-refinement-staging.json` for generated inputs and the
compiled input check; that evidence alone does not verify a PDE trajectory.

The fixed-seed h=2 and h=1 coupled preflights now both complete through
injected volume0.001 and pass full water mass/work and sampled pore checks.
They use the same executable, time step, tolerances, Eprime-unit water
modulus, seed half-width1 and physical parameters. Inlet pressure rises
from0.00395813 to0.00501159 sigma0, a26.62% change. Opening at the common
physical position(0,1) falls from2.98474e-5 to2.88945e-5, a3.19% change.
Maximum cell mass-rate defects are6.51e-12 and1.14e-12, respectively.
This measures startup discretization sensitivity; its contribution to the
later published pressure curve remains unmeasured. The fixed-seed h=0.5
preflight is running separately.

`merger-fixed-seed-two-mesh-startup.json` records all common parameters,
audits and pressure traces at common physical positions. Interface traces
use the arithmetic average of incident CG1+DG0 values and retain their
one-sided ranges. The unique source-corner trace reproduces the reported
inlet pressure. A finite continuum limit for pressure at the point source
is not established by this comparison; source regularization remains a
separate question. Moving tip probes are excluded.

The later sigma0-unit continuation has an accepted pressure drop from
0.257403 to0.240867 sigma0 between injected volumes0.27265625 and0.27484375,
a6.42% fall. Saved fields show maximum nodal damage increase0.27657 at
(12.0714,0), just ahead of the injected seed. The connection probe changes
from0.0014283 to0.0015157. Of the reference integral of damage change,
99.9154% lies in cells whose centroids are closer to the initial injected
seed than to the natural seed. This fixed geometric partition is a
diagnostic; it does not define fracture energy or a moving crack volume.
The before/after maps show growth near the injected crack and do not
establish merger or correspondence with a particular published event.

The digitized source's first local pressure maximum is0.300581 sigma0 at
volume0.11. The computed turning point preceding this drop is14.36% lower
in pressure and147.87% later in volume. These are descriptive turning-point
differences, with event equivalence and mesh convergence unproved. The
continuation later fails at volume0.329765625. The labeled field page and
its exact saved-state bindings are in
`figure-08-pressure-drop-damage-labeled.json`; the analysis is
`diagnose_merger_pressure_drop.py`.

The two audited printed-stress prefixes through injected volume 0.1 have
different water compressibilities. The `sigma0` and `Eprime` names specify
the stress unit used to convert the caption's fluid coefficient. They are
separate physical assumptions. Neither calculation resolves the published
mesh or full merger history.

The diagnostic reconstructs the initial and final fields at the recorded
volume quadrature points. It uses quadratic displacement, total enriched
pressure, the independent Lambert-W mineral-volume reconstruction and the
implemented linear intrinsic-density EOS. With reference densities equal
to one, its pointwise identity is

```text
reference water mass = reference pore volume
                     + reference pore volume * pressure / water_bulk
```

Differences between the two saved endpoints split the added mass into a
pore-volume contribution and a fluid-density contribution. The latter is a
signed inventory term, not heat or a new storage coefficient. The summed
mass input is independently reconstructed from every accepted source rate,
including the pressure-dependent conversion from prescribed current volume
to reference mass. All completed parent stages have passed mass/work and
sampled pore checks.

| Quantity at injected volume 0.1 | sigma0 convention | Eprime convention |
| --- | ---: | ---: |
| Added reference water mass | 0.025019660 | 0.025000028 |
| Reference pore-volume increase | 0.011022109 | 0.024937959 |
| Fluid-density contribution | 0.013997551 | 0.000062069 |
| Density contribution / added mass | 55.9462% | 0.248274% |
| Domain-mean final pressure | 3.09975e-6 | 1.42087e-5 |
| Uniform-inlet-pressure estimate / actual density contribution | 33.07 | 10.76 |

The mean pressures use the internal model stress units, before division by
sigma0. A separate saved-field check verifies the reported inlet pressure
against the continuous nodal value plus the cell enrichment at the unique
corner source cell, at every saved frame in both parent chains. The maximum
trace difference is below 5e-18. The pressure discrepancy is therefore not
caused by omitting the enrichment from this observable. This does not
establish equivalence to the source's injection-port geometry.

Total current-domain volume change is below 9e-15. The pore-volume increase
is supplied by an equal decrease in mineral volume, as required by the
closed outer displacement condition and the phase-volume identity. The
reconstructed cell masses match compiled values within 1.25e-16; the
pointwise mass split closes within 1.80e-17. Total added mass agrees with
the integrated source within 1.1e-14.

The last row applies inlet pressure uniformly over the final pore volume.
It substantially overestimates the measured density contribution because
the actual pressure field is nonuniform. It is a deliberately simplified
estimate, not the calculation used by the model. The measured fractions
show that the compressibility-unit assumption materially changes how the
injected mass is accommodated. They do not identify the sole cause of the
remaining 46–64% inlet-pressure discrepancy with the digitized source.

Fixed initial-damage masks also record signed near/far changes. These masks
do not define the evolving crack volume; redistribution can make a regional
pore-volume or mass increment negative. No convergence, crack-tip position,
or published-geometry equivalence follows from this decomposition.

The durable driver is
`validation/reference_model/wilson_landis/diagnose_merger_inventory.py`.
Source-bound receipts end in `-compressible-inventory.json`. The labeled
`figure-09-inventory-diagnostic-labeled.pdf` shows the measured fractions
and the uniform-pressure estimate errors separately from the source-pressure
comparison.

The h1 mesh/seed-h/2 Eprime preflight now completes through volume0.01.
Its full independent cell/global mass defects are2.28e-13/6.91e-14 and
all saved volume/face/corner samples retain positive pore fraction, with
minimum0.0998507. The integrated discrete energy defect is5.46% of
injected chemical work; numerical pressure work is0.279%. These are measured
work diagnostics, not a time-convergence result. The sigma0-unit h1 control
is running separately; the later0.1 stages retain their audit gates.

A new common-time comparison uses the same frozen library, nominal h1,
first step0.001, material, boundaries and solver tolerances. Reducing the
seed half-width from1 to0.5 changes the generated grid from3200 to3321
cells, changes the prescribed damage support, and moves the original
opening postprocessor from(0,1) to(0,0.5). MPI count also changes from1 to2.
It therefore supplies a combined geometry/grid control, not an isolated
seed-width experiment. At volume0.001 the inlet pressure increases61.18%.
Reconstructing displacement at the identical physical point(0,1) gives a
10.86% increase in2u_y; using the two different original probe positions
would give a different comparison. The four-panel labeled diagnostic
retains common-position EG pressure traces, Q2 displacement and damage.
It is included in the current45-page dossier. Neither this startup control
nor the separate fixed-seed refinement establishes merger reproduction or
a converged point-inlet pressure. See
`figure-09-h1-seed-geometry-startup-labeled.json`.
