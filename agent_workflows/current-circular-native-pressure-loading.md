# Native loading of the current circular mechanical crack

`load_explicit_circular_mechanics.py` continues an audited unloaded
preparation with uniform prescribed pressure. Require the preparation's
equilibrium and sampled-domain receipts and its complete checkpoint manifest.
The loader checks every source binding before restoring the native state.

Preserve the material, nonlinear variable declaration order, modal exterior,
scalar kernels, essential boundaries and convergence tolerances. The loading
changes the remote-pressure function, assigns it to auxiliary water pressure,
and uses the previous accepted damage as the lower bound. It retains the
exterior's Biot coefficient and prescribed total-stress functions. These are
the pressure and boundary terms of `eq:active-exterior-loaded-functional` and
the current finite-material stress and damage equations. This mechanical
problem has no fluid velocity, mass-balance solve or viscosity correction.

The native checkpoint and loading input have separate output prefixes. The
loader checks the original checkpoint files again after execution. Their
contents must remain unchanged. It records the original input, checkpoint
manifest and preparation gates in the loading manifest.

`current-circular-mechanical-pressure-prefix-r1` completes two steps from
time 1 to 1.02 at step size 0.01, with pressure rate 4e-6 and final pressure 8e-8
in the fixture's units. It uses the same 768-cell radius 30 preparation.
`verify_explicit_circular_native_history.py` compares actual saved coordinates,
connectivity, initial displacement, damage, water pressure and modal values.
All initial field and modal errors are exactly zero. Every saved damage
increment respects the existing 32-epsilon irreversibility and bound gates.
The saved water pressure matches its prescribed function.

`verify_loaded_circular_mechanical_domain.py` evaluates the explicit-zero
mineral root at actual Q1 pressure and Q2 deformation, using all saved states.
It retains the preparation sampler's executed volume, face and corner points
and raw damage bounds. The input must contain two zero fluid bulk moduli.
The current prefix passes these sampled-domain checks. No positivity between
samples is certified.

Before adopting the loaded history, complete independent displacement and
modal equilibrium, damage KKT and pressure/exterior source-work checks with
the actual material data and quadrature. Native continuity and positive pores
alone do not establish them. Then advance the pressure range and verify the
critical-pressure comparison under mesh, modal, domain and load refinement.
The two-step history does not recover Figure 5 or verify hydraulic propagation.
