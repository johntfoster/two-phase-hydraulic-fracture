# Parallel KGD verification

The actual-mesh flow/mechanics split passes field agreement and all six
original physical audits. Its observed application cost is2038.52seconds,
against1271.90seconds for the same-build coupled control. The pressure,
displacement and flux fields agree to approximately1e-11relative maximum
difference. The largest damage difference is6.57e-9, within the existing
active-bound classification tolerance. These results qualify that numerical
control but provide no speed benefit. Retain the coupled solver for KGD.

The next parallel control changes the MPI rank count while retaining an
already audited input byte-for-byte. `replay_kgd_mpi.py` observes each rank's
loaded application library and assigns each rank a separate physical core. The
source is `KGD-preserved-porosity-pressure-rows-short-r1`, with its six
original audits. This is the actual7872bulk-cell mesh with two startup
advances; it is not a propagation test.

The first input preflight retained the source's serial rank metadata despite
requesting four cores. Its source is preserved in the runtime archive. The
second preflight records the requested four ranks correctly. Neither
preflight executed the application. The detached campaign waits for the
currently owned workers and their postprocessing to finish before using
their four cores. It never treats a timeout as permission to restart a job.

`verify_kgd_mpi_parity.py` requires both executions, identical input and
library hashes, rank placements and all original physical audits. Original
node coordinates and element node sets define an exact reindexing. Solution
values are not interpolated. Retain both EG pressure components and the
normal-flux boundary multiplier. Compare measured application costs after
qualification; one replay does not establish repeatable speedup.

The second control uses the same MPI rank count and an immutable copied
native checkpoint. `continue_verified_mpi_kgd.py` checks every rank's restart
group and library, then advances the incompressible-water case to normalized
time0.01002. Its input recipe has been rendered from the qualified serial
source and matches the independently qualified serial loaded-step input
byte-for-byte. A future parallel execution must still pass its own native,
field, mass, damage, domain and work checks. No parallel continuation verdict
is supplied by that preflight.

The active campaign is recorded in
`.agent-runtime/detached-launches/KGD-MPI-scaling-campaign-r1-state.json`.
It tests two ranks first, including a native loaded advance, then four ranks
after the original milestone workers and their observers terminate. The two
earlier four-rank controllers were superseded before application launch;
their terminal records remain preserved. The active campaign requires both
the original six physical audits and exact-geometry field comparisons at each
rank count. Primary displacement, pressure and flux also have relative-only
agreement gates, so their small physical scales cannot pass solely through an
absolute numerical floor. These remain controls until their actual verdicts pass.
Complete KGD profiles, mesh/time
and boundary convergence, and the physical-viscosity opening range remain
outstanding.

The general physical-audit launcher is now
`audit_complete_kgd_history.py`. It uses the immediately preceding accepted
state for the final damage lower bound and checks its timestamp. The
historical runtime entry point dispatches to this launcher. Its old one-step
source remains preserved. A repeated completed two-step control reproduces
the previously qualified final-state damage result exactly. The full-history
damage audit and all physical thresholds remain unchanged.

The two- and four-rank cold and native loaded controls now pass all original
physical checks and field comparisons. Their campaign receipt is
`KGD-MPI-scaling-campaign-r1-execution.json`. On the native loaded control,
observed application costs are1054.15seconds serial,522.56seconds with two
ranks and237.61seconds with four. These are individual measured trials.

The normalized0.01step history through0.05002also passes all six original
audits and the serial/parallel comparison during growth. Its four-rank cost
is1256.10seconds against4058.41seconds serial. The maximum relative rank
differences are1.65e-9for flux,1.72e-12for total pressure and3.61e-12for
displacement increments. This rank sensitivity is much smaller than the
observed temporal flux discrepancy. `verify_kgd_mpi_milestone_parity.py`
retains the original numerical gates and exact geometric reindexing, allowing
only the separately qualified stopping-tolerance input difference and
requiring exactly matching accepted times. Its control and growing receipts
are `KGD-milestone-MPI-reader-regression-r1.json` and
`KGD-growing-serial-MPI4-parity-r1.json`.

The finer0.005history is active in the guarded onset campaign. Rank
qualification does not establish timestep convergence, complete KGD agreement
or the physical-opening range. Checkpoint:
`provenance/KGD-growing-MPI4-parity-and-finer-start-checkpoint-20261208-r1.json`.
