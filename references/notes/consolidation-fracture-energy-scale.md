# Fracture-energy scale in the consolidation diagnostic

The active manuscript retains fracture energy per current solid volume and
the spatial damage gradient. Its Wilson–Landis reduction in
`eq:ct-native-wl-scaling` takes pressure proportional to the small deformation
amplitude and constituent fracture energy proportional to its square. At
fixed fracture energy, the finite model retains a mechanical contribution
from the damage-gradient metric. The manuscript states this qualification
immediately after `eq:ct-reference-wl-parameter-map`.

The surface profile makes this contribution easy to measure. For one solid,
at F=I, d=1, and reference gradient -n/(2 ell0), the mineral-volume root is
one. The spatial-gradient part of the reference stress is

\[
 -\nabla_X d\otimes
   \left(\phi_{s0}G_{cs}(2\ell_0)\nabla_X d\right)
 =-\frac{\phi_{s0}G_{cs}}{2\ell_0}\,\mathbf n\otimes\mathbf n.
\]

This follows from `eq:active-constituent-piola` and is implemented by the
outer-product term in `ADReferenceDamageEnergy`. The stress vanishes relative
to an O(eta) pressure when G_cs=O(eta squared). Wilson–Landis Eq. (2.52)
uses the reference damage-gradient norm in its reference-volume fracture
term; their displayed aggregate stress, Eq. (2.58), has no corresponding
gradient-metric term. Their original source is retained under
`references/pdfs/`; the local research text identifies these equations on
journal pages 273–274.

In the new diagnostic, phi_s0=0.9, ell0=1 and p0=1e-4. Taking G_cs=1e-4
therefore gives an undeformed surface stress scale equal to 45% of p0.
Taking G_cs=1e-8 gives 0.0045%. These are undeformed local scale estimates,
not evaluated loaded boundary tractions. Each run equilibrates its own
initial deformation and pressure with the full finite energy, including the
fracture term; neither replaces that term with the source's reference metric.

The 1e-4 and 1e-8 runs measure this sensitivity. Section 4.2 does not provide
the constituent fracture energy for the consolidation figure, so neither
choice is claimed to match an unreported source value. A coupled pressure
and fracture-energy amplitude sweep is needed to demonstrate the stated
small-opening limit for this boundary-layer calculation. The explicit
negative-X reservoir, flow trace convention and listed-fluid-compressibility
inconsistency remain separate comparison requirements.
