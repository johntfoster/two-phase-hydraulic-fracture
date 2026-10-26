# Verification matrix

Current evidence categories for the concrete Model I/II witness. A local check,
a PDE operator test, and a scientific acceptance verdict are different results.

| Category | Evidence | Supported claim |
|---|---|---|
| Source provenance | `tools/restore_sources.py`, manifests in `provenance/` | All 970 imported files match preserved source hashes. Byte integrity only. |
| Preliminary algebra | Historical `evidence/contract-local-*` and capillary audit records | Surrogate/local identities, preserved as preparatory evidence. |
| Actual constitutive derivatives | `evidence/full-constitutive-extended-2026-10-26.json` | 204 checks pass; complete derivatives of actual Model I/II at nonunit, nondiagonal F. |
| Local thermodynamics | Same actual-energy evidence; `sections/coupled_theory.tex` | Rate identities at equilibrated local states with flow, reaction and damage; scalar-distension compatibility. |
| Coupled homogeneous reference | `evidence/homogeneous-reference.json` | Independent reaction/damage ODE with compressible fraction equilibrium, energy accounting and first-order backward-Euler refinement. |
| Compiled material/bounds | `moose/material-bounds-evidence.json` and raw outputs | Material derivative integrals match independent reference; active lower damage bound prevents healing. |
| Compiled Jacobian | `moose/compiled-evidence.json` and raw logs | Full 18-row AD/finite-difference comparison in both models. |
| Compiled homogeneous solution | Same compiled evidence and raw CSVs | Agreement with independent backward Euler and total-mass conservation. |
| Spatial operator convergence | Same compiled evidence and manufactured decks | Displacement and damage approach second-order L2 convergence in the stated forced 1D tests. Fluid-mass convergence order is not certified by the fixed-dt sequence. |
| Multidimensional PDE solution | None | Not performed; 3D constitutive derivative checks do not substitute for a multidimensional FE solve. |
| Nonuniform unforced discrete energy | None | Not performed; a continuous theorem, local rate check and forced MMS are not this test. |
| Physical validation | None | Not performed; no material calibration or experiment is claimed. |
| Source fidelity | Independent frozen-candidate audit in progress | No clearance claimed until the report and dispositions are complete. |
| Scientific acceptance | Required three independent verdicts, editorial cycles and fresh review | Pending. |

The implementation equations are mapped in `moose_app/EQUATION_MAP.md`.
Raw data, exact commands, source hashes and toolchain metadata accompany the
compiled evidence. Numerical tolerances belong to the individual checker;
no failed or missing category is promoted by another category's pass.
