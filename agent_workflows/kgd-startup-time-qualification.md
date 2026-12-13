# KGD startup timestep qualification

The qualified low-storage eta=0.01 state at comparison time2e-5 supplies
the same native checkpoint to both fixed-step tests. One step of1e-3 and
two steps of5e-4 end at comparison time0.00102. The finite material, mesh,
source, boundary operators, row weights, nonlinear tolerances and backward
Euler scheme remain unchanged. Each complete history passes the six original
damage, damage-history, phase-mass, sampled-admissibility, work and storage
checks.

The working accuracy targets, declared before the runs, are0.5percent
relative differences in the pressure, displacement-increment and volume-flux
fields and the inlet/offset probes, and0.001 absolute damage difference.
The reference-volume L2 field differences are:

| Quantity | Relative difference |
| --- | ---: |
| Total EG pressure, including cell enrichment | 1.1364e-7 |
| Displacement increment | 1.4236e-8 |
| Solid-relative water volume flux | 1.0809e-5 |

The maximum absolute damage difference is1.8604e-9. Both probe differences
are below1.11e-9 relative. The displacement probe is at reference height2;
it does not identify a physical crack side or measure physical aperture.
These results qualify this startup interval. Two step sizes do not establish
an asymptotic temporal order, propagating KGD agreement or accuracy during
later fracture growth. Evidence:
`validation/evidence/reference-model/KGD-startup-fixed-step-comparison-r3.json`.

The original `replay_verified_startup_timestep.py` accidentally reused the
variable holding the timestep as a checkpoint tag. Its two execution records
therefore contain the string `0002` in `dt` and `initial_dt`. The actual
ConstantDT input and saved time increments are1000 and500, respectively.
Their physical audits use actual saved intervals and remain valid. Preserve
those original records and the failed comparison attempts.
`compare_startup_timesteps_from_decks.py` checks the hashed input timestep,
its independent comparison-time conversion and every actual new saved
increment. It changes only its in-memory metadata view and records that
disposition explicitly. All numerical targets remain unchanged.

Use `replay_verified_startup_timestep_r2.py` for any future fixed-step replay.
It keeps the numeric timestep and checkpoint tag separate. The current
adaptive continuation driver also requires the corrected comparison record
and verifies the source's actual step before generating a new input.

`continue_time_qualified_adaptive_kgd.py` restores the original adaptive
settings, starts at the verified500 timestep, and requires the predeclared
temporal targets and all original physical gates. Its short observation
endpoint is comparison time0.00202. The queue
`.agent-runtime/queue-KGD-time-qualified-adaptive-forward-r2.py` runs that
segment, applies all six original physical audits, and only then continues
to comparison time3.5 and the full profile/source-curve checks. This is a
same-rank, same-library native continuation. No physical equation changes.
The earlier ramped trajectory remains a control until the replacement is
concretely qualified and its actual worker is verified.

The matched Wilson--Landis cases keep beta_s=0 and the published apparent
viscosity correction. Physical-compliance, physical-viscosity opening studies
and the subsequent capillary gas--water tests retain their own gates. The
new B0/porosity-constant material path has a separate startup sequence; do
not confuse its material-data comparison with timestep refinement.
