# Prepare the crack before irreversible pressure loading

The fixed-profile controls isolate boundary and mesh effects. A pressure-growth
study also needs an equilibrated initial crack. `prepare_circular_crack.py`
solves the sole finite constituent law for displacement and the shared damage
field at zero pressure, prescribing damage one on the selected line. During
this initial-state calculation damage lies between zero and one. An exponential
profile supplies the solver guess and may decrease during preparation. That
guess is not an irreversible physical history.

The initial-state equations are `eq:ct-damage`,
`eq:active-constituent-damage-force` and the C6 loaded boundary functional.
Material data and reference normalization are those of `circular_fixed_crack.py`.
The mesh, material and compiled library remain unchanged during loading.
This is the A/water reduction, with the other phases fixed absent.
Pressure is prescribed, so no phase transport or mass-conservation result is
inferred from this mechanical pressure-bath calculation.

`pressurize_prepared_crack.py` reads the native prepared checkpoint, retains
its mesh and unknown layout, and replaces the zero lower bound with the previous
accepted damage. It removes the initial guess from the restart input. The
pressure is rate times (time - 1), with matching exterior pressure and zero
remote total stress. The physical loading history begins at the prepared state,
time one. The current preflight has two advances to pressures 4e-6 and 8e-6.

Run with the verified MOOSE environment and fresh names:

```sh
python3 validation/reference_model/wilson_landis/prepare_circular_crack.py --name LOCAL_PREPARED
python3 validation/reference_model/wilson_landis/verify_prepared_crack_phase.py LOCAL_PREPARED --name LOCAL_INITIAL_KKT
python3 validation/reference_model/wilson_landis/verify_circular_fixed_crack.py LOCAL_PREPARED --name LOCAL_INITIAL_WORK
python3 validation/reference_model/wilson_landis/pressurize_prepared_crack.py LOCAL_PREPARED --name LOCAL_PRESSURE_PREFIX
python3 validation/reference_model/wilson_landis/verify_prepared_pressure_history.py LOCAL_PRESSURE_PREFIX --name LOCAL_HISTORY
python3 validation/reference_model/wilson_landis/verify_loaded_prepared_crack_phase.py LOCAL_PRESSURE_PREFIX --name LOCAL_LOADED_KKT
python3 validation/reference_model/wilson_landis/verify_circular_fixed_crack.py LOCAL_PRESSURE_PREFIX --name LOCAL_FINAL_WORK
python3 validation/reference_model/wilson_landis/verify_prepared_pressure_power.py LOCAL_PRESSURE_PREFIX --name LOCAL_SOURCE_POWER
```

The primary prepared receipt is
`circular-crack-preparation-a5-h0p5-R30-m4-r2`. Its phase audit independently
differences the scalar finite potential in damage and reference damage gradient,
assembles the nodal residual and checks the constrained equilibrium signs.
The scaled KKT violation is 1.42e-13 against a 1e-4 gate. Omitting either the
local or gradient contribution gives a violation 0.098. The initial guess
decreases locally by as much as 0.273 during preparation. Its separate
mechanical work defect is 2.23e-9 relative, and all sampled pore volumes are
positive. R1 and its source remain preserved; R2 corrects a metadata equation
label and includes pressure in the standard parameter schema. All saved R1/R2
field arrays are identical.

The loading preflight is
`circular-prepared-pressure-a5-h0p5-R30-m4-smoke-r1`. Native restart reproduces
all initial saved fields and boundary amplitudes exactly. Damage has no measured
decrease over either advance; its largest single-step increase is 9.87e-5.
Every saved state's independently reconstructed energy, volume, pressure and
sampled pore/J checks pass. The loaded phase check uses the immediately
previous accepted damage as its lower bound. Its scaled KKT violation is
5.66e-11 against a 1e-5 gate. Removing the gradient contribution gives 0.0977;
evaluating the phase residual at zero pressure instead gives 2.50e-5 and
fails the same gate.

The independent power check differences the pressure-transform potential
along the actual displacement/damage increment. It includes pressure times
the change in current water volume and the prescribed affine exterior motion.
The exterior finite-step remainder agrees with its positive quadratic modal
increment. Material finite-step remainders are signed measured quantities;
they are not an energy-stability theorem. The maximum relative weak-work
defect is 8.36e-7 against a 2e-6 gate. The total ledger defects are below
8.14e-15 absolute. Omitting water-pressure work or far-motion work fails
the unchanged relative gate in both advances. No fluid velocity, viscous
heating or solved phase-mass ledger is present in this pressure-bath fixture.

These results verify prepared initial data, native history continuity, loaded
damage equilibrium and the short pressure-source ledger. They do not establish
a propagation threshold or reproduce Figure 5. Further spatial/time/loading
controls, source-specific assumptions and a controlled small-opening study
remain required. The separate fixed-profile study shows substantial spatial
sensitivity and cannot certify a growth mesh.

The finer h = 0.2, R = 30, eight-mode prepared states for a = 5 and a = 10
both pass independent initial damage and mechanical-work checks. The labeled
`circular-prepared-a5-a10-initial-profiles-r1.pdf` compares their equilibrated
profiles with the exponential solver guess. See the source-specific assumptions
in `references/notes/figure5-prepared-pressure-protocol.md`.

The a = 5 continuation `circular-prepared-pressure-a5-h0p2-R30-m8-t1p1-r1`
has eight accepted advances from time 1.02 to 1.10 and reaches pressure 4e-5.
Its history, mechanical-work and source-power receipts end in `history-r1`,
`work-r1` and `power-r1`. The primary loaded damage receipt is `phase-r2`.
Native restart defects are zero, damage never decreases, the scaled phase
KKT violation is 1.42e-10, and the maximum relative weak-work defect is
5.89e-8. The zero-pressure negative control gives 1.90e-4 against the
unchanged 1e-5 gate. This stronger witness leaves the shorter fine-prefix
failed omission witness unchanged. The binding record is
`provenance/revision-20261203/circular-fine-pressure-eight-advance-qualified-r1.json`.

The `phase-r1` result for that continuation is diagnostic only: its worker
overlapped a verifier source edit. It is excluded from qualification. The
clean `phase-r2` replay uses the read-only `circular-phase-KKT-cohort-r2`.
The verifier correction handles a previously fully damaged node whose lower
and upper bounds both equal one. Its admissible increment is zero, so either
sign of the raw derivative is allowed. Eight independent box-minimizer cases
and an unchanged coarse-case residual projection verify this correction in
`loaded-phase-fixed-history-KKT-r1.json`. No physical MOOSE equation changed.

`continue_prepared_crack_pressure.py` continues a loaded native checkpoint.
Use `verify_pressure_continuation_history.py` for its immediate-parent history;
`verify_prepared_pressure_history.py` applies to the first restart from the
zero-pressure prepared state. Keep audit sources frozen while workers run.

`plot_prepared_pressure_diagnostics.py` reads the qualified path and measures
opening increments and the first outward axis crossings of d = 0.25, 0.5 and
0.75. Within the straight refined core the damage trace is linear, so these
crossings use linear interpolation between damage vertices. The labeled
`circular-fine-pressure-eight-advance-contours-r1.pdf` records all eight
advances. Each contour moves by a different amount; these diagnostics do not
define unstable propagation or a critical pressure.

The a = 10 five-advance prefix to pressure 2e-5 passes all four audits in
`circular-a10-pressure-five-advance-qualified-r1.json`. Native field and modal
restart defects are zero, the scaled damage KKT violation is 7.03e-11, and
the maximum relative weak-work defect is 6.95e-8. The a = 15 initial state
also passes damage and mechanical checks; see
`circular-a15-prepared-crack-r1.json`. These initial states and loading prefixes
remain separate from a propagation-pressure comparison.

`measure_prepared_pressure_curvature.py` differences the scalar finite potential
at fixed pressure in two directions: the last displacement increment and its
damage increment restricted to free damage vertices. It recomputes the modal
displacement direction at fixed affine background. Three difference sizes
check numerical resolution, and six quadratic controls include a known
indefinite Hessian. Diagonal congruence normalization balances the two directions;
its eigenvalue signs matter, while their magnitudes depend on basis scaling.
The coarse pressure-8e-6 and fine pressure-4e-5 states both pass these checks
and have positive curvature in this subspace. They are different pressure
states and do not form a spatial-convergence comparison. See
`fixed-pressure-two-direction-curvature-r1.json` in provenance. Positive
curvature in two directions does not certify full constrained stability.

The older coarse loaded phase receipt binds the source before the fixed-history
KKT correction. A fresh frozen-source `phase-r2` replay gives identical numerical
results and supplies the input to the coarse curvature check. The original
source is preserved and hash-verified; see
`coarse-loaded-phase-frozen-replay-r2.json` in provenance.

The six pressure-state auditors accept `--allow-failed-prefix` explicitly.
`pressure_run_record.py` first verifies a terminal execution receipt, its bound
output bytes, the inactive producer handle and mapped-library witness. It
checks agreement between saved CSV and Exodus times. For a failed execution,
the local audit parameters use the last accepted time and its actual pressure;
the source receipt is never rewritten. Each audit records the original exit
code, requested endpoint and accepted endpoint in its `execution` field.
Its `passed` flag applies to the stated prefix checks, not to completion of
the failed run. A successful pressure run must also reach its requested end.

Ten synthetic rejection controls and a completed coarse-run regression verify
this reader. All common results of the history, work, phase and power audits
are identical to their earlier values. See
`explicit-pressure-prefix-reader-verified-r1.json` in provenance and
`pressure-run-record-guards-r3.json` in evidence. Physical failed-prefix audits
are a separate requirement. This option neither changes residual tolerances
nor supplies a propagation criterion.
