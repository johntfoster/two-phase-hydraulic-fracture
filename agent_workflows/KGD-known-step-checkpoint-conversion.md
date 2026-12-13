# KGD checkpoint conversion by replaying a known step

The native restart reader requires the original MPI rank count. Preserve that
guard. A fresh Exodus initialization has reproduced all fields and solution
scalars exactly on two and four ranks; its evidence is
`validation/evidence/reference-model/KGD-fine-exodus-initialization-r4-owner-execution.json`.
Field equality alone does not establish the subsequent material history.

The next control initializes the penultimate state of the qualified history
`KGD-fine-profile-accepted-through0p212743-r1`, then takes its final actual
backward-Euler timestep. The known final solution supplies only the first
Newton guess. The finite material, residuals, bounds, loading, nonlinear
tolerances and six physical checks retain their original definitions. This
replay establishes no new physical prediction.

Use the numerical predictor in
`validation/reference_model/diagnostics/kgd_saved_state_r2/` and its traceability
record `validation/kgd_saved_state_replay_traceability_r3.yml`. It uses the
persistent MOOSE Exodus reader attached to the active mesh. The mesh nodes
therefore have the nonlinear system's degree-of-freedom metadata. The initial
helper instead constructed a separate bare reader mesh; libMesh's
`copy_nodal_solution` accesses the reader mesh's system metadata. That attempt
crashed before a nonlinear solve. Its source, library, input and execution
receipt remain preserved as `KGD-fine-saved-state-replay-n4-r2`.

The corrected isolated cohort restores the original CB fluid-balance source
and retains the original finite material source. Its new object supplies a
guess, with explicit checks that the old and older solution vectors remain
unchanged. Its source manifest is
`validation/evidence/reference-model/KGD-saved-state-replay-source-r2.json`.
Production libraries and running KGD jobs remain unchanged.

Prepare with `prepare_kgd_saved_state_replay_r3.py` and execute with
`run_kgd_saved_state_replay_r2.py` under
`validation/reference_model/wilson_landis/`. The actual solve has a 1200-second
wall budget and an 8-GiB address-space limit per rank. Require exact initial
fields and separately report target differences, including all ten solution
scalars. Preserve a failure rather than promoting it.

After a successful field comparison, run the original six-stage suite with
`run_kgd_audits_on_assigned_cpu.py`. Decode the new four-rank checkpoint with
`replay_kgd_converted_native_r1.py`, using the canonical CB app and ordinary
`SimplePredictor`. Require exact native fields and solution scalars, actual
rank and library observations, and no advances during readback. Only this
complete sequence can qualify the conversion for its single-water, zero
fully damaged grain-compliance benchmark scope. Gas--water entropy-viscosity
history and physical grain-compliance cases require their own controls.

Before transferring a production continuation, obtain its latest qualified
accepted prefix and coordinate the existing owner at a terminal window.
Do not start a duplicate unknown trajectory or discard an in-flight accepted
solve because an observation timed out. Record any performance benefit;
checkpoint conversion itself is not evidence of a speedup.
