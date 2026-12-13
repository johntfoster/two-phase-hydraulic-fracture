# Prepared crack comparisons for finite grain compliance

This sequence advances GOAL item10 after the confined-water test. It does not
replace the full Wilson--Landis figure series or item9 opening-resolution gate.
The material and phase balances trace the same manuscript equations recorded
in `moose_app/EQUATION_MAP.md`.

Use `validation/reference_model/prepared_compliant_fracture.py` with required
`--grain-compliance zero` or `physical` and the separately built finite-compliance
app. Its default app is the frozen f79 cohort. Both stages pass explicit beta_s;
physical beta_s=1/K_s, zero beta_s=0. Material and receipt metadata agree. Each
choice prepares its own equilibrium and initializes its own phase inventories.
Reuse requires the same explicit compliance, material, library and preparation
input bytes. Cross-compliance equilibrium projection is rejected.

The first matched matrix is named `compliant-{water,gas-water}-n24-two-step-`
`{zero,physical}-r1`. It uses576 uniform QUAD9 cells on the6-by6 reference
square, quadratic displacement/velocity, Q1 damage and centered CG1/P0 EG
pressure and saturation with the parent frozen entropy viscosity. The two
fluids retain separate mass balances. Gas is absent in water cases and initially
occupies saturation .25 in gas-water cases. The latter use capillary curvature
1e5 Pa; injection supplies water. Fluid viscosities are1e-3 and1.8e-5 Pa s.
Other physical data and unit scales are in each bound physical-case manifest.

The clamped skeleton and no-slip fluid boundaries enclose a finite compact
source of half-width .75 centered at(3,3). Its support aligns with cell faces.
Use rate .01 in the documented reference mass/time/thickness units, dt .05
and end .1. The source-free first step checks the preparation before injection.
Both stages use SEVENTH quadrature, automatic scaling, VI Newton and direct
LU/MUMPS, with identical tolerances and two MPI ranks. PETSc line-search
monitoring and per-step nonlinear/linear counts expose solver behavior.
Do not infer success or solver improvement from positive analytic storage.

`finite-grain-compliance-field-reference-r1.json` qualifies the new implicit
fraction gradients and envelope work derivative against independent bracketed
roots and scalar unrelaxed potential differences. Maximum root error is8.89e-16,
scaled directional discrepancy1.42e-10 and fraction-gradient error1.51e-11.
Its source bindings must match before field audits. Old reader sources and
mapped libraries remain unchanged.

After each terminal execution receipt, run the transfer/stationarity check
with exact seed and boundary requirements. Run `audit_compliant_fracture.py`
for transport, mechanical, fluid (passing the mechanical receipt name), and
admissibility. The adapter retains all existing gates; it supplies explicit
compliance to scalar material, gradient and work readers. Admissibility checks
all saved states at volume/facet quadrature and corners, reading nodal or
elemental phase fields as actually saved. The early r1/r2 preparation-reader
failures are retained separately. They do not change any solved state.

Use `compare_compliant_solver.py` for each terminal pair. It requires identical
decks after replacing only beta_s and the independent prepared-state file.
It reports source-weighted inlet pressure, full pressure ranges, iteration
counts and line-search monitor records. Exact rejection counts are reported
only for unambiguous all-full-step monitors; retain the raw monitor otherwise.
Pressure/solver comparisons alone do not certify the separate mass/work gates.

This576-cell matrix is an initial solver and ledger comparison. Its spacing
.25 exceeds the physical opening and does not establish resolved crack flow.
Subsequent physical-compliance propagation must use consistent preparations,
longer histories, actual opening/normal-spacing/localization measurements,
approximately eight elements across the opening and finer controls. Retain
zero compliance and the published viscosity correction for matched
Wilson--Landis figures.

## Direct enrichment jump and accepted water pair

Use `prepared_enrichment_jump_fracture.py` for subsequent prepared runs.
It wraps the explicit-compliance runner and evaluates the interior pressure
jump from p_cell (water) and p_cell+gamma''*S_cell (gas). Shared conforming
CG traces cancel analytically. This restores the pinned parent's direct P0
evaluation and traces `eq:active-eg-enrichment-jumps`; absolute pressures in
volume terms and reservoir fluxes remain full phase pressures. The app library,
centered/entropy fluxes and all physical laws remain unchanged.
`EG-enrichment-pressure-jump-compiled-r2.json` qualifies the evaluation with
assembled facet negative controls. Source and JIT-environment failures remain
archived; no tolerance was changed.

The new `enrichment-jump-water-n24-two-step-{zero,physical}-r1` pair reuses
the exact same-choice preparations. Both terminal runs and their transfer,
mass, admissibility, mechanical and fluid-work gates pass. Raw mechanical
receipts retain failure of the exact-zero solid boundary increment test
(about1e-29); `audit_compliant_essential_work.py` accounts for its explicit
test lift at the unchanged work gate and does not clip any saved field.
Pass that corrected mechanical receipt to the fluid-work audit.

The input-matched pair gives source-weighted pressures137.9233155 and
137.3792744 kPa at1ms, with6 and4 Newton/direct-linear iterations respectively.
Both steps have size0.5ms. The zero case accepts one quadratic backtrack;
the physical case uses full steps. This short direct-solver observation is
not a general conditioning or opening-resolution result. Section7.1 and
Table1 of the current manuscript report the verified water evidence.

The corresponding direct-P0 capillary gas-water runs also exit0 with verified
rank libraries. Their saved-field audits are pending at this checkpoint.
The superseded full-trace diagnostic runs were deliberately interrupted only
after archiving their inputs, logs, accepted fields and process evidence;
retain their exit1 receipts as intentionally stopped controls. They do not
establish convergence or inevitable failure.

## Accepted capillary pair and finer preparations

The direct-P0 capillary gas-water pair now also passes transfer, separate phase
ledgers, all-saved admissibility, essential-test mechanical work and fluid
chemical/energy work. At1ms, source-weighted water pressures are .882527 and
.882512 kPa for zero and physical compliance, with7 and4 Newton iterations.
Gas-mass defects are at most4.34e-19 and water-mass defects1.17e-15 in the
verification variables; mechanical relative work is below1.97e-13 and chemical
mass-work below1.07e-11. These are short storage/pressure checks, not propagation
or opening-resolution evidence. The manuscript table now contains both pairs.

Next preparations are `physical-grain-water-source-aligned-n96-r1` and
`physical-grain-gas-water-source-aligned-n96-r1`, both physical beta_s1/K_s
on the existing11520-cell source-aligned QUAD9 mesh. Their only initial guesses
are the corresponding new physical n24 preparations on the same f79 library.
They solve fresh equilibria; no old zero-compliance inventory is imported.
Commands and process births are in `.agent-runtime/detached-launches/`.
This mesh is an intermediate refinement. Its normal spacing alone does not
establish eight elements across the measured current opening. Follow item9
and `OPENING_RESOLUTION.md` after equilibrium, transfer and short-flow gates.

## Fine equilibrium and current-material matrix-flow checkpoint

Both n96 physical-compliance preparations exit0 on the f79 library and pass
independent equilibrium, energy and all-saved admissibility checks.
`verify_compliant_preparation_equilibrium.py` is qualified against scalar
unrelaxed energies and first applied to both coarse physical preparations.
Fine free-force/G defects are at most1.00e-14, damage KKT/effective Gc at
most2.31e-13 and relative energy discrepancy3.10e-14. Final sampled pore
minima are0.198061 for water and0.198053 for gas-water. These samples are
not a global positivity certificate. The finer water loading case
`physical-grain-water-source-aligned-n96-two-step-r1` has passed its
source-free step and is still solving injection. Wait for its terminal
receipt before the unchanged transfer, mass, admissibility and work audits.
Do not launch finer capillary loading before these single-water gates pass.

`explicit-physical-grain-P0-core-flood-r1.json` passes the fresh16/32/64-cell
matrix flood on the current material with beta_s=1e-14=1/K_s, fixed intact
damage and direct P0 pressure jumps. Saturation L1 errors decrease from
0.053764 to0.030280 to0.017011; pressure maximum errors decrease from
0.022087 to0.013538 to0.0078545. Maximum global phase-mass error is3.64e-14
and elemental rate error9.89e-12. The field/entropy coefficient reconstruction
retains the previous gates. Raw saturation undershoot remains reported.
This is the intact matrix reduction, not the damaged grain storage test.
The manuscript core-flood figure now uses this explicitly bound new series.

A fresh current-material circular Wilson--Landis preparation also passes
independent equilibrium and sampled admissibility. Its runner is
`wilson_landis/circular_explicit_grain_mpi.py`, with explicit beta_s=0 in
both stages. The full toughness target3.5 case is live; no completed curve
agreement is inferred. Published apparent viscosity remains active there.

The independently measured fine water preparation is still unresolved across
its opening. At reference x=3.5, the primary displacement-trace opening
candidate is58.36nm, while full deformed normal element chords are1.588um:
N_eff=0.03675, with two intersected cells. At x=3.875 the candidate is33.84nm,
normal chord1.579um and N_eff=0.02143. The damage0.5 band widths are138.47
and134.01um respectively; these are separate measurements. Fit/window
sensitivity and signed excess-stretch localization are retained in
`physical-grain-water-n96-preparation-opening-r1.json`. Physical side
identification remains unaccepted. These source-free static measurements do
not establish propagating crack conductance or a verified opening range.
Repeat measurements after the loading gates and at later growth stages.

The superseded pre-amendment jobs
`shifted-physical-water-gauss3-debug-two-step-mpi4-r2` and
`circular-kgd-full-toughness-h0p5-R160-eta0p01-mpi4-workspace-r3` were
explicitly stopped after archiving their inputs, accepted fields, logs and
verified process/library identities. Both terminal receipts report exit1
from the intentional SIGINT; all launchers and eight app ranks are absent.
The water control retains two output rows and the circular control nine.
No solver-failure or convergence claim follows. Current explicit-compliance
water and Wilson--Landis replacements remain active; the separate older
native continuation retains its original scope. Provenance:
`provenance/superseded-pre-amendment-controls-stop-terminal-20261205-r1.json`.

## Native history and factorization controls

Subsequent prepared physical runs can use
`prepared_checkpointed_compliant_fracture.py`. Only loading output changes;
preparation reuse remains byte-exact. The completed physical-water n24 prefix
matches all physical saved fields of the qualified noncheckpointed two-step
case within3.63e-14, below the existing native-restart5e-11 gate. Solver
iteration counters are retained separately and differ. Its independent phase
ledger and all-saved admissibility checks pass. This does not yet qualify
continued history or physical propagation.

`run_compliant_native_restart.py` consumes a completed same-library checkpoint,
checks explicit physical compliance and all source bindings, restores mesh
and stateful history, and removes ICs. The first native continuation to0.15
completes. The uninterrupted three-step control fails after MUMPS reports
FACTOR_OUTMEMORY; subsequent domain rejections do not identify a physical
pore-volume boundary. Retain the full failed execution and accepted prefix.
`compliant_mumps_workspace.py` supplies a separately named workspace400
control for both uninterrupted and native loading, without changing physical
or time/accuracy settings. Compare all physical fields with
`compare_compliant_checkpoint_fields.py` at matched accepted times; report
iteration counters separately. Independent mass/work gates still apply.

The native0.1-to0.15 continuation also passes independent fluid work:
relative chemical-mass residual1.82e-13 and mechanical weak-work defect
2.15e-14. Global water mass error is6.12e-16, elemental rate error4.57e-16,
and independent constitutive mass error9.72e-16. Temporal and numerical work
remainders remain explicit. This verifies that continuation segment, not
uninterrupted/restart equivalence or fracture propagation.

The workspace400 uninterrupted control gets past the original factorization
failure but then fails its third-step line search and cuts time. A separate
`compliant_fixed_scaling_control.py` run keeps automatic scaling fixed across
time steps, with workspace400, unchanged physical laws and unchanged accuracy
tolerances. This tests a solver hypothesis; no improvement or equivalence is
inferred before its terminal result and field/ledger checks. Existing failed
inputs and logs remain immutable. Fine n96 physical loading and the current
explicit-zero Wilson--Landis full target remain separate live gates.

## Accepted three-step fixed-scaling water history

`physical-grain-water-n24-fixed-scaling-three-step-r1` exits0 with verified
f79 rank libraries, at exact accepted times0/.05/.1/.15 without cuts.
MUMPS ICNTL(14)=400 and compute_scaling_once=true complete the same physical
case and unchanged accuracy controls. Both prepared transfer and full saved
mass/admissibility/essential-test mechanical/fluid-work gates pass. The maximum
global water mass defect is3.34e-16, elemental rate defect5.05e-16, mechanical
relative weak-work defect5.13e-14 and chemical mass-work defect1.81e-13.

`physical-grain-fixed-scaling-native-equivalence-r1.json` compares the native
continuation at.1/.15 with this uninterrupted history. All physical nodal,
elemental and global fields agree within3.62e-14 against5e-11. Solver counters
are retained separately. This qualifies the tested water checkpoint/history
transfer; gas-water entropy-viscosity history needs its own test before use.
Both refreshed-scaling three-step controls retain terminal exit1: default
workspace first reports FACTOR_OUTMEMORY; workspace400 first fails its third-step
line search. These are measured numerical controls, not constitutive-domain
witnesses or general conditioning conclusions. Section7.1 reports the result.

The next water run is `physical-grain-water-n24-native-t1-r1`, restored from
the fully audited three-step endpoint and targeting10ms. It keeps the source,
physical viscosity, finite grain compliance, mesh and accuracy settings fixed.
This coarse history tests longer loading and possible growth; it cannot close
the opening-resolution gate. Fine n96 water loading and full Wilson--Landis
figures retain their separate live status and exact inputs.

## Explicit-compliance transverse flow reader

Use `measure_compliant_flow_profiles.py` with an independently measured opening
record. It ports the retained intrinsic reader to the actual item10 mineral
root, leaving old sources/evidence unchanged. Exact affine-map, quadratic
velocity and CG1/P0 pressure/saturation controls compare against a closed
Lambert-W root at full and partial damage for both beta choices. Sixteen
water/gas-water and viscosity-scale cases pass a2e-12 relative component gate;
maximum relative defect1.26e-15. The physical versus old zero-compliance pore
fraction differs by0.0413 in a control, so the test detects ignored compliance.
This qualifies reconstructed fractions, velocities, phase fluxes, EOS pressure
and density, current gradients and phase-volume-weighted Newtonian heating.

The audited n24 three-step case supplies an initial field diagnostic at1.5ms.
At reference3.5/3.875mm, primary opening candidates are9.30/7.90nm, versus
actual current normal chords about250um, giving N_eff3.72e-5/3.16e-5.
Side identification remains unaccepted. The alpha0.5 reference tip stays at
4.125mm throughout this short history; no material propagation is measured.
The wider1.1mm current windows carry relative water volume fluxes2.4246e-7
and1.9045e-7 m2/s per thickness. Candidate intervals carry1.1878e-11 and
7.3227e-12 m2/s; over99.995% of these wider-window signed fluxes lies outside
the candidates. This is unresolved matrix/damage-band flow, not a validated
physical aperture or a slit-conductance comparison.

The labeled two-page diagnostic is
`build/reference-model/physical-grain-water-n24-three-step-profile-figure-r4.pdf`;
its CSV retains SI and candidate-normalized coordinates, unweighted phase
velocities, phase fluxes, pressure, gradients and shear heating. Full-window
and candidate integrals remain separate. Earlier r1/r2/r3 figure sources are
archived exactly; the final ordinate includes zero to expose the nearly flat
candidate-interval profile without an offset-axis magnification.

The fine n96 water injection now exits0 with all four rank libraries verified.
Strict transfer/source-free stationarity passes. Its full mass, all-saved
domain and mechanical/fluid-work gates are pending. Complete them before
launching finer gas-water loading. The longer coarse water and full matched
Wilson--Landis targets retain their separate live status.

The first managed fine-water mechanical and admissibility audit processes
terminated with tool-session status143 and no scientific receipt; their
processes are confirmed absent and interruption records are retained. Fresh
r2 audits use persistent local wrappers with child process birth identities
and terminal execution receipts. The transport audit remains live. These are
read-only analysis interruptions, not failed MOOSE runs or failed scientific
gates. Keep the finer gas-water loading gate pending until all required
water audits finish and pass.

## Completed10ms water loading and repeated native input

`physical-grain-water-n24-native-t1-r1` exits0 with verified f79 ranks and18
saved states from1.5 to10ms. Its final mean water pressure is2.30672MPa and
the alpha0.5 reference tip remains4.125mm, with zero reference advance.
The damage tail changes, so this is continued loading without demonstrated
threshold-tip propagation. Mass, sampled admissibility and mechanical-work
audits are running in persistent wrappers; fluid work follows the mechanical
gate. The longer continuation has not yet passed these scientific gates.

`continue_compliant_water_history.py` supports continuing an already-native
source. It removes the previous restart/time definitions, preserves the same
physical input and history, and checks explicit physical beta_s and library
identity. `physical-grain-water-recursive-restart-input-controls-r1.json`
reproduces the previously executed first-restart input exactly and verifies
that the repeated input equals a canonical first restart at the same target
checkpoint. Ambiguous first/repeated markers and duplicate start times are
rejected. The generated100ms target input is a preparation artifact; it is not
a launched or verified propagation run. Finish the10ms field gates first.

The fine n96 water phase ledger now passes: global water mass defect6.12e-16,
element mass-rate defect1.14e-14 and independent constitutive mass discrepancy
3.91e-14. Fine sampled admissibility and work remain pending. No finer capillary
loading is inferred from execution/transfer/mass acceptance alone.

## Accepted fine-water and10ms field gates

All required fine n96 water gates now pass: strict transfer/source-free
stationarity, separate phase mass, all-saved sampled admissibility, explicit
essential-test mechanical work and fluid chemical/energy work. Global mass
defect6.12e-16, element mass-rate defect1.14e-14, independent material mass
error3.91e-14, mechanical relative defect2.74e-12 and chemical mass-work6.32e-13
retain the original gates. Minimum sampled J is0.996876 and porosity0.197500.
The raw exact-zero boundary flags remain preserved; the essential lift is
bounded at2.97e-25 relative and no saved field is clipped.

The10ms coarse water history also passes mass, sampled domain, mechanical
and fluid-work gates. Global mass defect1.17e-15, element rate6.83e-15,
mechanical relative defect6.12e-12 and chemical mass-work3.42e-13. Its alpha0.5
reference tip has not advanced. `physical-grain-water-n24-native-t10-r1` now
continues that verified checkpoint from10 to100ms with the same physical
and numerical settings. Actual propagation and its range remain unverified.

`physical-grain-gas-water-source-aligned-n96-two-step-r1` is now launched as a
short capillary injection preflight after the fine-water gates pass. It uses
its independently qualified same-library physical-compliance preparation,
physical viscosities, centered EG/EV and Q2 displacement, with MUMPS workspace400
and checkpoint output. Preparation input bytes still match exactly. This is
not the capillary propagating-opening acceptance sequence: those results must
follow resolved single-water propagation.

Matched1ms coarse/fine opening and flow diagnostics also finish. At x3.5mm,
the fine opening candidate is74.71nm versus a1.595um full current chord,
N_eff0.04684, while the alpha0.5 band is138.5um. The coarse opening candidate
is7.07nm. Neither has accepted physical sides or resolved opening flow.
These are fixed reference-station diagnostics, not own-tip-matched8/16-element
convergence. Section7.1 reports the verified fine-water field gates and this
resolution limitation; the manuscript builds to48 pages and pages16/17 were
visually inspected.

## Physical-compliance200ms loading and serial checkpoint control

`physical-grain-water-n24-native-t20-r1` completes201 saved states from100
to200ms with verified f79 libraries. It retains physical beta_s=1/K_s and
physical water viscosity. Independent mass, domain and work audits remain
pending. At200ms the mean pressure is48.2473MPa; none of the0.25,0.5 or0.75
reference damage-threshold tips advances. Current tip displacement is solid
advection, not evidence of crack growth.

At current distances25,50,100,200 and500um behind the0.5 threshold tip,
opening candidates are243,308,457,731 and999nm. Actual maximum current
normal spacings are approximately250um, giving effective opening/spacing
ratios0.000973--0.003987. Physical side identification remains unaccepted.
Between99.44% and99.94% of the wider-window signed phase flux lies outside
these candidates. Damage width and excess normal-strain localization are
recorded independently in `physical-grain-water-n24-t20-opening-and-flux-SI-r1`.
The labeled five-page profile PDF and CSV use the matching figure receipt
`physical-grain-water-n24-t20-own-tip-profile-figure-r1`; first and last pages
were visually inspected. This loading history establishes no resolved
propagating-opening range or slit conductance.

The fresh serial checkpoint-output pair now agrees exactly in every compared
saved field, passing the original5e-11 gate with maximum difference zero.
Its exact prepared-seed/boundary transfer, mass and sampled-domain gates pass;
mechanical and fluid-work audits remain pending. Earlier failed four-rank
comparisons retain their failed status and are not explained by this result.

`continue_audited_serial_water.py` requires all serial source gates before
adopting that independently prepared serial family. A persistent guarded
pipeline waits for those gates, then requests only a1ms-to1.5ms native control
with the same physical material and solver settings. It requires its own
initial-field, mass, domain and work gates before any longer continuation.
`verify_native_initial_fields.py` compares source endpoint and native initial
nodal/element fields on identical meshes without interpolation. Its200ms
coarse-history control passes with zero field difference. These transfer
checks do not replace propagation or opening-resolution verification.

## Tighter-matrix physical loading control

`physical-water-intact-diffusion-scale-r1` checks the zero-load, fixed-F,
intact-water storage derivative against the independent scalar mineral root.
Writing the current pore fraction as n, the derivative of water mass divided
by its reference density is C+n/K_w at that state, where
C=(phi_s0-K/K_s)/K_s. Its value is1.14242e-10 perPa; the largest numerical
relative discrepancy is1.96e-9. Combining this storage with the intact Darcy
law gives the confined estimate D=k/(mu_w(C+n/K_w)). These are matrix
linearization scales, not coupled crack predictions.

At k=1e-14 m2 the6mm length-squared diffusion time is0.411ms, compared with
the completed200ms loading. At k=1e-18 m2 it is4.113s. A separate fresh
`physical-grain-tight-water-n24-two-step-r1` case therefore changes only SI
permeability to1e-18 m2, preserving all other explicit physical data,
beta_s=1/K_s, physical viscosities, centered EG/EV and Q2 displacement.
It prepares its own equilibrium and inventories on the24-by24 mesh with
one MPI rank, SEVENTH quadrature, dt0.5ms and a1ms preflight endpoint.
All transfer, mass, admissibility and work gates must pass before longer
loading. This comparison does not replace the original permeability case
or establish propagating-opening convergence.

The launch controller contains an erroneous exact comparison with the
literal1e-12 after conversion to normalized permeability; the actual stored
value is1.0000000000000002e-12. Its record is preserved. The independent
`queue-tight-matrix-water-audits-r1.py` consumes the same terminal execution
without replay, checking normalized permeability against its bound physical
manifest before running the unchanged scientific gates. No physical value or
scientific tolerance is altered to correct this bookkeeping comparison.

The fresh serial n96 checkpoint-output water source now passes every required
gate, including essential mechanical work and fluid chemical/mass work. The
latter relative discrepancy is6.37088e-13 at the unchanged2e-6 gate. Its
guarded `physical-grain-water-n96-serial-native-t0p15-r1` continuation has
started from the1ms native endpoint toward1.5ms, using the same library,
physical material and solver settings. Require exact initial native transfer
and the new history's mass/domain/work gates before extending it further.
Earlier failed four-rank field-equivalence controls retain their failed status.

For subsequent long physical histories, the independently qualified
`audit_qualified_compliant_domain.py CASE --name NAME` provides the same
all-saved-state domain check with batched mineral reconstruction and cached
reference geometry. Its mandatory
`compliant-domain-batch-full-history-qualification-r1` compares five complete
scalar histories, both compliance choices, prescribed and EG phase fields,
fine graded geometry and both signs near the pore-volume boundary. Every
existing volume/facet/corner sample and the original bound tolerance is kept.
Use one OpenBLAS thread for these small batched matrices. The original200ms
scalar audit is still running; the qualified reader uses a separate output
name and does not interrupt or overwrite it. Work and mass audits remain
separate requirements.

The qualified200ms domain receipt now passes all201 saved states and
4,167,936 volume/facet/corner samples. Minimum J is0.998625 and minimum pore
fraction0.200095; raw damage stays in[0,1]. A separate
`physical-grain-water-n24-t20-qualified-audit-pipeline-r1` controller verifies
that domain receipt and the passed original mass ledger before running the
unchanged mechanical/essential/fluid-work readers. It uses distinct output
names and preserves the still-live original scalar-domain pipeline. The
200ms history retains its no-measured-tip-advance and unresolved-opening scope.
The original scalar domain audit has since passed as well: all201 diagnostics
agree to3.33e-16. Its original mechanical-work stage continues. After verifying
identical reader commands and saved-field hashes, the duplicate qualified
mechanical reader is stopped with a preserved analysis-interruption record.
No source field, original audit or scientific tolerance is changed.

At the6 December completion checkpoint, the original200ms water pipeline and
fine serial native continuation through1.5ms have passed all queued independent
mass/domain/corrected mechanical/fluid-work gates. The200ms opening and
no-reference-tip-advance limitations remain unchanged. The fine tight-matrix
cold preparation failed; its distinct same-material coarse-initial-guess
preparation and domain check passed. Follow
`physical-grain-tight-water-n96-two-step-r1-pipeline-state.json` for the newly
started loading and its required gates. Keep the cold failure immutable.

The coarse FGMRES control also failed without an accepted injection interval.
The matched diagonal-scaling control completed after cuts and did not recover
the original interval. Neither establishes solver improvement. The stricter
viscosity prefix passed common damage; its independent balance pipeline is
`viscosity-relative1e13-mpi1-balance-pipeline-r1-state.json`.

The analytical [full-damage momentum limit](full-damage-momentum-limit.md)
identifies an idealized finite-solid, drag-free quasistatic restriction. Measure
actual stress/drag/inertial contributions before attributing any coupled-run
failure to this limit. The active constitutive energy and flow closure remain
unchanged.

The stricter viscosity prefix now passes all four required gates, including
maximum relative weak-work defect2.993e-10. Its full serial native continuation
is `circular-explicit-grain-full-viscosity-h0p5-R160-eta0p01-audited-serial-r2`.
`continue_audited_direct_circular_r2.py` preserves all input bytes except final
time, targets the published viscosity comparison injection6, and freezes the
latest checkpoint and inherited field history. The continued trajectory still
requires independent audits and figure comparisons.


## Fixed-absent gas density domain

The linear intrinsic density law rho_f/rho_f0=1+p_f/K_f requires positive
density. The current material evaluates both fluid laws even when gas is
fixed absent. Consequently an unused gas bulk modulus of0.1MPa rejects
water suction below−0.1MPa. This restriction can occur while the water and
mineral remain admissible. It is an implementation-domain limitation of the
fixed-absent reduction, not evidence that a particular coupled failure has
this cause.

`fixed-absent-gas-matched-water-EOS-r1.json` verifies12 compiled cases at
+0.1MPa and−0.2MPa with intact and fully damaged mineral. At identically
zero gas saturation and zero capillary energy, the restricted gas mass and
energy vanish. Matching the unused gas bulk to the water bulk gives the
same density domain as water. The checked active material properties agree
exactly with the constant-unused-gas-density control; independent reduced
water reference errors stay below9.84e-13. The two expected physical-unused-
gas suction rejections remain recorded. No present-gas law changes.

`prepared_single_water_reduction.py` requires exactly absent gas, zero
capillary energy, fixed saturation and matched unused/water bulk moduli.
Its compiled qualification and input provenance are checked before execution.
Do not apply this recipe to dilute positive gas or evolving saturation.
The fresh coarse loading control is
`physical-grain-tight-water-n24-matched-absent-EOS-r1`; its full trajectory
and independent audits are required before any solver comparison.

The original fine tight-matrix water loading completed with its original
unused gas law. Its transfer, sampled admissibility and mass stages passed;
mechanical and fluid-work audits remain separate. The queued
`physical-grain-tight-water-n96-native-t1-r1` continuation waits for all source
audits, retains that original law, and extends to10ms with the same physical
compliance, viscosities, ranks and nonlinear controls. Native field transfer
and all new mass/domain/work gates must pass independently. Sub-element tip
movement does not establish resolved propagation.


The fine tight-matrix1ms water history has now passed every required audit:
`physical-grain-tight-water-n96-transfer-r1`, `-domain-r1`, `-mass-r1`,
`-essential-work-r1` and `-fluid-work-r1`. The raw mechanical test remains
failed as recorded; the corrected homogeneous-essential-test construction
passes at maximum relative weak-work defect3.20e-12. The fluid chemical-mass
relative defect is1.17e-13 and the maximum compiled energy-average discrepancy
1.87e-20. The maximum cell water mass-rate defect is1.92e-14. These ledgers
do not establish physical sides, resolved propagation or opening resolution.
The audit-gated same-material native continuation to10ms is now executing as
`physical-grain-tight-water-n96-native-t1-r1`, with physical grain compliance
and viscosities. Exact native field transfer and all new-history ledgers are
queued after actual completion. No absent-gas EOS change is applied to this
continuation.


The fresh coarse fixed-absent EOS control terminated at dtmin before any
loaded step: `fixed-absent-EOS-coarse-coupled-control-outcome-r1` verifies
that the only material difference is the unused gas bulk modulus. Rate,
mesh count, time controls, quadrature and physical grain compliance match
the old coarse case; rank/library verification passes. Removing the extra
unused gas density bound is therefore insufficient to recover this solve.
No causal diagnosis or solver improvement is established. The independently
audited fine water history with the original law and its10ms native
continuation retain separate scope.
