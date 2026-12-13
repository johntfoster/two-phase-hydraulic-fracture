# A local representative for the sealed-water EG pressure

This is a numerical control of the existing pressure space. It does not change
the material, mass balance, centered facet flux or pressure penalty. The current
production inputs retain their mean-enrichment multiplier until the control
passes the same physical-field, phase-mass and work gates.

Write the pressure as $p_h=p_c+p_0$, where $p_c$ is continuous linear and
$p_0$ is cellwise constant. A global constant belongs to both component spaces.
The replacement $p_c\mapsto p_c-C$, $p_0\mapsto p_0+C$ leaves $p_h$, its
element gradients and its facet jumps unchanged. The material sees their sum.
The parent pressure penalty uses the enrichment jump, which also stays fixed.

For a sealed problem without an essential condition on physical pressure,
choose a mesh vertex $A$ and require $p_c(A)=0$. Every original pressure has
exactly one such representative: take $C=p_c(A)$. The continuous test space
vanishing at $A$, together with the complete cellwise-constant test space,
still spans the original EG test space. In particular, subtracting the value
of an arbitrary continuous test at $A$ leaves a continuous test vanishing
there, and its removed constant is an available cell test.

The summed continuous mass tests and summed cell mass tests both test the
physical balance with one. Their residuals agree because shared interior
fluxes cancel. Replacing one continuous row by the representative condition
therefore preserves the omitted physical row as a linear combination of the
retained rows. All original cell mass rows remain explicitly present.

The control removes the pressure scalar variable, its cell multiplier term
and its mean-enrichment scalar equation. A Dirichlet condition on the
continuous pressure component at the corner fixes the representative.
It is not a zero condition on reconstructed physical pressure: at that
corner the enrichment can carry nonzero physical pressure. A postprocessor
named `pressure_gauge` reports zero, explicitly identifying the absence of
an added multiplier body term for the unchanged physical mass/work readers.
The mean enrichment is still reported and may be nonzero.

Acceptance requires equal reconstructed pressures and gradients, displacement,
damage and fluid velocity at the existing field gate. Raw pressure components
are compared modulo their documented opposite global shifts. Independent
cell/global mass and complete work gates retain their existing thresholds.
Saturation is fixed in this water control. No saturation-bound or capillary
extension is adopted by this test, and native states with different unknown
sets must not be interchanged.
