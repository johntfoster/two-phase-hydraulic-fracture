# Interrupted fine-mesh KGD prefix and physical-field recovery

The R40, h=0.2, seven-point Lobatto recovery-ready preflight lost its process
handles without a terminal execution receipt. A fresh process scan confirms
that the original wrapper, launcher, observer and four workers are absent,
and that no application is advancing its output. Its three saved states end
at volume0.0001875; the requested target was0.001. The original fields,
checkpoints, input and log remain unchanged.

The pinned original generator reproduces the actual input byte for byte.
`recover_interrupted_r40.py` records those parameters and31 source/checkpoint
file bindings in a distinct interrupted-prefix receipt with null exit code.
The missing terminal library-binding receipt is an explicit limitation;
these records do not reconstruct continuous execution provenance.

Independent batched reconstruction passes the two accepted-step mass ledgers:
global defect6.00e-15, maximum cell-rate defect5.09e-11 and constitutive
inventory defect4.86e-17. Reconstructed pore volume stays positive at every
saved seven-point Lobatto volume/face point and sampled corner, with minimum
2.56668e-4. The scalar Brent and batched mineral roots agree within8.89e-16.
No positivity certificate between samples or completed propagation follows.

The integrated time-discrete energy defect is29.99% of injected chemical
work; numerical pressure work is5.51%. The auditor measures this defect and
does not require it to vanish. Mass conservation and sampled admissibility
therefore do not establish energy convergence or figure agreement for this
short startup prefix.

`stage_recovered_r40_restart.py` prepares a distinct physical-field
continuation using the verified frozen9e application library. It retains
exactly the constituent law, material values, mesh, damage seed, quadrature,
flow closure and boundary conditions. It initializes all displacement,
flux, pressure, pressure enrichment, damage and pressure-gauge fields from
the last saved frame. Numerical material history is initialized afresh;
this is neither a native old checkpoint restart nor a new zero-start run.
The new initial step is3.125e-5, half the last accepted increment. The
staged target remains0.001.

Before any coupled advance, require an allocated four-rank slot and a
zero-step actual-loader/physical-field/compiled-inventory continuity probe.
Afterward require complete new phase/cell mass and work reconstruction,
source immutability and all-saved-state physical-margin checks. The staged
input has not yet been executed. Its durable gate is
`recovery-ready-r40-physical-restart-staging.json`.

The first ad hoc generator import omitted its pinned helper directory; the
following audit consequently had no receipt to read. The failed audit log
is preserved as `recovery-ready-r40-interrupted-prefix-mass-power.log` under
`.agent-runtime/`. The corrected recovery driver changes import routing only;
no simulation, equation or tolerance changed.

The staged recovery now has a frozen detached controller,
`run_staged_r40_restart.py`. It polls actual application workers and reserves
one worker for the serial orientation study. It launches neither the
four-rank zero-step probe nor the coupled advance until the four-worker
allocation fits. It requires four actual library mappings, source-to-initial
nodal/enriched pressure, displacement, flux, damage, gauge and compiled-mass
continuity below1e-10, and unchanged source artifacts. Only after that gate
may it advance the staged case and run the full new mass/work and physical-
margin audits. The controller is queued; this scheduling does not constitute
execution or successful-restart evidence. Frozen sources and the detached
handle are under `.agent-runtime/recovered-r40-runner-cohort/` and
`.agent-runtime/recovered-r40-runner-detached-handle.json`.
