# Reduction to the Wilson–Landis poro-enthalpy

Discretization-free check that the finite-deformation damaged poro-energy reduces to the Wilson-Landis poro-enthalpy as eta goes to 0. A SymPy proof confirms ten exact identities. A NumPy/SciPy check solves the mineral equation by bracketed root search, forms stress, fluid content, damage force and microstress by centered differences at eight states, and shows the scaled differences from the linear limit decreasing in proportion to eta (1e-2, 1e-3, 1e-4). Pure Python, no MOOSE.

- **Manuscript:** `sec:reduction-check`; `tab:reduction`
- **Status:** complete
- **Cost:** 1 core, seconds (cheap Python/SymPy)

## Before you start

Build the application once (see [building the application](setup.html)):

```sh
moose_app/build.sh
```

Run every command from the repository root. Commands that start MOOSE use the
repository's conda wrapper, `.agent/shared/skills/setup-moose-conda/scripts/moose_conda_env.sh run --`.

## tab:reduction

Maximum differences between the finite constitutive response and the Wilson-Landis limit over eight states, for eta=1e-2,1e-3,1e-4 (energy/damage force/microstress scaled by eta^2, stress/fluid content by eta).

```sh
python3 validation/reference_model/reduction/proof.py
python3 validation/reference_model/reduction/check.py
```

Outputs: `build/reference-model/reduction/evidence.json`, `build/reference-model/reduction/symbolic.json`, `(table values are hand-typed into sections/s7_verification.tex from evidence.json / check.py stdout)`

## Code revision used for the published result

- none (pure Python; no MOOSE)

Results are reproduced with `moose_app/` as committed. Where the published result
was computed with an earlier source tree, that difference is listed here and the
rerun on `moose_app/` is tracked in [SITE_GOAL.md](https://github.com/johntfoster/two-phase-hydraulic-fracture/blob/main/SITE_GOAL.md).

## Known gaps

- All scripts are untracked (not ignored); outputs are only in git-ignored build/.
- Nothing renders the table automatically; the manuscript numbers are typed by hand.
- The "1.4e-15 or better" intact/compression/objectivity claims match evidence (1.39e-15, 2.2e-16, 7.6e-17).
- Two table entries do not match the recorded evidence when rounded: energy at eta=1e-2 is 0.0516494 in evidence.json (table 5.17e-2), and stress at eta=1e-2 is 0.1464796 (table 1.47e-1). All other entries match to 3 significant figures. Either correct the table or confirm that the evidence comes from a different check.py version (evidence dated 2026-12-04, check.py mtime 2026-12-03, and the recorded sha matches the current check.py).

## Inputs copied into this example

Generated inputs that the drivers write under `.agent-runtime/` are copied into
`examples/constitutive-reduction/inputs/` so that they can be read without running the generators.
