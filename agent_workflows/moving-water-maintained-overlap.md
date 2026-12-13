# Maintained-app overlap of physical-water history

The maintained7b03500 app now passes the final existing physical-water
interval, from0.9500000000000003 to1s, using the frozen69d1c7f history's
preceding native checkpoint. The original geometry, physical grain compliance
beta_s=1/K_s, water viscosity, pressure-work selection, boundary conditions,
step size and solver tolerances are retained. The single-rank execution
has a900s cap, one thread, CPU0 affinity and low priority. It converged in
three Newton updates. This is a repeated interval for transfer qualification;
it adds no new propagation stage.

Both represented endpoint fields, including the pressure gauge, agree with
the old history within5.27356e-16 at the unchanged5e-11 absolute field gate.
The original independent pore-domain, water-mass, damage and mechanical/fluid
work audits all pass. The water mass defect is1.16237e-15. The mechanical
work gate remains2e-6. The fluid energy reconstruction includes the recorded
backward-Euler chain remainder, EG pressure work and source-projection work;
its constraint-accounted relative reconstruction defect is2.07391e-15.
These are discrete balance checks with their stated remainders, not a claim
of exact physical energy conservation under finite time stepping.

The raw mechanical audit remains recorded with exit1. The established
moving-boundary pressure-work and damage-constraint audits account for the
actual implemented weak row and pass their original gates. No threshold was
relaxed and the raw record was not relabeled as passing.

Raw copied parameter dictionaries retain predecessor native-qualification
fields. Those fields describe the source's earlier transfer. The actual
current inputs and archived checkpoint bytes control this transfer's
provenance. `moving-water-maintained-transfer-source-provenance-r1.json`
binds checkpoint14 at1s for zero readback and checkpoint13 at0.95s for the
loaded overlap. No execution record is rewritten. Future continuation must
use the new qualification and its actual checkpoint rather than infer
qualification from inherited parameter flags.

The fresh endpoint checkpoint is supplied by
`localwell-moving-water-maintained-overlap-r1-native-qualified-r1.json`.
Its prefix is `build/reference-model/localwell-moving-water-maintained-overlap-r1_cp/0001`.
It is qualified for the tested overlap with the existing pressure-work input.
A change of pressure evaluation requires a separate matched control.

The historical physical-water chain still has unresolved tip motion and
insufficient current-opening resolution. This transfer does not resolve
propagation, establish a verified opening range, or qualify capillary
gas--water propagation. Continue to prioritize the running Wilson--Landis
KGD comparisons. The next physical-flow design must compare pressure
transmission, deformed normal spacing and velocity/flux localization under
normal refinement, while retaining the full approximately-eight-versus-finer
opening requirement in GOAL.md item9. A preliminary refinement trend cannot
replace that requirement.

Evidence is in `validation/evidence/reference-model/`:

- `localwell-moving-water-maintained-overlap-r1-field-gate-r1.json`
- `localwell-moving-water-maintained-overlap-r1-audit-pipeline-r1.json`
- `localwell-moving-water-maintained-overlap-r1-native-qualified-r1.json`
- `moving-water-maintained-transfer-source-provenance-r1.json`

The original records, libraries, canonical manuscript and figure bindings
remain unchanged. The full goal is active.
