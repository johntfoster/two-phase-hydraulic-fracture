# Sole active theory: one solid with gas and water

The active manuscript now specializes the reference-model damage law to one
solid and separate conservative gas and water masses. The fixed solid mass is
`J rho_s = phi_s0 rho_bar_s0`; the mineral variable is `bar J`. Chemical
sources and their transfer potential are absent. The accepted finite solid
energy and its small-opening reduction are unchanged. Older receipts below
retain their original multi-solid scope; they need an explicit reduction or
fresh one-solid verification before adoption in the refocused paper.

The one-solid interface port uses one entry for each solid material datum and
three intrinsic reference densities in s/g/w order. The material fixes
`J rho_s = phi_s0 rho_bar_s0`; variable solid-mass couplings are rejected.
The sole solid properties are `fracture_solid_fraction`,
`fracture_mineral_volume` and `fracture_solid_reference_mass`. Aggregate
momentum consumes this one reference mass for inertia/body work. The AD
mineral, energy, stress, spatial fraction gradients and stable fluid-storage
increment formulas retain the same finite equations. Fresh one-solid material, storage, volume Jacobian and matrix EG flow checks
pass. Homogeneous coupled capillary boxes, twenty intrinsic fixed-opening cases
and the two-step one-solid KGD finite-square input preflight also pass scoped
checks. Source-matched circular propagation, spatial capillary transport and
GOAL item 9 remain outstanding. The coupled verification proof is
`provenance/one-solid-coupled-capillary-slits-and-source-allocation-20261204-r1.json`.
Existing jobs remain bound to their archived two-slot interface libraries;
they are not migrated while running.

The active equation bindings are:

| Quantity | Manuscript authority |
| --- | --- |
| Conservative phase masses and fixed solid mass | `eq:ct-current-mass`, `eq:ct-reference-mass` |
| Sole bulk solid and current-volume fracture energies | `eq:ct-constituent-energy`, `eq:ct-fracture-density` |
| Mineral solve, phase reconstruction and separate fluid storage | `eq:ct-mineral-pressure-residual`, `eq:active-phase-reconstruction`, `eq:active-fluid-storage` |
| Aggregate stress and damage force | `eq:active-constituent-piola`, `eq:active-constituent-damage-force` |
| Intrinsic viscous gradient and flux test terms | `eq:ct-flow-relative-gradient`, `eq:ct-flow-relative-weak` |
| Aggregate viscous work and heating | `eq:ct-flow-aggregate-weak`, `eq:ct-flow-viscous-dissipation` |
| Centered EG phase flux and accepted-state entropy viscosity | `eq:active-eg-phase-flux`, `eq:active-eg-paired-rows`, `eq:active-eg-volume-detector`, `eq:active-eg-viscosity` |

The old label `eq:ct-two-fracture-terms` is superseded by
`eq:ct-fracture-density`; `eq:ct-source-work` is superseded by
`eq:ct-virtual-work`. The insertion, transfer-potential and chemical-rate
labels are retired. Their exact sources remain in the archive.

## Impermeable normal-flow boundary: implementation contract

`ADPhaseNoNormalFlow` implements `eq:active-normal-flow-field-row` and
`eq:active-normal-flow-constraint-row` on fixed reference faces. Its inputs
are one Cartesian fluid velocity or relative-volume-flux component, a
face-constant discontinuous multiplier, intrinsic pressure, phase fraction
(for velocity tests), J, inverse F, and the existing **negative reference
volume flux** property from `ADFractureFluidBalance`. Full AD state derivatives
are required. Component0 assembles the complete multiplier row once; every
component contributes its own field row. Multiplier and bulk variables occupy
disjoint blocks of the same mesh. Use quadratic Lagrange fluid fields and
MONOMIAL CONSTANT multipliers for the initial verification pair.

Both exterior EG mass fluxes are zero; do not add a reservoir mass BC on the
same faces. This constraint introduces no constitutive model or stabilization
change. The independent DG0/pressure-work algebra gate passes in
`normal-flux-pressure-lift-reference-r1.json`. The early lower-Hessian setup in
`ADReferenceDamageEnergy::initialSetup` resolves the pinned FE data-registration
failure without changing material calculations or framework source. Three
fixed-state boundary assemblies, a fully coupled state Jacobian and a two-rank
replay pass. The latter includes Q2 displacement, damage, CG1/P0 pressure and
saturation, with independently projected state anchors. Closed pure-water flow
also passes separate cell/CG mass, heating, pressure/reaction work and gauge
checks on 20, 80 and 320 cells; the 80-cell two-rank fields agree to2.94e-14.
See `normal-flow-boundary-discrete-r3.json`,
`normal-flow-boundary-coupled-state-r3.json`,
`normal-flow-boundary-coupled-state-mpi2-r3.json` and
`circular-water-boundary-trace-refinement-r1.json`. These are two-dimensional boundary gates. The additional fixed-reference
compressible gas–water suite passes separate phase storage, cell and CG mass
rows, pressure-fraction and boundary work, intrinsic heating, accepted-state
entropy detection, MPI and the coupled transient Jacobian. The incompressible
uniform-fraction solution also recovers the independently verified pure-water
field with the expected phase-viscosity scaling. See
`circular-gas-water-boundary-comparison-r2.json` and
`CIRCULAR_TWO_FLUID.md`. The detector reference explicitly differences complete
reconstructed inventories; the stable PDE storage increment is checked
separately. The short moving A/B gas/water disk suite also passes local EG masses,
entropy detection, relative phase/normal work and combined energy checks;
see `moving-curved-eg-ledgers-and-mesh-time-controls.json` in provenance.
Temporal accuracy and radius/mode/source-loading controls remain open before
source-figure selection. C6/C7 scoped scientific acceptance is recorded in
`reviews/circular-boundary-20261204-r2/acceptance-summary.md`; whole-project
final acceptance remains separate.

## Circular benchmark exterior: implementation and verification

The homogeneous quarter-circle mechanical boundary is specified by
`sec:active-circular-exterior`. It adds exterior work to the existing finite
interior; no volume material, pressure/saturation row or shear closure changes.
The homogeneous default is an intact drained tangent with zero pressure
perturbation and no remote load. The prescribed uniform-pressure and diagonal
remote-stress lift is described below. Spatial exterior fluid transport and
source-specific state selection remain separate requirements.

The prescribed uniform-pressure and diagonal remote-total-stress extension
is traced by `eq:active-exterior-parent-aggregation`,
`eq:active-exterior-intrinsic-normalization`,
`eq:active-exterior-particular-strain`,
`eq:active-exterior-particular-displacement`,
`eq:active-exterior-loaded-moment`, `eq:active-exterior-loaded-functional`,
`eq:active-exterior-loaded-modal-row`, `eq:active-exterior-loaded-field-row`
and `eq:active-exterior-loaded-power`. `QuarterCircleExteriorData`
supplies time-dependent affine displacement and nominal total traction from
prescribed pressure, Biot coefficient and remote stresses. The field BC
subtracts that nominal traction and assembles moments of displacement
relative to the particular field. The scalar self row stays `-L D c`.
The unknown amplitudes represent the decaying perturbation. Added data have
no solution derivatives; AD cross blocks retain the homogeneous form.
The G/K/B inputs are aggregate exterior coefficients. Obtain them from the
parent's phase-volume stress/Biot aggregation; they are not unweighted sums
of intrinsic phase properties. `exterior_phase_properties.from_reference_data`
converts the active material's reference-mixture G/K into intrinsic phase
tangents and then applies the actual reference phase fractions. Calibration
fractions and actual reference fractions remain distinct. The old calibrated
sum is a reduced expression after this conversion, not a general mixture rule.
Default zero exterior loading reproduces all saved moving EG fields exactly
in `loaded-exterior-zero-replay-r1.json`, with fresh local phase/work checks.
The loaded matrix reference, finite-difference Jacobian, serial/MPI and
two-thread gates pass in `circular-loaded-boundary-r2.json`. Nonzero loaded
finite A/water and A/B/gas/water pressure patches pass scalar-potential work,
small-pressure and geometry checks. Three coupled prescribed-exterior ramp
cases pass local EG masses, detector, phase/normal work and combined energy;
the affine-background and remote-stress power terms have separate omission
witnesses. See `LOADED_EXTERIOR.md` and
`loaded-exterior-finite-and-coupled-checks-r3.json`. Total displacement modes
and perturbation amplitudes are distinguished. Time accuracy, radius/mode
and source-loading selection remain open before hydraulic adoption.
Independent analytic, finite-interior work, Jacobian, MPI and load/geometry
checks precede any source-figure adoption. Spatial exterior fluid transport
is outside this prescribed affine loading model.

| Object | Family and authority | Configuration and derivatives | Required checks |
| --- | --- | --- | --- |
| `QuarterCircleExteriorData` | Read-only parameter user object; `eq:active-exterior-moduli`, `eq:active-exterior-diagonal`, `eq:active-exterior-coupling`, `eq:active-exterior-modal-norm` | Fixed reference radius/center, prescribed exterior G/K, even-mode basis, shared stiffness and analytic norms; no solution derivatives | Independent symbolic exterior/work reference; positive eigenvalues and parameter rejection |
| `ADQuarterCircleExterior` | Boundary field and modal coupling rows; `eq:active-exterior-moments`, `eq:active-exterior-field-row`, positive moment part of `eq:active-exterior-modal-row`, `eq:active-exterior-circle-measure` | One BC for each Cartesian Q2 displacement component and one shared scalar amplitude vector; fixed polar pullback; complete AD field/scalar blocks | Independent projected moments, reciprocal cross blocks, finite-difference assembled Jacobian, serial/MPI work and mode/refinement controls |
| `ADQuarterCircleExteriorModes` | Scalar self row; negative norm part of `eq:active-exterior-modal-row` | Same shared exterior data; exact negative L D c, AD scalar Jacobian | Analytic modal amplitudes, assembled Schur energy, scalar normalization and no duplicated self stiffness |

The independent operator reference and single QUAD9 mesh prerequisite are
verified in `circular-exterior-reference-r1.json` and
`circular-mesh-material-r1.json`. Those gates do not verify the new boundary
objects. The corrected build additionally passes four independently assembled
boundary saddle systems and four finite-material mechanical patches with
geometric refinement and independent work reconstruction. The two-rank replay
also passes, with all nodal/modal values within1.78e-15 of serial. No current
source-figure runner selects this boundary. See
`validation/reference_model/wilson_landis/CIRCULAR_BOUNDARY.md` for input pairing,
reproduction and the remaining hydraulic-boundary gates.

The active energy is `eq:ct-constituent-energy` in the manuscript rooted at
`main.tex`. The single-solid proof is `sec:ct-native-wl-limit`. No direct
Wilson–Landis small-strain solid material, old quadratic logarithmic degradation,
or separable 1D energy is an active implementation option.

| Object | Authority | Variables / properties | Configuration and derivatives | Fresh checks |
| --- | --- | --- | --- | --- |
| `ReferenceDamageConstitutive` helper | `eq:ct-reference-finite-split`, `eq:ct-constituent-energy` | F, damage, constituent G, K, K_s and calibration phi_s0 | Objective principal-logarithmic spectral split; real local Hessian and exact spectral lift into global AD, including repeated stretches | Independent energy, stress, mixed derivative and tangent checks, rotations and spectral switches |
| `ADReferenceDamageEnergy` material | `eq:ct-mineral-pressure-residual`, `eq:active-phase-reconstruction`, `eq:active-constituent-piola`, `eq:active-constituent-damage-force`, `eq:active-fluid-storage` | Quadratic displacement, damage, EG water pressure and gas saturation, fixed or coupled solid masses | Reference phase masses; implicit AD mineral roots; spatial crack gradient; separate backward Euler fluid masses | Exact intact reference; pressure/damage/deformation storage; multiphase derivative checks; single-solid/fluid reduction |
| `ADFractureWeakBalance` | `eq:ct-damage`, `eq:ct-reference-mass` | Local reference coefficient and reference test-gradient coefficient | Generic AD residual; current-volume damage viscosity uses rate_weight=fracture_J; accepts new material properties only in new decks | Constitutive Jacobian and damage bounds; phase balances |
| `ADFractureMixtureMomentum` | `eq:ct-total-momentum`, `eq:active-constituent-piola` | New solid Piola plus active fluid Piolas and inertia | Reference aggregate balance; quadratic displacement | Patch, equilibrium, coupled Jacobian and aggregate work |
| `ADFractureFluidBalance` | `eq:ct-flow-rate-potential`, `eq:ct-flow-viscous-stress`, `eq:ct-flow-degradation-weights` | Each fluid's mass, pressure, fraction, fraction gradient, velocity or relative volume flux; solid velocity; new degradation weights | Active phase-volume-weighted intrinsic Newtonian shear; explicitly matched comparison flow is separate; no solid-model switch | Poiseuille limits, fraction sweep, variable-fraction weak work and oblique geometry |
| `ADFracturePressureFractionFace` | `eq:active-velocity-pressure-face` | Continuous intrinsic velocity test, two phase-pressure/fraction traces, cofactor normals | AD face correction for enriched fraction jumps; both test traces assemble with half weight | Constant-pressure fraction-jump patch and coupled velocity-form Jacobian |

This map records the implementation contract. Object registration and tests
must be checked against the new source before any implementation-complete
claim. Older receipts and registry audits apply to archived sources only.

The spectral lift in `ADReferenceDamageEnergy` must distinguish zero and
nonzero principal-strain branches before using the repeated-stretch limit.
The divided difference applies to distinct branches even at small stretch
gaps. This changes the numerical stress derivative, with the same energy,
stress values and constitutive law. Elastic-only near-identity shear checks,
the compiled material suite and loaded Jacobian actions verify the correction.

The reference energy's `exp(x)-1-x` terms use a stable exponential
remainder and its analytic first and second derivatives. A short Taylor
evaluation near zero avoids subtracting nearly equal values; it evaluates
the same finite energy. A 90-digit independent reference checks energy,
principal-strain gradients and Hessians down to strains of order 1e-13.

The compressible-water merger inventory diagnostic applies
`eq:active-phase-reconstruction` and `eq:active-fluid-storage` to saved Q2
displacement and CG1+DG0 pressure fields. It separates reference water
volume from density change using the implemented fluid EOS, reconstructs
compiled cell masses and checks the prescribed volume source's actual mass
input. Fixed initial-damage masks describe spatial redistribution; they do
not define a moving crack boundary or isolate a cause of pressure error.

The prescribed tiny-strain history probe identifies loss of numerical
accuracy in the former absolute-inventory subtraction. The 90-digit finite
reference, scalar preliminary identity and general replacement are documented
in `references/notes/storage-increment-precision.md`. The replacement retains
the same backward-Euler mass equation, its AD derivative and the existing
phase/cell ledgers; no audit limit is relaxed.

The storage increment implementation uses the determinant's exact cubic
increment, the difference of the same implicit mineral equations and a
telescoping fluid-mass product. Accepted gradients, scalar field components
and mineral logarithms provide numerical history. They add no physical
state variables. `expm1` and `log1p` retain small increments; old histories
remain constants in the AD derivative. Large relative volume changes use
the difference of absolute logarithms, and large mineral logarithm changes
use the absolute roots' difference. These equivalent evaluations avoid
cancellation in the incremental equations during extreme compression;
the same finite law and backward-Euler difference apply in both regimes.
Independent 90-digit compression histories and a pressure-ramp Jacobian
are recorded in `references/notes/storage-increment-precision.md`.
This is a replacement evaluation of
`eq:active-fluid-storage`, requiring tiny/general prescribed histories,
coupled Jacobians and full phase/cell conservation checks. These local and
short coupled checks pass. New native checkpoints contain additional
numerical history; old-format native checkpoints require verified field
transfer or fresh initialization. A new KGD control remains necessary to
assess the observed nonlinear stall.

`ReferenceEGEntropyViscosityAux` retains its saved accepted coefficient and
diagnostics during native checkpoint initialization. Its existing detector
and cap equations prepare the next coefficient at subsequent accepted
steps. The same-library native restart check compares every saved output
with an independently audited uninterrupted gas-water smoke run, including
both enriched fields and the frozen coefficient. Fresh-run outputs are
unchanged. This restores the accepted-state freeze across restart; it adds
no stabilization term or state variable. See
`validation/evidence/reference-model/storage-native-restart-preserved-entropy.json`.

The opt-in residual-domain recovery in `FractureProblem` is a solver control,
not a new constitutive equation or stabilization. It leaves the PETSc function
domain-error flag set when material evaluation rejects a Newton trial, but
clears the framework's whole-solve failure latch so the line search can
request another residual. Jacobian-domain failures retain the original
behavior. The default is unchanged. Its known-solution check uses the active
fluid EOS at fixed F and damage: the reference test residual is the integral
of log intrinsic water density, with density 1+p and root p=0. Starting at
p=9 gives a negative-density full Newton trial. This numerical fixture is
neither a phase mass balance nor a fracture benchmark. Recovery, rejection
of inadmissible initial states, unchanged default controls and subsequent
coupled mass/work/admissibility checks are required before use.

The fixed-damage orientation relaxation fixture applies
`eq:ct-total-momentum` and `eq:active-constituent-piola` through the existing
`ADReferenceDamageEnergy` and `ADFractureMixtureMomentum` objects. Displacement
is quadratic, damage and zero pressure are prescribed, fracture toughness is
zero in this elastic-response diagnostic, and the reference exterior
opening is fixed, and end displacement traces are periodic. Fluid shear and
inertia are omitted in this static geometry test. It introduces no material
law or production discretization. Initial-field transfer, energy decrease,
equilibrium residual and admissibility must be checked before its geometry
can supply a flow comparison. A fixed-damage zero-pressure relaxation does
not verify a coupled injected-fracture trajectory.

Material inputs expose `G`, `K`, `K_s`, reference constituent fractions and
intrinsic densities. No independent distension modulus or intact Biot
coefficient is an input. The Biot coefficient follows from the mineral law.
Both solids share one displacement and crack field, but retain their own
material and fracture parameters. Initially, reactions and phase appearance
are disabled. A fixed absent-phase selection is a reduction, not phase appearance.

The new benchmark decks must use the same finite material for finite and
small-opening calculations. Published curves and analytic references are
comparison data; they cannot replace the new constitutive material.

KGD integration-order controls use the same `eq:ct-constituent-energy`,
`eq:active-constituent-piola` and `eq:ct-reference-mass` objects. The optional
`--quadrature-order` changes the volume and side Gauss rules, with their point
count recorded in the receipt and reconstructed by the independent cell
ledger. It changes no constitutive coefficient, FE space, source or EG flux.
The default FIFTH-order decks are byte-preserved. ELEVENTH-order controls
start from zero; native restarts must retain their integration rule. The
motivation is measured under-resolution of retained compressive energy in
fully damaged Q2 seed cells, not a phase-fraction floor or a residual
stiffness. Verification must reconstruct volume, face and separately sampled
corner porosities, compare mineral roots and compiled inventories, and check
integration-order sensitivity before declaring convergence.

The subsequent `GAUSS_LOBATTO` control uses the same operators with
ELEVENTH-order integration (seven points per direction). It includes the
element corners in material evaluation, where the Gauss controls admitted
negative pore fractions. The independent ledger uses Legendre endpoint
weights; polynomial moments and compiled one-/two-dimensional degree-12
integrals distinguish this rule from six-point Gauss integration. This is
an integration and admissibility control, with no phase floor or added
stiffness. All saved accepted times are checked before a stage advances.

`diagnose_kgd_geometry.py` measures the actual Q2 map underlying
`eq:ct-reference-mass` and the vertex-based estimator of
`eq:legacy-corner-aperture`. Independent boundary-area integrals and analytic
affine/bowed-edge controls verify the measurement. Close Q1/Q2 mean areas
do not imply local admissibility: the saved failed seed has positive Q1
corner determinants but a Q2 corner below the pore-volume threshold. This
diagnostic changes no flow operator and does not attribute a pressure error.

`diagnose_pressurized_admissibility.py` reconstructs
`eq:ct-mineral-pressure-residual` and `eq:active-phase-reconstruction` in
the Figure 5 prescribed-pressure mechanical fixture. It checks every saved
state at volume/face points and corners against independent scalar mineral
roots, including a positive-J/negative-pore counterexample. This fixture
solves no fluid mass balance, so this check is not a flow ledger. Its
`pressurized_crack.py` quadrature controls use the same finite energy and
AD force objects, with recorded rule type/count and restart consistency.
Five historical default input families remain byte-preserved. The new
Lobatto7 control starts from zero; no clipped fraction, added stiffness or
alternative solid law is introduced.

For active intrinsic shear with enriched or reconstructed discontinuous fractions,
use continuous intrinsic fluid velocity and include the pressure-fraction face
operator. Continuous relative flux is used for the matched reference flow,
the zero-shear Darcy core flood, and smooth-fraction constitutive work fixtures.
Do not infer an H1 intrinsic velocity from an H1 flux divided by an EG fraction.


The verified parent EG/entropy-viscosity Darcy core flood uses the following objects.

The explicit-reservoir consolidation input extends this test to negative X.
Wilson--Landis Eq. (4.8) prescribes pressure and full damage in that region.
The continuous pressure degrees of freedom are prescribed there and equal
zero bounds fix its P0 enrichment. The resulting constrained mass rows supply
the reservoir reaction; they do not assert closed-system mass conservation.
All unconstrained solid-side P0 mass rows retain `eq:ct-reference-mass` and
`eq:active-eg-phase-flux`, including the centered interface flux. The pressure
decomposition is fixed by the prescribed reservoir components, so no global
CG/P0 gauge is added. Momentum and damage retain the same finite material.
Pressure traction acts at the exterior reservoir end, not at X=0. Constant
extension of reservoir displacement and solid velocity to their X=0 traces
selects an undeformed reservoir solid motion without prescribing the trace
displacement. Nodal equality penalties regularize this extension; their
coefficient and measured extension defect are numerical data, not material
properties. Width and penalty sensitivity are required checks. The attempted
framework kinematic form has a measured coupled Jacobian error of 0.12077;
the equality-penalty form gives 2.77e-8 on the same fixed-damage test. The
failed kinematic attempt accepted no time step and is retained as failed
implementation evidence. It is not selected by the active generator.
The printed flow trace uses the existing named benchmark objects. Independent
verification must reconstruct solid-side inventories and every cell face
flux, check the prescribed reservoir values and kinematic extension, and
distinguish this input from the earlier condensed-boundary calculation.

`validation/reference_model/wilson_landis/evolving_consolidation.py` exercises
`eq:ct-damage` and `eq:active-constituent-damage-force` on the solid side of
the Figure 4 reservoir diagnostic. It moves damage into the nonlinear Q1
system, retains Q2 displacement and CG/P0 pressure, and assembles the existing
`fracture_damage_force` and reference `fracture_microstress` through
`ADFractureWeakBalance`. Accepted-state lower bounds enforce irreversibility;
the reservoir trace has d=1. There is no artificial damage viscosity. Initial
traction and water inventory are equilibrated independently from the scalar
potential including the nonzero constituent fracture energy and its spatial
gradient. The condensed reservoir and legacy deviatoric flow diagnostic are
retained from the prescribed-profile fixture. An explicit negative-X reservoir,
the printed-stress flow control and source parameter matching remain separate
requirements. The independent final-state scalar-potential variation checks
the damage KKT signs; when all vertices remain on their lower bounds it does
not verify free damage equilibrium or provide a sensitive microstress-omission
test. This input adds no material or constitutive option.
The optional printed Wilson–Landis trace form in `ADFractureFluidBalance`
consumes the same state and gradients as the legacy flow and adds only
`eq:printed-wl-bulk-rate`, `eq:printed-wl-bulk-stress` and
`eq:printed-wl-bulk-heating`. Its AD bulk coefficient is consumed by
`ReferenceEGLegacyFluxTransport` in `eq:printed-wl-eg-pressure-weight`.
All stresses and heating are current-volume quantities, with the existing
Piola pullback for reference residuals. The default remains deviatoric;
the printed trace setting is restricted to the named benchmark shear.
Verification requires independent quadratic-rate Hessians, compiled stress
and heating probes and preservation of the default legacy outputs.

The Figure 8/9 generator `merger.py --printed-trace` selects those same
printed-trace stress, heating and EG resistance equations. It retains the
finite constituent material, Q2 displacement, CG/P0 pressure, current-volume
injection and separately recorded fluid bulk modulus. Native restarts cannot
change the trace convention. Both historical default input families and
their parameters are byte-preserved; the new option adds only the trace form
and its AD bulk-resistance property. Fresh printed controls start from zero.
The independent `--seed-half-width` input holds the physical initial damage
profile and prescribed seed sets fixed while refining the mesh. Its default
remains half the mesh spacing. This changes an initial/boundary condition,
not the energy or residual equations. Restart checks retain the seed width
and mesh geometry. `verify_merger_seed_refinement.py` checks eight preserved
default decks and three fixed-geometry meshes in both fluid-modulus unit
conventions. Tip diagnostic points still follow spacing; pressure and saved
fields must be used for comparisons across these meshes.
Recovered interrupted prefixes have unknown exit status and historical
executable binding. Exact frozen-input reconstruction, field continuity,
admissibility and independent mass/work audits are separate checks; they do
not turn those prefixes into completed, successfully bound executions.

The gas artificial mass flux is paired on the pressure and gas-saturation
rows; subtracting them preserves the separate water mass row.

The finite-size reference injection fixture uses the prescribed `f_g` in
`eq:active-eg-volume-detector` and the source-inclusive residual in
`eq:active-eg-paired-rows`. Framework `ADBodyForce` assembles its negative
reference-volume test integral on the CG and constant enrichment rows.
Framework `ADGenericFunctionMaterial` supplies the identical prescribed
source to `ReferenceEGEntropyViscosityAux`. These sources are independent of
the solution, so their state derivative is zero. A compact biquartic function
has a fixed physical half-width and unit reference integral. No constitutive
or stabilization coefficient changes. Verification must independently check
normalization, both phase inventories, every cell source integral and the
prepared detector coefficient; the point-source fixture remains separate.

| Object | Active equation | Data and derivative policy | Required checks |
| --- | --- | --- | --- |
| `ADEGPhaseMassFlux` | `eq:active-eg-phase-flux` | Centered physical reference mass flux and pressure-jump mobility; AD | Constant pressure, equal/opposite faces, separate inventories |
| `ADEGEntropyDiffusion`, `ADEGEntropyDiffusionFace` | `eq:active-eg-entropy-form` | Density-weighted frozen viscosity; both CG and P0 tests; physical density derivatives retained | Paired row cancellation, continuous adjoint and jump work |
| `ReferenceEGEntropySpread` | `eq:active-eg-viscosity` | Raw total saturation, accepted-state element-mean entropy range | Same-state normalization audit |
| `ReferenceEGFluxJumpIndicator` | `eq:active-eg-facet-detector` | Both physical flux and saturation traces; shared face rate | Stationary discontinuity and thread/rank reductions |
| `ReferenceEGEntropyViscosityAux` | `eq:active-eg-volume-detector`, `eq:active-eg-viscosity` | Complete BE phase inventory; weighted affine physical-flux fit; frozen next-step coefficient | Affine divergence, source cancellation, coefficient reconstruction |
| `ReferenceEGDarcyTransport` | `eq:active-eg-darcy-speed` | Supplied constitutive logarithmic mobility sensitivity; reference flux and storage | Rigid Darcy core-flood speed and refinement |

`ADEGPhaseReservoirMassFlux` and `ReferenceEGReservoirOutflow` implement and measure `eq:active-eg-reservoir-flux`; the mass ledger includes its boundary penalty.

`ReferenceEGBrinkmanTransport` implements the numerical matrices and transport
scale in `eq:active-eg-brinkman-resistance`,
`eq:active-eg-brinkman-mobility` and `eq:active-eg-brinkman-speed` for active
intrinsic Newtonian shear. It consumes the reference volume flux, intrinsic
density, total porosity, phase fraction, relative permeability, supplied
logarithmic permeability sensitivity, deformation and flow weights. The
mobility retains all AD state derivatives; the speed is a real accepted-state
sensor input. It introduces an element-scale principal-symbol pressure weight,
not a physical constitutive resistance. Required verification includes exact
Darcy recovery, finite zero-drag limit, independent tensor inversion and
saturation differentiation, deformed/rotated states and numerical pressure work.

`ReferenceEGPointMassSource` selects the common reference source-element set,
arithmetic weights and prescribed rate data in `eq:active-eg-point-source`.
Its `arithmetic` trace is the default; `legacy_single_owner` preserves the
minimum-identifier source used in prior runs. The reference geometry fixes
the weights independently of the state, so they have zero state derivative.
Both Dirac objects must use the same weighted point traces; the entropy
detector uses their corresponding weighted cell means. Verification includes
interior/face/vertex points, MPI and numbering invariance, reflected coupled
fields, source work and the prescribed-volume density Jacobian.
`ReferenceEGPointMassInjection` consumes the actual phase mass rate and applies the weighted point evaluation to all
mass rows for that phase. `ReferenceEGEntropyViscosityAux` consumes those same
source objects and subtracts their element-mean rates from the cell detector;
it does not smear the physical source. These are explicit reference point
loads, with no source-state AD derivatives. Check interior/face/vertex source
locations, paired rows, complete inventory and projected detector-source totals.

`ADReferenceEGPointVolumeInjection` applies `eq:active-eg-volume-point-source` and
`eq:active-eg-volume-source-tangent` when phase volume per unit time is
prescribed. It consumes the intrinsic AD density from the active material,
its reference density, and a shared point-source object's reference-density
mass-rate scale. Dividing that scale by the reference density gives the
prescribed current volume rate. The residual uses the reference point and
the shared weighted source-element traces; all density derivatives remain in the AD tangent.
No constitutive closure is added. Initial use is the single-water benchmark;
multiphase entropy detectors require the converted accepted-state mass rate
before this loading can be enabled there. Verify incompressible equivalence,
independent compressible backward-Euler inventory and the source Jacobian.

`ADFractureFluidBalance` additionally exports its evaluated phase drag
coefficient, shear coefficient and apparent viscosity, without changing its
physical residual. `ReferenceEGLegacyFluxTransport` consumes those actual
AD coefficients for `eq:legacy-eg-pressure-weight` and supplies the real
accepted-state scale `eq:legacy-eg-transport-scale`. It uses the same reference
mass mobility pullback and centered EG operators; it is explicitly a named
legacy-flow comparison, with no solid-law alternative. Verify its Fourier-rate
Hessian, cutoff/smooth viscosity, Darcy/open limits, fraction independence,
state derivatives and fixed-opening flow before coupled benchmarks.

`ADQ1ApparentViscosityStretch` implements `eq:legacy-corner-aperture`.
Its default consumes Q1 displacement. An explicit vertex-reconstruction
option consumes the four corner degrees of freedom of Q2 displacement;
the physical solid and fluid materials retain the complete Q2 deformation.
The reference-volume mean and corner maximum define a constant element
stretch, with AD derivatives through the selected corners. This is a named
benchmark aperture estimate. Verify affine openings, rotations, interior Q2
variations, the unchanged Q1 case and coupled transport tangents before use
in new figure comparisons.

The finite-reservoir orientation fixture in
`validation/reference_model/wilson_landis/orientation.py` uses the existing
single-water legacy comparison operator and `eq:legacy-corner-aperture` with
the sole active material. The prescribed Q1 opening is interpolated into Q2;
all physical deformation is evaluated from that Q2 field. Continuous pressure
and P0 enrichment use the same centered phase flux and reservoir pressure
penalty. The fluid relative-volume-flux test has unit-fraction pressure
traction, so `ADFractureReservoirTraction` is used without a fraction factor.
Pressure reservoirs replace periodic identification in this fixture; channel
length, wall distance and mesh studies are prerequisites for interpreting its
Figure11 orientation errors. The fixture does not add a constitutive option.

## Diagnostic Jacobian action

`FractureJacobianProbeProblem` is an opt-in numerical diagnostic of the
assembled residuals mapped above. It compares their AD Jacobian action with
centered residual differences, one requested variable block at a time, at
the first assembled Newton state. The configuration, time history, damage,
material law and frozen stabilization remain fixed. It restores the base
residual and deliberately terminates after printing measurements; its exit
is never evidence of a converged physical simulation. Small known-solution
checks and a loaded crack-state check must precede interpreting the results.
No production input selects this problem type.

The optional `probe_row_blocks` report separates each measured action and
error by residual variable. It sums squared values on owned degrees of
freedom and then across ranks, including scalar constraint rows. The row
sums must recover the measured full-vector norms. It adds no residual
evaluation or physical approximation. Independent Q1-matrix controls verify
the reporting before the loaded displacement check uses it.

The optional `probe_direction_output` writes the normalized nodal direction
with its node identifier, degree of freedom and reference coordinates to
separate variable/rank CSV files. Its empty default writes no files. The
export precedes the directional residual evaluations, and neither changes
the direction nor adds an assembly. An independent Q1 mass-matrix check
must verify that the exported nodal field reproduces the reported action.
Saved Q2 displacement directions then permit a spatial check of signed
principal-strain and trace branches at the exact measured increments. A
branch crossing alone is not proof of the source of a global difference.


The active-property optimization belongs to
`ADReferenceDamageEnergy` and `eq:ct-constituent-energy`. It uses MOOSE's
`MaterialBase::isPropertyActive` query to omit only the elastic value,
stress and tangent evaluation when no consumer requests the reference
energy, solid Piola, any Piola component or damage force. No additional
closure, discretization or physical option is introduced. Mineral roots,
phase fractions and gradients, separate backward-Euler masses, degradation
weights and reference measures retain the same calculations. Stateful
initialization always evaluates the complete elastic response because the
active-consumer list is not yet available there. Validation
requires unchanged requested material probes and a fully coupled Jacobian,
plus prescribed-flow comparisons with and without mechanical-property
consumers. Existing mapped libraries and frozen runners stay unchanged.
The requested-property, volume/coupled-Jacobian, stateful-history,
steady flow,16-cell EG/EV core and evolving-damage gas/water replay gates
pass in the new build. See
`provenance/revision-20261203/active-property-evaluation-verification.json`.
The full prescribed-channel pair has identical saved fields and uses about6%
less child CPU time in this one loaded-host measurement; no general speedup
is established. Existing figure runs keep their frozen libraries.


## One-solid coupled and fixed-opening input ports

`closed_box.py` exercises `eq:ct-reference-mass`, `eq:active-fluid-storage`,
`eq:ct-total-momentum`, `eq:ct-free-rate` and
`eq:ct-flow-viscous-dissipation` with finite compressible gas/water,
capillary pressure and prescribed finite affine compression. The independent
homogeneous reference fixes both fluid masses and solves for pressure and
saturation from the same scalar energy/mineral law. This is a coupled PDE
check against a homogeneous reference, not a propagation or aperture test.
Its EG rows and all state derivatives remain active.

`fixed_channel.py` checks `eq:ct-flow-relative-gradient`,
`eq:ct-flow-relative-weak`, `eq:ct-flow-aggregate-weak` and
`eq:ct-flow-plate-limit` at prescribed geometry. A small positive conserved
solid fraction permits a zero-solid-volume limit without selecting a second
solid or a substitute mechanical law. Expected slit fluxes use the actual
fluid fractions. Variable-fraction forcing and aggregate work are independently
manufactured; held-state closure checks do not verify propagating openings.

`wilson_landis/kgd.py` retains the finite solid, source-matched flux-gradient
comparison, published apparent-viscosity correction, conservative phase mass
and EG penalty. Its one-solid input port preserves the physical parameters;
the finite-square preflight boundary remains distinct from the required
source-matched circular/infinite exterior and is not figure reproduction.


`ReferenceEGPointMassSource` implements `eq:active-eg-point-source` over
active bulk reference cells. Auxiliary lower-dimensional boundary multiplier
elements are excluded from the containing-cell count. The same source weights
supply all phase mass rows and the entropy detector. The mixed-dimensional
fixture `verify_point_source_bulk_dimension.py` compares interior and boundary
points, arithmetic and named legacy traces, and serial/MPI conservation and
cell detector reconstruction. The old arithmetic corner/edge dilution is
preserved as a completed negative control; it does not authorize legacy trace
selection as the production repair.

`wilson_landis/circular_kgd.py` composes the same one-solid KGD volume
objects with `eq:active-exterior-field-row`, `eq:active-exterior-modal-row`,
`eq:active-normal-flow-field-row` and
`eq:active-normal-flow-constraint-row`. Bulk objects use the domain block;
the face-constant normal reaction uses a disjoint lower-dimensional block.
The prescribed exterior tangent is explicit. A separate zero-pressure
mechanical preparation supplies equilibrium displacement/damage before
fluid inventory is initialized. The finite solid, relative-volume-flux
momentum, EG mass rows and published comparison viscosity retain their
existing definitions. No source-figure agreement follows from assembly or
a short coupled preflight. Full ledgers and boundary convergence are required.

Circular continuation restores the native single-solid material state and
all variable histories. It does not reinitialize phase storage, damage bounds
or pressure enrichment from a field projection. The independent three-step
replay is exactly equal to the uninterrupted trajectory; mesh/material/flow
and boundary guards reject incompatible restart requests. The optional
framework iteration-based timestepper changes accepted time-step sizes only;
the centered EG rows, finite material and backward-Euler definition are retained.

The input-only `opening_scale` family in `wilson_landis/circular_kgd.py`
implements `eq:wl-hydraulic-time-fields`, `eq:wl-hydraulic-data` and
`eq:wl-hydraulic-stretch` for the named single-water comparison. It retains
the same finite material and full published apparent-viscosity function.
Physical viscosity stays fixed. Input times are comparison times; physical
time is multiplied by eta^-3, injection by eta^4, permeability by eta^3,
fracture energy by eta^2 and cutoff opening by eta. Positive variable-row
factors normalize the equation orders stated in `sec:wl-hydraulic-scaling`.
Audits must report both physical and comparison-normalized residual defects.
This is not the physical-viscosity intrinsic-shear study of GOAL item 9.


The sealed `validation/reference_model/fracture_injection.py` example now
uses the sole one-solid material interface for intrinsic water and capillary
gas--water. It exercises `eq:active-phase-reconstruction`,
`eq:active-constituent-piola`, `eq:active-constituent-damage-force`,
`eq:ct-reference-mass` and `eq:ct-flow-viscous-dissipation` with Q2 displacement
and centered conservative EG pressure/saturation. No new compiled object,
closure or library is introduced. Fresh six-step inventory/cell/admissibility
checks and current-section measurement limitations are bound in
`provenance/one-solid-intrinsic-fracture-port-and-profiles-20261204-r1.json`.
Combined endpoint work and physical-opening convergence remain outstanding.


The independent intrinsic-fracture mechanical weak-work audit now exercises
`eq:active-constituent-piola`, `eq:active-constituent-damage-force`,
`eq:ct-flow-aggregate-weak` and `eq:ct-flow-viscous-dissipation` on both fresh
six-step one-solid ports. It retains original volume quadrature and centered
pressure-fraction face work, and controls independent scalar-root fraction
gradients at two difference steps. Both pass the 2e-6 relative gate. The
compressible-fluid free-energy/source-work ledger and item9 remain separate
pending gates. Cumulative section localization is integration-controlled, not
spatially resolved. Evidence:
`provenance/cumulative-localization-and-intrinsic-mechanical-work-20261204-r1.json`.

Prepared intrinsic startup now sets exact prescribed displacement boundary
values before initializing old-state fields. The work auditor requires a
homogeneous essential increment, as assumed by its zero-boundary test of
`eq:ct-flow-aggregate-weak`. Water and capillary cases pass the unchanged work
gate after this input initialization correction. No constitutive equation or
compiled object changes. The circular benchmark driver additionally exposes
the existing published Darcy exponent choices 4/6/8; the default remains 8.
Two-step mass/work/admissibility controls and the old-boundary negative control
are bound in `provenance/essential-boundary-and-published-Darcy-controls-20261205-r1.json`.
Physical-viscosity propagating-opening resolution remains outstanding.

The prepared intrinsic driver also exposes the existing fixed-size reference
injection fixture through `--well-half-width`. It uses the same biquartic
source, paired CG/cell rows and reference mass measure described above; zero
retains the point inlet. Mechanical preparation still uses only the finite
solid/damage equations at prescribed uniform pressure. This adds no compiled
object or physical closure. The fixed-size inlet is a source-sensitivity
control before physical-opening convergence.

The independent sealed-box fluid-energy audit tests the phase mass rows with
an admissible EG approximation to the mass potentials in
`eq:ct-pressures-potentials`. It compares the scalar reconstruction of
`eq:ct-energy-partition` with compiled energy, and combines the separately
audited mechanical work with `eq:active-eg-paired-rows`. It retains exact
inlet work, the source/test projection, temporal chain remainder, centered
facet and pressure-penalty work, all entropy diffusion terms and gauges.
This is an audit adapter, not a new compiled object or stability theorem.
The initial water/capillary proof is
`provenance/exact-source-fluid-energy-ledger-20261205-r1.json`.
The prepared driver exposes `--source-start-time` so time refinement can
hold the inlet switch time fixed. Strict transfer checks every saved
source-free state, including the extra state under step halving.

The graded transverse mesh is a numerical geometry fixture for GOAL item 9;
it changes no solid or flow law. `transverse_mesh.py` supplies actual
reference QUAD9 shape gradients and affine-rectangle measures for the
independent mass/admissibility/opening audits of `eq:ct-reference-mass` and
`eq:ct-flow-reference-weak`. The fixed-size source, actual facet lengths and
the production `hmin` penalty scale remain distinct. MOOSE mesh-only import
passes; the mesh's named bulk subdomain is `domain` (ID 1). Mechanical work,
energy, tip lookup and prepared-field transfer still need rectangular-map
adaptation before adopting coupled graded runs. See
`provenance/transverse-geometry-and-reference-map-20261205-r1.json` and
`provenance/rectangle-field-audits-and-replays-20261205-r1.json`.

The zero-pressure mechanical preparation auditor
`validation/reference_model/verify_static_fracture_preparation.py` independently
assembles the displacement and damage weak residuals on actual reference
QUAD9 maps. It traces to `ct-native-wl-specific-energy`,
`active-constituent-piola` and `active-constituent-damage-force` and checks the
free displacement equations, bound-constrained damage KKT signs and compiled
reference energy. Normal8/16/32/48 preparations pass; the direct normal64
initialization fails and remains preserved. This is static stationarity
verification and does not certify equilibrium stability, coupled transport
or a resolved physical opening. See the two mesh-continuation provenance
records dated 20261205.

`measure_intrinsic_flow_profiles.py` traces intrinsic and relative velocities
to `ct-flow-relative-gradient`, heating to `ct-flow-viscous-dissipation`, and
conditional fully open slit flux to `ct-flow-plate-limit`. It reconstructs the
EG pressure/saturation cell constants and BE solid velocity before evaluating
phase fractions and current velocity gradients. The saved-field diagnostic
uses independently fitted opening candidates and actual deformed section
chords. `verify_intrinsic_flow_reconstruction.py` checks affine deformation,
nonzero EG enrichments and analytic quadratic shear in pure water and two
fluids. These measurement checks do not establish propagation or accepted
slit geometry. Proof:
`provenance/graded32-flow-profiles-and-mechanical-work-20261205-r1.json`.

`diagnose_static_mesh_transfer.py` independently differentiates source and
transferred Q2 displacements on actual reference maps and compares the
resulting F and J at the same reference positions. This geometric diagnostic
identifies solver-initialization failures; it neither changes the mineral
law nor certifies a physical loading history. The failed nonmatching252
transfer and interrupted336 prefix are preserved in the 20261205 transfer
provenance record. `summarize_static_opening_refinement.py` aggregates bound
static endpoint and geometry receipts without accepting candidate sides or
substituting reference spacing for deformed spacing.

`nested_opening_mesh.py` supplies single-mesh reference subdivisions with
quadratic displacement/velocity and the same EG pressure/saturation objects.
It chooses the refinement using an independently measured current opening
candidate and exact restriction of the source Q2 map. It changes no physical
coefficient or residual. It preserves parent edges and compact-source faces,
then requires a fresh equilibrium and all coupled verification gates. Its
predicted counts cannot verify item9. See the nested-current-opening-targets
provenance record dated20261205.

`intrinsic_fraction_gradient.py` evaluates derivatives of
`eq:ct-mineral-pressure-residual` and `eq:active-phase-reconstruction` for the
relative-gradient work in `eq:ct-flow-relative-gradient`. The independent
work auditor uses these exact derivatives and verifies zero fixed-seed
damage increments as well as zero displacement increments on essential
boundaries. The compiled constitutive equations are unchanged. Complex-step,
polynomial-Hessian, water/capillary replay and seed-error negative controls
are bound in the exact-seed/analytic-gradient provenance records.

Candidate conforming reference-face correction in `FractureProblem::reinitNeighbor`
implements the common reference interface of `eq:ct-flow-reference-weak` and
`eq:active-eg-phase-flux`. For same-level conforming QUAD9 reference meshes,
the known neighbor-side normal coordinate is exactly plus or minus one.
Reinitializing its Q2/Q1 traces there corrects physical inverse-map roundoff;
no physical coefficient, AD constitutive formula or admissibility threshold
changes. A default-enabled numerical switch permits an off/on negative control.
Displaced, nonquad and nonconforming configurations retain framework handling.
Required evidence is the nested8 initialization ablation, strict essential data,
raw admissibility, centered phase ledgers, weak work and a Jacobian check.

The off/on initialization, strict essential-data, capillary modified-problem
Jacobian and genuinely invalid nodal-damage controls pass. The initial
bootstrap failure is preserved. Fine independent raw-state, phase-ledger and
weak-work checks remain running; physical-viscosity propagation remains open.
See `provenance/conforming-reference-face-controls-20261205-r1.json`.

`fracture_case_data.py` supplies explicit moduli, intrinsic reference densities,
fluid EOS bulk moduli, fracture energy/length, physical viscosities, permeability
and damage viscosity to the existing active objects. Its traces are
`eq:ct-constituent-energy`, `eq:ct-mineral-pressure-residual`,
`eq:active-phase-reconstruction` and `eq:ct-flow-relative-gradient`. The
prepared physical recipe retains the existing equilibrium, exact boundary ICs,
centered conservative EG and frozen entropy-viscosity workflow. Dimensionless
viscosity is mu/(P_star T_star), permeability is k/L_star^2 and fracture energy
is G_cs/(P_star L_star). The source is reference mass per time per unit
thickness in the two-dimensional calculation. No aperture multiplier is used.
The datum is illustrative, not empirically calibrated. Scalar SI covariance
and compiled material SI covariance pass; coarse coupled preflight results
remain separate from physical-viscosity propagation and opening resolution.

`essential_boundary_work.py` and `verify_intrinsic_essential_work.py` account
for the work removed when replacing the raw solid/relative-phase velocity
tests by homogeneous FE tests. Their traces are `eq:ct-total-momentum`,
`eq:active-constituent-piola`, `eq:ct-flow-reference-weak` and the existing
centered pressure-fraction facet work. The nodal test lift changes no state
or MOOSE object. The original exact-zero audit is preserved; the unchanged
work gate also bounds the sum of absolute lift contributions. The fluid-energy
ledger retains this contribution explicitly. Derivation and prerequisites:
`validation/reference_model/ESSENTIAL_WORK.md`.

The candidate shifted elastic spectrum in `ADReferenceDamageEnergy` evaluates
`eq:ct-reference-drained-energy` and `eq:ct-reference-finite-split` through
`H+H^T+H^T H`, the exact expression for `F^T F-I`. Principal logarithmic
strains use `log1p` of the shifted eigenvalues, and divided differences retain
their gaps before adding one. Energy, stress, AD tangents and repeated-root
limits retain the same constitutive definitions. The isolated candidate passes
the finite material replay, volume Jacobian and ninety-digit small-gradient
reference checks. The fixed-grid circular one-/four-rank controls pass mass,
work and sampled admissibility, and a fresh physical-water coarse preparation
and intrinsic-flow control pass their independent audits. The strict rank-field
comparison still fails on damage4.36e-9; no rank equivalence or propagating
resolution is inferred. Existing mapped libraries remain unchanged. See
`validation/reference_model/SHIFTED_SPECTRUM.md`.

`verify_compiled_diffuse_strip.py` isolates `eq:ct-flow-brinkman` and
`eq:ct-flow-degradation-weights` at fixed current fraction, identity deformation
and prescribed exponential damage weights. It uses the active intrinsic shear
in relative-volume-flux coordinates and quadratic velocity elements. Pressure,
saturation, solid equilibrium and damage evolution are prescribed here; this
does not replace their production EG/Q2 discretization. The independent
`diffuse_brinkman_strip.py` boundary-value reference and analytic inner limit
are traced by `eq:verification-diffuse-strip` through
`eq:verification-diffuse-strip-excess`. Evidence and assumptions:
`validation/reference_model/DIFFUSE_STRIP.md`.

`diagnose_constant_pressure_fraction.py` and
`verify_compiled_fraction_face_balance.py` test the existing reversible
pressure/fraction volume and facet terms at fixed state. The independent FE
assembly reproduces quadrature-induced velocity errors, and the discontinuous
fraction control verifies the required centered facet. The exact identity is
`eq:verification-constant-pressure-cancellation`. No production pressure term
is removed. `diagnose_saved_constant_pressure.py` repeats the integration
diagnostic on unchanged saved fields; finite-affine/Piola and missing-facet
controls verify its assembly. Matched coupled quadrature controls require
fresh equilibria and inventories. See `validation/reference_model/PRESSURE_QUADRATURE.md`.


The zero-pressure circular preparation is independently audited by
`validation/reference_model/wilson_landis/verify_circular_preparation_equilibrium.py`.
It assembles the scalar-energy envelope derivative for
`eq:ct-native-wl-specific-energy`, `eq:active-constituent-piola` and
`eq:active-constituent-damage-force`, plus the conservative circular exterior
field/modal rows. Its normalized equilibrium and damage KKT checks qualify
initial data only; they supply no propagation or source-figure acceptance.


### GOAL item10: finite intrinsic mineral compliance through full damage

`ADReferenceDamageEnergy` remains the sole AD constitutive material. Required
input `beta_s` is the fully damaged intrinsic grain compliance in inverse
pressure units: explicitly0 for Wilson-Landis regression/figure families and
1/K_s for physical single-water and capillary gas-water studies. The reference
coefficient is C=c0*(1-chi)+phi_s0*beta_s*chi, c0=(phi_s0-K/K_s)/K_s,
chi=d^2*(3-2d). This traces `eq:ct-damaged-grain-compliance`,
`eq:ct-constituent-energy`, `eq:ct-mineral-pressure-residual` and
`eq:ct-full-damage-compressible-root`.

The mineral log root, C_d, spatial derivatives, relaxed reference energy and
damage coefficient use this same C; the old-to-new increment uses the exact
Delta C=(phi_s0*beta_s-c0)*Delta chi. The strain coefficient
x=(K/K_s)*(1-chi) and drained tensile/compressive split remain as specified.
AD differentiation propagates the implicit root into Piola stress, damage,
phase fractions/gradients, capillary equilibrium and each phase inventory.
Storage is assembled once from those inventories; no extra pressure kernel
is added. At beta_s=0/full damage, C=0 is handled without division by C.

Configurations and discretization remain reference/current pullbacks as in
`eq:active-constituent-piola` and `eq:active-constituent-damage-force`, Q2
solid motion and centered conservative EG pressure/saturation with frozen EV.
Independent tests must compare the unrelaxed scalar energy and root at intact,
partial/full damage, pressure/damage/deformation/gradient tangents, tiny
transient changes and suction. Full-damage zero-load storage is phi_s0*beta_s.
Fresh flow, conservation, work and item9 physical opening-resolution gates
remain outstanding. Build separately; every old mapped cohort retains its
original implicit-zero behavior and evidence.


The item10 volume action fixture now verifies pressure, deformation, damage and
CG/P0 composition cross-couplings at nonuniform, near-full and exact full damage,
for beta_s0 and1/K_s. Damage is fixed at its exact full endpoint for the centered
perturbation test. The physical pressure/storage derivatives remain active there.
These local inventory rows are numerical Jacobian fixtures, not transport PDEs.
`verify_damaged_grain_jacobian.py` retains the2e-6 gate and checks every row block.
The rejected h1e-4 finite-difference reference is preserved; its quadratic error
converges under refinement, and all h1e-5/1e-6/1e-7 checks pass without changing
the material or tolerance.

`verify_damaged_grain_storage.py` compares separate gas/water backward-Euler
rates with90-digit independently solved old/new mineral states. Fourteen
histories include damage increments through1e-12 at nonzero pressure, tiny
full-damage pressure changes, mixed capillary gas/water changes and suction.
Actual constant-field endpoint values are recorded to distinguish representable
increments from nominal decimal inputs. No boundary-supplied volume or coupled
conservation/work result is inferred from this prescribed-state check.

`verify_confined_grain_cell.py` now exercises a solved local water balance:
`eq:ct-full-damage-compressible-root`, `eq:ct-reference-mass`,
`eq:ct-flow-viscous-stress`, `eq:ct-flow-reference-weak` and
`eq:active-eg-reservoir-flux`. It fixes F=I and damage1, with incompressible
water and zero capillary/crack energies. CG1/P0 pressure and quadratic HEX20
intrinsic velocities solve against three symmetry faces and three reservoirs.
Existing ADMatNeumannBC consumes the current AD fraction times prescribed
reservoir pressure; this is an identity-map positive-face fixture, not a
general deforming-surface BC. Existing centered mass/fraction facet terms,
paired reservoir rows and a representation gauge remain active. Saturation
is fixed absent gas, so its entropy diffusion is zero. Separate physical
boundary volume and numerical reservoir mass flux verify pore storage,
conservation, affine velocity, zero shear heating and endpoint pressure work.
The signed BE energy remainder is reported separately from physical heating.
Both beta_s choices pass on1 and2 cells per axis; the fully coupled crack
and physical item9 comparisons remain outstanding.

`prepared_compliant_fracture.py` is the item10 physical-data entry point for
the existing prepared EG/EV fracture recipe. Both mechanical preparation and
loading set `ADReferenceDamageEnergy/beta_s` explicitly; the returned material
metadata includes the same value. Preparation reuse requires the same choice,
material, mesh/input bytes and library. The runner binds its adapter and records
inverse-pressure units, physical viscosities, the grain-compliance manifest,
VI Newton/direct LU-MUMPS, line-search monitor and iteration postprocessors.
It changes no kernel or stabilization. Physical and explicit-zero controls use
the same controls and independently prepared equilibria. New run receipts do
not close item9 without actual opening, localization and flux refinement.

`damaged_grain_field_reference.py` supplies independent mineral fields,
fraction gradients and the pressure-potential envelope derivative with the
same C interpolation. It reuses the previously verified common drained
spectral derivative at zero mineral load; all new mineral terms are explicit.
`verify_damaged_grain_field_reference.py` compares roots with the bracketed
scalar solver and derivatives with scalar unrelaxed energy/fraction differences.
`audit_compliant_fracture.py` applies that qualified reader to the unchanged
transport/mechanical/fluid ledgers with their existing gates. Its new
admissibility reader handles actual constant preparation Aux fields and CG/P0
loading fields separately. `compare_compliant_solver.py` requires input-byte
agreement after replacing only compliance and independent preparation paths;
solver/pressure observations alone do not establish mass/work acceptance.

`prepared_enrichment_jump_fracture.py` evaluates the interior pressure penalty
using the P0 traces in `eq:active-eg-pressure-decomposition` and
`eq:active-eg-enrichment-jumps`, within `eq:active-eg-phase-flux`. Existing
ADParsedMaterial aliases supply p_cell for water and p_cell+gamma''*S_cell for
gas to the existing ADEGPhaseMassFlux. The shared conforming CG traces cancel
analytically; the active capillary curvature is constant. Physical phase
pressures, volume terms, mobility state derivatives, entropy viscosity,
reservoir pressures and paired mass rows are unchanged. The construction
restores the pinned parent's direct P0 jump evaluation without an app rebuild.
The old full-pressure subtraction runs retain their frozen inputs/libraries
as numerical controls. Nonlinear capillary-pressure extensions require a new
jump derivation and verification.

`verify_eg_enrichment_jump_precision.py` assembles a two-cell facet residual
with zero physical flux and prescribed small P0 pressure/saturation jumps.
No constitutive material or flow history is inferred. All four direct-P0
cases agree with the decimal-exact norm to3.51e-16 relative error; common
pressure offsets make full-trace subtraction exceed the existing2e-6 gate.
The new coupled water replays reuse exact same-compliance preparations and
app library. Their short water and capillary gas--water conservation/work and
pressure-solver comparisons pass; propagation and opening resolution remain
outstanding. See the current verification matrix for the bound receipts.

`verify_compliant_preparation_equilibrium.py` independently assembles all free
quadratic displacement residuals and Q1 damage KKT residuals from the qualified
pressure-potential directional derivative, on the saved reference QUAD9 maps.
It traces `eq:ct-constituent-energy`, `eq:active-constituent-piola` and
`eq:active-constituent-damage-force`, with explicit beta_s and the actual fixed
pressure/saturation state. It also reconstructs stored energy independently.
The clamped exterior and fixed seed are essential constraints; no exterior
restoring model is imported. Gaussian order matches the preparation. Gates
retain free-force1e-10, damage KKT divided by effective Gc1e-4, and relative
energy1e-10. A separate scalar-energy qualification precedes use. This is a
static equilibrium gate, not a flow or propagating-opening result.

`verify_explicit_grain_core_flood.py` supplies explicit physical beta_s=1/K_s
at fixed intact damage to the existing centered EG/entropy-viscosity matrix
flood. Direct P0 pressure jumps trace `eq:active-eg-enrichment-jumps`; the
phase rows and accepted-state entropy coefficients remain unchanged. Its
independent reference is `eq:verification-core-flood-reference`. The fresh
16/32/64-cell series passes both phase ledgers, coefficient reconstruction
and joint mesh/time convergence. It verifies the intact flow reduction,
not the fully damaged compliance endpoint. The endpoint has separate tests.
`plot_explicit_grain_core_flood.py` verifies bound execution/field bytes before
plotting the new series against the independent entropy solution.

`wilson_landis/circular_explicit_grain_mpi.py` supplies explicit beta_s=0 to
the same finite material for matched circular KGD comparisons. It retains
the published printed-trace shear and apparent-viscosity correction, uses
the direct P0 pressure jump, and rejects preparation/restart metadata without
explicit zero compliance. Its fresh preparation passes independent equilibrium
and admissibility checks. Full loading comparisons remain outstanding.

`wilson_landis/rectangular_core_lookup.py` and
`extract_graded_circular_kgd_profiles.py` reconstruct the comparison traces
from actual reference QUAD9 cells rather than nominal spacing. Q2 displacement
and Q1/P0 pressure follow the existing finite-element fields; no residual or
material law changes. Interior ties select the cell to the right and above,
retaining an explicit one-sided pressure trace. The core must be a complete
affine rectangle grid; curved exterior elements are excluded. Controls cover
exact quadratic displacement, enriched bilinear pressure, shuffled cell
ordering, nonuniform axes and rejection of warped/missing core cells. A saved
graded preparation supplies a separate geometry/nodal test. These traces
retain the distinction between fixed-reference-height displacement and an
independently identified physical crack opening. Matched physical-compliance
fields are rejected by the zero-compliance benchmark reader.

`prepared_checkpointed_compliant_fracture.py` adds native checkpoint output
only to the qualified physical loading input. Preparation bytes are unchanged.
It stores the finite-element fields and stateful material history used in
`eq:ct-reference-mass` and the existing backward-Euler phase balances.
`run_compliant_native_restart.py` restores that same-library mesh and history,
removes solution ICs, and changes only the start/end times and output base.
Source receipt, explicit physical beta_s and checkpoint hashes are checked.
Restart equivalence requires `compare_compliant_checkpoint_fields.py` plus
independent mass/work evidence; a successful execution alone is insufficient.

`compliant_mumps_workspace.py` changes only the direct factorization workspace
in a separately named loading deck. It preserves preparation, physical laws,
centered EG/EV, Q2 displacement, time controls and nonlinear tolerances. The
uninterrupted three-step default-workspace control terminates after MUMPS
FACTOR_OUTMEMORY and subsequent failed retries; its accepted two-step prefix
and failure logs remain preserved. No pore-admissibility or constitutive
failure is inferred from the invalid trials following that factorization failure.
The workspace400/native equivalence controls remain pending.

`compliant_fixed_scaling_control.py` isolates the numerical scaling refresh
in the workspace400 uninterrupted loading control. It clones the qualified
physical prefix, preserves all equations, spaces and accuracy tolerances,
and records the exact end-time/workspace/scaling-control changes. Its result
requires independent field and mass/work gates; it adds no physical closure.

The physical water native-history gate now passes against the uninterrupted
three-step fixed-scaling control. All physical fields agree within3.62e-14
at matched accepted times, with independent phase and aggregate work gates
also passing. This supports the same-material water storage/history transfer.
It does not qualify gas-water entropy history, a new constitutive law or
propagating-opening resolution. Original refreshed-scaling failures remain
preserved separately; no accuracy tolerance or phase field was changed.

`measure_compliant_flow_profiles.py` supplies the explicit-beta mineral root
from `eq:ct-mineral-pressure-residual` to the retained intrinsic profile reader.
It reconstructs actual CG1/P0 pressure/saturation and Q2 motion/velocity on
current-map inverse points. Phase fractions, solid-relative flux and heating
trace `eq:ct-flow-relative-gradient` and `eq:ct-flow-viscous-dissipation`.
The independent closed Lambert-W root, exact affine deformation, quadratic
velocity fields, nonuniform pressure/saturation/damage and both viscosity
scales qualify the new reader in full/partial damage for both beta endpoints.
The old profile reader source remains unchanged for its original evidence.

`plot_compliant_flow_profiles.py` converts bound profiles with their recorded
SI scales, exporting physical and candidate-normalized coordinates, unweighted
intrinsic/relative velocities, phase fluxes, pressure, gradients and shear heating.
It reports wider-section and candidate-interval signed fluxes separately.
Candidate sides and conditional slit conductance remain unaccepted until the
independent opening-resolution and applicability gates pass. Plotting and
unit conversion add no residual, constitutive law or fitted aperture.

`continue_compliant_water_history.py` extends the qualified same-library
water checkpoint workflow to a source that was itself restarted. It replaces
one mesh/checkpoint/start/end definition, removes ICs only for a first restart,
and preserves all physical, discretization and solver blocks. Explicit physical
beta_s and single-water scope are enforced. The input control reproduces the
previously executed and field-verified first restart byte for byte; a repeated
continuation equals the canonical input from the original physics at the same
new checkpoint. This qualifies input/history selection, not a new PDE result.
The longer source history must pass its independent mass/work/domain gates
before production continuation. Controlling storage remains the same
`eq:ct-reference-mass` and finite-grain-compliance equations.

`summarize_compliant_opening_resolution.py` combines bound opening and
intrinsic-flow reconstructions at identical time, injected mass and material.
Its SI CSV separates opening candidate, actual current normal chord, damage
width, positive excess-strain localization, intrinsic and relative velocity
gradient localization, heating and signed phase flux. It introduces no new
residual. The matched1ms summary retains fixed reference stations, unverified
physical walls and unconverged sampled velocity/heating quantiles. It cannot
certify own-tip matching, slit conductance or item9 opening resolution.

`refine_compliant_profile_quadrature.py` replays the same bound saved fields
and qualified explicit-compliance reconstruction with finer section quadrature.
It records changes in phase flux, mass flux and sampled velocity/heating localization
relative to the original16-point profile. The physical equations remain
`eq:ct-flow-relative-gradient` and `eq:ct-flow-viscous-dissipation`.
The adapter changes integration order only; it cannot certify opening mesh
resolution or identify physical walls. Original reader sources and receipts
remain unchanged.

`wilson_landis/circular_iteration_target_control.py` changes the existing
adaptive timestepper's iteration target while retaining the finite material,
explicit beta_s0, printed benchmark shear, published correction, step cap,
nonlinear tolerances, discretization and loading. It adds no physical residual.
Both independent preparation gates are required. The target8 input reproduces
the executing reference deck after runtime-path normalization; target12 differs
only in `TimeStepper/optimal_iterations` and passes MOOSE input checking.
`circular-iteration-target-input-controls-r1.json` qualifies that input change,
not temporal convergence or figure agreement. The same backward-Euler phase
masses and coupled equations still require independent field/work audits and
time refinement before comparison.

`replay_compliant_water_checkpoint_prefix.py` prepares the qualified finer
water case for native history continuation. It retains the source's
`eq:ct-reference-mass`, `eq:ct-mineral-pressure-residual`, finite-grain energy,
intrinsic flow, EG/Q2 fields and numerical tolerances. The only input changes
are end time, checkpoint output, fixed automatic scaling and MUMPS workspace400.
The source's transfer, mass, domain, mechanical and fluid-work receipts are
required; reversing the recorded input edits recovers the source exactly.
`physical-water-fine-checkpoint-prefix-input-controls-r1.json` records input
checking, not a new field result. Every overlapping physical field is compared
with the original fine loading using the unchanged5e-11 gate before the new
prefix is eligible for longer continuation. Its own mass/domain/work audits
remain separate from the input and overlap controls.

`summarize_compliant_profile_quadrature.py` binds profiles of identical saved
fields and section geometry. It converts flux, peak speed, integrated shear
heating and sampled localization widths to SI units. The heating integral
uses the reconstructed `eq:ct-flow-viscous-dissipation` with the same current
section quadrature weights. This postprocessing comparison changes no field,
material coefficient, physical wall assumption or mesh acceptance gate.

`continue_audited_compliant_water.py` adds mandatory source-case mass,
admissibility, mechanical-work and fluid-work gates to the qualified native
water continuation. Each gate must have the expected audit fields and unchanged
bound sources. A first replay prefix also requires its overlapping-field
comparison against the original fine loading. The native restart input uses
exactly the existing transformation; the positive input control reproduces the
executed100ms water deck byte for byte, and a wrong audit type is rejected
before runtime creation. The entrypoint hash identifies the current source.
This changes execution eligibility, not `eq:ct-reference-mass` or the material,
flow, EG/EV or Q2 residuals. Input-only control does not establish a new field
result, propagation or opening resolution.

`damaged_grain_mass_reference.py` reconstructs only the mineral volume, fluid
fractions, EOS densities and reference masses consumed by a transport ledger.
It uses the qualified closed mineral root for `eq:ct-mineral-pressure-residual`
and `eq:ct-reference-mass`; the bracketed scalar unrelaxed-energy reader remains
its independent control. The512-state test covers both beta endpoints, damage,
suction, capillarity and all fluid compressibility combinations. A coarse
physical gas--water replay through `audit_compliant_mass_only.py` retains the
existing full EG phase ledger and numerical tolerances. Neither control
establishes fine-mesh replay equivalence or a performance improvement. Active
production audits and their bound reader sources remain unchanged.

`replay_compliant_water_checkpoint_only.py` changes only checkpoint output
in the fully audited fine-water baseline. End time, automatic scaling,
workspace, material, source and numerical tolerances remain byte identical.
`physical-water-checkpoint-only-input-controls-r1.json` verifies that single
input edit. This follows the failed field comparison of the combined
fixed-scaling/workspace prefix; the failed5e-11 gate remains unchanged.
The new replay requires its own overlapping-field and mass/domain/work audits
before native continuation. Storage and flow remain the same active equations.

`wilson_landis/verify_loaded_damage_kkt.py` independently assembles the
rate-free circular benchmark's Q1 nodal damage residual from
`eq:ct-mineral-pressure-residual` and the constituent damage-force weak form.
It reconstructs pressure with its CG/P0 parts, uses the previous accepted
nodal damage as lower bound, and reports both the normalized damage KKT defect
and the original scaled inactive-set damage norm. This common check is needed
when comparing nonlinear algorithms whose convergence merits differ. It is
restricted to explicit beta_s0 and rate-free benchmark inputs. Its preparation
control reproduces the existing independent damage defect exactly and retains
large errors when either the local or gradient contribution is omitted. It
adds no residual to the active application and certifies no coupled mass/work
balance by itself.

`wilson_landis/verify_saved_damage_kkt.py` adds explicit selection of the
previous saved state to the same independent damage assembly. A deliberately
stopped history may supply its last accepted state only with its actual SIGTERM
record and matching final saved time; the original nonzero execution status is
retained. `verify_saved_damage_kkt_blockwise.py` restricts pressure-enrichment
reads to the bulk block, since boundary-only multiplier variables have no bulk
Exodus array. The corrected block-aware reader verifies accepted coarse step23
against step22 using the common damage norm. This verifies that saved state's
damage equation, not failed step24, other coupled equations or full-range figures.

`verify_compliant_damage_balance.py` extends the independent nodal assembly to
the physical one-solid water and capillary cases. It traces `eq:ct-damage`,
`eq:active-constituent-damage-force` and `eq:ct-irreversibility`, with explicit
beta_s, actual Q2 deformation maps and CG/P0 effective mineral pressure. The
rate contribution is the input's damage viscosity times current J times the
backward-Euler damage rate. Nodal increments are formed before interpolation,
matching the application's time derivative. Its independent consistent-mass
control detects omission of J, and its physical loaded-state checks compare
integrated viscous heating with the assembled nodal rate power. Passing this
weak damage check certifies neither a failed field replay nor a full coupled
balance, propagating opening resolution or nonlinear-solver robustness.

`verify_loaded_compliant_material_patch.py` samples element-center states beside
a specified vertex of a completed physical-water field. It traces the same
mineral equilibrium and constituent damage-force equations. A small affine
reference patch freezes each sampled F and effective pressure and retains its
damage gradient; existing material-value probes evaluate the compiled local
damage force and reference microstress. Independently integrated envelope
derivatives use exactly the same affine patch states. The explicit beta_s and
observed loaded-library hashes are checked. This material-value diagnostic
neither reconstructs the original element's varying Q2 state nor assembles its
weak residual. It therefore cannot certify the original field, its replay or
its propagation/opening resolution.

`wilson_landis/audit_circular_native_control.py` resolves the physical data of
a bound native benchmark control in memory and verifies its exact inherited
binary Exodus prefix without changing source receipts or execution status.
The adapter accepts explicit beta_s=0 only and changes no field reconstruction
or mass/work equation. `verify_circular_control_mass_precision.py` retains the
original mass-audit bytecode and acceptance gates while evaluating reference
water volume and integrated mass matrices in extended precision. The mineral
root traces `eq:ct-mineral-pressure-residual`; water storage traces
`eq:ct-reference-mass`. Fifteen independent70-digit scalar-root comparisons
qualify that arithmetic. The original failed ordinary-precision audit remains
preserved. `verify_circular_control_work_precision.py` uses those qualified
volumes in the original material/fluid/exterior weak-work identity, retaining
its boundary terms, time remainders and2e-6 gate.

`wilson_landis/continue_energy_scaled_circular.py` requires source-bound common
damage, mass, sampled-domain and weak-work gates before native recovery.
Only the diagnostic step-count stop is removed. Source fields, physical
equations, published flow correction, accepted row scaling and tolerance
numbers remain unchanged; the source checkpoint and inherited output frames
are recorded separately from newly solved states. Continuation itself
establishes no figure agreement or propagating opening-resolution range.

`wilson_landis/replay_circular_relative_control.py` performs a fresh solve from
an independently qualified explicit-zero preparation. It tightens only the
relative stopping tolerance in the source deck and records the chosen MPI
rank count separately. It changes no residual, material, closure, field space
or absolute verification gate. Its completed fields require independent
damage, mass, sampled-domain and weak-work checks before continuation.

`wilson_landis/diagnose_apparent_stretch_operator.py` checks arithmetic in the
published Q1 corner reconstruction and smooth apparent-viscosity correction
at a bound accepted benchmark state. It compares coordinate and displacement-
increment evaluations, then assembles the fixed-field changes in viscous phase
and mixture momentum and in the EG pressure penalty. The active intrinsic
closure, finite pressure-coupling energy, phase fields and production objects
remain unchanged. This diagnostic certifies no other nonlinear trial state,
solver remedy, new trajectory or figure agreement.

`FractureLateJacobianProbeProblem` is an opt-in diagnostic problem. It delegates
all earlier Jacobian assemblies to `FractureProblem` and invokes the existing
`FractureJacobianProbeProblem` at a specified assembly call. It adds no balance,
material property, closure or stabilization. The columns are actual reference
finite-element coefficients; the coupled benchmark retains Q2 displacement,
EG pressure and its original residual. This permits AD-action checks after
the nonlinear state has evolved rather than only at the first guess. Its
initial qualification uses the independent Q1 consistent mass matrix for the
algorithmic log(1+p) fixture at the analytically computed third Newton state.
That fixture verifies the diagnostic trigger and action calculation, not a
physical phase balance or a new constitutive model.

`FractureBoundedLateJacobianProbeProblem` extends the diagnostic coverage to
interior damage and scalar-constraint coefficient directions. Its authority
is the AD linearization of `eq:ct-mass-weak`, `eq:ct-momentum-weak`,
`eq:ct-damage-weak` and the existing boundary constraint rows. It consumes the
assembled Jacobian, reference FE coefficient vector and optional coefficient
bounds; it adds no weak term or material property. Q2 displacement and EG
pressure/saturation remain those of the tested deck. For a bounded variable,
the sine direction is multiplied by (u-lower)(upper-u) before normalization;
endpoint coefficients are held fixed and both trial vectors must satisfy the
specified interval. This is a directional check of the raw interior residual,
not a certificate for the projected VI operator or every matrix column.
Independent Q1 scalar fixtures verify direction weights, admissible
perturbations, trigger calls and exact mass-matrix actions in
`bounded-late-jacobian-known-states-r2`. The separate a903 diagnostic build
preserves all mapped apps. A coupled benchmark diagnostic now tests interior
damage, the pressure gauge, nine exterior-mode amplitudes and the normal-flow
multiplier. The first accepted-state scalar and damage directions complete in
`WL-accepted25-scalar-actions-r1` and
`WL-accepted25-roundoff-damage-actions-r1`. The latter interval equals the
material's existing32-epsilon allowance, independently qualified by
`roundoff-bounded-direction-r1`; raw base coefficients remain unchanged.
The stricter late-state attempt is retained as incomplete. No projected VI
operator or complete matrix certificate follows from these directions.

### Homogeneous full-damage momentum limitation

`verify_fully_damaged_quasistatic_limit.py` traces
`eq:ct-damaged-grain-compliance`, `eq:ct-mineral-pressure-residual`,
`eq:ct-total-momentum` and `eq:ct-flow-brinkman`. It uses the independent
finite-compliance energy derivative to verify the reversible stress−pI in a
uniform fully damaged tensile patch for physical and zero compliance. With
finite solid fraction, zero drag/inertia/body force and no skeleton reaction,
subtracting single-water momentum from aggregate momentum gives
−phi_s grad(p)=0. This analytical restriction is not a compiled coupled gate or
a diagnosis of an observed solver failure. The production kernels remain
unchanged. See `agent_workflows/full-damage-momentum-limit.md`.

### Current-opening mesh and section infrastructure

GOAL item9 and `OPENING_RESOLUTION.md` control
`plan_loaded_opening_mesh_r2.py`. It restricts actual current Q2 maps and
checks full normal chords before writing nested reference subdivisions.
`conditioned_opening_geometry.py` changes only the inverse-coordinate frame;
legacy edge/chord bytecode is reused in private contexts. Independent
70-digit inverse and affine/quadratic chord controls qualify the geometry
path. `physical-water-loaded-normal8-16-import-r1` verifies MOOSE topology and
boundary tags on both generated grids. No production residual or constitutive
law changes, and no coupled opening-resolution acceptance follows.
`measure_conditioned_compliant_sections.py` retains the opening fits and the
phase profiles traced to `eq:ct-flow-relative-gradient` and
`eq:ct-flow-viscous-dissipation`; its saved-field replay is a separate gate.

### Current one-solid Figure2/3 strip flow

`fixed_strip_explicit_grain.py` uses `ADReferenceDamageEnergy` with one solid,
three intrinsic reference densities and explicit beta_s=0. The preserved
generator is a template only; its two-slot material inputs are transformed and
checked before the current app executes. `ADFractureFluidBalance` and
`ADFractureWeakBalance` solve the named legacy relative-flux weak equation
`eq:legacy-eg-flux-rate` on prescribed displacement/damage/pressure-gradient
fields. The independent reference is `eq:wl-fixed-strip-weak`, with coefficients
in `eq:wl-fixed-strip-coefficients`. All82 checked flow cases pass independent
flux/profile gates; fresh source-curve discrepancies remain separate. There is
no pressure or saturation evolution in this prescribed-gradient reduction and
no change to production centered EG/EV. The figures do not verify mechanics or
propagation. See `agent_workflows/wilson-landis-fixed-strip.md`.


### Fixed-absent gas reduction domain

`prepared_single_water_reduction.py` specializes `eq:ct-constituent-energy`
to S_g=0 with zero capillary energy. The gas mass and restricted gas energy
then vanish. `ADReferenceDamageEnergy` still evaluates both intrinsic density
laws; a physical unused gas law imposes an additional suction bound.
Matching its unused bulk to water makes that density bound coincide with
water's without changing the restricted active energy. Twelve compiled
cases in `fixed-absent-gas-matched-water-EOS-r1` verify material properties
against an independent reduced-water reference and retain the two expected
unused-gas rejections. The adapter rejects present gas and checks its
qualification and fixed-state inputs. Production material and residual
sources remain unchanged; evolving or positive gas retains its physical EOS.


### Current one-solid explicit-surface consolidation

The `wilson_landis/consolidation_explicit_grain.py` test adapter uses
`eq:ct-constituent-energy` at damage0 and explicit beta_s=0. Existing AD
mixture momentum, solid kinematics, fluid momentum and separate water mass
objects consume the current reference stresses/masses. Quadratic displacement,
solid velocity and relative water flux couple to continuous-linear plus cell-
constant EG pressure. The shared centered facet mass flux and reservoir pressure
penalty specialize `eq:active-eg-phase-flux` and
`eq:active-eg-reservoir-flux`. Saturation is fixed, gas absent, damage held
intact, and shear degradation is zero. With S_g identically zero, its gradient and jump vanish, so every paired
entropy-diffusion term in `eq:active-eg-entropy-form` is zero. There is no
saturation transport or shock-stabilization test. The independent reference is the Biot/Terzaghi series
in the preserved `consolidation.py`. Only the one-solid input interface and
explicit compliance change from that generator; no new residual object or
alternative solid model is introduced. Compare fresh execution and global
water inventory before attributing source-figure agreement.

Its independent `verify_explicit_consolidation_fields.py` reader solves the
intact mineral root and reconstructs reference inventory, continuous pressure
mass rows and cell-indicator rows. The shared facet and reservoir penalties
are included. The fresh40/12 smoke field gate passes;100/40,200/80,400/160
joint refinements retain distinct passing execution and independent field gates.

The consolidation series now appears in
`eq:wl-consolidation-storage` through
`eq:wl-consolidation-settlement-series`. It is a linearized comparison
reference for the finite-material execution, not an implementation material.
The manuscript records completed100/40,200/80,400/160 results, their joint
space/time scope and a labeled source-curve comparison. The diffuse surface
and fracture propagation remain separate conditions.


### Thin-cell rigid-translation diagnostic

`verify_thin_cell_translation.py` uses the current compiled
`ADReferenceDamageEnergy` in solve-free affine QUAD9 patches. It traces
`eq:ct-constituent-energy` and the finite deformation gradient in reference
coordinates. Displacement remains Q2, with fixed damage and absent gas.
The same affine gradient is sampled with different aspect ratios, reference
coordinate offsets and constant displacement translations. Material J and
Piola-stress extrema use the existing AD material postprocessors. Exact
translation invariance supplies the reference. The test measures numerical
variation only; it changes no residual, constitutive law, tolerance or live
application library and does not establish a coupled solver failure cause.

The60 compiled patches completed with the unchanged application library.
Maximum translation-induced J/stress-extreme variations at aspect1e4 are
2.00e-14/9.60e-14, rising to2.19e-11/8.48e-11 at aspect1e7 in the test
units. This does not establish a coupled residual floor or authorize a
constitutive change. `verify_live_native_initial_fields.py` applies the
existing5e-11 field-transfer gate to a stable double capture of the native
initial slice. It binds that slice to an immutable NPZ, the audited source
and observed live application ranks; it does not bind the growing field
file or verify hidden material history or later balances.


### Current one-solid diffuse-surface consolidation

`wilson_landis/reservoir_explicit_grain.py` uses
`eq:ct-constituent-energy` with explicit beta_s=0, the named legacy rate
`eq:legacy-eg-flux-rate` and the printed bulk correction in
`eq:printed-wl-bulk-rate`. The source template prescribes pressure and full
damage on the negative-X reservoir, with constant extensions of the unknown
interface solid motion enforced by nodal equality penalties. Existing Q2
motion/flux, CG1+P0 pressure and Q1 damage consume AD reference stress, mass
and microforce properties. Saturation is fixed absent gas; artificial gas
saturation diffusion is zero. Reservoir constraints supply mass and damage
reactions; verify unconstrained solid cell ledgers separately. The adapter
changes only the one-solid material interface and explicit compliance. Its
independent current-energy reader must pass before a diffuse-curve comparison.
Source Fig4(a,b) are geometry schematics; both explicit and diffuse result
curves appear in Fig4(c,d).

The80/12 smoke, width20 and penalty10 controls pass current-energy solid-cell
mass, reservoir constraint and sampled-admissibility gates. Their normalized
settlement differences are zero and pressure differences below1.01e-14.
The400/80 refinement also passes;800/160 and1600/320 remain in the run
sequence. `plot_explicit_reservoir.py` reads only passed library-bound cases
and compares the diffuse-surface strokes without fitting. The source's
panel roles are corrected in `figure4-panel-description-correction-r1`;
all explicit-surface numerical comparisons remain identical in the r2 plot.


### Centered reference positions in the opening reader

`measure_qualified_reference_opening.py` checks both current-map and reference-
position qualifications. The copied reader changes only N@X to
X_center+N@(X-X_center). Its displacement, damage and F interpolants replay
bitwise; all scientific and mapping tolerances remain unchanged. The saved
false rejection and70-digit witness are in
`centered-reference-opening-map-controls-r1`. This is a postprocessing
precision correction, not a production residual or constitutive change.
The normal8/16 flow pipeline uses the existing physical-compliance centered
EG/Q2 objects and all current mass/work gates; static opening counts do not
verify its new loaded histories or propagation.
