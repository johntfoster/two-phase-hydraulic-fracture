# Current one-solid diffuse-surface consolidation

The source is Wilson–Landis journal page281, PDFpage18, Eq4.8 and Fig4.
Panels(a,b) show the sharp and diffuse geometries; both numerical result
families appear in(c,d). The earlier explicit-surface comparison's r1 footer
misidentified the diffuse curves as panels(a,b). Its source-bound correction
is `figure4-panel-description-correction-r1.json`; the r2 plot preserves every
numerical comparison and corrects only those labels. Old artifacts remain.

`reservoir_explicit_grain.py` adapts the preserved finite-material reservoir
generator to one solid and explicit beta_s=0, with an exact reverse-input
check. It uses the current finite-compliance app and the named legacy
relative-flux-gradient shear with the printed one-third bulk correction.
Pressure is centered EG, motion/flux are Q2 and damage Q1. Saturation is
fixed absent gas, so the artificial saturation-diffusion operator vanishes.
This is not an independent upwind method or an alternative solid material.

The negative-X region on the same mesh has prescribed pressure p0 and full
damage; its constant pressure enrichment is constrained to zero. Solid motion
is extended constantly from the unknown interface motion by nodal equality
penalties. Damage evolves irreversibly in positive X. Pressure and damage
constraint reactions supply the reservoir. Audit the unconstrained solid
inventory separately; do not claim conservation of a closed reservoir.
The extra width, motion extension and material choices remain assumptions.
The calibration retains compressible water to match the source's listed
Biot data, intrinsic toughness1e-8, p0/G=1e-4 and reservoir width10ell0.
The retained generator applies no aperture-based viscosity multiplier in
this consolidation fixture. The published correction remains in the separate
matched crack-flow benchmarks that require it.

`verify_explicit_reservoir_fields.py` uses the independent current scalar
energy with explicit beta_s=0 and retains all prior solid-cell inventory,
motion and prescribed-state gates. The80-cell/12-step smoke case passes:
cell mass-rate defect1.51e-14, global solid-water defect1.39e-13, compiled
inventory difference7.82e-14, exactly prescribed pressure/enrichment/damage,
and reservoir motion differences below1.74e-18. Omitting the interior pressure
penalty produces1.60e-5, above the unchanged1e-8 cell gate.

Fresh matched80/12 controls double reservoir width to20 or motion penalty
to10. Both pass their independent field gates and the existing1e-8 normalized
observable gate. Settlement differences are exactly zero, and pressure
differences are1.01e-14. Their receipt is
`explicit-grain-WL-reservoir-coarse-controls-r1.json`. Joint400/80,800/160,
1600/320 refinements complete with independent field audits in
`explicit-grain-WL-reservoir-refinements-r1`. The additional800/320 control
also passes. At fixed800 cells the normalized settlement/pressure changes
are0.001457/0.004692; at fixed320 steps the800-to1600-cell changes are
0.00008935/0.000007170. The spatial pair has an identical time sequence.
The published cell widthell0/4 corresponds to800 positive-X cells. Require
actual execution and each independent ledger before adopting its curve.
`plot_explicit_reservoir.py` compares digitized diffuse-surface strokes without
fitting. The initial80/12 plot is a coarse diagnostic, not recovered source
agreement. Propagating KGD, actual opening resolution and physical two-fluid
fracture remain separate outstanding gates.

The selected unit permeability and viscosity also specify the damaged-layer
shear group. Holding their ratio fixed preserves the intact Biot diffusivity,
while the benchmark drag is proportional to viscosity/permeability and its
gradient resistance is proportional to viscosity. The sensitivity adapter
changes just those two input values in the same current one-solid fixture.
Its first import failure precedes MOOSE and is preserved separately. The
corrected unit parity control has identical input bytes and saved fields,
and its parameterized mass reader passes. Reducing both coefficients to1e-4
on400/80 passes the independent ledger with identical initial equilibrium.
Maximum normalized changes over the computed history are0.001427 in
settlement and1.271e-6 in far-boundary pressure. These are a coefficient
sensitivity at that resolution, not source-parameter identification.

`compare_reservoir_shear_group_r3.py` labels source Figure4(c,d), shows the
published time window in its upper panels and the complete computed time
window in its difference panels. The earlier r2 display cropped the earliest
settlement effect; its unchanged numerical results and preserved plot are
bound in `reservoir-shear-group-full-time-window-correction-r1`. Digitized
half-stroke intervals are plotting bounds, not statistical confidence or
spatial/temporal convergence bounds. The source-comparison assumptions also
include the explicitly chosen degradation parameter a=1.01.
