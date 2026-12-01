# Final independent review of notation and scientific claims

Verified snapshot `6007ca0ff5ced7fea824d33ca2bc6ce14371fbece4cd3945d3208a6c26ca40cc`. The manifest digest matches the declared identifier, all 56 payload digests match, and the directory contains no unlisted payloads. The 18 parent files also match the checksums for revision `b0610a4f520de54bd164d345e6654a8b206ba376`.

## Required findings

None.

## Verified claims

- CF-FC01. The solid-energy shear probe at `sections/crack_flow.tex:14–61` preserves the mass-specific energy normalization. A simple shear about the identity leaves the determinant and the grain-compression term fixed. The two partial densities consequently multiply the constituent shear curvatures directly. Subtracting each residual curvature and normalizing gives the displayed common quadratic weight with a positive denominator. The text identifies the transport interpretation of that curvature as a constitutive assumption.
- CF-FC02. The drag coefficient at `sections/crack_flow.tex:65–105` matches the parent `fluid_phase_interaction_law` after substituting the parent relative mass flux. Under a superposed rigid motion the relative velocity transforms homogeneously, and the additive spin in the fluid velocity gradient drops out of the symmetric rate. The viscous qualifier preserves the definition of reversible material stress in the parent's `multicomponent_solids.tex:2250–2302`.
- CF-FC03. Differentiating the rate potential gives one stress term against the fluid variation gradient and a fraction-gradient term against the fluid–skeleton relative variation. Their signs in `sections/crack_flow.tex:106–161` follow from the negative rate derivative. The two fraction-gradient forces cancel in the summed momentum balance. Contracting them with the two phase velocities yields the relative-velocity work needed to recover the squared rate at lines 163–201. The resulting positive heating contribution is consistent with the total-energy and interphase bookkeeping in the parent's `MC_interaction_energy_conservation`.
- CF-FC04. The continuum claims at `sections/crack_flow.tex:203–236` keep the smooth single-fluid, negligible inertia and conversion, and infinite fluid bulk modulus limits explicit. With a stationary channel and zero axial gravity, the stated no-slip parabolic profile integrates to the coefficient in the displayed cubic law. The physical aperture and diffuse-band width have distinct roles in that verification. `sections/verification.tex:10–14` limits the spatial numerical evidence to the drag-only formulation. The frozen PDF renders the limiting assumptions and verification scope on pages 14 and 15.

## Optional editorial note

- CF-FC05. At `sections/crack_flow.tex:65–80`, describing the integrand as a rate-potential density and the integral as the bulk rate potential would distinguish the local and integrated quantities in the prose. The display makes the measure and the intended variation clear.

ACCEPT
