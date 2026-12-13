# Wilson–Landis comparison status

The intrinsic-flow finite-size-source water fixture now has three audited
meshes through time 3.2. Final source-pressure changes are +23.63% then
+2.30%; the latter damage-increase change is +8.17%, and displacement is
nonmonotonic. The new adjacent-mesh page binds all three complete ledgers.
The gas-water 32-cell run completed. All six water/gas trajectories pass full
phase/cell ledgers and every saved volume/face/corner admissibility sample.
The n16 dt0.005 fixed-source-start refinement is running; no converged gas
effect or Wilson-Landis agreement follows from these separate fixtures.

A paired replay of the localized merger step isolates its nonlinear stopping
tolerance: original criteria fail the cell ledger at 6.14e-8; tighter
criteria pass at 6.60e-10 with the same 3e-8 audit limit. Initial fields agree
below 3.56e-15 and both pore checks pass. Four default generator families
remain byte-preserved. Fresh printed-trace histories with the tighter
tolerances complete through 0.1 in both compressibility-unit conventions,
with full mass/work audits and positive all-saved-time sampled pore
fractions. Maximum cell mass-rate defects are 1.86e-12 for sigma0 and
1.48e-12 for Eprime. The sigma0 stage toward0.85 failed at0.329765625;
its accepted prefix passes mass/work and sampled pore audits. These new
histories do not validate the old failed trajectory; full-range and
source-resolution comparisons remain incomplete.

The new labeled Figure 9 page uses only those audited printed-stress
histories. At volume 0.1 it gives pressure/sigma0 of 0.106058 and 0.157943,
against 0.294471 interpolated from the digitized source: -63.98% and
-46.36%. The h=2 calculations remain coarser than the source h=0.5; geometry,
compressibility and aperture assumptions remain explicit. Passing the new
ledgers does not explain this discrepancy or establish merger reproduction.

The measured merger inventory separates the two compressibility assumptions:
fluid-density change supplies 55.95% versus 0.2483% of added water mass at
volume 0.1. Compiled cell masses agree with independent reconstruction within
1.25e-16. A uniform-inlet-pressure estimate overpredicts this density term
by factors 33.07 and 10.76, showing why that estimate does not describe the
actual nonuniform fields. The saved CG and cell traces reproduce every
reported inlet pressure within 5e-18; the plotted observable includes its
enrichment. See `references/notes/merger-inventory.md` and the new labeled
inventory diagnostic page.

The stable material evaluator now passes fifteen material checks, both
smooth coupled Jacobian suites and isolated 2D/3D near-identity controls.
Independent 90-digit differentiation verifies its exponential remainder.
These are numerical evaluations of the same finite law. The first spectral
branch correction leaves the loaded sharp-crack row measurements unchanged.
The stable-remainder replay also completes: relative errors change by less
than 4.21e-13, with four confirmed library bindings and exact field restore.
No nonlinear propagation or source-figure agreement follows from the local
derivative checks. See `references/notes/newton-domain-recovery.md`.

The previous h1 queue is absent without having launched either case.
A detached replacement now uses the verified wide-increment storage
evaluator, tight tolerances, two ranks and both compressibility conventions.
The Eprime preflight is running; later stages are gated on full audits.
The source recipe's seed half-width decreases from 1 to 0.5 along with h2
to h1. This is therefore a combined mesh/seed-width sensitivity, rather than
an isolated mesh-error test. Its mass/work, pore and early-pressure results
remain pending; the source h0.5 resolution is still unmatched.

All numerical counterparts use `ADReferenceDamageEnergy`. The named
Wilson–Landis flow comparison retains its flux-gradient shear; this selects
no alternative solid law. Transport PDEs use the parent centered EG mass flux
and pressure penalty. Gas–water cases also use its entropy viscosity.
Displacement is continuous quadratic. Original source and archived runs remain
separate from the new evidence.

Paths in the table are relative to `validation/evidence/reference-model/`.
Figures are generated under `build/reference-model/wilson-landis/`.

The opt-in residual-domain recovery now passes eight known-solution
controls, including two ranks, fixed-damage VI bounds, expected rejection of
inadmissible initial states and basic-line-search failures. A benign control
is bit-identical with recovery off/on; the default coupled EG/EV Jacobian
remains below2.14e-8. These are numerical tests, not fracture verification.
A fresh data-complete Lobatto7 KGD control started from zero with only the
one solver flag changed. It is now interrupted at volume0.0001875, with
absent process handles and no terminal execution receipt. Its prefix audit
and same-law restart decision remain pending; no solver-failure verdict is
inferred from the interruption (`domain-recovery-known-solution-vi.json`).

The earlier Gauss Figure 5 length and mesh-series trajectories fail sampled pore
admissibility before their reported pressure peaks. Volume Gauss samples
remain positive, while faces/corners become negative. The a5, fine a10 and
a20 minimum pore fractions are -0.002568, -0.008320 and -0.005641. Their
reported peaks remain preserved as numerical diagnostics, not physically
validated source agreement. The additional-length and three-mesh pages now
bind these checks and label the failed states. A separate diagnostic page
shows all saved-time histories and the compressed layer near a cell edge.
The fresh a5/h0.2 Lobatto7 control starts from zero and changes only
quadrature plus a shorter end time0.25; material, mesh and loading ramp are
unchanged. It completed through load 0.25 with minimum sampled pore fraction
0.000816742 and pressure +0.4561% relative to the domain-failed Gauss prefix.
A new labeled page compares these prefixes. The fresh Lobatto9 prefix now
also passes through load 0.25, with minimum sampled pore fraction 0.000724337.
Its endpoint pressure is 0.013526% below Lobatto7, and the maximum history
pressure difference is 0.044141% of the Lobatto7 prefix peak. The new
three-rule page records these results. The Lobatto7 peak continuation now
completes with pressure reversal, damage growth and positive sampled pore
volume through load 0.625. Its peak is 0.074666% below the published LEFM
reference at a/ell0=5; no retained digitized marker exists at this length.
The new positive-peak page separates this result from the old failed Gauss
curves. Lobatto9, mesh, boundary and load-step convergence remain open.
The current-evaluator a=10 control and Lobatto9 continuation are running;
their pressure-peak and all-state admissibility verdicts remain pending. See
`references/notes/figure5-admissibility.md`.

The two old Figure 8/9 processes are absent without terminal receipts. Their
interrupted prefixes end at volumes 0.34984375 and 0.283515625. Recovery
exactly reproduces the frozen inputs and gives zero restart-field mismatch,
but exit status and original library bindings remain unknown. All saved-time
volume/face/corner checks pass with minimum pore fractions 0.098665 and
0.098719. New labeled pages show quarter-domain cell means at volume 0.1
and the available injection-pressure histories. At 0.1 the pressures are
64.1% and 46.4% below the digitized source value for the sigma0 and Eprime
compressibility-unit interpretations. The sigma0 full cell ledger failed:
maximum cell mass-rate defect6.0688e-8 exceeds3e-8. Its queue stopped before
the other prefix audit or fresh printed controls. Neither prefix reaches
merger or the later source snapshots. See
`references/notes/merger-interrupted-prefixes.md`.

The all-time corner checks reject both new Gauss controls:
minimum pore fractions -0.001152626 for three points and -0.000886925 for
six. The three-point run reached 0.001; the six-point run failed at
0.0002236328125. Both accepted-prefix mass/work audits passed, but neither
trajectory was continued.
The six-point original audit was preserved after an accidental duplicate
observer was removed; the simulation was not restarted. This operational
correction is recorded under `.agent-runtime/kgd-duplicate-observer-correction.json`.
The Lobatto7 basic preflight includes corners in constitutive evaluation and
stopped at volume 0.000189453125 after trial-domain failures. Its accepted
states have minimum sampled pore fraction 8.66645e-6. Its rule is verified
by positive polynomial moments and compiled 1D/2D integration probes. The fresh
matched backtracking control also stopped at 0.000189453125, with positive
sampled accepted states; its prefix mass/work audit passes, but continuation
failed. No failed state was transferred.
All saved accepted times, not a subset, gate its continuation. The completed
low-storage toughness backtracking run reached 0.01 but has negative corner
porosity -0.000514814, so its continuation is also stopped.

The Figure 6 Q2 seed has a measured integration/admissibility discrepancy.
At the failed h=0.2 legacy endpoint, volume/face Gauss-point pore fractions
remain positive but a sampled corner is negative. The same seed field's
retained compression energy is 4.07e-9 with three points per direction and
5.12e-7 with twelve points, whose sampled pore fractions remain positive.
Cell-mass conservation therefore does not validate its pointwise state or
integration accuracy. See `references/notes/kgd-quadrature-admissibility.md`
and `figure-06-kgd-quadrature-diagnostic-labeled.json`; the new labeled page
is in the current dossier. The coarse printed h=0.5 result also has a large
local energy quadrature discrepancy, despite positive sampled corners.

Fresh matched-source printed h=0.2 q3/q6 controls use the same frozen application
library and physical inputs. The q3 preflight solves to 0.001 and passes mass
accounting (5.17e-14 global, 9.42e-10 cell rate), but its history has negative
corner porosity at 0.00025. Its continuation was stopped by the new gate.
Both Gauss continuations are stopped as described above. Nominal time inputs are
matched, but adaptive cutbacks must be accounted for when comparing actual
histories. The large-domain printed preflight has positive sampled corners;
its existing full-range queue remains active as an integration-unresolved
comparison. No phase floor, stiffness change or constitutive alternative is
introduced by these integration controls.

The selected same-mesh Figure 4 refinements are now complete and audited:
printed 400/80, deviatoric 400/80, printed 400/160 and printed 800/160.
Published-curve differences for 800/160 are 0.005842 settlement and 0.008639 pressure
in normalized plotted units. At fixed 160 steps, the change from 400 to 800 cells
is 0.0001884 settlement and 2.84e-5 pressure. At fixed 400 cells and printed
trace, the change from 80 to 160 time steps is 0.002815 and 0.009062. Third levels
400/320 and 1600/160 have also completed with full audits. Successive temporal
changes decrease to 0.001457/0.004691, while successive spatial changes
decrease to 8.9344e-5/7.0992e-6. The 400/320 published-curve differences are
0.006214/0.012948; temporal refinement does not remove the source discrepancy.
No combined 1600/320 result is asserted. Source material,
reservoir and fluid-compressibility assumptions remain explicit.

The new single-mesh reservoir input prescribes pressure and full damage
throughout negative X, with X=0 retained as an internal interface. Its coarse
80-cell/12-step printed-stress run passed independent solid-region global and
cell mass checks (1.36e-13 and 1.51e-14). Omitting the pressure-penalty part of
the face flux produces a 1.59e-5 cell defect, so the audit distinguishes that
missing term. Reservoir pressure, enrichment and damage match their imposed
values exactly. Motion-extension defects are below 6e-17 and the reservoir
flux gradient is below 1.1e-17. The reservoir's constrained mass equations
supply reaction sources; no closed-reservoir mass balance is asserted.

Doubling reservoir width from 10 to 20, or increasing the nodal motion
equality penalty from 1 to 10, changes normalized pressure and settlement by
less than 2e-13 on the matched coarse grid. These checks are recorded in
`consolidation-reservoir-coarse-controls.json`. The initial framework
kinematic-constraint attempt accepted no step and was stopped after an
independent fixed-damage Jacobian test measured a 0.12077 relative defect.
The equality-penalty control gives 2.77e-8. Historical inputs, logs and source
are preserved in `provenance/revision-20261203/reservoir-constraint-jacobian.json`.
This numerical constraint choice changes no constitutive law.

The frozen `.agent-runtime/reservoir-consolidation-cohort` now runs printed
400-cell/80-step, deviatoric 400/80, printed 400/160 and printed 800/160
calculations, with a full cell-mass audit required before each advance. The
last spacing is the source's ell0/4. Source-unspecified reservoir width,
motion and fracture energy, the finite current-volume corrections, and the
listed fluid-compressibility inconsistency remain explicit assumptions.
This is ongoing Figure 4 refinement, not completed reproduction.

The printed 400-cell/80-step same-mesh reservoir case has completed its full
audit. Its solid-region global/cell mass defects are 4.29e-8/8.89e-14 and the
independently reconstructed inventory matches the compiled integral to
1.85e-13. The maximum normalized differences from the digitized diffuse
source curves are 0.005712 for settlement and 0.005995 for pressure; differences
from the uniform intact Biot series are 0.01262 and 0.01011. These are absolute
differences of plotted normalized quantities, not relative percentages.
See `figure-04-same-mesh-reservoir-labeled.json` and its labeled PDF. The
matched deviatoric 400/80 run has also passed. Changing only its flow trace
changes normalized settlement by at most 0.0002084 and far pressure by
2.05e-9 over the matched history. Separate temporal/spatial refinement remains
live.

The printed-stress viscosity trajectory has now completed V=0.1 and passed its
independent complete cell-mass audit: maximum global defect 2.23e-11 and cell
rate defect 7.90e-10. At that endpoint pressure is 10.02% and the seed-face
opening is 5.26% above the digitized published curve. Its new labeled partial
comparison is `figure-06-printed-viscosity-initial-transient-labeled.pdf`.
The retained deviatoric result gives 7.48% and 4.99%, respectively. The two
nominal time steps differ (0.001 versus 0.002); their difference does not
isolate the stress-trace effect. See `kgd-coarse-trace-comparison.json`.
Neither result covers the complete published volume range.

The h=0.2 legacy source-spacing trajectory terminated at V=0.05684375 after
inadmissible negative-pore-volume Newton trials and exhaustion of its minimum
time step. Its accepted prefix passed the independent mass/power audit:
global mass defect 3.12e-11 and cell rate defect 3.45e-10. It is a failed
trajectory, not a completed mesh-refinement result; no unchanged retry was
launched. The new printed-stress R400 trajectory and its gated full-range
continuation are separate fresh calculations.

`evolving_consolidation.py` adds rate-independent damage evolution to the
solid-side condensed-reservoir diagnostic. The 80-cell/12-step case completed
with water-mass defect 9.54e-13 and retained its initial damage on the lower
irreversibility bound. Independent scalar-potential variations satisfy the
bound force signs; every tested vertex is constrained, so this is not a check
of free damage equilibrium. The 400-cell/80-step case also completed, with
water-mass defect 4.29e-8 and independent KKT force defect 3.01e-16; every
tested vertex remains constrained. Its maximum normalized differences from
the Biot series are 0.04788 for settlement and 0.01011 for pressure. The new
constituent toughness is explicit sensitivity data; the source does not supply
its value for Section 4.2. A separate completed 400-cell/80-step run reduces the
constituent toughness from 1e-4 to 1e-8 at the same pressure 1e-4, to measure
finite fracture-energy stress sensitivity. Its maximum settlement difference
from the Biot series decreases to 0.01262; the pressure difference remains
0.01011. Water defect is 4.29e-8, and the independent bound-force defect is
4.03e-16. Damage remains on its irreversible lower bound. See
`figure-04-evolving-damage-diagnostic-labeled.json` and the corresponding
labeled PDF. The known small-opening scaling and the undeformed surface
stress estimate are explained in
`references/notes/consolidation-fracture-energy-scale.md`. This is not a fitted
source parameter. The new same-mesh reservoir and printed-stress refinement
are recorded separately above. These runs do not replace the prescribed-profile evidence
or establish matched reproduction of Figure 4.

| Published figure | New counterpart and evidence | Remaining work or qualification |
| --- | --- | --- |
| 1: crack representation | `geometric-illustrations.json`; `figure-01-labeled.pdf` | Geometric illustration; no constitutive verification is inferred |
| 2: fixed-strip profiles | `fixed-strip-profiles.json`; `figure-02-labeled.pdf` | Prescribed mechanical state and matched flow; source-stroke comparisons remain distinct from coupled fracture |
| 3: aperture/flux | `fixed-strip.json`, `completed-benchmark-stages.json`; `figure-03-labeled.pdf` | 78 fixed-state cases; the selected small-opening cutoff and its effect remain explicit |
| 4: consolidation | `figure4-eg-explicit-comparison.json`, `figure-04-eg-explicit-diffuse-refined-labeled.json`, `diffuse-consolidation-refinement.json`, `diffuse-consolidation-sensitivity.json` | Explicit-surface refinement completed. Prescribed diffuse profile verified through 1600 cells/320 steps, with separate spatial/time and coefficient sensitivity. This holds damage fixed and condenses the reservoir. Finest differences from digitized diffuse curves: settlement 0.006156, pressure 0.012918. Listed storage is matched with compressible water because the caption's incompressibility conflicts with its listed Poisson ratios |
| 5: critical pressure | Mesh/length comparison, `figure-05-admissibility-diagnostic-labeled.json` and `figure-05-three-rule-prefix-labeled.json` | Earlier peak histories fail sampled pore admissibility. Fresh Lobatto7/9 prefixes pass through load0.25, with endpoint pressure change -0.013526%. Peak continuation is live. Resolved propagation, equilibrium, integration, boundary, load-step and length/resolution studies remain required |
| 6: hydraulic pressure/opening/length | `kgd-toughness-reference.json`, `kgd-calibration*.json`, `figure-06-viscosity-initial-transient-labeled.json`, `figure-06-completed-domain-prefixes-labeled.json`, `kgd-*-mass-power.json` | Independent inviscid reference verified. Printed-stress R40/R400 segments complete V=0.1 with phase/cell and all-saved sampled pore audits. R400 endpoint pressure is3.81% lower with nearly unchanged opening; mesh extent, steps, restart and libraries also differ. Raw digitized-center pressure differences are+10.02%/+5.83%, both within broad stroke bounds. The earlier7.48%/4.99% values refer to the deviatoric comparison. Startup source pressure is clipped. Full source range, both regimes, all degradation exponents, source boundary matching and convergence remain pending |
| 7: opening profiles | KGD solution fields | Source-time profiles and quantitative comparisons remain pending |
| 8: merging-crack contours | Interrupted-prefix comparison and failure witness | Old h2 prefixes provide volume0.1 maps with positive sampled pore fractions. The sigma0 complete cell ledger fails6.0688e-8 versus3e-8; the queue stopped. Later0.85/0.9/3.5 snapshots and fresh printed controls remain unmet |
| 9: merging injection pressure | Same interrupted-prefix comparison and digitized `fig9-merger.csv` | Available prefixes end at0.350/0.284; at0.1 pressures are64.1%/46.4% below the source for the two bulk interpretations. One cell audit failed; no merger dip or full-range reproduction is established |
| 10: cell deformation | `geometric-illustrations.json`; `figure-10-labeled.pdf` | Published Q1 geometry illustrated separately from the quadratic-displacement implementation |
| 11: orientation error | Selected source-aperture, independent discretization, periodic and mechanical-opening diagnostic receipts below | Recorded source openings have been compared; substantial geometry/orientation differences remain. Independent velocity-discretization agreement and periodicity checks do not reproduce the published curves. Matched geometry and convergence remain required |

The rendered Figures 5, 6 and 8 captions specify
`sqrt(Gc/(E ell0)) = .001`, hence `Gc/(E ell0) = 1e-6`.
Plain text extraction loses the radical. Earlier inputs retain their actual
parameters and are preserved as parameter-family diagnostics; they are not
silently relabeled as caption-matched results.

For incompressible water, the intact reference pressure storage is
`(B0 - initial_porosity)/Ks`. Its undrained bulk modulus is
`K + B0**2/storage`. The compiled calibration families verify both quantities.
Approaching zero storage at fixed Biot coefficient can stiffen the matrix
substantially. Each KGD run therefore records its actual drained and undrained
properties, phase fractions, permeability, viscosity and numerical boundary.
See `provenance/revision-20261203/kgd-undrained-calibration-audit.json`.

Current KGD continuation uses an initial porosity of 0.01 and an intact Biot
coefficient of 0.02. Its undrained plane-strain modulus is 1.01109 times the
selected drained value. The finite clamped quarter square also differs from
the published circular infinite-domain map. These differences require
quantification; the initial transient is not evidence of full figure agreement.

The pointwise-aperture trajectory at volume 0.1 passes independent mass and
power accounting (`kgd-water-t0p1-mass-power.json`): the global mass defect is
2.64e-11 and the maximum element mass-rate defect is 2.84e-10. Numerical
pressure work is 1.10% of injected work; the measured backward-Euler energy
defect is 0.173% of injected work. This verifies accounting, not source agreement.
`diagnose_kgd_heating.py` independently separates drag and shear heating at
the last accepted step. In this pointwise-aperture case, 41.9% of shear heating
occurs where the normal-stretch aperture estimate is at or below one, and 66.7%
where it is below the viscosity cutoff. Its aggregate matches the full auditor
to 1.7e-18. This identifies sensitivity to the aperture estimate; a controlled
same-volume corner-estimator trajectory now quantifies its effect: at V=.1
it reduces pressure by 70.18% and shear heating by 82.53%, and increases opening
by 27.97%. These differences compare estimator choices within the same finite
solid model. See `figure-06-aperture-estimator-t0p1-labeled.json`.

For Figure 5 at half-length 10, the coarse sampled peak is 2.88% above the
nearest digitized published marker, whose plotted half-length is 9.9792 and
normalized pressure is 0.174219. Its raster half-marker height is 0.002719;
that height is an image-extraction uncertainty, not a statistical confidence
interval. The 0.47% comparison in the table is against LEFM, not against that
published marker. Load-sampling and finite-domain effects remain unresolved.

The first source-resolution Figure 5 attempts failed before accepting a step.
The smaller-porosity/Biot KGD family accepted two steps and then failed the
minimum time-step criterion. Their exact terminal states are recorded in
`source-resolution-and-low-porosity-failures.json`; the latter's accepted
prefix has a separate mass/power audit. These failures are not refinement
evidence. The admissibility-limited broken-band attempt was deliberately stopped after
two accepted steps. Separate zero-width line-seed runs completed at h=.5 and
h=.2. The h=.1 continuation now completes with exit 0 at t=.6 and fixed-probe
damage .9841. For h=.5/.2/.1, sampled peaks exceed LEFM by
13.35%/3.89%/1.11%; the finest peak is 3.54% above the nearest published marker.
The finest native restart chain is continuous to 1.12e-15 and shows a pressure
decline after the sampled peak. `figure-05-line-seed-three-meshes-labeled.pdf`
contains the three meshes. The new a=5, h=.2 run completed with a sampled
peak 0.13885% below LEFM, followed by pressure decline and crack growth.
The a=20 source-spacing run remains live. These use basic projected Newton
search and the unchanged finite solid law. Full
length, load-sampling and infinite-boundary convergence remain open; seed
conventions are kept distinct.

Figure 7 specifies approximate crack half-lengths 25, 50 and 75 in its legend.
These are the targets for the coupled profiles. Its ordinate is upper-face
displacement, which is half of the symmetric full opening. The new
`figure-07-reference-targets-labeled.pdf` shows the extracted published curves
and an independent toughness reference at these nominal lengths. Direct
quadrature verifies the reference full volumes; this page contains no new
MOOSE profiles and does not close the coupled Figure 7 gate.

A printed-stress toughness-regime preflight uses the frozen verified library,
the finite solid law, Q2 displacement and centered EG pressure. Its audit
queue gates each native continuation on complete phase-mass and power checks.
It changes only the prescribed viscosity-rate group to the source's toughness
value. Full source-range, domain, mesh and exponent checks remain open.

The default-workspace toughness diagnostic was stopped after four accepted
tiny steps following repeated factorization failures. Its accepted prefix
passes the independent cell mass and power audit, with global defect
2.47e-14 and maximum cell-rate defect 2.19e-9. The increased-workspace
backtracking case remains live. A separate basic projected Newton case
differs only in its existing line-search setting: all other input bytes
match after that substitution. It accepts the original first step .000125
in seven Newton updates. This is a solver witness; its full cell mass/work
audit and the target trajectory remain pending. No constitutive change or
tolerance relaxation is involved.

`kgd-intact-storage-scales.json` estimates the intact storage contribution
before interpreting domain changes. With the current porosity .01 and B=.02,
uniform pressure at the inviscid initial-crack reference value would store
0.639 times the injected volume in the R40 square, and 63.9 times in R400.
The estimate uses intact linear coefficients throughout the square; it is
not a partition of the evolving damaged solution. The independently compiled
porosity .0001, B=.000101 family gives corresponding ratios 6.52e-5 and .00652,
while its undrained plane-strain modulus differs from the drained value by
0.282%. The low-storage family still needs coupled propagation verification.
Increasing the domain at fixed nonzero storage therefore requires checking
both the mechanical boundary effect and the fluid inventory contribution.

Actual inventory reconstruction now bounds that concern in three completed
viscosity cases. At V=.01, R40, the water increment outside the fixed initial
damage 0.1 neighborhood is only 0.00318% of injection; at V=.001, R400 it is
0.000455%. The pointwise finite volume identity and compiled element masses
are reproduced independently. The uniform-pressure estimate therefore does
not establish a large distant-water inventory in these viscosity solutions.
See `references/notes/kgd-fluid-inventory.md`. Toughness-regime inventory and
an isolated domain-size comparison remain open.

An independent linear Taylor–Hood reference now checks the prescribed
orientation geometries at opening .01024. It assembles the same finite-domain
rate potential and pressure traction using Q2 flux and continuous Q1 pressure.
It has no constant enrichment or EG reservoir mass penalty. All six
angle/trace cases pass algebraic residual, Q1 continuity and work checks;
the aligned reference is within 4.35e-5 relative of Poiseuille. The maximum
EG/reference flow difference is 0.4071%, substantially below the remaining
source discrepancies. With the printed stress, the 26.57-degree aligned-flow
errors are -27.276% for EG and -27.290% for the reference, versus the published
-13.380%. At 45 degrees they are +11.376%, +11.808%, and +0.845%, respectively.
Thus changing this pressure discretization and reservoir enforcement on the
same geometry does not recover the published curves. The diagnostic does
not isolate enrichment alone or identify the remaining geometry difference.
Production remains EG; this independent solver is verification evidence.
See `figure-11-discretization-reference-labeled.pdf`.

The independent printed-stress reference also has a periodic version. It
identifies Q2 flux and Q1 pressure-fluctuation traces on translated ends and
uses the exact Piola load for mean pressure gradient -1. The three cases pass
continuity and power checks, including the dependent pressure-gauge row.
Replacing finite reservoirs changes flow by -0.4732% at 26.57 degrees and
-0.8789% at 45 degrees. The published orientation discrepancies persist.
See `figure-11-periodic-reference-labeled.pdf`. The prescribed rotated opening
also contains negative principal logarithmic strains in fully damaged cells:
minimum values -0.00804 and -0.00378, respectively, versus zero when aligned.
The active split retains an elastic response to those strains. This kinematic
finding motivates a mechanically relaxed opening test; it does not prove
disequilibrium or identify the source geometry.

The basic-line-search toughness preflight now completes eight steps to .001
and passes full mass/work accounting: global mass defect 4.92e-13 and maximum
cell-rate defect 7.39e-11. Native continuation to .01 is live. Its measured
water increment outside the fixed initial-damage 0.1 neighborhood is 33.0483%
of injection, unlike the much smaller viscosity-case values. A new coupled
test uses the previously compiled porosity .0001, B=.000101 calibration.
It retains the same finite theory, flow closure, mesh and numerical method;
its mass/work and propagation gates remain open.

The fixed-channel opening diagnostic now includes mechanical relaxation with
the active finite solid law, prescribed damage, zero pressure and zero
fracture toughness. Periodic displacement traces and the far opening are held
fixed. These specializations isolate elastic response; they are not a coupled
injected-fracture solution. The aligned state is unchanged. Both oblique
states reduce elastic energy by more than 99.7% and pass independent energy,
free-direction variation, boundary and initial-transfer checks.

Separate printed-stress EG flow solves on the three verified geometries
pass complete cell mass and work audits. The aligned flow is identical to
the earlier control. At 26.57 and 45 degrees, the volume-equivalent opening
of the fully damaged band is 0.87687 and 0.89985 times the far opening.
Flow at the same far opening changes by -24.40% and -46.64% after relaxation.
Using each band's volume-equivalent opening gives cubic-normalized
conductances 0.81546 and 0.81569. These are not uniform physical slit widths,
so this normalization is a geometry diagnostic rather than source agreement.
The Q1 vertex aperture estimator is retained while the physical deformation
is Q2. Its comparison rule, the published opening definition and the full
aperture sweep remain open. See
`figure-11-mechanical-opening-diagnostic-labeled.pdf`.

Final scientific acceptance and editorial gates remain open. Intermediate
constitutive and EG reviews do not certify these unfinished figure comparisons.

A new finite-reservoir orientation fixture is implemented in `orientation.py`.
It uses the active material, parent centered EG mass flux and reservoir penalty,
Q2 flow and displacement, and the corner-aperture comparison estimate. The
opening is a Q1 interpolation represented exactly in Q2. Only the historical
rotated-lattice geometry routine is reused; no historical constitutive or
transport objects are selected. The aligned length 12 preflight passes: relative Poiseuille difference 4.76e-5,
maximum cell mass-rate defect 2.63e-20 and relative work defect 1.20e-13.
Physical heating includes the reference pullback J; its raw compiled heating
density postprocessor has a separately checked reference-mesh integral.
Aligned length 24 changes flow by less than 1e-6 relative. The two rotated
orientations completed both lengths, and all six cases passed independent
cell-mass and reservoir-work audits. At a=.01 and h=.25 the longer channels
differ from Poiseuille by −24.90% at 26.57 degrees and +18.26% at 45 degrees.
Doubling length changes these flows by −.83% and −1.25%, respectively.
`figure-11-orientation-length-diagnostic-labeled.pdf` displays these unresolved
differences. A new sweep uses the exact published openings .00128, .01024, .08192
and includes a wall-distance sensitivity. Full large-opening source comparisons
require further control of the finite-reservoir boundary effect.
The finite pressure reservoirs require a channel-length study before source
orientation errors can be interpreted. The initial input-path setup failure
is preserved separately; it accepted no solution.

At the exact published aperture a/ell0=.00128, all three new orientation
cases pass independent cell/work audits. The 26.57 degree error relative to
the aligned case is −23.1527%, compared with the digitized −12.2535%; the 45 degree
error is +19.9547%, compared with +2.8169%. The differences are −10.8992 and
+17.1378 percentage points. The labeled comparison is
`figure-11-source-a0p00128-labeled.pdf`. These discrepancies remain unresolved.
Positive pressure-penalty sensitivity uses gamma 1, 16, 64 at fixed geometry;
default gamma 4 input bytes remain unchanged and source comparisons require
gamma 4. Separately, an h=.2 KGD preflight and audited continuation queue are
running; finite-domain and pressure-storage assumptions remain explicit.

The selected aperture sweep is now complete at .00128, .01024 and .08192,
with all nine cell/work audits passed. At .01024, doubling the far-wall
distance changes flow by 1.64e-6 relative. Varying the pressure penalty over
1,4,16,64 changes rotated flow by at most 2.27% relative to the baseline.
These selected tests do not explain the larger orientation discrepancies.
Their labeled artifacts remain separate from the original plotted evidence.

The printed Eq. (2.60) uses a one-third trace subtraction; the existing
deviatoric benchmark uses two thirds. An explicit printed-source option is
now derived and compiled, with positive volumetric heating and the matching
EG pressure weight. Six independent compiled stress/heating/resistance
probes pass, with scaled tensor defects below 2e-14; the coupled Jacobian
defect is below 5.59e-7. The default legacy option and active intrinsic closure
are preserved and checked. Three new printed-source orientation runs at
a=.01024 pass independent mass and work audits. Their flow differs from the
deviatoric benchmark by −1.85e-8 relative when aligned, −3.14% at 26.57 degrees
and −5.79% at 45 degrees. The corresponding orientation errors are −27.28%
and +11.38%, compared with published −13.38% and +0.845%. The new labeled
trace-comparison page verifies identical mesh bytes and all other input
settings. It identifies a numerical consequence of the printed stress but
does not resolve the orientation discrepancy. Full figure agreement remains open.

The printed-stress h=2 merger continuation with the sigma0 fluid-modulus
unit convention fails at minimum time step after volume0.329765625 of the
requested0.85. Its57 accepted continuation steps pass the complete water
mass/work audit: global defect6.77e-14 and maximum cell-rate defect8.69e-12.
All saved volume, face and corner samples retain positive pore fraction,
with minimum0.0986661. The endpoint pressure is0.262421 sigma0 versus
0.230473 from the digitized Figure9 curve, a +13.86% difference. This
endpoint comparison does not establish convergence or merger reproduction.
The h=1 mesh/seed control and Eprime-unit continuation are running separately.
Evidence: `merger-printed-spectralfix-h2-sigma0-failed-prefix-comparison.json`.

An earlier39-page comparison dossier added a separate labeled Figure9 page
for this failed continuation. Its three panels show the published volume
range, accepted pressure history with failure endpoint, and sampled pore
fractions. Earlier completed prefixes and historical plots remain separate.
An additional Figure8 diagnostic shows the before/after damage fields
across the6.42% pressure drop near volume0.273. Growth is concentrated near
the injected tip; the connection probe remains near0.0015. This does not
establish merger or equivalence to the source's first pressure maximum.

The new-storage R400 control completes volume0.01 with full scalar and
batched mass/work audits and minimum sampled pore fraction0.00360219.
Adaptive continuation toward0.1 is running after an audited interrupted
prefix through0.022359375 and an exact four-rank native restart probe.
The earlier volume0.0055 snapshot remains separate historical interval
evidence. Full Figure6 reproduction remains open.

The superseded old-arithmetic R400 control was intentionally retired at
volume0.007 after preserving its fields, inputs, native checkpoints, logs,
library bindings and final accepted-prefix audits. Its MPI return code1
records the requested termination, not a solver-reported convergence
failure. This releases four ranks; the advancing toughness control remains
live. See its separate retirement receipt and
`provenance/revision-20261203/retire-superseded-r400-control-request.json`.
The current43-page dossier includes the six-case physical-margin histories.

All six equal-volume Figure11 localization cases now pass complete cell/work
and saved-opening audits. At45°, changing the combined opening/damage-band/
outer-truncation prescription changes the relative orientation result from
+11.376% to-26.547%; the source marker is+0.845%. At26.57°, the two results
are-27.276% and-25.459% versus-13.380%. Neither prescription matches both
markers. The new labeled comparison and the corrected complete cover are
included in the44-page current dossier. This is prescribed-geometry evidence,
not a claim that the finite solid law causes the discrepancy.

The full aperture-range finite-strip study has begun, with78 staged cases
and unchanged conservation/work/opening gates. Its scalar-regressed batched
auditor matches12 complete saved-field audits within3.34e-12 in physical
integrals. Source mesh/domain matching remains unresolved. See
`orientation-fullrange-v1-staging.json`; a started controller is not completed
figure verification.

The earlier interrupted R40 h0.2 Lobatto7 prefix now passes independent mass
and sampled physical-margin reconstruction through0.0001875. It retains a
null execution code and missing original terminal loader receipt. Minimum
sampled pore fraction is2.56668e-4; the integrated discrete energy defect
is29.99% of injected work. A physical-field continuation is staged, pending
a four-rank allocation and zero-step continuity probe; it is not running.
See `references/notes/kgd-interrupted-prefix-recovery.md`.

The first complete aperture triplet in the full Figure11 sweep (opening2e-5)
passes all gates. Its26.57°/45° flow changes are+30.36%/+27.56%, versus
published+21.97%/+47.46%. The separate labeled three-case prefix plot shows
the uncompleted range explicitly. It is not yet added to the44-page dossier;
source geometry/domain matching remains unresolved.

The h1 Eprime preflight completes volume0.01 with full independent mass/work
and all-state sampled-positive-pore audits. The next sigma0 h1 preflight is
running. A new labeled common-startup comparison against fixed-seed1 h1
finds+61.18% inlet pressure and+10.86% displacement at the same point when
the seed half-width becomes0.5. The grid and damage support also change;
this is not an isolated seed-width estimate. It is included in the45-page
current dossier. The fresh-history R40 fine-prefix runner is frozen and
queued for four workers; its probe and advance have not yet run.

Both h1 compressibility preflights have now completed; the Eprime h1 study
is running toward0.1. A metadata-only correction adds water EOS storage
to its reported undrained moduli. Old compressible-water receipts inherited
incompressible KGD moduli, while their material inputs already used finite
water bulk modulus correctly. Six compiled sealed-compression probes verify
the corrected tangent within1.71e-10 relative error. Both propagation inputs
are byte-identical after correction. The receipt
`merger-fluid-storage-metadata-r1.json` contains22 historical correction
sidecars; original receipts and frozen live generators remain unchanged.
This does not change the recorded propagation outcomes or source ambiguity.

A circular elastic exterior reference is now derived independently and
verified symbolically and by volume/boundary work and finite-annulus limits.
A conforming single QUAD9 quarter-disk mesh prerequisite also passes geometric
refinement and two compiled four-phase material probes. These are reference
and infrastructure gates, not a new boundary condition in the active app.
The interior retains the sole finite-deformation law. Source pressure/loading
and exterior tangent selection, manuscript traceability, boundary assembly
and coupled mode/radius convergence are the next boundary tasks. See
`references/notes/circular-exterior-boundary.md` and the two circular receipts.

The circular exterior now has traced MOOSE objects and passes independent
serial matrix/work/Jacobian, alternative-G/K and two-rank gates. Actual finite
mechanical patches pass for A/water and A/B/gas/water with the same aggregate
drained G/K, including geometric refinement. Fixed pore pressure and damage
make these mechanical checks. Review, circular no-normal-flow transport,
combined work/phase ledgers and modal/radius convergence remain open. No
source-figure run selects the new boundary.

The R400 native continuation has completed0.1 with full audits, positive
sampled pore fraction and an integrated energy defect0.6114% of source work.
Its new R40/R400 labeled segment comparison is in the46-page dossier.
The existing fine R40 recovered-field runner has passed its four-rank zero-step
continuity gate and begun coupled advancement; its target is not yet complete.

The original full Figure11 sweep terminates after64 accepted cases at an
absolute cell-mass gate; its failed unit-load case is preserved. A stricter
Newton attempt and two decimal pressure-homogeneity trials also remain failed.
Binary load normalization passes the unchanged full-field and physical gates.
A new frozen tail controller first repeats the failed aperture with actual
library-map capture and all gates, then advances through14 upper-range cases.
That first monitored replay has passed. Loading and absolute nonlinear
tolerances scale together; the plotted quantity is conductance Q/gradient.
The old unit-load audit is not relabeled as passed. The current47-page dossier
includes only the original64-case prefix for this range. See
`orientation-pressure-normalization.md` and the binary-tail staging receipt.

The circular normal-flow design has a pressure-consistent constant-multiplier
boundary reference with positive tested trace conditioning and cancelling
pressure/reaction work. The first DG1 candidate's failed finer-grid gate is
retained. The replacement is not yet in the manuscript or MOOSE; coupled
transport and full boundary verification remain open.
