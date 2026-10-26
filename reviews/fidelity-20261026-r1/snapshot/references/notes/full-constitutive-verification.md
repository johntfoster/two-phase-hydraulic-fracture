# Full-energy constitutive verification

Date: 2026-10-26. This report verifies an actual constitutive example of both
four-phase fracture models. It covers independent energy differentiation and
local power accounting. It does not verify a coupled PDE solution, convergence,
material calibration, phase disappearance, or scientific acceptance.

## Energy and held-fixed variables

`validation/fracture_constitutive.py` defines the authoritative numerical
parameters, all nondimensional, and the callable `State(F,m,phi,d,q)`,
`energy(state, model)`, and `derivatives(state, model)` interfaces. The model
argument is `I` or `II`. Phase order is A, B, g, w. The independent derivative
coordinates are the nine entries of F, four current masses per reference
mixture volume m, four independent current volume fractions phi, damage d, and
three entries of the reference crack gradient q. Fraction closure is enforced
by the mixture equations rather than the extended derivative chart.

The energy is

\[
 E_0=\sum_i m_i\psi_i+Jq_{\rm cap},\qquad
 r_i=m_i/(J\phi_i),\quad x_i=r_i/r_{i0},\quad
 z=F^{-T}q,\quad\zeta=m_B/(m_A+m_B).
\]

For each solid,

\[
 \psi_s=w_s+h_s/r_s,\qquad
 w_s=\frac{g_sW_s+K_{gs}(\log x_s+x_s^{-1}-1)}{r_{s0}},
 \quad W_s=\frac{\mu_s}{2}(J^{-2/3}F:F-3)
                 +\frac{K_s}{2}(\log J)^2,
\]

\[
 h_s=G_{cs}\left(\frac{d^2}{2\ell_s}+\frac{\ell_s}{2}|z|^2\right).
\]

Fluids retain only their own compressible density energy; they have no brittle
fracture contribution. These are the C=0 choices in the compatibility audit,
not a polynomial surrogate. Model I uses separate degradation, toughness and
length functions with one physical damage field. Model II uses common smooth
composition-dependent functions, partitioning the fracture energy as
\((\phi_A+\phi_B)h\), not twice that quantity. The capillary example is
\(q_{\rm cap}=0.3(\phi_g+\phi_w)+0.8\phi_g\phi_w/(\phi_g+\phi_w)\).
All functions are illustrative constitutive choices, not fitted material data.

The derivative function returns `F` (P), `m` (mass potentials), `phi`
(fraction derivatives), `d` (local damage derivative), and `q` (reference
microstress). These are derivatives of the reduced common-reference energy;
the constrained mechanical traction requires the pressure/fraction restrictions
and the phase momentum decomposition. The program does not identify an
unconstrained energy derivative with a phase stress without that conversion.

`action_energy(F,m,r,phi,d,q,model)` keeps transported mass weights independent
of intrinsic densities and fractions. Its composition variable is the primitive
ratio \(\phi_Br_B/(\phi_Ar_A+\phi_Br_B)\). `primitive_derivatives` evaluates its
partials on the physical state, then compares them to reduced-coordinate
partials through the full chain rule. This explicitly distinguishes the action
and common-reference derivative conventions.

## Independent checks and results

The reproducible command, from the repository root, is:

```bash
python3 validation/check_full_constitutive.py > /tmp/full-constitutive-new.json
```

Install the pinned dependencies in `validation/requirements-local-checks.txt`
if needed. The actual execution recorded here used Python and NumPy versions
reported in the JSON. No SymPy or automatic differentiation is used in this
suite. Each first derivative is a hand-derived analytic expression compared
with centered finite differences of the complete scalar energy.

The canonical current evidence is
`validation/evidence/full-constitutive-extended-2026-10-26.json`:
**204 of 204 checks passed**. The largest scaled error was
**5.566405739121372e-10**; the finite-difference tolerance was **3e-7** and the
relative perturbation **2e-6**. Exact analytic identities used **1e-12**, and
Boolean/domain tests used zero tolerance. Every named check has its observed
error and tolerance in the JSON; the three full state vectors, parameter
source hashes, source revision, runtime versions and command are included.

The evidence covers:

- Complete stress, all mass and fraction derivatives, damage force and
  microstress at three nonunit-J, nondiagonal deformations for each model;
  compositions are 0.12, 0.43 and 0.81, with nonzero current crack gradients.
- Fixed-transported-weight action density and fraction derivatives, their
  chain-rule relation to reduced derivatives, the insertion Euler identity,
  and cancellation of cross-phase composition terms from fraction restrictions.
- Full energy-rate differentiation with nonzero mass-conserving conversion,
  deformation, fraction, damage and crack-gradient rates. A separately
  assembled phase-specific energy rate agrees with the reduced gradient rate.
- Actual fraction-equilibrated EOS states, nonuniform fraction gradients,
  distinct fluid velocities and velocity gradients, nonzero reaction and damage
  rates, and the local free-energy ledger including reversible phase-fraction
  power, chemical conversion, microforce and gradient power. The illustrative
  reaction rate uses a positive Onsager coefficient and retains the parent
  kinetic transfer offsets; its dissipation is checked independently.
- Frame indifference, the scalar-distension restriction, and the full
  fixed-reference-gradient tensor Legendre correction at nondiagonal F.
- Direct phase-volume fracture pressure and its cancelling fixed-composition
  insertion potential; nonzero metric and composition chains demonstrate that
  dropping those terms is detectable by the selected states.
- Positive active densities and EOS tangents, intact and residual degradation,
  pure-composition extensions of the chosen interpolation, zero-gradient
  microstress, and rejection of negative J, absent active phases and out-of-range
  damage. Pure-composition interpolation checks are not phase-appearance tests.
- Local projected viscous damage updates preserve no healing and the upper
  bound and have nonnegative viscous power. They are checks of a local bound
  update, not a solution of the spatial damage balance.

## Equation and source map

The constitutive witness follows the compatibility audit C5 and C10--C16.
The off-constraint derivative checks implement sections 3 and 3.1 of the
integrated source-specialization contract. The local moving-domain capillary
accounting follows C17--C20 of `capillary-moving-domain-correction.md`, extended
here by the actual common-composition and damage storage.

The companion manuscript equations are `eq:ct-energy-partition`,
`eq:ct-model-I`, `eq:ct-model-II`, `eq:ct-compatible-family`,
`eq:ct-composition-force`, `eq:ct-pressures-potentials`,
`eq:ct-stress-microstress`, `eq:ct-reduced-derivatives`, and
`eq:ct-free-rate`. This report does not certify the manuscript's full dynamic
boundary-value problem or its independent source-fidelity gate.

## Preserved earlier evidence and remaining gates

The first execution passed 177 checks before adding the direct fracture,
limiting-law and rejected-state checks. Its result is preserved at
`validation/evidence/full-constitutive-2026-10-26.json`; the exact earlier
checker bytes are archived as
`validation/evidence/full-constitutive-initial-check-script.py`. That archived
file matches the original `validation/check_full_constitutive.py` SHA-256 in
the initial JSON. It is historical source evidence, not the current reproduction
entry point. The material implementation is unchanged between these two runs.

A compiled implementation must be compared independently against the same
energy and derivative values. Coupled reaction/transport/fracture simulations,
mesh and time convergence, physically calibrated parameters, independent
source-fidelity review and manuscript acceptance remain separate gates.
