# Intact-side window sensitivity during growth

The original preferred quadratic fit is unavailable at all twenty selected
coarse-water sections. Retain those failures. The alternative fits do not
automatically identify physical walls or define a resolved opening range.

`measure_scaled_window_opening.py` multiplies the reference normal fit
windows by a declared positive scale. It preserves the regularization length,
damage thresholds, polynomial degrees, tangent sampling width and current
geometry methods. The sample extent must cover the selected windows. For the
current regularization length of100µm, the preferred windows are350–450µm
at scale1,525–675µm at scale1.5 and700–900µm at scale2. These are distances
from the reference centerline, not physical apertures.

The unit-scale completed-history control reproduces all original opening
records exactly. Independent rotated, localized-jump controls with a common
quadratic background recover the prescribed opening within2.90e-15 for
scales1,1.5 and2. Invalid scales and an insufficient sample extent are rejected.
These controls verify measurement arithmetic rather than physical wall fits.

Use fresh output names in the verified MOOSE Python environment:

```sh
python validation/reference_model/measure_scaled_window_opening.py \
  --normal-window-scale 1.5 --mode opening --domain-gate DOMAIN \
  CASE --tip-locations CENTERLINE --state INDEX \
  --straight-horizontal-symmetry --name OPENING
```

Compare all fit degrees, thresholds and normal windows, retaining negative
values, insufficient-sample failures and missing candidates. No absolute
value, aperture floor or preferred-fit substitution is permitted. A candidate
must still pass side-selection uncertainty and mesh-refinement requirements.

The default sampling-section extent also grows to cover the larger fit
windows. Consequently, a full-window phase flux based on this enlarged
section has a different integration domain. Keep the original fixed-window
profiles for comparisons across fit families. Distinguish any later
candidate-opening integrals from those fixed-window integrals. Never use a
sampling-window width as a slit aperture or as the opening in an element
count. The physical8/finer propagation tests and all mass/work gates remain
outstanding until their own evidence passes.
