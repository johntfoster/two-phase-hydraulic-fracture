# Sole active theory: constituent reference-model damage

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
| `ADFractureEnrichmentFlux` | `eq:ct-reference-mass` and reference weak rows | CG1 plus elementwise DG0 pressure/saturation | Intermediate baseline only: averaged volume flux with upstream density. Superseded for the core flood by the centered parent EG/entropy-viscosity objects below; remaining intermediate-fixture and matched-flow migration pending | Element phase-mass balance; mesh/time convergence; Buckley–Leverett |

This map records the implementation contract. Object registration and tests
must be checked against the new source before any implementation-complete
claim. Older receipts and registry audits apply to archived sources only.

Material inputs expose `G`, `K`, `K_s`, reference constituent fractions and
intrinsic densities. No independent distension modulus or intact Biot
coefficient is an input. The Biot coefficient follows from the mineral law.
Both solids share one displacement and crack field, but retain their own
material and fracture parameters. Initially, reactions and phase appearance
are disabled. A fixed absent-phase selection is a reduction, not phase appearance.

The new benchmark decks must use the same finite material for finite and
small-opening calculations. Published curves and analytic references are
comparison data; they cannot replace the new constitutive material.

For active intrinsic shear with enriched or reconstructed discontinuous fractions,
use continuous intrinsic fluid velocity and include the pressure-fraction face
operator. Continuous relative flux is used for the matched reference flow,
the zero-shear Darcy core flood, and smooth-fraction constitutive work fixtures.
Do not infer an H1 intrinsic velocity from an H1 flux divided by an EG fraction.


The verified parent EG/entropy-viscosity Darcy core flood uses the following objects.
The gas artificial mass flux is paired on the pressure and gas-saturation
rows; subtracting them preserves the separate water mass row.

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

`ReferenceEGPointMassSource` selects the common reference source element and
function-valued phase rate in `eq:active-eg-point-source`.
`ReferenceEGPointMassInjection` applies its unchanged point evaluation to all
mass rows for that phase. `ReferenceEGEntropyViscosityAux` consumes those same
source objects and subtracts their element-mean rates from the cell detector;
it does not smear the physical source. These are explicit reference point
loads, with no source-state AD derivatives. Check interior/face/vertex source
locations, paired rows, complete inventory and projected detector-source totals.
