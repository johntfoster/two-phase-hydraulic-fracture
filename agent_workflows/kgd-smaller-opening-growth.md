# Matched growth check on the joint material path

The existing eta0.005 startup uses the same finite material and compiled
library as the eta0.01 KGD calculations. Its own prepared equilibrium and
two accepted startup increments have passed all six physical checks. The
checkpoint remains available with one MPI rank. This control extends that
state; it does not transfer the larger-opening solution.

The input qualification is
`validation/evidence/reference-model/KGD-eta0p005-growth-input-qualification-r1.json`.
It verifies the joint porosity path, B0/porosity, storage, fracture energy,
injection, permeability, cutoff stretch and time scalings. Mesh coordinates
and connectivity match the eta0.01 baseline exactly. Shrinking displacement
with fixed matrix properties would test a different limit.

`continue_verified_kgd_constraint_step.py` retains the original fixed-step
generation and accepts the explicitly audited damage-constraint work at its
unchanged tolerance. It retains an existing endpoint tolerance of 1e-10.
On the original source, its generated input is byte-identical to the earlier
fixed-step driver. `compare_porosity_path_growth_r2.py` retains the physical
and field arithmetic of the startup comparison, with the same explicit
constraint-work source qualification. Its same-field control gives zero
differences.

The completed calculation advanced from normalized time0.00002 to0.01002 with
one step0.01, then to0.05002 with step0.005. This reproduces all normalized
saved times of `KGD-onset-mpi4-dt0p005-r1`. Both completed histories passed the
complete physical suite before the scaled-field comparison ran. Displacement,
pressure and fluid-volume increments are normalized by eta and relative flux
by eta^4; each equilibrium and initial fluid background is retained separately.

The original owner was `.agent-runtime/queue-KGD-eta0p005-growth-r1.py`. It waited for
the loaded-crack direct/split comparison to release physical CPU5. The
completed scaled comparison is
`validation/evidence/reference-model/KGD-eta0p01-vs0p005-fixed-growth-r1.json`.
The main profile, fine-mesh and viscosity producers continue independently.
The smaller-opening comparison records differences on two scales. It cannot
establish an asymptotic rate, complete KGD agreement or physical-viscosity
opening resolution by itself.

## Extension beyond the startup history, 9 December

`KGD-eta0p005-matched-growth-step12-r1` advances the qualified state at
normalized0.05002 to0.07002. Its input qualification and plan are
`KGD-eta0p005-matched-growth-step12-input-qualification-r1.json` and
`KGD-eta0p005-matched-growth-step12-plan-r1.json` in the reference-model
evidence directory. It retains the same physical equations, mesh, original
40-iteration nonlinear limit and residual tolerances. The native adaptive
stepper resets to the one required interval; it is not replaced by a new
stepper type. The run stops at its first nonlinear failure or3600seconds,
and successful execution must pass all six physical checks and preserve
all47 inherited output variables exactly. A successful solve alone does not
qualify the scaled-field comparison.

`compare_porosity_path_prefix_r1.py` compares every shorter-history state
with the matching normalized-time prefix of the completed baseline. It
uses no future state or interpolation and retains the original quadrature,
mineral-volume reconstruction, initial-background subtraction and scaled
field definitions. `KGD-porosity-prefix-reader-controls-r1.json` records
exactly zero same-field differences and exact reproduction of all12 records
of the existing startup comparison when its baseline is replaced by the
matching prefix of the43-state history. The saved baseline prefix also
matches all47 original variables exactly. These controls qualify the reader,
not a new propagation state, a limiting rate or physical-opening resolution.
