# Verify process state after diagnostics

Inspect the actual PID and birth time before classifying a simulation as
running. Use `python3 tools/inspect_goal_workers.py CASE [CASE ...]` for the
bounded-controller cases. This command reports current state, debugger owner,
CPU ticks and affinity without signaling any process. A saved controller or
an old worker list alone does not establish execution.

After a debugger exits or times out, check every affected worker. A process
in state `T` or `t` is stopped and cannot advance. Check `TracerPid` as well.
In the observed target8 preparation incident, a timed-out debugger left the
original worker stopped with no tracer. After verifying its exact PID, birth,
input and ownership, `SIGCONT` resumed that same worker; CPU ticks then advanced.
No state was discarded. The record is
`.agent-runtime/detached-launches/pressure-work-stiff-water-target8-resumed-after-debugger-r1.json`.

Do not automatically resume an unexplained stopped process. Establish the
cause and ownership first, including any user-requested stop or active debugger.
Retain diagnostic logs and record interruptions when interpreting elapsed
times. The overlapping target8/target16 preparations do not provide a controlled
performance comparison. Their equilibrium and opening checks remain required.
