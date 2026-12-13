# Pressure-gap diagnostic and loaded damage width

The current matched benchmark is already at small measured deformation and
uses zero fully damaged grain compliance. Its8.31% late pressure discrepancy
remains unresolved. The following diagnostics narrow the next refinement
check; they do not change the theory, nominal toughness, target definition or
canonical manuscript comparison.

At normalized injected volume2.51002, the inlet pressure differs from its
mean over the first80% of the damage-contour length by2.4163e-7 of the inlet
value. Total modeled fluid heating is5.0136e-7 of source power, and numerical
pressure work is8.6102e-11 of source power. These measurements cover the
qualified coarse history and its matched benchmark flow closure. They make
longitudinal pressure loss an unlikely explanation for an8% pressure excess.

The fracture-energy component per measured contour length is1.21804 times
nominal Gc at that endpoint. This is a stored surface-energy diagnostic,
not a measured critical energy release rate. At the middle of the wake,
damage stays close to one at the first off-axis node. Its subsequent tail
resembles an unloaded exponential shifted away from the centerline.

For a one-dimensional reference profile, let d=1 for0<=y<=b and
d=exp(-(y-b)/ell_s) for y>b. With an identity deformation and unit mineral
volume, its two-sided energy per reference crack length is

    E_line/Gc = integral_0^infinity (d^2/ell_s + ell_s*d_y^2) dy = 1+b/ell_s.

The analytic controls check b=0,0.2 and0.5 independently by quadrature.
This profile is an explanatory comparison, not an additional material model
or an aperture definition. The tail offset is obtained from
y+ell_s*log(d(y)/d(0)), taking the median at y=1,2,3,4 at x=0.5a.
The following values use reference units with ell_0=1, ell_s=2 and h=0.5.

| Half-damage contour length a | Measured median tail offset | Energy-equivalent unit-peak offset | Actual fracture-energy ratio |
| ---: | ---: | ---: | ---: |
|24.8173|0.34104|0.34720|1.17360|
|49.9079|0.41212|0.40899|1.20449|
|75.0202|0.43865|0.43473|1.21736|
|77.7878|0.44058|0.43607|1.21804|

The energy-equivalent offset is ell_s times the ratio's excess above one.
It uses the full reference-volume energy integral, whereas the tail offset
uses local damage samples. Their close agreement supports a widened-profile
description. It does not establish that mesh spacing causes that width.
Both are damage-energy quantities, separate from physical opening and actual
deformed normal element spacing required by GOAL.md item9.

At the late endpoint, the sampled elastic-displacement difference is3.79%
when the reference uses actual inlet pressure and the half-damage length.
Using the measured three-quarter-damage contour changes it to2.43%. The
unloaded exponential-tail hypothesis a-ell_s*log(2) changes it to1.28%.
These are diagnostic reference choices. They leave the original pressure
history and half-damage target selection unchanged and establish no physical
tip or opening. An improved diagnostic comparison is not a validation pass.

The discriminating mesh check is the corrected r2 exact-history replay,
followed by `KGD-matched-mesh-comparison-r2.json` and
`KGD-matched-mesh-damage-wakes-r2.json`. Compare the same stages and recorded
stations, retaining each mesh's own tip. Report the fine/coarse tail-offset
ratio, b/h on both meshes, the independently measured deformed spacing,
the fracture-energy excess and the pressure change. A width proportional
to h would support a discrete-band explanation; a fixed physical width
under refinement would contradict that explanation. Two meshes give a trend,
not a convergence rate. The early0.09002 comparison cannot by itself settle
the later length75 result. Later matched profiles remain necessary.

Reference-model evidence is `KGD-loaded-damage-width-hypothesis-r1.json`,
`KGD-three-target-pressure-damage-energy-r1.json`,
`KGD-three-target-elastic-compliance-r1.json` and
`KGD-three-target-elastic-contour-sensitivity-r1.json`.
The separately rendered, visually inspected PDF is
`build/reference-model/wilson-landis/KGD-loaded-damage-width-diagnostic-r1.pdf`.
In its energy panel, L is the full contour length2a. It has no canonical
manuscript placement. No nominal Gc is fitted or corrected.
