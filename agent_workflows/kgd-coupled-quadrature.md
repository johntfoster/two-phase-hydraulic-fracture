# KGD quadrature diagnostic, 11 December 2026

The matched benchmark retains the finite material, explicit zero fully damaged
grain compliance and the published Wilson–Landis flow correction. Pressure is
EG and displacement is quadratic. These single-water controls have constant
saturation and zero saturation entropy diffusion.

The production `FIFTH` Gauss rule has three sites per coordinate. In the
qualified coarse endpoint of the 0.005 timestep history, none of its sites
samples normal compression in the first row behind the half-damage tip.
Five-point and twelve-point rules sample normal compression in 37 of the
40 selected cells. The first symmetry-edge normal gradient changes sign
at 0.897938 of the reference row height, beyond the final three-point site
at 0.887298. This displacement trace is not a physical crack aperture.
Evidence: `KGD-first-row-production-rule-coverage-r1.json`.

A separate coupled test advances the same accepted coarse state from
normalized volume 0.2727430834960937 to 0.2927430834960937. Both controls use
the previously qualified saved-state predictor adapter. It imports the
known three-point endpoint only as a Newton guess; old fields are unchanged.
The three-point case reproduces the accepted solution with zero Newton
updates. Changing only the Gauss rule to five points converges in five
updates. Both actual initial primary fields and scalars are exact, and both
new native checkpoints decode exactly.

The five-point pressure is 0.148973067311, compared with 0.148891152470 for
three points: a relative increase of 0.0550166%. The half-damage length changes
from 19.8007508 to 19.7874576, or −0.0671346%. Relative L2 changes in the
unloaded-reference displacement traces at heights 0.5, 1 and 2 are 0.123180%,
0.108408% and 0.0925848%. These are reference-height traces, not identified
crack surfaces. Evidence: `KGD-coarse-coupled-quadrature-step-r1-comparison.json`.

Each control passes six independent physical checks at its declared Gauss
rule. The mass and work auditor reuses the original balance and weak-work
formulas, selects the byte-exact loaded initial state and integrates at the
actual rule. Continuous pressure cancels symbolically on shared faces.
Endpoint damage-constraint work is included at the unchanged relative gate
2e-6. Mass rate defects are below 1.61e-13 in the comparison normalization;
corrected relative work defects are below 1.25e-11. The original preparation
and object-registration failures remain preserved separately.

The fixed-field compression integral has a measurable integration error.
Its effect on pressure over this single interval is much smaller than the
several-percent published-curve discrepancy. This test does not bound the
accumulated effect of a quadrature-refined loading history, establish an
asymptotic quadrature rate or identify the cause of the late pressure gap.
The old history is a three-point history. Full-history quadrature and later
spatial convergence remain outstanding. No production rule is changed by
this diagnostic, and physical-viscosity opening verification remains separate.
