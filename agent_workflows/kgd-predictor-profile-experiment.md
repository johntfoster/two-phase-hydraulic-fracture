# Independently audited KGD predictor trajectory

The default scale-one predictor increment now passes all six full-history
physical gates at the unchanged thresholds. It required3 Newton updates;
the earlier ordinary starting guess required45 on the same increment.
The strict5e-11 raw-field replication test remains failed because damage
differs by9.90e-9. Pressure, displacement and contour-tip differences are much
smaller and are recorded separately. No exact solver-field equivalence is
claimed and no physical threshold is relaxed.

The completed source is `KGD-main-predictor-one-step-r1`. A fresh decode of
its actual final native checkpoint reproduces all21 solution/scalar groups
exactly. The new, separately tracked trajectory targets normalized volumes
2.51002 and3.51002 to obtain the outstanding length75 profile and the later
pressure/injection curve. It retains the finite material, zero damaged-grain
compliance, printed trace, AppendixB viscosity correction, EG pressure,
quadratic displacement and all physical rows. Each bounded window has a10800s
budget,80 Newton updates, an adaptive target40/window8, maximum normalized
step0.02 and a stop at the first failed solve. The accepted time history is
new; it does not establish temporal convergence or equality to the ordinary
trajectory. The old trajectory remains preserved and independent.

The plan is `KGD-predictor-profiles-r1-plan.json`. Source and recovered fields
must qualify before advancing. Every successful window receives the full
physical suite, then labeled profile/observable renders. The controller uses
explicit exact-prefix damage and signed constraint-work inheritance; their
full-reassembly regression controls cover two144-interval histories. Mass,
domain, raw work and storage still cover the complete target fields. Missing
target profiles and all mesh, time and physical-opening limitations remain
explicit. Canonical manuscript figures are not replaced automatically.

## Tighter bound-window result

The separate trial with `snes_vi_zero_tolerance=1e-12` also converged in3 updates.
Its first controller stopped on an expected literal log string, not a failed
physical solve. A bounded read-only diagnostic inspected the PETSc context on
all four ranks at entry to its inactive-norm routine, before any Newton update,
and verified the value1e-12. This diagnostic intentionally terminates its own
ranks and creates no accepted increment. The parameter's role is defined by
the [version-pinned PETSc VI implementation](https://raw.githubusercontent.com/petsc/petsc/v3.24.4/src/snes/impls/vi/vi.c).

At the independent1e-12 bound-classification window, the inactive damage norm
falls from1.05e-10 for the default predictor to1.37e-14 for the tighter trial.
This passes the predeclared1e-12 precision criterion. Its separate full physical
audits and native-end readback are running. The solved increment is reused;
it is not rerun because the log attestation failed. The original controller
failure and compiler-path diagnostic remain preserved.

## Fine-mesh guard

The ordinary fine continuation reached its10800s guard after accepting one
new increment through normalized volume0.10002. Its requested0.11002 endpoint
is incomplete. Original files, terminal records and the actual native
checkpoint are preserved in the guarded-prefix archive. A zero-advance closure,
fresh native decode and physical audit of the17-state accepted prefix are
running independently. A guarded prefix does not qualify the requested full
trajectory or the published KGD profiles.

These benchmark families use the named legacy comparison shear and apparent
viscosity. They do not qualify the physical-viscosity, finite-grain-compliance
opening gate or gas–water crack propagation.
