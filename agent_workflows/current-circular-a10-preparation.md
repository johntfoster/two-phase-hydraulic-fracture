# Fresh circular preparation for a10

`current-circular-mechanical-preparation-a10-h0p5-R60-r1` extends the current
finite-material mechanical sequence to half-length10. It uses spacing0.5,
radius60, four exterior modes, opening scale0.01, reference porosity0.001
and intact Biot coefficient0.01. The input explicitly selects beta_s=0
for the matched Wilson–Landis family. This is the same finite energy used
in physical-compliance studies, with its zero-compliance endpoint selected.
The two frozen cohorts have byte-identical material source and header files.

The generator and equation traces are those in
[current-circular-mechanical-preparation.md](current-circular-mechanical-preparation.md).
Pressure is zero. This stage solves unloaded displacement, damage and exterior
modes, without fluid mass or velocity equations. Its exponential initial damage
is a solver guess. Preparation relaxes to equilibrium before irreversible
loading. It does not import the older failed a10 peak state.

The launch controller is `.agent-runtime/run-circular-a10-current-preparation-r1.py`.
It retains the8GiB process address-space limit and6GiB available-memory guard.
The independent consumer is
`.agent-runtime/audit-circular-a10-current-preparation-r1.py`. It requires a
successful execution with the actual rank library, then checks equilibrium,
stored energy, every saved state's sampled pore domain and the native manifest.
No pressure loading is launched by that consumer.

After those gates pass, prepare fresh native opening-control variables with
the accepted residual normalization and quadrature. Verify that preparation
before loading; require initial transfer, loaded work/equilibrium and sampled
admissibility throughout. Critical pressure, modal/domain/spatial/load-step
convergence and comparison with source data remain outstanding. Radius60
preserves the current a5 family's radius/length ratio6; that ratio does not
establish an infinite-domain limit.
