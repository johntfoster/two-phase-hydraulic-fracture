# Recovering the capped temporal comparison

The 0.02 control completed its requested interval, all six checks and explicit
native decoding. Preserve and reuse that result. The 0.01 control reached its
declared 1200-second limit after accepting its first substep at volume 0.282743.
Its second substep was unfinished. The 0.005 case never started, and the queued
comparison stopped when the three-case owner failed. This supplies one qualified
level, not a temporal convergence result.

`KGD-coarse-temporal-capped-prefix-snapshot-r1.json` binds the terminal raw output,
input and actual checkpoint. The raw output has two states, starting at 0.272743,
and its native counter is0001. The preceding complete history has 30 states.
Combining the accepted data would give31 states; that count must not select a
native checkpoint. Every former raw MPI worker was confirmed terminal.

Recover without repeating the completed 0.02 control or the accepted 0.01
substep:

1. Verify the archived raw first state's fields, masks and scalar unknowns
   against the qualified complete source endpoint. Verify the one accepted raw
   step's convergence witness and its declared future-time prefix.
2. Assemble the complete source plus the accepted raw step, preserving both
   original files. Produce a fresh zero-advance native decode from the explicit
   archived counter0001 and compare its actual unknowns with the assembled
   endpoint. This is a real zero-advance execution, not a successful exit code
   assigned to the failed producer. Preserve the original nonzero exit and
   unfinished requested endpoint in the closure receipt.
3. Qualify the assembled prefix with the six-check constraint-work suite and
   explicit endpoint native decoding. Keep its complete-history endpoint index
   separate from its native checkpoint counter.
4. Use the qualified prefix as the source of one remaining prescribed 0.01
   increment to0.292743. `continue_kgd_controlled_timestep_history_r1.py` imports
   through `Problem/restart_file_base`, emits a fresh raw continuation and
   appends it to the complete inherited history. Its existing source gates
   require a successful closure, exact prescribed history, six checks and an
   explicit native readback. Do not seed a recovered native writer with an
   assembled history whose frame count differs from its saved output counter.
5. Prepare a new resource plan for the unstarted 0.005 case. The measured first
   0.02 solve took998 seconds, so1200 seconds for an entire four-step comparison
   is not a defensible budget. Record a larger bounded budget before launch,
   leaving material, rows, nonlinear tolerances, prescribed times and physical
   gates unchanged. Do not rewrite the original failed plan or claim it passed.
6. A new comparison owner must reuse the qualified 0.02 result and wait for the
   completed resumed0.01 and fresh0.005 histories. Then run
   `compare_kgd_temporal_refinement_r1.py` with their actual case names and native
   receipts. Its output remains a short-interval coarse-mesh sensitivity test.
   It supplies no complete-history rate or fine-mesh error bound.

The accepted prefix is now closed in
`KGD-coarse-temporal-dt0p01-accepted-through0p282743-r1.json`, with31 actual
accepted states, all six checks and fresh explicit native decoding. Its native
checkpoint remains0001. The original producer's exit1 and unfinished request
remain separate. The closure uses a fresh native output before assembling the
accepted history, and records a separate continuation input so that the actual
closure command is not misrepresented as a transient execution.

`KGD-coarse-temporal-recovered-r1` is advancing the remaining0.01 increment and
then the unstarted0.005 control under the recovered plan. It reuses the completed
0.02 result. The continuation and native decoder versions ending in`r2.py`
consume the explicit continuation input when a closure supplies one. All three
matched endpoints still require physical checks before the final comparison.
