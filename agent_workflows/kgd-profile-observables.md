# KGD crack-surface and reference-height observables

The full KGD comparison must distinguish a displacement sampled above the
crack from the crack-surface displacement. The symmetry-line displacement in
the diffuse calculation is constrained to zero. A reference-height trace is
therefore retained with its height; twice this value is not an independently
measured opening.

`kgd_elastic_trace_reference.py` supplies an independent analytical control.
It solves isotropic plane-strain elasticity above a sharp central crack with
uniform pressure p, half-length a and zero tangential traction. Let Eprime
denote the plane-strain modulus and nu the Poisson ratio. For reference
coordinates X and Y, with Y nonnegative, define

\[
s=Y-\mathrm{i}X,\qquad R=\sqrt{s^2+a^2}.
\]

Choose the root with positive real part in the upper half-plane. The vertical
displacement is

\[
u_y(X,Y)=\frac{2p}{E'}\operatorname{Re}\left[R-s+\frac{Y}{2(1-\nu)}\left(1-\frac{s}{R}\right)\right].
\]

For the upper surface inside the crack this gives

\[
u_y(X,0)=\frac{2p}{E'}\sqrt{a^2-X^2}.
\]

The full opening is twice the upper-surface displacement. The crack-volume
integral per unit out-of-plane thickness is 2 pi p a squared divided by
Eprime. The upper-half-plane Fourier solution multiplies the surface
transform by exp(-abs(k)Y) times (1+abs(k)Y/[2(1-nu)]). Its inverse gives
the displayed expression. The code also evaluates horizontal displacement,
the displacement gradient and the stresses.

The reference passes surface displacement and traction, closed-ligament
displacement, zero surface shear, crack volume, numerical gradient and
stress-divergence checks. Independent exponentially damped Fourier inversion
agrees with the closed form within 7.80e-12 in the stated normalization.
The largest normalized stress-divergence defect is 4.05e-11 against 1e-8.
Evidence: `KGD-elastic-height-trace-reference-r1.json` in
`validation/evidence/reference-model/`.

At nu=0.25, a/ell0=25 and Y/ell0=2, the analytical trace is 2.77 percent
below the surface displacement at X=0 and 7.35 percent below it at X/a=0.9.
At X/a=0.99 it is 31.6 percent above the surface value. The sign change and
the nonzero trace beyond the sharp tip are properties of this elastic field.
They are not errors measured in a diffuse-fracture computation. The labeled
four-panel diagnostic is
`build/reference-model/wilson-landis/KGD-elastic-sampling-height-panels-r1/kgd-elastic-sampling-height.pdf`.
Its render receipt is separate from the canonical manuscript bindings.

`compare_completed_kgd_observables.py` requires the completed execution,
original mass/work/admissibility checks and the qualified graded-core profile
extraction. It retains the published pressure and length curves separately
from the inviscid analytical reference. Published source values are
interpolated only within their recorded abscissa range; saved solution fields
are not interpolated. The pressure comparison uses the actual inlet pressure
and all overlapping saved states. Length comparisons retain each damage
threshold. Missing target lengths remain unavailable.

At attained stages, the analytical displacement is evaluated at each recorded
reference height and at the same injected volume. The analytical half-length
and uniform pressure are recorded separately from the computed own-tip length.
This is an elastic reference for the toughness regime. It is not a solution
for a viscous crack with nonuniform pressure or for a permeable matrix.
Physical crack-surface opening agreement remains unavailable until the sides
are independently identified. The finite-deformation opening and actual
normal-spacing measurements required by GOAL item 9 remain separate.

The startup control exercises both an attained threshold length and an
unavailable length25. All default25/50/75 targets and the published pressure
range remain unavailable at its comparison time2e-5. These reader controls
do not establish propagation, source-figure agreement or convergence. Full
comparison is queued behind the full trajectory and its original physical
audits; it cannot turn a missing stage into a verified result.
