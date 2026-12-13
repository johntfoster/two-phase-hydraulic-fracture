# Damage wake in the audited KGD benchmark

The pressure loss along the crack is negligible at the latest audited state,
while its damage-regularization energy per half-damage contour length is
1.21438 times the nominal surface energy. This ratio is a field diagnostic,
not a measured critical energy release rate. No toughness is recalibrated.

`KGD-main-damage-energy-partition-r1.json` separates the actual reference
energy in `eq:ct-fracture-density`. At normalized volume 2.03460984375 and
half-damage contour length 67.9023, the terms normalized by nominal surface
energy times contour length are:

| Contribution | Measured | Straight unloaded unit-peak 1D profile |
| --- | ---: | ---: |
| Local damage term | 0.718749 | 0.5 |
| Along-crack spatial gradient | 0.007021 | 0 |
| Transverse spatial gradient | 0.488605 | 0.5 |

The excess is principally in the local term. About 81.18% of the energy lies
in cells whose reference centers are behind 0.8 times the contour tip. Only
2.21% lies above the rectangular core height of 4. Region assignments are
by reference cell center; the sum covers every bulk cell. Both quadrature
orders recover the earlier total, and the component densities sum to the
same previously verified integrand. The reference integral has no extra
Jacobian factor.

At the middle of the wake, damage is 1 on the symmetry line, 0.989084 at
the first off-axis node y=0.5, 0.767553 at y=1 and 0.460343 at y=2. The
unloaded exponential with ell=2 has values 0.778801, 0.606531 and 0.367879
at those off-axis positions. The loaded wake is wider. Its first off-axis
value rises from 0.969613 near contour length25 to 0.989084 near length68.
These are damage profiles; they identify neither physical crack walls nor
a hydraulic aperture.

The 1D uniform-Q1 minimum provides a separate integration control. Its exact
semi-infinite energy ratio is sqrt(1+h²/(12ell²)): 1.002601 for h=0.5 and
1.000417 for h=0.2, with ell=2. The finite-domain discrete minimizers reproduce
these values. This small interpolation error does not account for the wider
coupled wake by itself. The coupled fracture includes mechanical and pressure
work and need not minimize the surface-energy component alone.

The interpretation is recorded in `KGD-main-damage-wake-interpretation-r1.json`.
Its optional strip-tail estimates explicitly assume an exponential continuation
outside the sampled rectangular core. They do not replace the full bulk energy
integral. The next discriminating comparison is the damage wake on the two
meshes with identical accepted loading histories, followed by later matched
KGD stages. Attribution of the pressure gap and mesh convergence remain open.
