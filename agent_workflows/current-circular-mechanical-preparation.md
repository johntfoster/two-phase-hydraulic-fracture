# Current-material circular crack preparation

`prepare_explicit_circular_mechanics.py` prepares the single-solid finite
material with explicit zero damaged-grain compliance and the circular modal
elastic exterior. Its energy, stress and damage equations are
`eq:ct-damaged-grain-compliance`, `eq:ct-constituent-energy`,
`eq:active-constituent-piola` and `eq:active-constituent-damage-force`.
The exterior traces `eq:active-exterior-loaded-functional`.

The historical mesh and preparation formatters supply geometry and boundary
operators. Their source remains unchanged. The generated material block
contains one solid datum per property and solid/gas/water reference densities.
The app is the frozen finite-compliance executable. Pressure is zero during
preparation; this mechanical problem solves no fluid mass or velocity.

The initial exponential damage is a solver guess. Preparation uses constant
zero/one bounds, with the seed fixed at one, so this stage finds the unloaded
equilibrium before irreversible loading begins. Displacement is quadratic;
damage is linear. The variable declaration order is `d ux uy amplitudes`,
with the scalar modes last. Keep this order in any native continuation.

The generator records the material data, quadrature and residual row scales.
It writes a separate checkpoint manifest after successful execution, binding
the closed execution receipt, input and every native checkpoint file. Source
and checkpoint bindings must pass before pressure loading.

`current-circular-mechanical-preparation-a5-h0p5-R30-r1` completes on 768
elements with scale 0.01, half-length 5, spacing 0.5, radius 30 and four exterior
modes. The independent preparation audit passes displacement, modal and
damage equilibrium and stored energy at the existing gates. The largest
normalized displacement residual is 1.91e-14; the relative energy difference
is 1.59e-14. All saved volume, face and corner samples pass pore admissibility,
with minimum pore fraction 0.0009999998720051143.

The mechanical domain wrapper derives the two zero fluid moduli from the
captured material input because this preparation has no transport metadata.
It requires the one-solid explicit-zero choice and the observed current
executable, then runs the existing preparation sampler unchanged. Its output
binds both reader sources and the actual input.

Continue from the native endpoint at time 1. Require exact initial transfer of
motion, damage and modal amplitudes. Replace the lower damage bound with the
previous accepted state. Apply uniform pressure through the existing auxiliary
field and the exterior's remote-pressure function, preserving its total-stress
and Biot conventions. Verify initial and loaded weak work and equilibria,
including modal residuals, before accepting a pressure history. The pressure
path still requires spatial, modal, domain and load-step convergence and
comparison with the published critical-pressure data. This preparation alone
does not recover Figure 5 or establish hydraulic propagation or item 9.
