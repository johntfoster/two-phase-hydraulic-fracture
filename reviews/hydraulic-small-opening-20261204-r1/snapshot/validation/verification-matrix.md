# Active verification matrix

The circular normal-flow boundary passes fixed-state assembly, active-state
Jacobian and two-rank boundary checks after early Hessian registration resolves
the pinned lower-FE mapping failure. Actual pure-water flow passes cell/CG mass
and full power checks on 20, 80 and 320 cells; the 80-cell two-rank replay also passes.
The measured normal-to-total boundary velocity L2 ratio falls from 9.884% to
1.484% to 0.1808%; this is a face-mean constraint, not pointwise zero flux at
finite resolution. See `circular-water-boundary-trace-refinement-r1.json`.
Fixed-reference compressible gas–water transport now also passes separate
phase storage, every cell/CG mass row, intrinsic heating, full weak momentum
work, complete-inventory entropy detection, a transient Jacobian and MPI.
Uniform incompressible fractions recover the pure-water solution with the
expected viscosity scaling. See `circular-gas-water-boundary-comparison-r2.json`.
Moving-solid transport, combined circular exterior work and scientific
acceptance remain pending before source-figure adoption.


Opt-in residual-domain recovery passes eight known-solution numerical
controls: serial/two-rank backtracking, fixed-damage VI, preserved benign
iteration history, and expected failure of default/basic/inadmissible-start
controls. The default coupled EG/EV Jacobian remains below2.14e-8. A fresh
four-rank Lobatto7 KGD control changes only that one solver option; its
coupled audits are pending. Neither the physical law nor EG stabilization
changes. The known log-density fixture is not a phase mass balance.

An opt-in Jacobian-action diagnostic passes two independent Q1 mass-matrix
controls (action-norm errors below 1e-13, centered-difference relative errors
below 1.82e-9). The loaded four-rank test completes: flux errors are below 1.24e-10,
pressure errors below 5.85e-7, and the smallest-increment displacement
errors initially reach 1.21e-5 and 8.07e-5; smaller increments reduce them
to 6.99e-6 and 2.28e-5. Row-level localization is running, after two
independent Q1 row-report controls pass. Larger pressure increments give
relative errors below 8.30e-9.
It measures displacement, flux and pressure blocks at a loaded crack state. It deliberately terminates after measurements and
does not count as a successful physical run. All 61 pre-existing application
sources and headers match the frozen production cohort byte for byte.

Figures 8/9 now have labeled recovered-prefix fields and pressure comparisons.
Their original handles are missing and exit/library-binding observations are
unavailable. Frozen input reconstruction and restart fields agree exactly;
all saved-time sampled pore fractions remain positive (minimum0.098665 and
0.098719). The prefixes end at0.350/0.284, with inlet pressure at0.1 below
the source by64.1%/46.4%. The sigma0 full cell ledger fails6.0688e-8 versus
the unchanged3e-8 limit. That queue stopped before the other audit and fresh
printed runs. Its failure is localized below; a corrective control is pending.
The completed component diagnostic now locates that defect at step 81,
time 0.33015625, element 2. Independent inventories agree to 1.18e-15.
The logged final nonlinear residual 9.38e-8 passes its relative stopping
criterion; the pressure-enrichment norm is 8.99e-8. A paired saved-state
one-step replay tests tighter nonlinear tolerances with the unchanged cell
audit limit. The original replay fails at 6.14e-8; tightening the two
nonlinear tolerances reduces the defect to 6.60e-10 and passes, with initial
field mismatch below 3.56e-15. Both pore-sample checks pass. This one-step
correction does not validate the original trajectory. Fresh printed-trace
controls are staged separately with the tighter tolerances.
Fresh printed-trace h2 controls retain the same finite law and EG/Q2 spaces;
sourceh0.5, later snapshots and full-range merger remain incomplete.

Figure 5 mesh and length-series histories fail sampled pore admissibility
before their reported peaks. Their volume Gauss samples stay positive but
faces/corners are negative; prior apparent LEFM convergence cannot establish
physically admissible agreement. The all-saved-time mineral reconstructions
agree with independent Brent roots below1.3e-15. The updated plots bind the
failed checks, and a new diagnostic page shows the compression layer. A fresh
a5/h0.2 Lobatto7 prefix through loading time0.25 retains the law, mesh and
loading ramp. It completes with minimum sampled pore fraction 0.000816742;
the matched Gauss prefix reaches -0.000390368. Final pressure changes by
+0.4561%, without propagation at the fixed probe. Five default input families
are byte-preserved. The fresh Lobatto9 prefix also passes through load0.25,
with minimum sampled pore fraction 0.000724337. Its endpoint pressure is
0.013526% below Lobatto7; the maximum history change is 0.044141% of the
Lobatto7 prefix peak. The three-rule comparison is labeled and source-bound.
The Lobatto7 continuation now completes through load 0.625 with positive
sampled pore volume, a pressure reversal and damage growth. Its numerical
peak is 0.074666% below the published LEFM reference at a/ell0=5. No retained
digitized marker exists at this length. Lobatto9, equilibrium, boundary,
mesh, load-step and asymptotic quadrature convergence remain open. A fresh
current-evaluator a=10 control is queued to address a published-marker length.

The fresh three-/six-point Gauss KGD controls both fail all-time corner
admissibility despite passing their mass/work audits. Their continuations
are stopped. Minimum pore fractions are -0.001152626 and -0.000886925.
The new boundary-inclusive Lobatto7 control retains the finite material and
EG/Q2 spaces. Its positive weights, polynomial moments and compiled 1D/2D
integration are verified. The basic run failed at volume 0.000189453125;
its accepted states retain positive sampled porosity. The matched backtracking
control stopped at the same volume, also with positive accepted samples; its
prefix mass/work audit passes. The default framework exception handling fails the
whole nonlinear solve rather than allowing a fresh residual within that
line-search attempt. Higher-rule convergence remains open. The low-storage
toughness backtracking run reached 0.01 but failed corner admissibility;
continuation is stopped. No physical correction or fraction floor is introduced.

Figure 6 has a demonstrated Q2 seed integration/admissibility issue. The
failed h0.2 legacy prefix conserves its quadrature cell masses, while a
sampled corner has negative pore volume. Increasing the integration points
on the same saved seed field changes retained compressive energy by about
126-fold. A fresh three-point printed control also passes its mass audit
but has negative corner porosity in its accepted history; continuation was
stopped. The six-point control was subsequently rejected too. No corrected trajectory or
source agreement is claimed. Higher-order and actual time-grid controls
remain required. See the new admissibility/seed-quadrature receipts and
`figure-06-kgd-quadrature-diagnostic-labeled.json`.

The selected same-mesh reservoir 400/80, 400/160 and 800/160 studies passed
their cell audits. The 800/160 normalized source discrepancies are
0.005842/0.008639 for settlement/pressure. The spatial sensitivity at 160
steps is 0.0001884/2.84e-5; temporal sensitivity at 400 cells is
0.002815/0.009062. Separate third levels 400/320 and 1600/160 are complete
and audited: successive temporal changes decrease to 0.001457/0.004691,
and spatial changes to 8.9344e-5/7.0992e-6. The 400/320 source discrepancies
are 0.006214/0.012948; no combined finest-mesh/finest-time run is asserted.

The independent Q2/Q1 seed-geometry diagnostic verifies cell area by a
separate boundary integral and analytic bowed-edge controls. The old failed
h0.2 seed has only 0.0353% mean-area difference but actual corner J=0.989434
versus Q1 reconstructed J=1.035133. Mean-area agreement does not establish
local admissibility or a flux-error attribution (`*-geometry.json`).

The explicit negative-X reservoir for Figure 4 now has three completed coarse
printed-stress controls: widths 10 and 20, and motion equality penalties 1 and
10. Each passes the full solid-cell EG mass ledger. The baseline global/cell
defects are 1.36e-13/1.51e-14; omitting the pressure penalty gives 1.59e-5.
Observable changes in both controls are below 2e-13. Prescribed reservoir
pressure/damage, positive fractions and constant reservoir motion are checked
independently. See `consolidation-reservoir-coarse-controls.json` and the
associated `*-mass-reservoir.json` receipts. Fine printed/deviatoric and
separate time/space studies are running from frozen sources. The printed
400/80 case has since passed: global/cell mass defects 4.29e-8/8.89e-14;
maximum differences from digitized published diffuse curves are 0.005712
settlement and 0.005995 pressure, in their plotted normalized units. It is
included in the current labeled PDF. The failed
kinematic-constraint attempt and its measured coupled Jacobian defect are
preserved; it accepted no step and supplies no physics evidence.

December 4 continuation: `evolving_consolidation.py` now solves the existing
damage residual with accepted-state irreversibility bounds in the solid-side
condensed-reservoir Figure 4 diagnostic. Both 80-cell/12-step and
400-cell/80-step runs completed. Water defects are 9.54e-13 and 4.29e-8,
respectively. Both independent final bound-force checks passed. A second
400-cell/80-step case with constituent toughness 1e-8 also passed, with
maximum settlement/pressure differences 0.01262/0.01011 against the Biot
series. No tested case exhibits resolved damage growth. Explicit
reservoir refinement, free damage equilibrium and source parameter matching
remain open. The new explicit-reservoir cohort is distinct from these
condensed-boundary diagnostics.

The printed-stress coarse KGD viscosity case completed V=0.1 and passed full
cell-mass and measured power accounting (`kgd-printed-viscosity-corner-R40-h0p5-mpi2-t0p1-mass-power.json`).
Pressure/opening discrepancies at that endpoint are +10.02%/+5.26% against
digitized source curves. The old deviatoric values are +7.48%/+4.99%, with a
different nominal time step; this does not isolate a stress-trace error.
The legacy h0.2 case failed at V=0.05684375 after inadmissible Newton states;
its accepted-prefix audit passed (global3.12e-11, cell rate3.45e-10), and
spatial convergence remains unproven. The failed trajectory was not restarted.

The completed water injection studies remain spatially unresolved. At fixed
physical source switch time 0.01, reducing dt from 0.01 to 0.005 on n8 changes
final point-source pressure by +0.00406%. Refining n8 to n16 at dt=0.01 changes
it by +130.79%. The corresponding fixed-size source changes by +23.63%.
See `water-injection-refinements-labeled.json` and the standalone labeled PDF;
the fixed-size-source n32 water run now passes its full ledger. The final
source-pressure change from n16 to n32 is +2.30%, while maximum damage
increase changes +8.17% and the displacement trend is nonmonotonic. The
matching gas-water n32 run is active; spatial convergence remains open. The rigid Darcy logarithmic
point-source pressure in `references/notes/point-injection-pressure.md` is a
limiting interpretation, not an explanation of every coupled-field error.

Every numerical receipt below belongs to the new reference-model law. Archived
runs provide historical evidence only. Final benchmark and review gates remain
open.

| Requirement | Active driver / evidence in `evidence/reference-model/` | Status |
| --- | --- | --- |
| Exact intact finite reference and Wilson–Landis constitutive limit | `reference_model/reduction/` | Replayed successfully after migration |
| Local elastic gradient and Hessian | `reference_model/check_local_hessian.cpp` | Passed; defects below 4e-10 |
| Compiled stress, crack forces, volumes, masses and calibration scaling | `reference_model/verify_material.py`; `compiled-material.json` | Fifteen cases passed; 3D, rotations, full damage and nonuniform fields included |
| Equivalent solids and absent fixed phases | Compiled material suite | Equal-material and calibration-rescaling defects zero |
| Volume FE Jacobian with EG pressure/saturation | `reference_model/verify_volume_jacobian.py`; `volume-jacobian.json` | Relative Frobenius defect below 6.4e-8 |
| Separate backward Euler material mass history | `reference_model/verify_storage_history.py`; `storage-history.json` | Passed; prescribed material history, not a coupled PDE test |
| Same-library native storage and EG/EV restart | `reference_model/verify_storage_native_restart.py`; `storage-native-restart-preserved-entropy.json` | Four-step gas-water smoke split after step2: all saved nodal/element/scalar outputs agree within1.74e-18. Accepted viscosity/diagnostics retained at native initialization; fresh outputs unchanged and full phase/cell ledger passes. Older layouts and failed-run recovery are outside this test |
| Batched KGD/merger inventory and work auditor | `reference_model/wilson_landis/verify_batched_transport_auditor.py`; `batched-kgd-auditor-regression-r3.json` | 400 scalar-Brent constitutive comparisons agree within8.89e-16; eight full saved-data ledger/work comparisons pass unchanged inventory/global/cell bounds. Includes compressible water, legacy/printed shear, low porosity and Lobatto7. Scalar/batched coarse timing12.90s/0.25s; no simulation completion or propagation agreement follows |
| Buckley–Leverett convergence and elemental mass | `reference_model/verify_core_flood.py`; `core-flood-eg-ev.json` | Parent centered EG/entropy-viscosity passed at 16/32/64 cells: saturation L1 errors 0.05376/0.03028/0.01701; accumulated phase-mass defects below 3.7e-14 and elemental rates below 1e-11. Raw saturation bounds passed; independent viscosity reconstruction below 2.1e-15 |
| Entropy detector and accepted-state coefficient | `reference_model/verify_entropy_detector.py`; `entropy-detector.json`; core-flood audit | Exact affine source cancellation, nonzero unresolved residual and stationary saturation-jump signals passed; full inventory/facet coefficient independently reconstructed |
| Intrinsic Brinkman numerical pressure and transport scale | `reference_model/verify_brinkman_transport.py`; `brinkman-transport.json` | Nine operator cases passed: independent Fourier-rate Hessian and saturation-response differentiation; Darcy/open/dilute limits, deformation and rotation |
| Q2-velocity/EG-pressure mixed PDE | `reference_model/verify_brinkman_eg_mms.py`; `brinkman-eg-mms.json` | 4/8/16 meshes converge in Darcy, Brinkman and Stokes limits; independent element mass and aggregate power include numerical pressure work |
| Arithmetic point injection and entropy source | `reference_model/verify_arithmetic_point_source.py`, `reference_model/verify_point_source_3d.py`; `arithmetic-point-mass-source.json`, `point-source-3d.json` | Twenty 2D and four 3D storage tests pass on one/two MPI ranks, including legacy and omitted-source controls. Global defects below 8e-16; source-detector defects below 3e-14. Arithmetic numbering defects below 7.2e-15; the legacy fixture changes by 9.6 |
| Fixed-size reference mass injection | `reference_model/verify_finite_well_transport.py`; `finite-well-water-n8-smoke-mass.json`, `finite-well-gas-water-n8-smoke-mass.json` | Analytic compact-source integrals sum to one. Water and gas–water four-step cases pass independent inventories and complete EG cell ledgers; maximum global defect 3.4e-12 and cell-rate defect 8.2e-11. Existing point-source inputs remain byte-identical. Separate finite-size-source mesh studies are running |
| Nonconstant source in entropy detector | `reference_model/verify_finite_well_detector.py`; `finite-well-detector.json` | Prescribed affine physical flux with a polynomial source isolates the volume-source path. Independent quadrature reproduces the positive prepared viscosity and residual; this does not establish a coupled fracture convergence result |
| Injection-source reflection symmetry | `reference_model/diagnose_injection_symmetry.py --point-traces`; `point-source-trace-correction.json` | Same point, rates, material and library; all other input bytes identical. Legacy displacement reflection defects 0.9923/0.8989 persist. Arithmetic traces restore all measured field symmetries below 3e-12. This isolates trace effects; longer propagation and convergence remain open |
| Fixed physical injection history across time grids | `reference_model/verify_injection_time_protocol.py`; `injection-time-protocol.json` | Independent backward-Euler source integrals agree at common times for dt=.01/.005/.0025 with the same switch time .01. Four prior point/finite-size water/gas input decks remain byte-identical under the default. Coupled time-refinement comparisons remain open |
| Matched-start early coupled time sensitivity | `reference_model/compare_injection_refinement.py`; `arithmetic-water-fixed-start-early-time-sensitivity.json`, `arithmetic-gas-water-fixed-start-early-time-sensitivity.json` | Full mass-audited dt=.01/.005 histories compared through .04 with source start .01 and identical library. Final source pressures change by −0.0396%/−0.0317%; final maximum damage growth changes by +2.2547% in both. Interpolated startup histories remain sensitive; this does not establish time convergence. Full-length and spatial comparisons are gated on their live mass audits |
| Source-weighted pressure and injected volume | `reference_model/verify_source_observables.py`; `source-observables-verification.json` | Bi-quartic source quadrature agrees with independent adaptive integrals below 3e-14. Actual injected volume averages inverse intrinsic density before time integration; a negative control rejects inversion after averaging. Prior legacy point observables are preserved below 1e-12 |
| Coarse corrected-source gas effects | `reference_model/compare_gas_injection.py`; `gas-injection-coarse-source-comparison.json` | Arithmetic-point and fixed-size-source water/gas runs reach t=3.2 and pass full mass ledgers. Equal reference injection gives source-pressure changes of −1.85% and −3.19%, respectively. These are separate forcing scenarios; actual EOS volumes differ and mesh/time convergence remains open |
| Prescribed volume point source | `reference_model/verify_volume_source.py`, `reference_model/verify_arithmetic_volume_source.py`; `volume-source-arithmetic-one-cell.json`, `arithmetic-volume-point-source.json` | Constant-density mass/volume operators agree exactly. Four-cell nonuniform-density tests pass both traces: cell mass defects below 4e-15, weak pressure-work defects below 6e-15, maximum Jacobian defect 4.35e-8. The earlier higher-rate failed legacy storage fixture is preserved. Multiphase entropy-detector conversion remains outside this source's enabled scope |
| Fully coupled EG/EV transport Jacobian | `reference_model/verify_eg_transport_jacobian.py`; `arithmetic-point-eg-jacobian.json` | Smooth finite-strain, fixed-damage case with arithmetic point sources passed; maximum defect 2.14e-8, nonzero pressure/saturation jumps and viscosity |
| Coupled arithmetic/legacy source mass ledgers | `reference_model/verify_weighted_fracture_transport.py`; `arithmetic-point-fracture-mass.json` | Four water/gas–water cases pass independent actual inventories and complete cell fluxes. Maximum global defect below 3e-11 and cell rate defect below 1.6e-9. The short source comparison does not establish propagation convergence |
| Evolving-damage intrinsic fracture transport | `reference_model/fracture_injection.py`; `reference_model/verify_fracture_transport.py`; `fracture-eg-ev-mass.json`, `fracture-eg-ev-t8-coinjection-water-mass.json` | Water-only and gas–water 20-step smoke cases and 800-step runs passed independent actual-mass and complete element phase ledgers. Long-run maximum global defect below 4e-11 and element rate below 1.6e-9. Gas–water raw saturation range [0.0301,0.1651]. Mesh/time refinement is running; earlier near-depletion failure remains preserved |
| Intrinsic Poiseuille fraction sweep and pure fluids | `reference_model/fixed_channel.py`; `fixed-channels.json` | Ten cases passed; includes both pure fluids and finite-damage Brinkman blend |
| Variable-fraction aggregate work/heating | Same fixed-channel suite | Moving-solid and both phase work identities passed; defects below 2e-14 |
| Constant-pressure discontinuous-fraction patch | `reference_model/verify_pressure_fraction_face.py`; `pressure-fraction-face.json` | Zero flow with face term; missing-term negative control gives predicted artificial heating 0.050625 |
| Coupled moving-solid two-fluid box | `reference_model/closed_box.py --jacobian --condense-solid-velocity`; `closed-box-eg-condensed.json` | Parent EG/EV: both phase masses, independent 0D reference, aggregate viscous energy balance and full Jacobian passed; condensed intrinsic/relative forms verified |
| Damage evolution and irreversibility | `reference_model/verify_damage_history.py`; `damage-history.json` | Passed against independent scalar minimization; growth and irreversible unloading |
| Oblique/bent channel geometry | `reference_model/verify_oblique_channel.py`; `oblique-channels.json` | Both fluids passed aligned/oblique nonorthogonal-mesh patches; propagating geometry remains separate |
| Wilson–Landis explicit-surface Figure 4(c,d), parent EG | `reference_model/wilson_landis/consolidation.py`; `figure4-eg-explicit-comparison.json` | Fresh 100/40,200/80,400/160 runs passed global mass ledgers. Finest normalized max series errors: settlement0.002966, pressure0.009422; max differences from digitized published curves0.001685 and0.002795. Listed storage matched using explicitly compressible water |
| Prescribed diffuse-surface Figure 4 counterpart | `reference_model/wilson_landis/diffuse_consolidation.py`; `diffuse-consolidation-refinement.json`, `diffuse-consolidation-sensitivity.json` | Full initial Q2 projection and global mass checks passed through 1600 cells/320 steps. At 320 steps, doubling 800 to 1600 cells changes normalized settlement by 5.69e-5 and pressure by 7.17e-6. Held damage and condensed reservoir differ from the complete source fixture |
| Figure 5 sampled pressure peaks | `reference_model/wilson_landis/analyze_pressurized_crack.py`; all-state admissibility receipts | Historical pressure reversals occur after sampled pore-domain failure. Numerical LEFM differences are preserved as diagnostics and do not establish physically admissible agreement |
| Figure 5 line-seeded mesh refinement | `figure-05-line-seed-three-meshes-labeled.json` | All three meshes fail sampled pore admissibility before their peaks. Apparent LEFM errors of 13.35%/3.89%/1.11% are numerical diagnostics; physical, integration, load-step and domain convergence remain open |
| Figure 5 integration prefix | `figure-05-integration-prefix-labeled.json` | Matched a5/h0.2 Lobatto7 prefix through load 0.25 passes all saved volume/face/corner samples, minimum 0.000816742. Pressure changes +0.4561% versus the domain-failed Gauss baseline; no peak or propagation-convergence claim |
| KGD admissible small-storage calibration | `reference_model/wilson_landis/verify_kgd_calibration.py`; `kgd-calibration.json` | Two 24-probe families check intact/damaged/broken states, pressure storage and undrained stiffness. They expose stiffening in the proposed near-zero-storage calibration. Hydraulic calibration and convergence remain explicit benchmark requirements |
| KGD independent toughness reference | `reference_model/wilson_landis/kgd_reference.py`; `kgd-toughness-reference.json` | Crack-volume, toughness and fixed-volume energy-release checks passed with the rendered caption's squared toughness ratio 1e-6; labeled analytic/published comparison is separate from new MOOSE results |
| KGD graded-mesh EG water ledger | `reference_model/wilson_landis/verify_kgd_transport.py`; `kgd-viscosity-phi0p01-B0p02-R40-mass-audit.json`, `kgd-water-t0p1-mass-power.json` | Initial transient and continuation to V=.1 passed independent constitutive inventory and complete element flux ledgers. Continuation maximum element rate defect 2.84e-10, global defect 2.64e-11; numerical pressure work is 1.10% of injected work and measured integrated energy defect is 7.66e-8. Earlier failed prefixes remain preserved. Full propagation comparison remains open |
| Legacy corner-aperture estimate with physical Q2 deformation | `reference_model/verify_corner_aperture.py`; `corner-aperture.json` | Geometry, rotations, affine openings and interior Q2 variation passed. Interior bubble changes actual energy while retaining vertex estimate; coupled Jacobian maximum defect 6.67e-8. Isolated cohort library only |
| Printed Wilson–Landis trace stress and EG weight | `reference_model/wilson_landis/verify_printed_trace.py`; `reference_model/verify_printed_wl_transport.py`; `printed-wl-transport.json`, `printed-wl-eg-transport-jacobian.json` | Exact symbolic variations, aggregate work, variable-fraction force cancellation and pullback passed. Six compiled cases reproduce stress, heating and independent rate-Hessian resistance to scaled tensor defects below 2e-14; coupled Jacobian maximum 5.59e-7. Explicit opt-in; active intrinsic selection rejects it. Fourteen legacy coefficient cases, fifteen material cases and active intrinsic Jacobian replay passed with the new library. Three same-mesh orientation cases at a=.01024 passed independent mass/work audits; printed stress changes oblique flow by −3.14%/−5.79% but leaves source discrepancies unresolved |
| KGD corner-aperture refinement preflight | `reference_model/wilson_landis/verify_kgd_transport.py`; `kgd-corner-preflight-mass-power.json`, `kgd-corner-h0p25-mass-power.json` | Eight steps at h=.5/.25 pass complete element mass ledgers. Numerical pressure work fractions 3.56%/1.56% are measured; time-dependent physical energy defects remain explicit. Longer propagation pending |
| Same-volume aperture-estimator comparison | `reference_model/wilson_landis/compare_aperture_estimators.py`; `figure-06-aperture-estimator-t0p01-labeled.json` | At volume .01, the corner estimate reduces inlet pressure 45.6% and shear heating 44.5% relative to pointwise stretch. Both histories pass independent mass audits. Same-time volume .1 comparison is being audited; full source range remains open |
| Damage interpolation at its bounds | `reference_model/check_damage_roundoff.cpp`; `provenance/revision-20261203/damage-interpolation-roundoff.json` | Initial witness d−1=4.44e-16 is accepted without clipping. Raw nonzero derivatives and rejection of finite bound violations verified; existing local Hessian defect remains 3.58e-10 |
| Figure 6 initial transient and spatial pressure | `reference_model/wilson_landis/analyze_kgd.py`; `figure-06-viscosity-initial-transient-labeled.json` | Pointwise aperture run completed to V=.1; all restart nodal/element fields match exactly. Inlet pressure remains substantially above published values. Explicit damage-contour extents and pressure profiles prevent an interior pressure from being substituted for inlet pressure; full figure remains open |
| Figure 7 reference profiles and target convention | `reference_model/wilson_landis/compare_opening_reference.py`; `figure-07-reference-targets-labeled.json` | Source legend verified at journal page 284: nominal half-lengths 25/50/75, with upper-face displacement. Independent inviscid toughness profiles integrate to their full volumes within 1e-11. Published viscosity curves retained as targets. Coupled finite-deformation profiles remain pending |
| KGD intact storage and domain scales | `reference_model/wilson_landis/diagnose_storage_scale.py`; `kgd-intact-storage-scales.json` | Uniform-pressure, intact linear estimate at initial crack length 5 gives stored/injected volume ratios 0.639 and 63.9 for R40/R400 with porosity .01 and B=.02. The independently compiled porosity .0001, B=.000101 family reduces these estimates to 6.52e-5 and .00652. This isolates a calibration/domain scale; measured viscosity partitions are recorded below. Toughness partition and low-storage propagation remain unverified |
| Actual finite KGD inventory partition | `reference_model/wilson_landis/diagnose_kgd_inventory.py`; `kgd-*-inventory-partition.json`; `references/notes/kgd-fluid-inventory.md` | Three completed viscosity cases satisfy the pointwise water/total/mineral-volume identity within 5.6e-17 and compiled element inventories within 1.1e-15. Total domain-volume change is negligible. Water increment outside the fixed initial-damage 0.1 neighborhood is 0.00318% at V=.01, R40, and 0.000455% at V=.001, R400. Uniform-pressure storage estimates do not describe these measured viscosity fields; toughness partition and isolated domain convergence remain open |
| Wilson–Landis Figures 1–11 with the new finite solid law | Fresh matched benchmark inputs | Pending |
| Independent fixed-geometry orientation flow reference | `reference_model/wilson_landis/orientation_taylor_hood_reference.py`; `figure-11-discretization-reference-labeled.json` | Six Q2/Q1 reference solves pass residual, continuous-pressure mass and power checks; aligned error from Poiseuille below 4.35e-5 relative. EG/reference flow differences below 0.408% for both trace choices. Larger published orientation discrepancies persist. This is an independent reference, not an active application discretization; reservoir enforcement also differs |
| Periodic orientation reference and opening kinematics | `orientation_taylor_hood_reference.py --periodic`; `figure-11-periodic-reference-labeled.json`, `orientation-prescribed-opening-strains.json` | Three periodic Q2/Q1 references pass mass/power checks; finite-reservoir changes are below 0.879%. Rotated prescribed openings retain compressive principal strains in fully damaged cells. Static relaxation is recorded below; coupled pressure-driven opening and the complete source geometry remain unverified |
| Fixed-damage opening relaxation and transferred EG flow | `relax_orientation_opening.py`; `verify_orientation_relaxation.py`; `figure-11-mechanical-opening-diagnostic-labeled.json` | Three static zero-pressure, zero-toughness cases pass independent energy, free-direction, periodicity and transfer checks. Three subsequent EG flow cases pass complete mass/work audits, with cell defects below 6.8e-20 and relative work defects below 4.7e-13. Aligned flow is unchanged; oblique band/far opening ratios are .87687/.89985. This is a geometry diagnostic, not coupled fracture propagation or published-geometry equivalence |
| Initial toughness mass/work and actual inventory | `kgd-printed-toughness-corner-R40-h0p5-mpi2-workspace400-basic-preflight-mass-power.json`; associated inventory partition | Eight steps complete through V=.001, global defect 4.92e-13 and element-rate defect 7.39e-11. Outside the initial-damage 0.1 neighborhood, added water is 33.0483% of injection. Lower-storage coupled test and full propagation remain pending |
| Fixed-size-source water spatial sensitivity | `finite-well-water-three-mesh-adjacent-changes.json` | All n8/n16/n32 trajectories pass full phase/cell ledgers through t3.2. Final inlet-pressure changes are +23.63% then +2.30%; final damage increase changes +8.17% from n16 to n32 (maximum history difference 12.94% of the n16 peak). Displacement is nonmonotonic. The gas-water n32 run is active; asymptotic convergence remains unproved |
| Scientific review and three editorial cycles | GOAL.md acceptance gates | Intermediate EG numerical snapshot has three exact independent ACCEPTs; final full-project gates remain pending |

The n16,dt=.005 water-only intrinsic fracture refinement stopped at t=2.9790625
after negative pore-volume Newton trials. At the final accepted injected
reference volume 0.029740625, inlet pressure differs by 118.4%, the displacement
probe by −47.3% and maximum damage growth by 172.7% from the interpolated coarse
trajectory. These are failed-prefix sensitivity measurements, not convergence
evidence. See `water-fracture-n16-failed-prefix-comparison.json`. The coarse
gas–water comparison therefore remains a mesh-dependent diagnostic. A native
restart with smaller steps, backtracking and limited increments failed to
advance and retains its actual exit 1 receipt.

Independent volume/facet reconstruction localizes the water-refinement limit
to an element face: at t=2.9790625 the minimum volume-quadrature pore fraction
is 0.0659103 and the minimum face value is 6.71994e-8, with J=0.799672 and
d=0.956392 at that face. The final accepted face value decreased monotonically
over the last saved steps. This is an admissibility boundary of the discrete
trajectory; it does not prove physical pore closure or a converged solution.
See `fracture-eg-ev-water-only-n16-dt0p005-mpi4-t8-roundoff-admissibility.json`.
A n32 spatial study at the same nominal dt=.005 has been launched separately.

The n16 gas–water refinement also terminated with exit 1, at t=2.60484375.
Its independently reconstructed minimum pore fraction is 0.0750147 at volume
quadrature and 4.73206e-7 at a face, with J=0.799645 and gas saturation
0.130931 at that face. The face margin decreased over the final saved steps;
subsequent Newton trials produced negative pore volume. The accepted-prefix
audit passes both phase inventories and all cell ledgers: maximum global
defect 3.1e-11, cell rate defect 1.8e-9 and independent material inventory
defect 5.6e-16 over 525 accepted steps. Neither finer trajectory establishes
a converged gas-effect prediction; no failed run was silently restarted.

The n32 water-only point-source run terminated with exit 1 at t=0.6396484375.
Independent reconstruction gives minimum pore fractions 0.0682979 at volume
quadrature and 2.19328e-6 at a face, with J=0.799855 and p=-0.278079 at that
face. This earlier failure under refinement reinforces the lack of a
converged point-source fracture trajectory. The finite-size source fixture
keeps its physical half-width fixed across meshes and is reported separately;
its smoke tests do not show that the point-source admissibility issue is resolved.

The finite-reservoir orientation fixture passes its aligned preflight at
a=.01,h=.25,width8,length12 with the sole active material and named legacy
comparison flow. Independent cell mass defect is 2.63e-20 and relative
reservoir-work/heating/numerical-work defect is 1.20e-13. The physical heating
integral uses the current/reference J factor. Flow differs from a^3/12 by
4.76e-5 relative. This is a boundary/operator check; rotated length/width/mesh
studies and the complete published aperture sweep remain open. See
`orientation-aligned-a0p01-L12-workspace-mass-work.json`.

The six orientation length-study cases pass independent mass/work audits:
maximum cell defect 1.41e-19 and maximum relative work defect 5.51e-13.
The rotated flow discrepancies remain substantial and are explicitly plotted
in `figure-11-orientation-length-diagnostic-labeled.pdf`. Passing conservation
is not evidence that the published orientation errors are reproduced.

The basic toughness trajectory requested through volume 0.1 stops at
0.02615625 with nonlinear maximum-iteration/dtmin failure. All accepted
volume/face/corner samples remain positive, minimum 0.00894650. Its full
accepted-prefix mass/work audit passes (global mass defect 4.74e-13,
maximum cell rate defect 3.28e-10). This verifies the numerical ledger of
that prefix, not a completed toughness benchmark. The low-storage basic
case reaches 0.01 but has negative corner pore fraction -0.000514814;
its continuation stays stopped. Its independent prefix mass/work audit
passes, with global mass defect 3.11e-13 and cell rate defect 5.97e-10.
Passing that ledger does not repair the negative pore fraction.

The fresh printed-trace, tighter-tolerance sigma0 merger preflight completes
through volume 0.01. Its complete mass/work audit and all-saved-time
volume/face/corner pore checks pass: global mass defect 3.59e-13, maximum
cell mass-rate defect 8.39e-12, minimum pore fraction 0.09994624. This new
trajectory remains separate from the failed historical prefixes. Both stress-
unit interpretations now complete through volume 0.1 with positive sampled
pore fractions and full mass/work audits: maximum cell defects are 1.86e-12
for sigma0 and 1.48e-12 for Eprime. The sigma0 stage through 0.85 is running;
full-range and source-resolution comparisons remain incomplete.
The separate `figure-09-audited-printed-prefix-labeled.json` binds both
complete parent chains and their ledgers. At volume 0.1 their pressures
remain 63.98% and 46.36% below the interpolated digitized Figure 9 value.
These are coarse-prefix discrepancies, not an isolated closure-error
measurement or a completed source-figure comparison.
The compressible-water inventory reconstruction additionally matches
compiled cell masses within 1.25e-16. Fluid-density change supplies 55.9462%
of added mass in the sigma0 convention and 0.248274% in the Eprime convention.
Using inlet pressure uniformly over the final pore volume overestimates
this contribution by factors 33.07 and 10.76. These are measured storage
partitions, not a causal explanation of the source-pressure discrepancy;
see `references/notes/merger-inventory.md`.

The near-zero-strain numerical material checks identify and correct a
zero/nonzero-branch spectral lift and cancellation in the exponential
remainder. The stable rebuilt application passes all 15 material cases,
two known-solution row checks, 2D/3D near-identity controls and both smooth
coupled Jacobian suites (intrinsic maximum 2.14e-8; printed benchmark maximum
5.59e-7). Independent 90-digit differentiation of 36 principal-coordinate
states verifies the stable remainder. The first branch correction leaves
the loaded-crack row measurements unchanged. Its full tangent and nonlinear
convergence remain separate open checks; see `references/notes/newton-domain-recovery.md`.
The stable-remainder loaded replay completes with six unique directions/
increments and 48 row records, four library bindings and zero field-restore
defect. Its global relative differences change by less than 4.21e-13.
Neither isolated numerical defect explains this loaded finite-difference
result. A staged h1 merger control keeps material/loading coefficients
fixed while reducing the recipe's seed half-width with the mesh; source
h0.5 and isolated mesh/seed effects remain open.
An additional diagnostic exports the exact displacement directions, verified
against an independent Q1 mass matrix and complete four-rank nodal coverage.
At the saved sharp state, shrinking increments from 1e-9 to 1e-11 reduces
mechanical-row differences by factors 58.20 and 201.38, while pressure-row
differences grow by factors 53.54 and 75.54. Explicit strain-branch crossings
also decrease substantially. These trends bound interpretation of the
whole-vector finite-difference error; they do not establish a missing
derivative, complete tangent accuracy or nonlinear propagation convergence.

The tiny prescribed-strain storage probe exposed an arithmetic
limit in the former material evaluation. At fixed intact damage, water-rate error was
61.3% for strain increment1e-14, and all active fluid rates are zero at
increment1e-16 despite nonzero exact finite-law increments. The nine cases
include single water and gas-water reductions with independent90-digit
references. The general replacement now uses exact determinant increments,
the difference of the implicit mineral equations and telescoping phase-mass
products. All nine cases agree within3.08e-13 relative error. A varying
3D two-solid/two-fluid history agrees within2.78e-15 absolute error; all
15 material cases, intrinsic/printed coupled Jacobians and a damage-active
storage Jacobian pass. New water/gas-water phase-cell ledgers pass, with
maximum cell defects2.43e-13/4.23e-14. The 16/32/64 EG/EV core flood also
passes with the new library. The solver-stall connection remains unproved. See
`references/notes/storage-increment-precision.md`; all conservation thresholds
and previous run statuses remain unchanged.

The subsequent large-change arithmetic check preserves the same finite
mineral law and backward-Euler masses. The original incremental evaluator
fails an admissible prescribed isotropic compression to stretch1e-6.
Equivalent absolute logarithms and mineral roots handle large changes;
small changes retain the accurate increment equations. All three compression
cases agree with90-digit reference mass rates within7.28e-11, the nine tiny
increments remain within3.08e-13, and the 3D history remains within2.78e-15.
Damage/storage and large-pressure-ramp Jacobian defects are6.30e-8 and1.78e-7.
The new four-step intrinsic water/gas-water histories reproduce every saved
scalar report of the previous evaluator exactly and pass both phase/cell
ledgers. These results are separately named `storage-wide-*` and
`finite-storage-compression-wide`; the extreme compression fixture is an
arithmetic test, not a physical fracture benchmark.

The coarse printed-stress Figure9 continuation with sigma0-unit fluid
modulus fails at minimum time step after volume0.329765625, before its
requested0.85. Its57 accepted continuation steps pass the water mass/work
audit, with maximum global/cell-rate defects6.77e-14/8.69e-12; every saved
volume, face and corner sample has positive pore fraction, minimum0.0986661.
Endpoint pressure0.262421 sigma0 is13.86% above the interpolated digitized
source value0.230473 sigma0. This is a verified prefix of a failed run,
with h=2 versus source h=0.5; full merger agreement remains unverified.
See `merger-printed-spectralfix-h2-sigma0-failed-prefix-comparison.json`.

The fixed-seed merger startup comparison now includes h=2,1,0.5 at
injected volume0.001, with the same physical seed half-width1 and frozen
library. All three executions and full mass/work and sampled pore audits
pass. Inlet pressure rises26.62% and187.26% on successive refinements;
the common-position opening changes-3.19% and+3.95%. The source point
pressure is unconverged and opening is nonmonotonic. Common-position
enriched pressure traces and their one-sided ranges are retained in
`merger-fixed-seed-three-mesh-startup.json`; the labeled Figure9 diagnostic
does not establish a full merger or published-curve match.

The R400 h0.5 stable-storage Figure6 control completes volume0.01 with
exit0. Its independent full mass/work audit gives global defect1.55e-12
and maximum cell mass-rate defect1.99e-9; all saved volume/face/corner
pore samples are positive, minimum0.00360219. The same-library zero-step
native restart preserves physical fields exactly on four ranks. Adaptive
continuation toward volume0.1 is live; temporal convergence remains open.
The published startup pressure stroke is clipped at the plot ceiling, so
the raw digitized center near volume0.01 cannot support a pointwise
pressure error score. The new labeled page qualifies this comparison.

The gas-water n32 fixed-support case completes320 steps through time3.2.
`finite-well-gas-water-n32-saved-bounds-global-mass.json` verifies the full
saved Q1+P0 saturation range[0.09562670,0.10062954] and compiled global
phase inventory defects below7e-13. This is a narrower check than the
independent constitutive and complete element-flux audit still running.
It does not establish a converged gas effect or full constitutive audit.

The independent batched intrinsic finite-well auditor passes360
constituent mass/fraction comparisons against scalar Brent roots, with
maximum absolute difference5.00e-16. Five complete saved-data regressions
against completed scalar audits (water/gas-water n8 and n16, water n32)
agree within8.89e-16 across inventory defects, both phase ledgers, raw
saturation bounds and numerical pressure work. Source, quadrature, frozen
entropy coefficients and all acceptance thresholds are unchanged. The
original scalar verifier and its live n32 gas-water audit are preserved.
See `batched-finite-well-auditor-regression-r1.json`.

The n32 gas-water batched full audit completes with independent constituent
mass defect3.89e-16 and maximum gas/water element mass-rate defects
5.36e-12/1.12e-11; global defects remain below7e-13. The original scalar
audit is preserved and still live. All six fixed-support n8/n16/n32
water/gas-water trajectories now have passing full phase/cell audits.
`finite-well-water-gas-three-mesh-comparison.json` quantifies the remaining
sensitivity: gas-water final source pressure changes+23.67%,+2.42% and
maximum damage growth+1093.09%,+10.66% on successive refinements. The n32
gas effect is-3.04% in source pressure and-4.54% in maximum damage growth.
No asymptotic convergence or converged gas effect is established.

The fixed-physical-start temporal fixture preserves all n16 physical and
spatial input bytes, changing only dt and proportional dtmin. Both dt0.01
and0.005 inject reference mass0.0319 by time3.2 after the same switch at0.01.
The four-step coupled gas-water witness passes phase ledgers, with maximum
cell rate defect1.83e-11. The deliberately incorrect dt-based source rule
produces a gas inventory error5.00e-6 and is rejected. Full water/gas n16
baseline audits agree within8.89e-16. See
`finite-well-fixed-start-audit-verification.json`; full time refinements are
running or queued, without a convergence claim.

The first adaptive R400 continuation was interrupted after its last accepted
volume0.022359375; its exit status is unknown and all original simulation
handles are absent. The preserved prefix passes full mass/work and all-saved
volume/face/corner pore audits: maximum cell rate defect1.25e-9 and minimum
sampled pore fraction0.00576096. A new same-library native restart probe
preserves all physical fields exactly on four actual bound ranks. Its
continuation is live under a distinct case name; the interrupted execution
is not relabeled as successful. See the interrupted-prefix restart gate
and `kgd-printed-viscosity-R400-h0p5-storage-adaptive-restart1-t0p1-restart-probe.json`.

All six n8/n16/n32 finite-well water/gas-water dt0.01 trajectories pass
the all-saved-state admissibility diagnostic:321 states each, with9 volume,
12 one-sided face and4 corner samples per cell. The smallest sampled pore
fraction is0.190202 and the smallest deformation determinant is0.987901.
Scalar Brent pore reconstructions agree within1.12e-15 and compiled phase
inventories within4.45e-16. This is a separate physical-admissibility gate;
positivity between samples and propagation convergence are not certified.
See `finite-well-six-cases-all-state-admissibility.json` and its labeled
margin-history PDF.

The original full scalar audit of the completed R400 volume0.01 control
has now finished independently. It reproduces the batched cell-rate defect
within8.28e-25, global mass defect exactly and pressure-work measurements
within7.95e-19. Constitutive mass reconstruction differences remain below
6.86e-16. The scheduling coordinator released its allocation and resumed
all six stored old worker identities; they are no longer suspended.

The superseded old-arithmetic R400 control is subsequently retired
intentionally at volume0.007, after preserving29 output/input/checkpoint
files and its terminal receipt and scientific audits. The accepted prefix
passes full mass/work (global9.21e-13, cell-rate9.24e-10) and all-saved
sampled pore checks (minimum0.00360219). Its nonzero exit is retained with
the intentional-retirement explanation; it is not a completed benchmark
or a solver-reported failure. The two advancing toughness workers remain
active. The old absent h1 queue is replaced by a detached two-rank
wide-storage h1 study; its Eprime staged input matches the earlier recipe
byte for byte. Full coupled results remain pending.

The new Figure11 prescribed-localization gate preserves six earlier default
inputs and meshes exactly. Both localization patterns have opening volume
per reference length0.01024 within3.30e-17 in direct mesh integration. A
fresh same-library aligned pair passes complete EG cell mass/work and
saved-Q2 opening-volume audits. Conductances relative to the ideal slit
are1.000043514 and1.003125365, a0.30817% pattern difference. These are
fixed-geometry implementation/flow checks; node position, damage support
and discrete outer truncation change together. All six cases now pass their audits:26.57° orientation changes are-27.276%
and-25.459%;45° changes are+11.376% and-26.547%. Neither pattern recovers
both source markers. Maximum cell/work defects are9.33e-20/7.92e-13.
Source identification and the full aperture sweep remain unresolved. The earlier
v1 monitoring-path failure is preserved separately and supplies no verified
loader-bound result. Production remains parent EG with quadratic displacement.

The batched orientation auditor preserves the scalar three-point cell/face
flux, pressure-penalty work and heating reconstruction. Twelve bound complete
saved-field comparisons pass across both trace conventions, three angles,
penalty variants, node-centered openings and relaxed displacement fields;
maximum relative physical-integral difference3.34e-12. Production cell/work
tolerances are unchanged. Evidence:
`batched-orientation-auditor-regression-r2.json`. These comparisons verify
array evaluation, not new PDE solutions or published-figure agreement.

The full Figure11 aperture-range counterpart has78 explicitly staged cases
(26 apertures, three angles), gated behind completion of the six-case
localization study. It retains the recorded finite strip and between-node
geometry, printed benchmark stress, sole finite solid law, EG pressure and
Q2 displacement. Every case requires actual library binding, successful
execution, full cell/work and saved-opening audits. The controller has begun the first
solve after all six prerequisite cases passed. This is incomplete
source-figure verification; source mesh/domain matching
remains unresolved. See `orientation-fullrange-v1-staging.json`.

The interrupted R40 h=0.2 Lobatto7 recovery-ready prefix is now independently
audited through0.0001875 (two accepted steps, target0.001): global/cell mass
defects6.00e-15/5.09e-11, sampled minimum pore fraction2.56668e-4 and mineral
root difference8.89e-16. Its null exit and missing original terminal loader
receipt remain explicit. Integrated time-discrete energy defect is29.99%
of injected work; no energy-convergence claim follows. A same-theory
physical-field continuation is staged with fresh numerical material history;
four-rank zero-step continuity and full subsequent audits remain required.
See `recovery-ready-r40-physical-restart-staging.json` and the interrupted
prefix mass/pore receipts. No duplicate simulation has been launched.

The h1 Eprime merger preflight completes0.01 with mass/cell defects
6.91e-14/2.28e-13 and all-saved sampled pore minimum0.0998507. The discrete
energy defect is5.46% of injected work; it remains a diagnostic. A same-
first-step comparison of seed half-width1 and0.5 at h1 gives+61.18% inlet
pressure and+10.86% common-position2u_y(0,1), with different actual grids,
damage support, original probe positions and MPI count explicitly recorded.
This is a combined geometry sensitivity, not isolated seed effects or mesh
convergence. The labeled comparison is included in the45-page dossier.

The recovered R40 fine-prefix runner is now frozen and queued against
actual four-worker availability, with one slot reserved for orientation.
It requires a four-rank zero-step continuity and actual-loader gate before
coupled advance. No new fine-prefix application has yet been launched;
queue state is not scientific verification.

The compiled transient equivalent-solid reduction now passes four16-cell
startup runs (water-only and gas–water, each single A and calibrated A/B).
Same finite law, intrinsic shear, parent EG/EV and Q2 displacement; all saved
nodal/element fields agree within3.69e-14. Actual-constituent scalar cell
inventories agree within3.61e-16. Global/element phase defects are at most
3.55e-13/1.74e-11. Damage remains constrained at its initial value; this is
not growing-crack, large-deformation or mesh/time-convergence evidence.
Receipt: `transient-equivalent-solid-reduction-r2.json`.

The active-damage equivalent-solid reduction passes four new coarse cases
with declared rate1 and Gc2.5e-5. Damage grows3.63e-5–4.55e-5 monotonically;
single A and equivalent A/B damage histories match exactly. All-field
difference is at most6.95e-14; independent scalar inventory defect4.17e-16;
global/cell phase defects6.57e-11/1.36e-9. These are short coupled
implementation checks, not resolved propagation or convergence. Explicit
material-data auditing reproduces four old ledgers exactly and rejects
wrong toughness with3.56e-5 inventory error (required2e-10).
See `transient-growing-damage-solid-reduction-r2.json`.

The unrequested-elastic-work optimization passes15 independent material
probes, volume/coupled box Jacobians (max6.36e-8/5.77e-8), direct old/current
energy initialization, six old/new prescribed-flow consumer masks, one16-cell
EG/EV core flood and a same-input evolving-damage gas/water replay. All
steady-flow and evolving-damage replay fields match exactly; core physical
fields differ at roundoff. Initialization always computes the full response.
This is evaluation-work verification, not new figure matching or convergence.
See `active-property-evaluation-verification.json` under provenance.

The compressible-water merger's derived undrained metadata now includes
fluid storage. Six reference-state sealed-compression HEX27 probes give
maximum relative bulk-tangent defect1.71e-10 and water-mass defect9.72e-16.
Both generated propagation inputs remain byte-identical. Historical22
receipt corrections are recorded as sidecars; original receipts and frozen
running cohorts are unchanged. This is an analytical/material gate, not
propagation or figure agreement. See `merger-fluid-storage-metadata-r1.json`
and `references/notes/merger-undrained-metadata.md`.

The circular exterior reference has an exact symbolic equilibrium/traction
check,72 independent exterior volume-energy versus boundary-work checks
(maximum defect7.58e-14), and144 finite-annulus convergence checks. Removing
modal cross-coupling gives at least4.97% work error and is rejected. This is
an analytical boundary reference, not the published source algorithm or an
implemented MOOSE boundary. Its single-mesh QUAD9 prerequisite passes three
geometry refinements and two compiled four-phase constant-material probes;
volume differences are below1.47e-14. See `circular-exterior-reference-r1.json`,
`circular-mesh-material-r1.json` and `references/notes/circular-exterior-boundary.md`.
Manuscript traceability, exterior pressure/loading selection, consistent
boundary residual/Jacobian and coupled modal/radius convergence remain open.

The circular exterior now has manuscript traceability and three implemented
objects. The corrected cf1 build passes four independent discrete saddle
systems (all-field defect2.54e-14, boundary work1.89e-14, full Jacobian1.65e-8),
another G/K calibration, and a two-rank replay (field difference1.78e-15).
Four actual finite-material mechanical patches pass independent energy,
volume, modal projection and virtual work (max9.48e-12). Geometric refinement
reduces normalized affine displacement error1.8181e-4 to2.3613e-5. These
prescribed-pressure/damage patches do not test phase transport or fracture.
The failed first unsigned-sign candidate remains archived and was never used
by a figure run. Scientific review, exterior loading/state selection, circular
no-normal-flow constraints, complete coupled work/ledgers and modal/radius
convergence remain required before hydraulic adoption.

The native R400 continuation now completes volume0.1 with39 audited steps,
global/cell mass defects1.48e-11/6.02e-10 and all-saved sampled pore minimum
0.00452233. Its integrated energy defect is0.6114% of injected chemical work;
numerical pressure work is0.0618%. A newly labeled R40/R400 comparison shows
3.81% lower endpoint pressure and0.0711% greater opening in R400. Refined
intervals, steps, restart history and frozen libraries differ, so this is not
an isolated domain study. Raw endpoint pressure differences from digitized
source centers are+10.02%/+5.83%, both within broad retained stroke bounds.
Full source range and boundary matching remain open. The46-page comparison
dossier now includes this completed-segment page.

The original Figure11 full-range controller stopped after64 audited cases:
the next solve exits0 but fails the3e-11 cell-mass gate at1.2034e-10.
Stricter Newton/MUMPS refinement fails to converge. Decimal-load trials pass
mass/work but fail the unchanged1e-8 full pressure homogeneity gate.
Those failures remain preserved. Exact binary loading, with consistent
absolute nonlinear scaling, passes flux/CG-pressure/P0-pressure/heating
homogeneity to roundoff, the original cell/work/geometry gates, and a largest-
aperture guard. A continuously mapped first replay passes before a new frozen
controller advances the14-case upper range. These are normalized actual-load
ledgers; unit-load absolute residuals are not back-certified. See
`orientation-binary-qualification-r4.json`,
`orientation-binary-tail-v1-staging.json` and
`references/notes/orientation-pressure-normalization.md`.
The47-page dossier includes the original64-case accepted prefix. Source
geometry, pressure accuracy and complete figure agreement remain open.

The first circular DG1 multiplier trace candidate fails its preliminary0.05
conditioning gate at subdivision16. A separate diagnostic retains that
failure. A replacement DG0 reaction multiplier with explicit phase-pressure
lifting passes the same threshold (minimum0.94291) and boundary pressure/mass
and reaction work checks on four meshes and two deformation states. This is
an analytical boundary-space gate, not a MOOSE or coupled-flow result.
See `normal-flux-pressure-lift-reference-r1.json` and
`references/notes/circular-normal-flow.md`. Trace the replacement in the
manuscript before implementing it; then require full phase ledgers, work,
manufactured slip, Jacobian, serial/MPI and mesh/radius checks.


The completed Figure5 controls now compare a5 L7/L9 and a10 L7, using the
actual clamped finite-square boundary. The a5 pressure peaks differ by
0.001724%; the a10 peak is 4.24% above LEFM and 6.75% above the nearby source
marker. Different libraries, load controls and exterior assumptions prevent
a convergence or published-figure reproduction claim. The corrected labeled
49-page dossier and input-bound evidence are recorded in
`completed-figure5-and-finite-well-time-controls.json` under provenance.
Both n16 half-step finite-well trajectories pass 641 saved-state sampled pore
checks. Final pressure changes are below 0.0009%; startup differences reach
0.86% of peak. Rank count changes 4 to 2 with the time step; spatial gas-effect
convergence remains open.

The new moving circular A/B gas/water fixture solves actual finite aggregate
equilibrium with separate compressible fluids and the conservative circular
exterior. At 20 cells over two accepted advances, separate global inventories
and aggregate interior/exterior weak power pass. The independent material
chemical-conjugacy identity also passes. These are implementation and
material-identity gates, not moving-cell mass, numerical chemical-work or
physical fracture validation. The first two work-auditor failures are
preserved: an absent INITIAL volume output and an incorrect reference
exterior off-diagonal coefficient. Correcting that coefficient leaves the
production equations and 2e-8 power gate unchanged. See
`CIRCULAR_MOVING_TWO_FLUID.md` and the new receipts. Full-matrix finite
differences at the initial tension/compression switch are distinguished from
tests at later strained iterates; global initial-switch agreement is not
claimed. Moving phase ledgers, numerical work, detector checks, convergence
and scientific review remain open before hydraulic-figure adoption.


The moving circular EG phase audit now reconstructs full reference fluxes,
tensor pressure penalties, separate CG/cell mass rows, the same-state entropy
detector, accepted-state viscosity, relative phase momentum and normal
boundary work. Six serial/MPI/mesh/time cases pass their positive checks:
maximum cell/CG residuals 6.61e-13/2.23e-13, sensor error 5.05e-9, relative
phase-work error 2.03e-13 and absolute combined energy defect 1.18e-13.
Signed numerical chemical work and measured backward Euler material/exterior
defects are recorded separately from intrinsic/Darcy heating.

The original 320-cell audit stops because the omitted continuous-adjoint
signal 2.69e-12 is below the unchanged 3e-11 mass gate. The failed log and
source remain intact. Its final positive-check receipt explicitly binds the
coarse-case omission witness; all four coarse omissions exceed their
original thresholds. Positive fine-mesh tolerances are unchanged. This is a
scoped omission witness, not a claim that every refined case detects every
omission at the same absolute scale.

The standalone labeled `circular-moving-mesh-time-controls-r2.pdf` records
20/80/320-cell and 2/4/8-step comparisons. The last mesh refinement changes
radial/tangential nonuniform modes 0.00721%/0.1026%. The last time refinement
changes them 2.72%/4.01% and heating 3.57%, despite a mean-pressure change of
only 0.000494%. Temporal accuracy remains unresolved. Circle geometry changes
with mesh. These tests do not establish radius/mode/source-loading accuracy,
fracture growth or hydraulic-figure adoption. See
`references/notes/moving-circular-eg.md` and the active equation map.


Nonzero exterior loading now has nine finite-pressure mechanical patches,
using the parent phase-volume weights. Prescribed-pressure A/water and
A/B/gas/water cases pass independent pressure-transform virtual work, stored
energy and volume checks. Their finite/linear dilation differences halve
with pressure: A/water 0.3934%/0.1964%/0.09809%, A/B 0.4295%/0.2142%/0.1070%.
Two curved meshes approach the nonlinear ideal-circle reference. These
intact patches do not solve phase transport or verify crack propagation.

Three fully coupled closed A/B gas/water ramps with prescribed exterior
pressure and remote nominal stress pass both EG phase ledgers, frozen EV,
normal/relative phase work and the combined energy ledger. The far-motion
and remote-stress source powers are retained separately; omitting either
fails the original 2e-8 absolute energy gate. The exterior backward Euler
defect agrees with the positive quadratic change of perturbation modes.
Serial/MPI fields agree within 7.73e-16 scaled error. The largest combined
energy defect is 9.49e-14. The half-step total nonuniform radial/tangential
amplitudes change 4.93%/4.40%; raw perturbation coefficients change about 8.1%.
The labeled comparison and receipt distinguish those frames. Time accuracy,
radius/mode and source-loading convergence remain open before source-figure
adoption. Scoped C6/C7 acceptance is recorded below. See `LOADED_EXTERIOR.md` and
`loaded-exterior-finite-and-coupled-checks-r3.json`.


C6/C7 now has three independent exact ACCEPT simulated reviews on
snapshot 336a354846b4e0cb2d5ab7c3c59571e3769113abd308bd7b83428923bc2c3fdc.
Three subsequent Foster checks required no source edits; scientific source,
structural/digit invariants and PDF identity preserve that scoped acceptance.
The review response fixes executable-relative resources, the live absolute
mesh path and dependency records. A relocated frozen coupled replay reproduces
all saved fields exactly and passes fresh independent mass/work audits.
See `circular-boundary-scoped-acceptance.json` in provenance.

The supplemental quarter-step and 80-cell prescribed ramps pass the original
ledger gates. The next time halving changes total nonuniform modes 2.97%/2.61%;
the 20-to-80-cell change at dt 0.005 is 0.178%/0.856%. These are sensitivity
controls, not established time accuracy. New rectangular-core circular mesh
geometry has sampled positive Jacobians and conforming complete boundaries.
Its coarse h = 1 case fails the unchanged 1e-4 relative-radius target; h = 0.5 and
h = 0.2 pass. Geometry alone does not verify a fracture field or growth threshold.


Six new fixed-damage circular crack cases pass independent scalar-potential
mechanical work, reference energy, volume and sampled positive-pore checks.
They use the sole finite material with A/water, prescribed uniform pressure,
Q2 displacement and explicit parent-weighted exterior coefficients. No flow,
phase-mass or damage equation is solved in these mechanical controls.
The u_y(0,2) probe changes -0.00184% for radius 30 to 60, below 1e-9% for
four to eight modes, +25.02% for h = 0.5 to 0.2, and -49.70% between zero
remote total stress and zero far-field strain. The last choice changes
prescribed physical loading and is not a discretization error. Radius
changes the graded ring; mesh refinement changes the circle approximation.
These are sensitivity controls, not spatial convergence or source matching.
See `FIXED_CIRCULAR_CRACK.md` and
`circular-fixed-crack-boundary-mesh-controls-r2.json`. A further h = 0.1
calculation is separate and must pass its audit before use.


The h = 0.1 fixed-profile calculation reached the 16-iteration limit without
convergence. The failed receipt and log remain preserved. Increasing only
the iteration budget to 80 gives a converged state with the same equations,
load, tolerances and library; its independent mechanical audit passes.
The u_y(0,2) sequence is 0.0006962054, 0.0008704074 and 0.0009659976 on
h = 0.5, 0.2 and 0.1. The last change is 10.98%, so spatial convergence
remains unresolved. The maximum sampled displacement-gradient norm increases
from 0.00265 to 0.00808 and 0.01790. The labeled three-mesh plot is separate
from the published-figure comparison dossier.

Zero-pressure finite preparation now solves displacement and damage from a
prescribed damaged line. The exponential profile is only a solver guess;
irreversible history begins after this prepared state. Independent scalar-
potential initial and loaded phase KKT checks pass, including gradient and
wrong-pressure negative controls. The prepared native checkpoint reproduces
all initial fields and boundary amplitudes exactly during a two-step pressure
loading preflight. Damage never decreases. All saved-state pressure, energy,
volume and sampled pore/J checks pass. Independent directional work retains
both water-pressure-volume work and prescribed far-field motion, with measured
signed material finite-step and positive quadratic exterior remainders.
Both source omissions fail the original relative work gate. See
`PREPARED_CIRCULAR_CRACK.md` and
`circular-prepared-crack-and-pressure-prefix-r1.json` in provenance. These are
mechanical pressure-bath checks; they do not solve phase transport or establish
a propagation pressure, spatial/time convergence or Figure 5 agreement.

The finer h = 0.2 preparations for half-lengths 5 and 10 now pass initial
damage and mechanical-work audits. The a = 5 eight-advance continuation to
pressure 4e-5 passes all four independent checks, including a zero-pressure
omission signal 1.90e-4 above the unchanged 1e-5 phase gate. Its primary damage
receipt is `circular-prepared-pressure-a5-h0p2-R30-m8-t1p1-phase-r2`;
the source-ambiguous `phase-r1` is excluded. See
`circular-fine-pressure-eight-advance-qualified-r1.json` in provenance.
The fixed-history KKT correction and eight analytic box-minimizer checks are
recorded separately in `loaded-phase-fixed-history-KKT-r1.json`. The labeled
opening/contour plot is a saved-path diagnostic, not a critical-pressure result.

The fixed-pressure stability protocol is recorded in
`references/notes/pressure-controlled-propagation-criterion.md`. Exact algebra
checks in `prescribed-pressure-stability-algebra-r1.json` verify the affine
exterior contribution to the pressure conjugate and the modal correction
needed when comparing successive pressure steps. A positive-definite quadratic
control has a negative load-conjugate slope, demonstrating why that slope alone
cannot certify instability with this prescribed affine background. This is a
finite-dimensional algebra check; no fracture eigenmode or propagation pressure
is established by it.

The scalar finite potential now supplies a fixed-pressure curvature check in
the saved displacement direction and the damage direction restricted to free
vertices. Both tested accepted states pass three difference-size checks and
have positive curvature in this two-dimensional subspace; six exact quadratic
controls include an indefinite Hessian. The fixed affine-background correction
is retained. See `fixed-pressure-two-direction-curvature-r1.json` in provenance.
These states have different pressures and resolutions; the check establishes
neither spatial convergence nor full constrained stability.

The length10 five-step pressure prefix passes native history, phase equilibrium,
mechanical and source-power audits. The length15 zero-pressure preparation also
passes phase and mechanical checks. Their provenance records are
`circular-a10-pressure-five-advance-qualified-r1.json` and
`circular-a15-prepared-crack-r1.json`; longer pressure paths remain separate.

Explicit `--allow-failed-prefix` support retains failed execution status while
auditing only accepted saved states, with both requested and accepted endpoints
recorded. Ten synthetic guard controls pass. A completed coarse-run regression
reproduces every common result of the four original audits exactly, with
unchanged numerical gates. See `explicit-pressure-prefix-reader-verified-r1.json`.
An audit pass on a prefix does not establish completion of its failed run or
identify a critical pressure. Physical failed-prefix audits remain pending.


## GOAL item 9: flow resolution in a propagating opening

Status: **outstanding** for both the single-fluid and capillary gas--water
cases. Protocol: `reference_model/wilson_landis/OPENING_RESOLUTION.md`.

| Gate | Category | Required evidence | Current status |
| --- | --- | --- | --- |
| Objective opening and current-cell measurement | Implementation / finite deformation | Common-coordinate solid-side trace extrapolation, affine/rigid-motion controls, known localized opening, actual quadratic-map cut spacings and cell counts | Geometry controls pass (`opening-current-geometry-controls-r4.json`); first saved-field diagnostic recorded; physical side acceptance and localization/flow extraction pending |
| Fixed-width baseline | Analytical | Applicable pure-fluid and uniform-fraction slit profiles and cubic conductance with independent aperture | Existing scoped evidence; not a propagating-opening pass |
| Single-fluid moving opening, physical viscosity | Coupled convergence / physical validation | About 8 actual current elements versus 16, then 32 where needed; matched stages and distances; separate opening/damage/velocity-gradient localization; profiles, integrated flux and applicable conductance | Outstanding |
| Capillary gas--water moving opening, physical viscosities | Coupled convergence / physical validation | Repeat after single-fluid acceptance; both intrinsic velocities, phase fluxes and mass ledgers, capillary work and appropriate conductance reference | Outstanding |
| Resolved range and tip limit | Convergence / reporting | Measured opening interval and uncertainty, smallest verified opening, closest verified distance behind tip, unresolved/failed stations, material/loading range and refinement differences | No range established |
| Matched Wilson--Landis correction | Source fidelity | Retain and label the published apparent-viscosity correction in the matched benchmark branch | Retained; separate from physical-viscosity evidence |

Working spatial targets are 2% opening and phase-flux differences, and 5%
relative L2 profile-difference and peak-speed errors. Record raw errors and
sensitivity to 2%/5% accuracy levels. Preserve the existing conservation,
positivity, Jacobian and weak-work gates. Control longitudinal/time error and
stabilization influence. Eight is tested, not presumed sufficient. A fixed
slit, a pressure-bath mechanical prefix or a damage-band element count does
not close either propagating-flow gate.


## One-solid conservative manuscript specialization

The active equations now use one solid and separate conservative gas and water
masses. Solid reference mass is fixed. The action, thermodynamic identities,
weak forms and entropy detector contain no chemical source or transfer-potential
terms. The finite constitutive law and small-opening reduction are retained.
The equation-map header records the label migration and interface status.

| Gate | Evidence | Status and scope |
| --- | --- | --- |
| Accepted finite energy and reduction displays | Twelve normalized source-display comparisons against the archived pre-specialization source | Unchanged; no claim of complete hydraulic recovery |
| Exact constitutive reduction | `reference_model/reduction/proof.py`; `build/reference-model/reduction/symbolic.json` | Ten exact identities pass |
| Numerical constitutive reduction | `reference_model/reduction/check.py`; `build/reference-model/reduction/evidence.json` | Energy, stress, fluid content, damage and microstress converge under the prescribed small-opening scaling; finite intact law, compression split and frame indifference pass |
| Conservative two-fluid power and variable-fraction tests | `reference_model/reduction/verify_two_fluid_power.py`; `one-solid-two-fluid-power-r1.json` | Exact intrinsic-gradient, flux/solid variation and aggregate-heating identities pass; integrated omission controls detect missing fraction-gradient work for moving and stationary solids |
| Source and rendered manuscript | `provenance/one-solid-conservative-specialization-20261204-r1.json` | Build, cross-references and delimiter layout pass; pages 2, 13 and 20 inspected |
| One-solid interface and coupled checks | Current one-solid receipts below | Material, Jacobian, storage, matrix EG, capillary box and intrinsic slits pass; full propagation and spatial capillary transport pending |
| Scoped scientific acceptance | `reviews/one-solid-conservative-20261204-r2/acceptance-summary.json` | Three exact ACCEPTs for the specialized equations; later new results and whole-project final review remain outstanding |
| Moving-opening resolution | GOAL.md item 9 | Outstanding |

The power check uses prescribed analytic fields. It verifies the derived work
identities, not a coupled MOOSE solution, transport convergence or an opening
resolution range.


## One-solid implementation and core-flood baseline

The material accepts one solid datum and intrinsic densities in s/g/w order.
The solid reference mass is fixed. Aggregate momentum consumes that single
mass. There is no selectable second solid or variable solid-mass evolution.

| Gate | Fresh evidence | Outcome |
| --- | --- | --- |
| Compiled finite material | `one-solid-compiled-material-r1.json` | Ten finite, nonuniform, capillary/compressible and single-water cases pass independent scalar-energy expectations; multi-solid input rejected |
| Variable solid-mass rejection | `one-solid-retired-variable-mass-r1.json` | Fails explicitly before computation |
| Volume FE Jacobian | `one-solid-volume-jacobian-r1.json` | Relative Frobenius defects 6.38e-8; local mass constraints, not transport evidence |
| Complete phase storage | `one-solid-storage-history-r1.json` | Four prescribed states pass reconstructed gas/water backward-Euler differences and constant solid mass |
| Matrix centered EG/entropy-viscosity flood | `one-solid-core-flood-eg-ev-r1.json` | 16/32/64-cell L1 errors 0.05376/0.03028/0.01701 under joint mesh/time refinement; phase mass and independent coefficient/freeze reconstruction pass |
| Core-flood figure | `one-solid-core-flood-eg-ev-r1-figure.json` | Profiles, pressure, breakthrough and errors included in active manuscript; raw undershoots reported |
| Prepared-pressure work diagnostic | `pressure-envelope-work-diagnosis-r1.json` in provenance | Analytic envelope derivative and refined differences resolve old fixed-step failure without relaxing gates; failed executions remain failed |

The one-solid interface proof and source bindings are in
`provenance/one-solid-interface-and-core-flood-20261204-r1.json`.
Spatial capillary matrix flow, circular fracture input adapters, full
KGD/Wilson--Landis comparisons and item 9 remain outstanding. Older receipts
retain their old interface and scope. No matrix result closes a fracture gate.

## One-solid capillary, closure and coupled-input checks

The archived bindings and exclusions are in
`provenance/one-solid-coupled-capillary-slits-and-source-allocation-20261204-r1.json`.
These results extend the implementation baseline; they do not complete item 9.

| Gate | Category and evidence | Outcome and limit |
| --- | --- | --- |
| Homogeneous capillary storage/work | Implementation; two `one-solid-capillary-box-*-r2.json` receipts and `one-solid-capillary-box-field-reference-r1.json` | Both phase masses, all saved fields and weak work pass in intrinsic/relative variables; maximum Jacobian defect 5.89e-8; no spatial capillary transport |
| Intrinsic fixed-opening flow | Analytical / implementation; `one-solid-intrinsic-fixed-channels-r2.json` | Twenty cases pass actual phase-fraction and width sweeps, both pure-fluid limits and variable-fraction work; maximum flux defect 5.93e-9 and weak-work defect 5.01e-15 |
| Point source with auxiliary boundary faces | Implementation; completed old-library r2 and fixed serial/MPI2/relocated receipts | Old boundary dilution reproduced; corrected arithmetic bulk-cell allocation passes eighteen cases; initial bootstrap-failed r1 excluded |
| Single-water coupled KGD input port | Implementation; `one-solid-kgd-printed-corner-R40-h0p5-port-r2.json`, mass/work and endpoint-work audits | Two accepted steps; global mass 5.97e-15, cell mass-rate 2.27e-10, relative endpoint work 1.14e-7 against unchanged 2e-6 gate; finite square, no figure or propagation agreement |
| Source-fix KGD replay | Regression; `one-solid-kgd-point-source-bulk-filter-replay-r1.json` | Identical inputs and exactly identical saved fields before/after bulk-source fix; cannot explain earlier KGD differences |

The finite-step energy difference has a measured signed material backward-
Euler remainder. Endpoint weak work passes after accounting for that remainder;
no energy-stability theorem or zero raw energy defect is claimed. The published
apparent-viscosity correction remains in the source-matched preflight. Physical-
viscosity propagating-opening convergence remains a separate outstanding gate.

## Opening and actual current-cell measurement controls

`opening-current-geometry-controls-r4.json` passes seven groups of independent
geometry checks. The known localized-jump traces are objective under finite
rotation and common deformation. Exact curved-edge lengths and bubble inverse
maps detect loss of quadratic geometry. Known uniform current meshes recover
8, 16 and 32 elements. In a deliberately localized opening, nominal reference
counts 8/16/32 still give only two intersected current cells and effective
counts 1.60/1.78/1.88. Invalid/ambiguous geometry is rejected.

`one-solid-kgd-current-opening-diagnostic-r4.json` applies the measurement to
two sections of the accepted short, source-corrected finite-square preflight.
Candidate openings depend on side-fit choices, and current cell sizes greatly
exceed those candidates. No physical sides or resolved range are accepted.
The first reader attempt failed on masked-array handling before measurements;
its failure receipt and source are preserved. These diagnostics supply no
new propagating-crack, physical-viscosity or figure-reproduction pass.

## One-solid circular KGD coupled baseline

The circular adapter uses the finite solid, a zero-width damaged seed line,
zero-pressure mechanical preparation, explicit linear exterior moduli, EG
pressure and quadratic displacement/relative volume flux. The named source
comparison retains the printed trace and published viscosity correction.

| Gate | Evidence | Outcome |
| --- | --- | --- |
| Preparation and transfer | `one-solid-circular-kgd-R30-h0p5-m4-r3-prepare.json`; mass audit below | Equilibrated finite-material state; Q2 displacement/Q1 damage match within 5.56e-17; non-DOF boundary output differences recorded separately |
| Curved-mesh constitutive inventory and every CG/P0 mass row | `one-solid-circular-kgd-mass-r3.json` | Two advances; constitutive average 2.42e-16, global mass 6.52e-15, cell rate 7.38e-11, continuous rate 4.50e-11 |
| Combined interior/fluid/exterior endpoint work | `one-solid-circular-kgd-endpoint-work-r2.json` | Maximum relative defect 1.56e-10 against unchanged 2e-6; material/exterior remainders measured separately |
| Exterior modal and normal-flow constraint | Same work receipt | Modal defect 8.05e-20, face-mean reference normal volume flux 2.95e-26; current normal/total flux L2 ratio about 1.4%, so no pointwise finite-mesh constraint claim |
| Nonlinear stopping control | Earlier `one-solid-circular-kgd-endpoint-work-r1.json` and tighter replay | Initial 2.93e-6 defect fails; changing only nonlinear tolerances passes; failed receipt preserved |

Full time histories, mode/radius/mesh and hydraulic source-limit convergence
remain outstanding. A longer run is tracked in the live checkpoint. These
short corrected-viscosity states do not close physical-viscosity item 9.

## Circular KGD continuation and startup controls

| Gate | Evidence | Outcome and scope |
| --- | --- | --- |
| Native material/variable history and checkpoint preservation | `one-solid-circular-kgd-native-field-replay-r1.json` | Exactly zero difference in all saved fields at restart and final state versus the uninterrupted three-step solve; parent checkpoint unchanged |
| Independent native/fresh phase and work checks | `one-solid-circular-kgd-native-mass-r1.json`, `one-solid-circular-kgd-native-work-r1.json`, corresponding fresh-three-step receipts | All CG/P0 phase rows and combined interior/exterior endpoint work pass; not a long-history accuracy result |
| Restart guards | `one-solid-circular-kgd-native-guards-r1.json` | Four intentional changes to radius, material, mode count and controller rejected before MOOSE launches |
| Volume/face/corner admissibility | `one-solid-circular-kgd-three-step-admissibility-r1.json` | All 25 independent samples per bulk cell/state pass; minimum pore fraction 8.45e-4 at final corner samples; no global positivity certificate |
| Gradual adaptive startup | Live checkpoint and frozen adaptive-startup cohort | Starts at 1e-5 with growth factor 1.2; accepted advances observed; final completion and full audits pending |

The simultaneous large-step control remains a distinct numerical experiment.
Do not infer that either live run has completed or passed admissibility at all
saved states. A terminal execution receipt and complete audits are required
before adopting either history.

## Consistent hydraulic small-opening family

The manuscript derives the fixed-physical-viscosity family in
`sec:wl-hydraulic-scaling`. This is the named comparison with the full source
apparent-viscosity correction, not the active intrinsic-shear opening study.

| Gate | Evidence | Outcome and limit |
| --- | --- | --- |
| Exact balances and smooth viscosity scaling | `hydraulic-small-opening-exact-and-viscosity-r3.json` | Exact branch identities, source toughness invariant and mass/force/power orders pass; missing cutoff/permeability scaling detected |
| Six coupled finite scales | `hydraulic-small-opening-coupled-six-scale-comparison-r2.json` and per-scale mass/work/admissibility receipts | eta=1, .5, .25, .125, .0625, .01; two accepted comparison advances; normalized cell/CG ledgers and work pass without weakened gates |
| Pressure and flux differences | Same comparison and `hydraulic-small-opening-coupled-prefix-figure-r4.json` | Last two pressure halving ratios .508/.508 and flux .513/.510; fixed-mesh startup trend, not a developed KGD or source-figure comparison |
| Failed unscaled longer paths | `circular-kgd-large-start-failed-prefix-admissibility-r1.json`, `circular-kgd-adaptive-start-failed-prefix-admissibility-r1.json` | Both actual execution codes remain 1; accepted corner fractions reach -3.30e-4 while volume samples stay positive; excluded from physical verification |
| Longer reduced-opening path | Live checkpoint | eta=.01, fixed physical viscosity and consistent input/time scales; completion and full-history gates pending |

The first raw-formula numerical check lost reference precision; its extended-
precision correction retains the same identity gate. A subsequent receipt
serialization failure and the first normalized-auditor coordinate-shadowing
failure are preserved. None changed a physical equation, simulation field or
verification tolerance. The corrected r2 hydraulic cohort has the current
normalization audits. Scientific review of the new derivation and results is
pending; old scoped acceptance does not cover this addition.
