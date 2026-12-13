# Qualified small physical-water preconditioner reuse

`small-water-superlu-reuse-preconditioner-r1` completes with both C3 MPI rank
libraries verified. It changes only preconditioner reuse and explicitly records
the existing default reset threshold25. All physical inputs, Jacobian, loads,
mesh and convergence tolerances remain those of the completed reference.

The saved fields differ by at most5.0724e-15, below5e-11. Monitored true linear
residuals pass. Both reference and reuse runs need four Newton and17 Krylov
iterations. SuperLU_DIST prints three factorization records with reuse,
compared with four in the reference. The reported factorization totals are
1.486s and0.622s, respectively. Concurrent work and different process priorities
prevent a controlled timing comparison; these results establish no speedup.

The independent domain, mass, nodal-force, constrained mechanical and fluid-work
checks all pass. Maximum cell water-mass rate defect is2.2308e-16; relative
mechanical work is3.0607e-14 and chemical mass-work9.7482e-14. Constraint-accounted
reconstruction differs by3.2371e-15. The run has no new upper-damage nodes.
The audit pipeline retains both factorization observations and iteration counts.

This qualifies the option only on the small physical-compliance water problem.
It is not a physical/zero-compliance comparison, an operator-conditioning
estimate or a refined-flow result. The ongoing refined trial retains its
original settings. A refined reuse control requires its own matched fields,
true residuals, memory record and independent phase/work gates before adoption.
