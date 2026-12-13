# Fine-grid line-search observation

The fine hash-assembly predictor attempt remains a coupled solve of the
original equations. Its live residual history showed an extended interval
with approximately10percent reduction per Newton update. A read-only
debugger observation distinguishes an accepted short step from a fixed
configured damping factor without launching a second physical solve.

At rank0's SNES monitor entry for iteration22, the preceding accepted
line-search length was0.1, configured damping was1, and the line-search
reason was success. The reported reduced residual changed from1.632949e-6
to1.468874e-6. This single observation supports the short-step explanation
at that iteration. It establishes neither the reason for rejecting the full
step nor the step lengths at other iterations. The individual raw damage
residual is not the reduced variational-inequality stopping norm.

The source is `observe_live_kgd_linesearch_r2.py` under
`validation/reference_model/wilson_landis/`. It checks process birth time and
the mapped application library, derives structure offsets from the installed
PETSc headers, reads the line-search fields at the exact monitor symbol,
detaches, and verifies that the same inferior remains live. It changes no
solver option or accepted solution field. Debugger overhead perturbs runtime
and remains part of the recorded job cost.

The first probe reached the monitor but failed before reading a value because
this GDB did not supply the requested breakpoint convenience variable. It
detached safely. Its failed receipt and source remain preserved. The corrected
probe checks the function symbol and uses an explicit pointer cast.

The evidence files are `KGD-fine-live-linesearch-r1.json`,
`KGD-fine-live-linesearch-r2.json` and
`KGD-fine-line-search-disposition-r1.json` in
`validation/evidence/reference-model/`. Leave the active bounded attempt
unchanged. Qualify any accepted increment with the original six physical
audits and native readback before continuing its existing profile queue.
This observation supplies no KGD agreement or physical-opening acceptance.
