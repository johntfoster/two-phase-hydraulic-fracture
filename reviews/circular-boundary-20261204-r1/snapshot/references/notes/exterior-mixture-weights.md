# Exterior coefficients and the parent mixture rules

The source is the exact pinned multicomponent parent at revision
`b0610a4f520de54bd164d345e6654a8b206ba376`. The phase intrinsic/partial
stress relation and Biot aggregation are in
`references/parent-theory/sections/multicomponent_solids.tex`, especially
`eq:MC_phase_biot_split`, `eq:MC_solid_biot_rollup_definition` and
`eq:MC_solid_biot_rollup_coefficient`. The additive component relations,
including their intrinsic component-volume factors, are in
`eq:MC_additive_component_stress` and `eq:MC_additive_biot_mixture_rule`.
A and B here are distinct single-component solid phases sharing motion;
there is no remaining component sum inside either phase.

The parent's partial effective stress is phase fraction times intrinsic
phase effective stress. At an intact stress-free zero-pressure reference
state, the total tangent is the sum of intrinsic phase tangents weighted by
actual phase volumes. The aggregate Biot coefficient is one minus the sum
of the phase-volume-weighted intrinsic complements. Fluids therefore enter
through their volume fraction as well: `B = phi_g+phi_w+sum(phi_s*bar_B_s)`.
This is the parent's aggregation applied to the active constitutive law,
not an additional averaging law for the fracture model.

The active reference-model G/K data are per calibration reference mixture
volume. Intrinsic phase tangents are therefore G/phi_s0 and K/phi_s0; the
intrinsic Biot complement is K/(phi_s0 K_s), with material selection for
each solid. Only when actual reference fractions equal calibration fractions
do these factors cancel into bare sums of the reference-normalized G/K.
Those bare sums are not valid for unweighted intrinsic phase inputs or
changed reference masses. The single-solid normalization and B0=1-K/K_s
remain unchanged.

The manuscript now gives the parent's weighted phase aggregation explicitly,
then the calibrated exterior tangent and the normalization conversion.
`exterior_phase_properties.py` implements that conversion with explicit
actual fractions. Its material-reference check compares the weighted
coefficients to independent scalar-energy stress tangents for three
compositions and changed phase masses, tests identical-phase splitting,
and checks that existing calibrated exterior data are recovered. The
boundary implementation accepts the resulting aggregate constants; it does
not introduce another mixture rule or change the finite material law.

The earlier unweighted-looking presentation is archived under
`.archive/20261203-previous-work/exterior-before-explicit-parent-weights/`.
Its interpretation required already weighted calibration-volume data.
The explicit parent form also handles changed masses, for which direct
sums of calibration parameters give the wrong exterior coefficients.
