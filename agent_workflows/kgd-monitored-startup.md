# Monitored first-increment control

The current h0.2 cold control starts with normalized increments of 1e-5.
Its nonlinear residual has decreased to approximately3e-12 against the
unchanged1e-12 absolute tolerance. This observation alone establishes
neither a roundoff floor nor failure. Preserve that producer and its
declared execution guard.

Prepare a distinct time-control experiment at normalized time0.01002.
Both h0.5 and h0.2 cases take one backward-Euler increment from their
own equilibrated zero-pressure states. This is a larger hydraulic load
than the original startup control. It does not replace that history or
establish temporal convergence. The monitored inputs remain unexecuted
until scheduled with their own source and resource checks.

| Object | Equation or role | Configuration and evidence required |
| --- | --- | --- |
| Existing finite material | `eq:ct-constituent-energy`, mineral equilibrium, Piola stress, damage force and phase inventories | Preserve all coefficients, explicit zero damaged-grain compliance and AD derivatives. |
| Existing flow and mass rows | Named Wilson--Landis benchmark specialization and conservative backward-Euler mass balance | Preserve the corrected viscosity, EG pressure, Q2 displacement, source and boundary data. Change only the time-stepper and termination time. |
| Existing damage rows | `eq:ct-irreversibility` | Preserve the previous accepted state as lower bound and all solver tolerances. |
| Framework `VariableResidualNormsDebugOutput` | Observation of the assembled residual by variable | Enable through `Debug/show_var_residual_norms`. This adds output, not an equation or acceptance criterion. Raw damage norms can contain active-constraint forces and must be interpreted with the independent KKT audit. |

The paired controls must pass their own initial-transfer, damage,
complete-history damage, admissibility, mass, work and matrix-storage
checks. If both complete, compare them on the common partition of their
actual rectangular cores. Compare initial equilibria and load increments
separately. Record solver behavior and any failed state without changing
the1e-12 nonlinear or existing physical acceptance thresholds. Subsequent
KGD profiles still require time, mesh and finite-scale verification.
