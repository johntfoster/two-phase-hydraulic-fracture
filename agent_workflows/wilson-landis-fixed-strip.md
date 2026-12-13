# Current one-solid fixed-strip comparisons

The active Figure2/3 entry point is
`validation/reference_model/wilson_landis/fixed_strip_explicit_grain.py`.
It uses the separately built finite-compliance app, the one-solid interface and
explicit beta_s=0. The original two-slot generator remains unchanged as a
source template; an exact reverse-input check limits the physical input port
to one-solid vectors and required compliance. The flow option is the named
legacy relative-volume-flux-gradient benchmark with its published correction.
Pressure gradient, deformation and damage are prescribed. This flow-only
reduction introduces no alternative production pressure/saturation method;
production remains centered conservative EG/EV with quadratic displacement.

The journal source is Wilson–Landis PDF pages15–17, especially Eqs4.1,4.5 and
Figs2–3. Appendix C, PDF pages25–26, supplies the smooth correction. The cutoff
relation is lambda_c=1+2sqrt(Gc/(E ell0)); retain its radical. Figure2 does not
tabulate the numerical material group for that cutoff. Its source plot spans
approximately±10ell0. The early profile output sampled only±4ell0;
`sample_full_fixed_strip.py` extends the output endpoints and sample count in
fresh decks, while checking that every physical input byte remains unchanged.

Fresh execution receipts are:

- `explicit-grain-WL-fixed-strip-smoke-r1`: two controls.
- `explicit-grain-WL-fixed-strip-full-profiles-r1`: two full-window profiles.
- `explicit-grain-WL-fixed-strip-sweep-r1`:78 corrected/uncorrected aperture cases.

All loaded libraries are observed per process. The generated decks retain the
finite material and fixed-field source choices. The two profile cases use
h/ell0=.25, a/ell0=.01/2, kappa/ell0²=.001 and selected cutoff1.002. The sweep
uses h/ell0=.5/.25/.125, permeability ratio1e-14 and selected cutoff1.0001.
These reconstruction choices remain explicit and are not inferred uniquely
from the published caption.

`verify_explicit_grain_fixed_strip.py` independently assembles the Q2 operator
in `eq:wl-fixed-strip-weak` with the executed three-point quadrature. The82-case
receipt `explicit-grain-WL-fixed-strip-independent-operator-r1` passes the
fixed1e-8 relative flux/profile gates: maximum integrated-flux error8.55e-12,
maximum sampled-profile error5.35e-11. This is independent flow implementation
evidence, not a coupled solid or propagation test.

The labeled two-page comparison is
`build/reference-model/wilson-landis/explicit-grain-WL-figures02-03-labeled-r1.pdf`.
Its source-bound receipt and CSV retain every sampled discrepancy. All72
nonzero-aperture Figure3 points lie within digitized half-stroke widths.
Median relative errors range0.29–0.64% across the six series; maximum20.5%.
Stroke overlap is not an exact-solution or convergence certificate.

Figure2 retains substantial differences: peak-normalized maximum errors81.0%
(closed) and12.0% (open), with relative L2 errors74.9% and7.13%. The independent
operator reproduces the application. A separate closed-profile-only cutoff
fit gives1.04240 but still leaves40.6% peak-normalized maximum error; the open
profile is held out. See `explicit-grain-WL-figure2-cutoff-identification-r1`.
This is parameter-reconstruction sensitivity, not source identification or
validation. Do not substitute this fitted cutoff into the active physical
closure or the separately specified KGD figures.

The results and labeled figures enter `sections/wl_fixed_strip_checks.tex`.
The required KGD propagation histories, further figures, current-opening
resolution and final scientific/editorial acceptance remain outstanding.


`explicit-grain-WL-figure2-drag-cutoff-identification-r1` extends the closed-
profile reconstruction to the source's exponents4,6,8 in Eq2.62. The new
independent reference replays18 exponent4 controls exactly before fitting.
The corresponding fitted cutoffs are1.04240,1.01920,1.01083, with closed-profile
peak-normalized maximum errors40.6%,42.4%,52.0%. The open profile remains a
holdout. None recovers Figure2. These parameter sensitivities neither identify
the published input nor verify the new exponents in the compiled strip.
No fitted data are adopted in physical or KGD inputs.
