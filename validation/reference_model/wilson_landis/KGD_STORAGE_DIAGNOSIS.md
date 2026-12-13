# Matrix storage in the current KGD prefixes

The frozen toughness prefix does not yet reproduce impermeable KGD. At scaled
injected volume 0.0817463, 91.7437% of the injected water increment lies in
initially intact cells, 7.7611% in initially damaged cells and 0.4951% in the
remaining transition cells. These fixed initial-damage sets locate inventory;
they do not define physical crack surfaces or crack volume.

The far-intact subset, with corner damage below 1e-6 in both exported states,
contains 89.5263% of the injected water. Its solved inventory increment is
0.000182961009970. An independent integration of the small-strain relation

\[
\Delta m_w/\rho_{w0}=B\,\operatorname{div}_X\Delta u+c\,\Delta p
\]

gives 0.000182961010314. Here the actual finite-material data give
\(B=1-K/K_s=0.01\) and
\(c=(\phi_{s0}-K/K_s)/K_s=0.014256\). The pressure contribution is
0.000181827171159 and the strain contribution is 0.000001133839155.
The summed absolute cell discrepancy divided by summed absolute inventory
is 5.53e-9. Thus the observed accumulation is consistent with poroelastic
storage in the current material. This check does not establish the sole cause
of every pressure or opening discrepancy.

At this stage the computed inlet pressure is 0.067566 times sigma0, whereas
the impermeable inviscid finite-seed reference gives 0.196095. The reference
half-length is 8.27786 ell0. The solved damage-half contour moves from
5.51653 to 5.53449 ell0; the other thresholds are retained in the evidence.
The imposed seed length is 5 ell0. Neither a threshold contour nor a trace at
a specified reference height is automatically a physical crack side.

For context, a uniformly pressurized intact matrix has an approximate storage
capacity c times its reference area. A fixed elastic slit of half-length a has
full opening volume \(2\pi a^2p/E'\). For a circular domain of radius R, their
capacity ratio is approximately \(cE'R^2/(2a^2)\). With R=160 ell0 and
a=5 ell0, this ratio is 7.30 for the current material. This estimate omits the
damage transition and nonuniform pressure; it illustrates why a small local
storage coefficient can dominate a small initial crack in a large domain.
It is not a replacement for solved mass accounting or propagation.

Wilson and Landis describe the KGD reference as an impermeable elastic domain
with an incompressible Newtonian fluid in section 4.4, journal page 282.
Their Figure 6 caption, page 283, also specifies finite kappa/ell0 squared
of 1e-12. Therefore reducing permeability further is a sensitivity study,
not a claim to have matched every printed numerical parameter. The current
finite-material calibration B=0.01 and porosity=0.001 must be distinguished
from the impermeable elastic reference. A constitutive small-strain limit
does not remove the storage associated with these particular data.

The existing low-storage control uses porosity 1e-6 and B approximately 1e-5,
giving c=1.4399856e-5 in the same finite material. Its coupled history remains
incomplete and has not demonstrated propagation or KGD agreement. Retain the
original comparison, all failed controls and the published viscosity correction.
Do not infer success of the low-storage limit from the capacity estimate.

The viscosity prefix is different: its initially intact cells have a net
inventory change of -0.0304% of injection at scaled volume 0.0461795.
The far-intact linear pressure and strain contributions nearly cancel.
The corresponding early published pressure stroke is clipped by the figure
axis and cannot supply a resolved endpoint pressure discrepancy.

Evidence:

- `validation/evidence/reference-model/KGD-priority-toughness-inventory-and-profiles-r1.json`
- `validation/evidence/reference-model/KGD-priority-toughness-matrix-storage-linearization-r1.json`
- `validation/evidence/reference-model/KGD-priority-viscosity-inventory-and-profiles-r1.json`
- `validation/evidence/reference-model/KGD-priority-viscosity-matrix-storage-linearization-r1.json`
- `validation/evidence/reference-model/KGD-priority-prefix-diagnostic-panels-r1.json`

These are partial-history diagnostics. Full phase/work audits, the complete
profiles and trajectories, mesh/time checks, and computational KGD recovery
remain outstanding. New gas-water fracture production runs remain downstream
of the single-fluid gate.
