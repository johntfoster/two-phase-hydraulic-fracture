# Joint limit with vanishing undrained stiffness correction

The zero-storage and zero-Biot-coefficient limits require a relative-rate
condition when the comparison includes sealed compression. This is a choice
of benchmark material data within the existing finite energy. The data remain
constant during each calculation. The accepted eta=0.01 KGD calibration is
unchanged.

The authority is `eq:ct-reference-damaged-tangents` and the intact mineral
law in `sections/coupled_theory.tex`. Take one incompressible fluid, intact
material, zero crack-gradient energy and no capillary energy. Define the
initial porosity and fixed-deformation storage by

\[
\varphi_0=1-\phi_{s0},\qquad B_0=1-K/K_s,\qquad S_p=(B_0-\varphi_0)/K_s.
\]

The existing mineral equation becomes

\[
\phi_{s0}\ln\bar J+S_p p\bar J-(K/K_s)\ln J=0.
\]

For sealed reference water volume, the volume constraint gives

\[
J-\phi_{s0}\bar J=\varphi_0,\qquad \bar J=(J-\varphi_0)/\phi_{s0}.
\]

Substitution gives the exact finite pressure

\[
p=\frac{(K/K_s)\ln J-\phi_{s0}\ln\bar J}{S_p\bar J}.
\]

The mean total Cauchy stress follows from the same pressure potential:

\[
\frac{\operatorname{tr}\boldsymbol\sigma}{3}=\frac{K\ln J+(K/K_s)p\bar J}{J}-p.
\]

At fixed material data, linearization gives the familiar sealed response

\[
p=-\frac{B_0}{S_p}\operatorname{tr}\boldsymbol\varepsilon,\qquad K_u=K+\frac{B_0^2}{S_p}.
\]

Thus vanishing B0 and storage alone do not remove the undrained stiffness
correction. Requiring B0 squared divided by storage to vanish removes that
correction. The separate bounded-pressure potential limit in
`joint-impermeable-benchmark-limit.md` remains valid under its stated
assumption that p/eta is bounded. It is not uniform over sealed loading.
For its porosity proportional to sqrt(eta) and storage proportional to eta,
B0 squared divided by storage tends to a positive constant. Under sealed
compression, p/eta then grows as eta to the power minus one-half.

For future material-limit comparisons that include sealed loading, keep the
ratio b=B0/varphi0 fixed at its qualified baseline value and set

\[
\varphi_0=c_\phi\sqrt\eta,\qquad B_0=b\varphi_0,\qquad K_s=\frac K{1-B_0},\qquad S_p=\frac{(b-1)\varphi_0(1-b\varphi_0)}{K}.
\]

Here b is greater than one and b varphi0 is less than one. The original
positive mineral-volume penalty is retained at every finite eta. This path
has

\[
K_u-K=\frac{Kb^2\varphi_0}{(b-1)(1-b\varphi_0)}\longrightarrow0,\qquad \frac{B_0}{S_p}=\frac{Kb}{(b-1)(1-b\varphi_0)}.
\]

The normalized sealed pressure therefore stays bounded for strains of order
eta, while the stiffness correction vanishes with sqrt(eta). The bounded
normalized-pressure energy and fluid-volume reductions have the same leading
sqrt(eta) material corrections. These constitutive statements do not supply
uniform bounds for a growing crack or simultaneous mesh refinement.

`check_joint_undrained_limit.py` evaluates both paths at 70 decimal digits,
with compression and extension at seven scales from1e-2 to1e-8. Its exact
finite mineral pressure and stress reproduce the linear undrained tangent.
For the calibrated old path, the limiting Ku is0.7251007264 rather than the
drained K=0.625. The revised path tends to0.625. All sampled pore fractions
are positive. The evidence is
`validation/evidence/reference-model/KGD-joint-material-undrained-limit-r1.json`.
Compiled sealed-path material checks are separate from this analytical check.

At eta=0.005 the revised data are approximately varphi0=0.0007071067812,
B0=0.0007115261986, Ks=0.6254450205 and storage7.066036562e-6. The already
running eta=0.005 trial instead uses storage4.994968750e-6. Preserve its
inputs and evidence as a conditional bounded-pressure path comparison; do
not relabel it as this revised path or as general sealed-limit verification.
Its baseline at eta=0.01 is common to both paths, so the main full KGD run
does not change. A new revised-path scale requires fresh preparation and
coupled qualification before any propagation or convergence claim.

The Wilson--Landis comparison keeps explicit beta_s=0 and the published
apparent-viscosity correction. The physical opening studies keep physical
grain compliance and viscosities and their separate approximately-eight
versus-finer current-opening gate. Neither path closes that gate. Include
the sealed stiffness condition and the scope of any parameter-path results
in the manuscript before final scientific acceptance.
