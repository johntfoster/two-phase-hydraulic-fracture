# Independent source-fidelity assessment — full coupled theory

Date: 2026-10-26.

Snapshot: `reviews/fidelity-20261026-r1/snapshot`.

Declared and independently verified SHA-256 of `MANIFEST.json`:
`dac6ddc9ef340ca641ed6701d97d2eb9c8a61712d4695b7b7bc1a1320c08a34c`.

## Scope, isolation, and integrity

This is the bounded source-fidelity gate for the full four-compressible-phase
Model I/II theory, not a scientific acceptance vote, a PDE verification review,
or clearance of arbitrary open-reservoir boundary conditions. The authorized
concrete elastic family has identity plastic/stress-free maps and the C=0
specialization. The assessment does not require a more general constitutive
family or the separately pending compiled implementation.

All project scientific reads were confined to the frozen snapshot. I did not
read another reviewer's report, enumerate neighboring review directories, or
read the project's live working tree. General workspace identity/task routing
and the source-specialization review skill were read outside the project; they
were not used as scientific evidence. No frozen files were edited. The only
project output is this report. No child reviewer was spawned.

Independent integrity results:

- Manifest-listed files: **48**; missing: **0**; hash mismatches: **0**.
- Present-but-unlisted files: only the expected `MANIFEST.json` and
  `SNAPSHOT_ID` self-exclusions.
- `SNAPSHOT_ID` agrees with the manifest digest.
- All **18** parent files also match their separate hashes in
  `provenance/parent-theory.json`, which identifies revision
  `b0610a4f520de54bd164d345e6654a8b206ba376`.
- The manifest digest was rechecked after the assessment.

The actual frozen parent `main.tex`, `defs.tex`, and governing section contexts
were inspected, including the mass measures, Hamilton coefficient collection,
solid scalar-distension restrictions, component-potential appendix, energy and
entropy equations, interaction heating, and skeleton-reference transport.
The full new `sections/coupled_theory.tex` and specialization contract were
read. Technical derivation notes were treated as source material, not votes or
proof of their own correctness.

Below, `CT` means `sections/coupled_theory.tex`; parent paths are relative to
`references/parent-theory/sections`. Line references identify the frozen bytes.

## Block-by-block findings

### SF-01 — Phase measures and compressible kinematics: faithful

CT lines 19–70, `eq:ct-measures` through `eq:ct-gradient-rate`, preserve the
distinction between intrinsic density, current partial density, phase-attached
inserted mass, and mass pulled back to the skeleton. Parent anchors are
`material_mass.tex:127,164,176,254` (`material_mass_2`,
`current_conversion_rate_definition`, `component_spatial_mass`, and
`unified_stoich_current`), and
`multicomponent_solids.tex:35,131,244,365,376`.

The fluid reference mass is correctly not a material invariant of the
skeleton. The A/B common motion removes relative solid transport but does not
merge their mass balances. From the parent identities I recover
`a_s = J r_s/r_s0` and `a_s phi_s r_s0 = m_s`; no incompressible identity
`a_s=J` is imposed at finite grain modulus. The composition-rate identity
follows from the two solid mass balances and `sum_s rho_s Z_s=0`.

### SF-02 — Two fracture constructions and normalization: faithful extension

CT lines 75–158, especially `eq:ct-energy-partition`, `eq:ct-model-I`,
`eq:ct-model-II`, and `eq:ct-composition-chain`, state new constitutive
choices rather than claiming the parent's additive component law dictates a
toughness interpolation. The stored fracture energy is per current solid
phase volume: `sum_s phi_s h_s`. Its mass-specific representation is
`h_s/r_s`, not an initial-partial-density normalization.

Model I sums constituent contributions to one damage field; it does not
erroneously impose two separate damage balances on that one field. Model II
has one common `h` weighted once by `Phi`, and retains derivatives of
degradation, toughness, and length. The cross-phase mass ratio is explicitly
distinguished from the parent's within-phase component fractions. Identity
stress-free/plastic maps remove those additional map derivatives by an explicit
closure, not by silently freezing evolving maps.

### SF-03 — Hamilton storage, insertion signs, and tau: faithful

CT lines 163–248 (`eq:ct-action`, `eq:ct-constraints`,
`eq:ct-source-work`, `eq:ct-insertion`, and `eq:ct-tau`) retain the selected
parent's actual functional and sign convention. Compare
`virtual_power_derivation.tex:45,67–100,237,273,790,863,1173` and
`multicomponent_solids.tex:2863,2880,2906`.

At fixed transported mass, intrinsic-density variation differentiates the
specific energies only. Insertion variation instead varies the mass weight:
the `-psi_i delta C_i` from stored energy cancels the positive recipient
storage part of `(psi_i+L_i) delta C_i`. The remaining coefficient is
`|v_i|^2/2 + L_i - D_i tau - pi_i/rho_i`. The reference-solid normalization
therefore gives `D_S tau=|v_S|^2/2`, with both solid offsets zero. No legacy
free-energy term has been imported into that law. Fluid offsets retain both
relative-gradient and relative-kinetic terms.

### SF-04 — Primitive versus reduced derivatives: faithful and consistent

CT lines 190–230 and 568–598 distinguish the off-constraint primitive chart
from the mass-constrained reference energy. Parent anchors are
`virtual_power_derivation.tex:668–727` and the
`appendix_component_potential_derivation.tex` density/Euler-identity chain.

Independent differentiation gives
`H_ri = phi_i(p_i*/r_i + K_zeta Z_i)` for a solid and
`H_phii = r_i K_zeta Z_i`. Thus
`pi_s=phi_s p_s*+rho_s K_zeta Z_s`, but fraction stationarity reduces to
`lambda=-p_s*`. The composition terms cancel from this fraction condition,
not from `mu_s=psi_s+pi_s/rho_s` or reaction power. This is the crucial
cross-phase extension of the parent, and the manuscript handles it correctly.

The reduced derivatives correctly have `E0,phi_s=-J p_s*`,
`E0,m_i=mu_i`, and a stress derivative with the unequilibrated weighted
pressure sum. Only after fraction equilibrium does that derivative become
`J T F^-T`. The phase-volume crack term gives pressure `-h_s`, whereas its
direct fixed-composition mass insertion cancels; the composition contribution
does not cancel. There is no double differentiation of the mass weight.

### SF-05 — Scalar distension and current-gradient stress: faithful

CT lines 250–269 and 504–526 compare correctly with
`multicomponent_solids.tex:2351–2400,5891–5925` and, specifically,
`MC_scalar_distension_stress_restriction`.

For `F=a_s^(1/3) Fbar_s`, with the constitutive dependence through this
product, the chain rule gives
`psi_,Fbar:Fbar/3 = a_s psi_,a`. At fixed reference crack gradient,
`delta z=-F^-T delta F^T z`, so the mechanical coefficient is
`-z tensor xi`. Transporting that same argument in both distension partials
retains the scalar trace identity. The manuscript does not claim the stronger
arbitrary-tensor distension restriction.

The stated compressible energy has positive grain moduli and retains a finite
intrinsic-density response. Its scalar compatibility is an identity, not a
result inferred from a J=1 state. CT lines 691–704 correctly retain the
tensor pressure-path correction when the spatial crack gradient is nonzero;
a scalar Biot coefficient is not substituted for it.

### SF-06 — Capillary moving-domain correction: justified, explicitly not inherited

CT lines 273–300 (`eq:ct-domain-variation`, `eq:ct-tractions`) correct the
parent `virtual_power_derivation.tex:437–449` and the printed traction in
`multicomponent_solids.tex:5240–5280`.

For the stated skeleton-carried domain, Reynolds/shape differentiation gives
the additional boundary term `integral_boundary Q w_S.n`. Because stored
energy enters the action with a minus sign, external natural traction acquires
`+Q n`. With fraction equilibrium and Euler homogeneity
`sum_f phi_f gamma_f=Q`, the resulting aggregate tensor is
`T=sigma'-p_E I`, exactly the tensor appearing in total bulk momentum.

The phase split is also consistent: `r_S=p_E grad Phi-grad Q`,
`r_f=p_f grad phi_f` has zero resultant but generally nonzero power. I
independently obtained `sum_i r_i.v_i=sum_f p_f u_f.grad phi_f`. A zero
force resultant is not being used to discard this power. No change of stored
energy and no unspecified empirical force is needed for this correction.

### SF-07 — First-law/entropy correction and Coleman–Noll chain: consistent

CT lines 338–430 (`eq:ct-conservative-rate` through
`eq:ct-coleman-noll`) give the complete local rate collection for this branch.
The parent comparisons are `multicomponent_solids.tex:138–184,1071,1446,1625`
and `MC_phase_rate_free_energy_transport_identity`.

I independently expanded the specific-energy rate using
`D_S z=grad dot(d)-L_S^T z` and the primitive composition chain. It produces
the displayed raw rate, including `K_zeta D_S zeta`, source-carried `psi_i c_i`,
and `Q div v_S`. Subtracting it from the stated extensive first law gives
the displayed stress, density, fraction, microstress, damage, insertion, and
interaction coefficients without extra residual terms.

For a fluid, converting `D_f r_f` to `D_S r_f` would leave precisely
`phi_f p_f u_f.grad(log r_f)`. The manuscript labels restoring this power as
a correction to the parent rather than pretending that an observer-change
identity makes it vanish. Conservative interfacial internal-energy and
entropy rates are paired with the same reversible compression power. The
caloric completion distinguishes internal energy from Helmholtz energy, and
the bath qualification avoids interpreting isothermal as insulated.

### SF-08 — Momentum, kinetic source offsets, and total energy: consistent

CT lines 302–330 and 432–478 (`eq:ct-momentum`,
`eq:ct-total-momentum`, `eq:ct-free-rate`, `eq:ct-kinetic-rate`,
`eq:ct-total-energy`) retain the parent insertion momentum from
`virtual_power_derivation.tex:273,790,1206,1325`. The reaction offset and
interaction-energy anchors are `multicomponent_solids.tex:3190,3998`.

Multiplication of the nonconservative momentum equation by phase velocity,
followed by conservative mass transport, gives the source coefficient
`c_i(v_i.grad tau-|v_i|^2/2)`, not either a full kinetic-energy subtraction or
zero. Since `sum_i c_i=0`, its sum is `sum_i c_i Delta_i`. Adding the free
rate cancels stress and reversible interaction powers and gives precisely
`D=-sum_i b_i.v_i-sum_i c_i(mu_i+Delta_i)+R dot(d)`.

I separately checked the total momentum conversion: the nonconservative
source `-sum_i c_i v_i` cancels only upon conversion to conservative momentum.
The manuscript does not discard it prematurely. Adding the thermal first
law instead of the Helmholtz rate cancels reaction and interaction supplies,
leaving total internal-plus-kinetic energy with heat transport and no spurious
internal energy source.

### SF-09 — Sufficient constitutive laws and limitations: appropriately bounded

CT lines 483–563 give sufficient drag, reaction, and irreversible damage laws,
not a purported derivation of material parameters. Reaction affinities retain
`Delta_i`. The normal cones do zero work along admissible absolutely
continuous damage trajectories almost everywhere; the remaining power is
`eta_d dot(d)^2`. Positivity is restricted to the active-phase domain.

The fluid resistance shift follows directly from the parent
`pulled_back_solid_skeleton.tex:92,144`: positive drag alone does not ensure
invertibility after conversion. The explicit acceleration qualification
prevents treating the dynamic expression as an algebraic Darcy closure.
The limitations regarding tensile-only degradation, phase disappearance,
global ellipticity, calibration, and selective quasistatic truncation are
appropriate. I did not infer simulation validation from these constitutive
identities.

### SF-10 — Closed-boundary weak form: consistent within its declared ensemble

CT lines 13–17 and 600–680, particularly `eq:ct-mass-weak`,
`eq:ct-fraction-weak`, `eq:ct-momentum-weak`, `eq:ct-damage-weak`, and
`eq:ct-closed-energy`, have the correct Piola transforms, reference weights,
integration-by-parts signs, and source factors J. Compare the parent
`pulled_back_solid_skeleton.tex:300,357,394,423`.

Fluid tests have no relative normal component at the material boundary.
Their tangential relative component has zero pressure-traction power. The
common normal component therefore receives the aggregate traction without
overprescribing independent fluid normal traction and impermeability. The
microtraction sign is consistent with positive external damage power.
Closed relative mass flux eliminates advective energy flux, and the stated
zero external mechanical/microforce work then yields the integrated dynamic
energy identity. The local tau equation correctly has no invented mass-flux
facet term. CT lines 714–722 explicitly withhold open-reservoir variational
clearance.

## Independent reproduction and discriminating algebra

After inspecting both Python sources, I copied the snapshot to
`/tmp/fidelity-r1-38_mn2uy/snapshot` and ran:

```text
python3 validation/check_full_constitutive.py
```

Result: **204/204 passed**, maximum scaled error
`5.566405739121372e-10`. This includes both actual energy models, nonunit-J
finite differences of all reduced gradients, fixed-transported-weight
primitive derivatives, scalar-distension identities, composition and metric
terms, and equilibrated local relative-flow/reaction/damage power checks.
The script's optional Git metadata lookup printed “not a git repository” in
the temporary copy and used its documented unavailable fallback; it did not
affect checks. The copied run output is `/tmp/fidelity-r1-38_mn2uy/check-result.json`.

I additionally performed an independent SymPy 1.14.0 collection, without
importing the constitutive module: arbitrary four-phase source rates, fraction
rates and gradients with their sum constraints, distinct fluid velocity
gradients, and `p_f=p_E+gamma_f`. Substitution of each phase mass balance into
the raw free-energy rate yielded exactly zero for its difference from
`sum T_i:L_i-sum r_i.v_i+sum mu_i c_i+Y dot(d)+xi.grad dot(d)`.
The reversible-force resultant and the kinetic/transfer-offset difference
also simplified exactly to zero. This separately tests the power cancellation
on which the two source corrections rely. These are local identities, not PDE
or material-validation results.

## Optional documentation finding

### SF-11 — Refresh the prospective contract status, without rewriting historical evidence

**Optional; no governing correction required.**
`references/notes/source-specialization-contract.md:254–273` still states
that the full rate collection and derivation remain unwritten and that the
capillary ledger must be extended to damage. The frozen CT now contains that
extension. Preserve the preparatory provenance, but add a dated current
disposition or clear historical-status banner in the next working version so
that this prospective checklist is not mistaken for the current candidate's
completion state. Its historical audit references are not evidence of a pass;
this report's assessment rests on the actual frozen candidate and equations.

## Decision

No required source-fidelity or governing-algebra correction was established
within the authorized closed-material, neutral, isothermal, scalar-distension,
four-positive-phase Model I/II scope. The current-mass functional, insertion
normalization, cross-phase chain rules, gradient metric, corrected capillary
boundary power, corrected fluid density work, and dynamic energy ledger are
mutually consistent and trace to the selected parent with explicitly identified
extensions/corrections. This conclusion does not grant scientific acceptance,
PDE verification, calibration, or open-reservoir clearance.

FIDELITY PASS
