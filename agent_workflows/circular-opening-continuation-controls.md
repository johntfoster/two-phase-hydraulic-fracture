# Circular opening continuation controls

Use the qualified damage multiplier 1/Gc and scalar load-row multiplier 100
for the current circular mechanical continuation. These numerical weights
do not change the finite material. Its fully damaged grain compliance is
explicitly zero for the Wilson–Landis comparison; this fixture solves no
fluid transport.

The target8 adaptive attempt accepted three loaded steps with 56, 52 and 57
Newton iterations. The controller consequently halved dt from 0.001 to
0.0005, 0.00025 and 0.000125. Those cuts followed successful solves. The
attempt was intentionally retired, preserving its partial trajectory and
terminal execution receipt. Its nonzero exit records that retirement and
does not establish a material failure or a pressure peak.

`circular-opening-peak-a5-target55-r1` starts afresh from the audited native
preparation. Its iteration target is 55, initial and maximum dt are 0.01,
and minimum dt is 0.01/128. The smaller-step attempt used minimum dt
0.001/128. Physical input, nonlinear tolerances and target-opening rate are
unchanged. The input comparison is recorded in
`validation/evidence/reference-model/circular-opening-target55-controller-input-control-r1.json`.
The first 0.01 step converged. Full range, pressure peak, damage growth and
load-step convergence remain verification gates.

The separate `circular-opening-load-normalized-replay-r1` experiment raises
the load-row multiplier to 1/sqrt(Gc). It passes strict field comparison and
sampled pore admissibility, but fails the unchanged independent damage-force
gate: its scaled inactive residuals are 1.9870645964543655e-12 and
2.0612350849970603e-12, above 1e-12. Energy-work defects pass. The rescaling
raises the initial residual norm and hence the relative nonlinear stopping
threshold above the independent force limit. Do not adopt this candidate or
count its application exit as equilibrium acceptance. See
`provenance/circular-load-row-normalization-rejection-20261207-r2.json`.

For completed opening histories, use
`verify_circular_opening_domain.py`, not the preparation-only sampler.
The target55 audit observer revision2 uses the opening reader and checks
history, domain and independent equilibrium/work in sequence. Retain failed
observer logs and existing successful receipts; an observer correction does
not require rerunning the simulation. Physical opening-resolution studies
still require finite grain compliance and physical viscosities under GOAL.md
items 9 and 10.
