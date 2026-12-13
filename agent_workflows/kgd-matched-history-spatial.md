# Spatial comparisons with matched loading histories

The coarse and fine startup cases each have saved times 0 and 10020. Later
existing trajectories use different accepted time sequences. Comparing them
at a common endpoint alone combines spatial and temporal differences.

`KGD-matched-history-spatial-r1` is a convergence diagnostic. It waits for the
optimization test's recorded terminal outcome and for its actual MPI launcher
and observed rank processes to exit. It then uses that released logical CPU 13;
it adds no concurrent numerical worker. Its scientific inputs are entirely
from the original F79 histories, regardless of the optimization verdict.

Starting from the independently prepared coarse core 40 checkpoint, follow
the actual qualified fine loading stages 02 through 08. Each interval uses the
existing native continuation with its original finite material, flow correction,
nonlinear tolerances and physical gates. Retain the working timestepper type;
do not introduce TimeSequenceStepper into a checkpoint lacking its restart data.
An interval has a declared 3600-second limit and the existing 12 GiB address-space,
6 GiB available-memory and 2 GiB disk guards. Stop for inspection on any failed
execution, additional saved-time cutback or physical check.

Before comparison, verify the complete inherited coarse prefix and every
saved time against the qualified fine history. Check each case's initial
fields against its own prepared state. New initial-check receipts use a
separate spatial-control suffix so they do not share a writer with the fine
producer. Both histories must pass all six physical audits, including the
damage-cone work at relative tolerance 2e-6 and inactive damage norm 1e-12.

Use the existing `compare_kgd_common_region.py` reader over the common
reference region [0,40] by [0,4], with spacings 0.5 and 0.2, at every saved state.
The outer physical radius remains 160. Report pressure, displacement increment,
relative volume flux and damage differences. No solution fields are transferred
between meshes, and no saved solution state is interpolated in time.

Completion of this sequence quantifies mesh differences at matched histories.
It does not establish an asymptotic spatial rate from two meshes, temporal
convergence, a verified finer-core extent at later stages, complete KGD
profiles, or the physical-viscosity opening gates. Those requirements remain
part of the active goal.
