# Successful solves and timestep cutbacks

The retained viscosity trajectory exhibits seven successive halvings after
successful steps 100 through 106. The actual saved intervals fall from
3599.443026 to 28.120649 in step 107. Newton counts for those preceding
successful solves are 20, 19, 21, 21, 18, 16 and 15. The input target is 12
with a window of 2 and a cutback factor of 0.5. The pinned MOOSE source
reduces the next step when nonlinear or linear work exceeds its threshold,
even after a successful solve. There are no logged solve failures in these
seven pairs.

`validation/evidence/reference-model/KGD-viscosity-successful-step-cutback-diagnosis-r1.json`
binds the actual input, pinned timestepper source, worker library and a frozen
log. Saved Exodus times independently establish the interval ratios. The
diagnostic records the running worker's exact PID and birth time. The source
trajectory continues with its original settings.

Iteration count measures solver work. It supplies no independent truncation
error estimate. Further controls should distinguish a failure cutback from a
successful-solve work cutback. Before changing an iteration target or using
fixed steps in production, compare complete histories at matched injected
volumes, retain all original physical checks, and test timestep refinement
over the affected propagation interval. The qualified toughness startup
comparison covers its own startup interval only. It does not qualify late
viscosity propagation.

The already queued alternate-iteration Jacobian test addresses assembly cost
first. Its matched-step field comparison and six original physical gates
remain mandatory. No controller change, solver speedup, full KGD agreement
or physical opening-resolution range follows from this diagnosis.
