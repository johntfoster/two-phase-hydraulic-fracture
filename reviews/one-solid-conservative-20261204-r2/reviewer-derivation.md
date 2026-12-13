# Independent simulated AI scientific review: derivation and correctness

Snapshot: `b62d74145387e07ceff87b6a03fccf299fad06626a50745c8d93f2c65e4ecc8e`.
Scope: `snapshot/REVIEW_SCOPE.md`. This decision concerns the conservative
one-solid/gas/water formulation and its stated analytical evidence. It does
not accept the unfinished application interface, complete Wilson–Landis
hydraulic comparisons, KGD propagation or GOAL item 9.

I verified the SHA-256 digest of the exact manifest bytes and rehashed all
148 listed files. There are no missing files or mismatches. All 18 entries
of the supplied parent-theory provenance manifest also match their supplied
source bytes. I read only this scientific snapshot, not earlier or other
review reports. I did not edit the manuscript or immutable payloads.

## Required changes

None within this scope.

## Scientific findings

**D1 — Solid mass and reference normalization are consistent.**
`sections/coupled_theory.tex:48`–`:57` fixes
`J rho_s = phi_s0 rho_bar_s0`. The reconstruction at `:355`–`:360` then gives
`phi_s = phi_s0 bar J/J`. Multiplying the specific bulk energy in
`sections/constituent_extension.tex:24`–`:31` by that conserved reference mass
gives the intended reference-mixture energy. The crack contribution retains
`J phi_s h_s = phi_s0 bar J h_s`; the phase-volume weight is preserved.
Gas and water retain independent conservative masses. The intrinsic fracture
parameter and regularization length are now locally defined at `:33`–`:36`,
with energy-per-area units distinguished from the mixture-volume weighting.

**D2 — The mineral equation and explicit stress/damage forces follow from
one finite energy.** `sections/coupled_theory.tex:337`–`:403` is consistent
with the bulk energy and current-solid-volume crack density. With
`c=(phi_s0-K/K_s)(1-g_m)/K_s` and
`A=(K/K_s)(1-g_m) ln J - phi_s0 ln bar J`, the penalty is `A^2/(2c)`.
Intrinsic equilibrium gives `A=c(p_E+h_s)bar J`. At fixed mineral volume,
its deformation derivative gives the positive logarithmic Piola term. Its
explicit damage derivative is
`(p_E+h_s)bar J A_alpha - (p_E+h_s)^2 bar J^2 c_alpha/2`, matching the two
pressure-dependent damage terms. The spatial crack-gradient variation gives
the negative microstress tensor term. The branch restriction is the positive
mineral residual derivative multiplied by positive `bar J`.

**D3 — Capillary and reversible fraction-gradient powers are retained.**
The phase pressures and tractions in `sections/coupled_theory.tex:170`–`:213`
retain the moving-domain capillary traction. Starting with phase mass
conservation gives
`D_xi log rho_bar_xi = -div v_xi - D_xi phi_xi/phi_xi`.
Using `D_s phi_s = -sum_f D_s phi_f` and `p_f=p_E+gamma_f` in the raw
energy rate produces `eq:ct-free-rate`
(`sections/thermodynamic_details.tex:127`–`:138`). Its fraction-gradient power
is the negative of `sum_f p_f(v_f-v_s) dot grad phi_f`. Independently dotting
each phase momentum balance with its own velocity gives its positive in
`eq:ct-kinetic-rate` (`:143`–`:153`). These cancel in the stored-plus-kinetic
identity; the damage balance supplies microtraction power and irreversible
resistance. The thermal balance consistently distinguishes heat from relative
volume flux with the locally defined heat superscript. No conversion source
or transfer-potential work is needed in this conservative specialization.

**D4 — Relative-flux viscous tests and aggregate heating agree.**
`sections/crack_flow.tex:141`–`:180` differentiates
`v_f=v_s+q_f/phi_f` at fixed state. The resulting intrinsic gradient includes
`-q_f tensor grad phi_f/phi_f^2`. The positive flux residual includes the
negative reciprocal-fraction-gradient test term, while a solid-rate variation
at fixed relative flux gives the sum of fluid viscous stresses. Testing the
flux rows on `q_f` and the aggregate row on `v_s` gives exactly
`sum_f sigma_f:grad v_f = 2 sum_f g_S phi_f mu_f |dev sym grad v_f|^2`.
The reference pullback and phase traction have the proper Jacobian and
phase-volume weights. The stationary uniform-fraction slit result at
`:223`–`:239` gives volume flux proportional to phase fraction under its
stated assumptions. No general variable-fraction conductance is inferred.

**D5 — The accepted finite reference law and constitutive limit are preserved.**
I independently compared twelve normalized equation displays with the supplied
accepted reference-model source: intact finite energy, mineral law, pressure
transform, Biot coefficient, damaged finite energy/equilibrium, relaxed energy,
damaged tangents, small-opening scaling, mineral linearization, limiting
energy and parameter map. All twelve are unchanged. The finite intrinsic
mineral variable and the constrained fully damaged limit are retained.
The text distinguishes the constitutive small-opening result from the extra
flow and boundary specializations needed for hydraulic recovery.

**D6 — Conservative weak forms and EG source specialization agree with the
balances.** `sections/reference_equations.tex:65`–`:109` retains independent
fluid mass fluxes and the reversible pressure fraction-gradient terms.
`sections/eg_discretization.tex:29`–`:39` adds the same artificial gas flux to
both rows, so their difference remains the physical water row. Its detector
at `:69`–`:76` retains prescribed injection while removing chemical production.
Same-state entropy normalization and accepted-state coefficient freezing are
explicit. These equations require subsequent implementation and coupled
verification; they do not prove transport convergence by themselves.

## Independent replay and rendered inspection

I copied the snapshot to the fresh writable runtime directory
`.agent-runtime/one-solid-r2-derivation-replay` and removed only the copied
power receipt before its no-overwrite check. All commands ran in that copy
and exited zero:

- `python3 validation/reference_model/reduction/proof.py`: ten exact
  constitutive identities reduce to zero.
- `python3 validation/reference_model/reduction/check.py`: exact intact
  energy, compression split, mineral stationarity, objectivity, scalar
  compatibility and all five limiting derivatives pass. Energy errors at
  scales `1e-2,1e-3,1e-4` are approximately `0.0516494,0.00519316,0.000519600`;
  stress errors are `0.146480,0.0145230,0.00145059`. Fluid-content, damage-force
  and microstress errors also decrease at the stated asymptotic rate.
- `python3 validation/reference_model/reduction/verify_two_fluid_power.py`:
  exact gradient, separate flux/solid variations, aggregate heating and
  conservative capillary-power checks pass. Both moving- and stationary-solid
  omission controls detect the missing fraction-gradient term. Integrated
  checks at 8, 16 and 32 quadrature points pass their existing tolerances.

I inspected the supplied PDF's rendered page 13 in the private replay copy.
The intrinsic-gradient, two flux-test integrals, aggregate stress and heating
displays are legible; their bracketed expressions remain on single rendered
lines. The supplied build log has no undefined-reference, overfull-box or
LaTeX warning matches. No new build or working-tree output was required.

These are analytical and constitutive checks. The supplied verification text
correctly leaves full hydraulic propagation, coupled interface verification
and physical-viscosity opening resolution outstanding. No optional changes
are needed for this scoped scientific decision.

ACCEPT
