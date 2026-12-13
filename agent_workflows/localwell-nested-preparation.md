# Nested initialization of the physical-water opening meshes

The direct 65,376-element static initialization was stopped after twenty
minutes and six accepted updates. Its residual fell from 6.335552e-5 to
6.333669e-5, less than 0.1%, with accepted quadratic step lengths below
1e-4. The interrupted record preserves the application, input and solver
trace. This budget decision does not prove unrestricted nonconvergence.
No coupled loading or KGD run was interrupted.

The replacement follows nested grids with 3,552, 12,384 and 65,376 elements.
The first retains every 47th final subdivision boundary; the second adds
every seventh boundary while retaining all previous ones. The last grid is
exactly the original normal8 candidate mesh. Tangential and source-support
edges remain unchanged. Each level has its own finite equilibrium and
sampled-domain audit before its fields initialize the next level.

`prepare_localwell_opening_refinement_r2.py` retains the physical-water
family's material, library47a193, units, essential data, solver and tolerances.
Every generated input is compared with the original preparation, allowing
only mesh and initial-guess changes, and passes MOOSE syntax before solving.
The initial guess requires its own passed equilibrium and domain records.

The bounded supervisor declares a stagnation budget before execution: after
300s, stop an initialization attempt if six or more accepted updates reduce
the residual by less than1% and its last six quadratic step lengths are at
most1e-3. Keep all outputs and distinguish that stop from an unrestricted
convergence result. Wall, memory and disk guards remain separate. Stop the
chain on any failed or guarded stage; do not change physical or force gates.

The first bootstrap failed on an import path before any application stage.
Its script and log are preserved; the corrected supervisor is
`.agent-runtime/queue-localwell-nested-preparations-r2.py`. Its current handle
and stages are in the native checkpoint. Use
`.agent-runtime/poll-goal-workers-r4.py` to observe it with the KGD producers.
An observation timeout does not authorize a restart.

Successful static preparations still establish neither propagated fluid flow
nor achieved current-opening counts. Re-measure each loaded solution's
physical-side candidates, current chords, flow and localization. Tangential
and temporal controls remain required before the eight/finer comparison.
