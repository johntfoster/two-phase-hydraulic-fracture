# Fine increment wall budget and matrix reuse

The first fine predictor control has an1800s wall budget. Its first Jacobian
required743.38s and later assemblies approximately160–171s on shared cores.
The preceding accepted fine increment needed39 Newton updates, converging to
9.657434e-13. These costs motivate a longer bounded attempt if the short tests
end without an accepted increment. They do not establish failure of the
physical equations or justify changing an acceptance tolerance.

The long owner waits for both short-control owners and the original fine
profile queue to become terminal, checking PID and birth time. If either
control qualifies, it records the qualified case and starts no duplicate
increment. Otherwise both must have stopped specifically at their wall
limits, every verified rank must be gone, and both saved histories must have
exactly the original accepted times and fields. New accepted states, an audit
failure after acceptance, or a nonlinear failure stop the owner for inspection.

Only then may it attempt the same0.005 normalized increment from the audited
0.10002 source. The budget is10800s with80 Newton updates, original residual
and physical tolerances, same MPI2 library and CPUs2/3. The matrix starts with
hash assembly and retains its allocated sparsity on subsequent evaluations:
`use_hash_table_matrix_assembly=true` and
`restore_original_nonzero_pattern=false`. Matrix values are still assembled
from the original equations. No phase mass, material, boundary or damage law
changes. Success requires all six physical audits and a fresh exact native
end decode. No unbounded retry is configured.

The plan is `KGD-fine-predictor-hash-reuse-long-r1-plan.json`. The generated
input is checked against the original fine predictor deck after removing only
the two matrix-storage flags. This attempt has not established efficiency,
mesh/time convergence, the length75 profile or physical opening resolution.

Both short attempts have now ended on their declared wall limits, with the
original17-state histories exactly preserved. The original stopped after4
updates at1.985290e-4; the hash attempt stopped after5 at1.695780e-4. Neither
reported a failed nonlinear solve or accepted a new state. The long attempt
has started on its verified two CB-library ranks, and its actual deck matches
the generated preflight exactly.

The r2 fine profile queue waits for the long attempt's all-six physical suite
and exact native decode. Only then does it advance windows0.15002,0.51002,
2.51002 and3.51002. Each window repeats those checks before the following one
and creates standalone labeled renders. It owns no canonical manuscript file.
