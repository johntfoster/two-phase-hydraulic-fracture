# Simulated AI scientific review: derivation and correctness

Snapshot: `5d05704d1640dcc874f73d59d3dca040d3d252e8d5792cc5c3ca47955dad542b`.
Scope: the one-solid conservative gas–water specialization specified in
`snapshot/REVIEW_SCOPE.md`. This review does not accept the unfinished
one-solid application interface, complete hydraulic comparisons or GOAL item 9.

The SHA-256 digest of the exact bytes of `manifest.json` equals the declared
snapshot identifier. I rehashed all 117 listed payloads: no missing files and
no mismatches. I also checked all 18 entries of the supplied parent-theory
provenance manifest against the supplied pinned parent source. All match.
The review used immutable snapshot sources, not the moving working manuscript.

## Required changes

None within this scientific scope.

## Derivation findings and checks

D1. **Conservative measures and mineral normalization are consistent.**
`sections/coupled_theory.tex:42`, `:48`, `:56`, `:67`, `:357`, and
`sections/constituent_extension.tex:25` give fixed solid reference mass
`J rho_s = phi_s0 rho_bar_s0`, `J = a bar J` and
`phi_s = phi_s0 bar J/J`. Thus the bulk solid energy is per reference mixture
volume after multiplication by the fixed reference mass, while the fracture
energy remains `J phi_s h_s = phi_s0 bar J h_s`. The volume fraction has not
been discarded with the old second solid. Separate gas and water reference
masses retain their own transport balances.

D2. **The mineral equation and explicit stress/damage derivatives follow from
that energy.** `sections/coupled_theory.tex:339`, `:370`, `:392` and
`sections/constituent_extension.tex:25` are mutually consistent. Writing
`c = (phi_s0-K/K_s)(1-g_m)/K_s` and
`A = (K/K_s)(1-g_m) ln J - phi_s0 ln bar J`, the bulk penalty is
`A^2/(2c)`. Intrinsic equilibrium gives `A = c(p_E+h_s) bar J`.
Its fixed-mineral-volume deformation derivative is the positive logarithmic
stress term in the Piola expression. Its damage derivative is
`(p_E+h_s) bar J A_alpha - (p_E+h_s)^2 bar J^2 c_alpha/2`, with
`A_alpha` here denoting only the explicit coefficient derivative at fixed
`bar J`. This reproduces the two pressure-dependent damage terms. The metric
variation of the spatial damage gradient supplies the retained negative
microstress tensor term. The stated branch condition is the positive mineral
residual derivative multiplied by `bar J`.

D3. **Capillary and fraction-gradient powers cancel correctly.**
`sections/coupled_theory.tex:173`, `:198`, `:206`, and
`sections/thermodynamic_details.tex:126`–`:167` retain the moving-domain
capillary traction. Using `p_f = p_E + gamma_f`, the phase fraction-gradient
forces sum to zero. Their power does not: it is
`sum_f p_f (v_f-v_s) dot grad phi_f`. The free-energy identity contains its
negative and the kinetic identity its positive. Starting independently from
`D_xi log rho_bar_xi = -div v_xi - D_xi phi_xi/phi_xi`, substituting phase
conservation and `D_s phi_s = -sum_f D_s phi_f` into the raw energy rate gives
precisely the displayed free-energy expression. Dotting the phase momentum
balances with their own velocities gives the displayed kinetic expression.
Their sum, followed by the microforce balance, gives the stored-plus-kinetic
identity and the closed drag-only decay inequality. No chemical source or
transfer-potential term is needed in this conservative specialization.

D4. **Relative-flux viscous tests and heating are correct.**
`sections/crack_flow.tex:141`–`:180` uses
`grad v_f = grad v_s + grad q_f/phi_f - q_f tensor grad phi_f/phi_f^2`.
For fixed state and solid motion, `delta v_f = delta q_f/phi_f`; its gradient
gives both terms of the positive flux residual, including the negative
fraction-gradient term. At fixed relative flux the fluid variation equals
the solid variation, giving the aggregate viscous stress. Evaluating the flux
rows on `q_f` and the aggregate solid row on `v_s` reconstructs
`sum_f sigma_f:grad v_f = 2 sum_f g_S phi_f mu_f |dev sym grad v_f|^2`.
The partial stress and reference pullback have the correct phase-volume and
Jacobian weights. The slit solution at `sections/crack_flow.tex:223`–`:239`
has conductance proportional to `phi_f` under the stated uniform-fraction,
stationary, fully developed assumptions.

D5. **The constitutive reference and asymptotic claim remain intact.**
I compared twelve normalized equation displays against the accepted finite
source supplied under
`reviews/reference-model-reduction-20261203-final-r2/snapshot/`.
The intact finite energy, mineral law, pressure transform, Biot coefficient,
damaged finite energy/equilibrium, relaxed energy, damaged tangents,
small-opening scaling, mineral linearization, limit energy and parameter map
are unchanged. `sections/coupled_theory.tex:674`–`:686` correctly distinguishes
this constitutive limit from the extra dissipative specialization needed for a
complete Wilson–Landis comparison. A finite fracture-energy calculation is
not asserted to equal the source theory exactly.

D6. **Conservative weak forms and the EG source specialization agree with the
balances.** `sections/reference_equations.tex:66`–`:109` retain the phase
pressure fraction-gradient terms and phase boundary work. The reference mass
flux is pulled back once. `sections/eg_discretization.tex:29`–`:39` places the
same entropy-diffusion contribution in both rows, leaving the water row as
their exact difference. The detector at `:71` retains prescribed reference
injection while removing chemical production. Same-state normalization and
accepted-state frozen viscosity remain explicitly stated at `:104`–`:111`.
These source-level statements do not by themselves verify the future coupled
one-solid application.

## Independent command replay

The checks ran in the writable private copy
`.agent-runtime/one-solid-r1-derivation-replay`, with their sources copied from
the immutable snapshot. The copied power output was removed before executing
its deliberate no-overwrite script. All three commands exited zero:

- `python3 validation/reference_model/reduction/proof.py`: all ten exact
  identities reduce to zero.
- `python3 validation/reference_model/reduction/check.py`: finite intact
  energy, compression split, mineral stationarity, objectivity, scalar
  compatibility and all five limiting derivatives pass. For scales
  `1e-2, 1e-3, 1e-4`, the maximum energy errors are approximately
  `0.0516494, 0.00519316, 0.000519600`; stress errors are
  `0.146480, 0.0145230, 0.00145059`. Fluid content, damage force and
  microstress also decrease at the stated first-order asymptotic rate.
- `python3 validation/reference_model/reduction/verify_two_fluid_power.py`:
  exact gradient, separate flux/solid variations, aggregate heating and
  conservative capillary power pass. Moving- and stationary-solid omission
  controls detect the missing fraction-gradient term. Quadrature checks at
  8, 16 and 32 points pass the existing script thresholds.

The derivation-surface scanner was also run against the frozen source; its
output was used as an index, not treated as mathematical verification.

One initial symbolic-proof invocation ran from the repository root before the
private replay working directory was applied. It regenerated only
`build/reference-model/reduction/symbolic.json`. I verified those bytes are
identical to the frozen output (SHA-256
`bda21a24072ff6b992987b9824590f20bbf4a513c3c4a8218bc1ad5c5ad7904a`).
The three reported replays subsequently ran in the private copy. No manuscript,
implementation source, immutable review payload, live input or mapped library
was changed.

## Optional notes

D7. `sections/coupled_theory.tex:444`: change “The mineral root ... supply” to
“The mineral root ... supplies” in an editorial cycle.

D8. `sections/thermodynamic_details.tex:65` uses `q_xi` for phase heat flux,
whereas `sections/crack_flow.tex:141` uses `q_f` for relative phase volume flux.
The local heat-flux definition makes the equations interpretable, but a distinct
heat-flux symbol would improve clarity when readers compare the appendices
with the fluid equations. This does not change the derived identities.

ACCEPT
