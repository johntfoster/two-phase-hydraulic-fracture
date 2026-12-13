# Fine-mesh KGD predictor increment

The fine history `KGD-fine-iteration80-accepted-through0p10002-r1` contains
17 accepted states through normalized volume0.10002. Its full physical suite
and exact native readback passed. The earlier ordinary continuation exhausted
its10800s budget before its requested0.11002 endpoint. That endpoint remains
incomplete.

Enabling the scale-one Newton predictor reproduces every solution field and
scalar exactly in a fresh zero-advance native decode. Extrapolation over the
preceding5000s interval gives a raw damage maximum1.0920708278831568. Four
independent damage degrees of freedom exceed the upper bound. The raw
admissibility check failed and is preserved. The framework's previously tested
bound projection limits the Newton starting guess. The projected guess passes
sampled mineral and pore-volume checks at volume quadrature, faces and corners.
Accepted fields are never clipped after solving. This starting-guess check
establishes neither nonlinear convergence nor physical verification.

The bounded experiment advances one normalized0.005 increment to0.10502,
using the existing fine material, EG pressure, quadratic displacement, physical
rows, apparent-viscosity correction, zero damaged-grain compliance and original
nonlinear and physical tolerances. The MPI rank count remains2, on CPUs2/3.
It has an1800s solve budget and stops at the first failed nonlinear attempt.
A successful increment must pass the six physical checks and a fresh final
native decode. No automatic retry or production-equivalence claim is made.

The first continuation controller stopped before any MPI launch because it
looked for new checkpoints under the closed output rather than the immutable
checkpoint used by its zero-advance recovery. The r3 continuation driver
selects that source checkpoint explicitly, verifies every bound native file,
and preserves its step number. The r2 owner is the first actual increment
attempt. Its plan is `KGD-fine-predictor-one-step-r2-plan.json` in the reference
model evidence directory. The original stopped owner remains recorded.

The projected-state r1 diagnostic mislabeled its projected extrema as raw.
The immutable r2 diagnostic corrects those labels and explicitly describes
starting-guess projection. The disposition receipt retains the original raw
failure and both diagnostics. These diagnostics do not complete KGD mesh or
time convergence, the length75 profile, or the physical-opening gate.
