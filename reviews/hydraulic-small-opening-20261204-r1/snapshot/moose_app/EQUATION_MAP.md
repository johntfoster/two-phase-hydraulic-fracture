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
