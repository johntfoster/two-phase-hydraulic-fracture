# Current constituent-only specialization contract

## Matched logarithmic pressure coupling

The current manuscript uses the matched logarithmic elastic construction
in Foster's *Pressure coupling and the Biot coefficient in finite-strain
poroelasticity and poroplasticity*, revision
9e469c871ccf833287771e447b90761cc5c5ab03. The source equation labels are
distention-mineral-volumetric-energy, verification-mineral-factors, and
poroplastic-biot-correction. The multicomponent parent continues to control
the phase measures, pressure equilibrium, and transfer work.

The current energy and stress equations are ct-constituent-energy and
ct-compatible-family. Each solid has its own mineral pressure equation
ct-mineral-pressure-residual. The fixed-pressure correction
ct-tensor-pressure-path includes the spherical elastic response and the
phase-field gradient metric. Equations ct-biot-pressure-tangent and
ct-biot-source-limit give the Legendre tangent and intact solid–water
reduction, with the modulus conversion in ct-matched-drained-modulus.

The matched Biot checker in the validation directory verifies the local
constitutive derivatives and intact source limit. The Model I implementation
and numerical results described below use the earlier separable energy.

## October 2026 constituent scope

John's 26 October 2026 request (Telegram 7685) narrows the manuscript to separate
solid A/B fracture energies, with G_cA and G_cB. The prior parent-notation
constraint remains in force. One shared motion and one shared damage field are
retained; two independent crack fields are not introduced. Gas and water remain
separate compressible mobile phases. This note supersedes the common-solid
branch and obsolete notation in historical derivation notes; those bytes remain
preserved because recorded evidence binds them.

The exact controlling parent remains revision
b0610a4f520de54bd164d345e6654a8b206ba376, with its 18-file closure under
references/parent-theory and hashes in provenance/parent-theory.json.

## Equation-level relationship

The candidate labels refer to the manuscript rooted at `main.tex`. The main
balances appear in `sections/coupled_theory.tex`, with the action, power
collection, and reference equations in the appendices. Parent paths are
relative to `references/parent-theory/sections`. The table classifies the
equations for review.

| Candidate block | Parent source/context | Relationship |
|---|---|---|
| ct-measures, current-mass, reference-mass, distension | material_mass: material_mass_2, current_conversion_rate_definition, component_spatial_mass, unified_stoich_current; multicomponent_solids: common_solid_skeleton_motion, MC_solid_distension_decomposition, MC_solid_true_mass_conservation; pulled_back_solid_skeleton: reference_relative_mass_flux | Inherited measures and single-component specialization; separate solid masses, shared motion, finite intrinsic compressibility. |
| ct-state, gradient-rate | Common solid motion and spatial-gradient transport | Damage extension; reference gradient transformed by F inverse transpose. |
| ct-energy-partition, constituent-energy, two-fracture-terms, damage-force | virtual_power_derivation: U_def; parent phase-specific psi | Constitutive extension: sum rho_s psi_s^d + phi_s h_s, with separate constant G_cs and ell_s. The shared microforce is the derivative of the sum. |
| ct-capillary-chain | virtual_power_derivation: primitive_gamma_derivatives | Inherited degree-one capillary storage, phi gamma. |
| ct-action, constraints, source-work | virtual_power_derivation: vp_principle, W_def, C1_def–C4_def | Single-component restriction of parent action, retaining transported weights and positive recipient insertion energy; add signed damage work. |
| ct-primitive-variation, pressures-potentials, fraction-equilibrium | multicomponent_solids: MC_phase_pressure_definitions, MC_volume_fraction_restrictions; equivalent_pore_pressure_capillary_relation | Derived phase-local specialization. pi_s=phi_s bar p_s. The explicit h_s/rho cancellation in mass potential does not remove its pressure/equilibration effect. |
| ct-insertion, tau | MC_transfer_work_full_recovery, MC_transfer_work_reference_normalization | Retained parent insertion normalization; phase-following offsets remain for fluids. |
| ct-stress-microstress, scalar-compatibility | MC_distension_force_definition and scalar-distension subsection | Damage-gradient metric extension and scalar-distension compatibility. |
| ct-domain-variation, tractions | Moving-domain variation of U_def | Explicit capillary shape/traction correction, restricted to declared closed material boundary. |
| ct-momentum, total-momentum | Parent coordinate variation and phase mass balance | Damage-dependent stress; retained source momentum; conservative sum. |
| ct-damage, damage-weak | Signed damage virtual work | One aggregate microforce balance and natural microtraction. |
| ct-conservative-rate, raw-rate, entropy, thermal-first-law, coleman-noll, free-rate, kinetic-rate, total-energy | MC_interaction_energy_conservation, MC_reaction_power_local_thermal_equilibrium and parent first-law/entropy collection | Specialization plus explicit conservative capillary storage/power and fluid-following density-work corrections; no cross-phase material-parameter derivatives. |
| ct-drag, reaction, damage-law, dissipation | MC_mechanical_interaction_admissibility, MC_admissible_conversion_component | Sufficient dissipative closures, with positive phase domain and bounded irreversible damage. |
| ct-compatible-family, fluid-eos, relative-flow | Parent intrinsic pressure derivatives and relative_flux_linear_system | Illustrative energy/EOS; parent modulus normalizations preserved through reference energy derivatives; no calibrated material claim. |
| ct-reduced-energy, reduced-scalar-derivatives, reduced-derivatives, reference-acceleration and weak blocks | pulled_back_solid_skeleton and constrained energy chain rule | Reference specialization and weak forms; transported mass held correctly; metric and phase-volume derivatives retained. |
| ct-closed-energy, tensor-pressure-path | Combined kinetic/free-energy power and fixed-pressure derivative | Derived closed-boundary energy identity and finite-deformation gradient correction. |

Candidate labels use the prefix eq:. Numerical verification labels in
sections/verification.tex specify the existing homogeneous reduction rather than
additional governing theory. The present constitutive choice is exactly the
unchanged numerical Model I / model=1 branch. Model II records remain historical.
The applicable checks and retained raw outputs are bound by
validation/evidence/constituent-scope.json, regenerated by
validation/summarize_constituent.py. No material operator or trajectory was changed.
