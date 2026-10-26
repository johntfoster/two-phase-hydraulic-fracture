# Verification program

The current verification includes actual-energy derivative checks, local
thermodynamic identities, a coupled homogeneous reference, and compiled
one-dimensional plane-strain residual tests. Scientific review remains separate.
The intended minimum evidence covers:

1. Phase and total mass balance with compressible A/B/g/w and reaction stoichiometry.
2. Finite-deformation stress and density derivatives at nonunit J.
3. Phasewise versus common-solid fracture microforces, gradient boundary terms,
   evolving-composition derivatives and irreversible damage dissipation.
4. Zero-damage, zero-reaction, pure-reactant/pure-product, incompressible-limit,
   fixed-composition and single-fluid reductions.
5. Independent residual/Jacobian checks for adapted implementation paths.
6. Coupled spatial/temporal checks appropriate to the claimed implementation.

The new code-to-equation map must precede implementation acceptance. Archived
Talha runs are comparison material, not evidence for changed equations. Local
symbolic identities, coupled solves, convergence and physical validation are
separate evidence categories. No physical validation is presently claimed.

## Current reproduction order

1. Install `requirements-local-checks.txt` in a Python environment.
2. Run `python3 validation/check_full_constitutive.py` and save stdout to a new
   scratch file. Compare complete check records and source hashes with
   `evidence/full-constitutive-extended-2026-10-26.json` (204 checks).
3. Run `python3 validation/homogeneous_reference.py` to reproduce the independent
   reaction/damage reference, its energy identity and time-refinement series.
   The canonical result is `evidence/homogeneous-reference.json`.
4. Follow `moose_app/README.md` to build the new app and run the compiled checks
   in `validation/moose`. These use full phase dynamics, not a selectively
   truncated reacting Darcy equation.
5. Run `python3 validation/plot_homogeneous.py` only when regenerating the figure
   from the unchanged canonical JSON. It records input and output hashes.

The compiled material and Jacobian tests, homogeneous comparison, manufactured
spatial refinement, and active damage-bound tests have distinct artifacts in
`moose/`. Raw output must accompany each compiled evidence record. Preserve the
recorded files when re-running; a new timestamp, output path, or executable
location is reproduction metadata, not an independent scientific result.

The manufactured fields have prescribed loads and boundary values. They test
operators, not a physical open-reservoir ensemble. Spatial second-order evidence
is established for the displacement and damage examples. Fluid-mass errors in
the fixed-time-step study approach a limiting level; no second-order claim is
made for them. No nonuniform unforced discrete energy estimate or physical
validation is claimed.

## Historical full-repository checks

The following preparatory scripts, preservation utility and historical evidence
remain in the complete working repository. They are not shipped or required by
the scientific source supplement. For archive-local commands use SUPPLEMENT.md
and the current reproduction order above.

### Local contract checks

Run `python3 validation/check_fracture_contract.py` with the dependencies in
`validation/requirements-local-checks.txt`. The script checks exact composition
and transported-weight identities, phase-volume fracture normalization,
variable-coefficient microstress boundary work, and finite-difference derivatives
of a dimensionless energy at two nonunit deformation Jacobians. It also re-hashes
the 18 imported parent files. The polynomial derivative surrogates are not
proposed complete elastic constitutive laws.

The first result is `evidence/contract-local-2026-10-26.json`, with 21 passing
checks, source digests, package versions, perturbations and tolerances. These
checks do not establish capillary power consistency, full constitutive
compatibility, a coupled PDE solution, convergence, physical validation, or
scientific acceptance. Preserve this result when making a new evidence snapshot.

### Capillary moving-domain audit reproduction

Run `python3 validation/check_capillary_moving_domain.py` using the same pinned
local-check dependencies. The file is the exact Python block from
`references/notes/capillary-moving-domain-correction.md`. It checks six symbolic
assertion groups for the undamaged neutral isothermal branch: reversible force
sum, free-energy power, total free-plus-kinetic power, the two corrections to
printed thermal power, transfer normalization, and drag dissipation.

The result is `evidence/capillary-moving-domain-reproduction-2026-10-26.json`.
Its six passing groups test one-dimensional constitutive jets with relative
flow and reaction. They do not verify either fracture model, an open-boundary
action ensemble, a PDE solve, convergence, or physical calibration.

The post-integration contract rerun is
`evidence/contract-local-after-audit-integration-2026-10-26.json`. Its 21 check
records match the original result; its contract digest identifies the updated
conventions. Prior evidence remains unchanged. Current categories and pending
requirements are listed in `verification-matrix.md`.

## Raw compiled output conventions

The archived ordinary average postprocessors did not execute at INITIAL. Their
time-zero CSV entries are placeholders, not the prescribed initial masses or
phase fractions. Initial physical data are specified in the input decks and
independent reference. Positive-time entries contain solved averages. The
reported compiled mass defect is an endpoint statistic. Existing raw records
are preserved unchanged; whole-history readers must exclude those placeholder
entries rather than interpreting them as zero-mass physical states.
