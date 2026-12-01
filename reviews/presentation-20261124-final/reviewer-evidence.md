# Independent simulated final review — numerical evidence and claim scope

Snapshot: 5eee1aa683b1f1ec02b8a38019162ddf61f79277a119f9f501b5a40e050a9fa1.

The SHA-256 of the manifest matches the snapshot identifier. All 140 payloads match that manifest, and all 18 pinned parent files match the parent provenance manifest. The 28 recorded evidence, source, and raw-output hashes in the constituent-scope evidence record also match. The 66 numbered math blocks, 3 figure and table blocks, 75 equation and float labels, and 13 citation commands match the pre-rewrite baseline.

## Required finding

- **FE-01**, Section 7.2, opening paragraph, `sections/verification.tex:35–40`. The new description calls a term in the separable energy “distension.” In the model cited there, `validation/fracture_constitutive.py:70–78` evaluates the skeletal volumetric term as a quadratic function of log J, independently of intrinsic density. Section 2 and the controlling parent's solid-distension decomposition distinguish the skeleton volume ratio J from the solid distension. Describe the separable model as using “separate skeletal volumetric and intrinsic-density terms.” This is a prose clarification and requires no change to the model or verification results.

## Evidence reviewed

The frozen matched Biot checker passed, including the intact limit and tensor pressure tangent. The full local checker replayed 204 historical checks. The selected evidence supports the paper's counts of 82 constituent checks and 37 shared checks. The homogeneous replay agrees to the reported precision, including the energy-ledger defect and observed refinement orders. The statement attributing the absence of spatial transport to the stipulated zero phase velocities is correct.

The prescribed-deformation homogeneous test, compiled Jacobian and bounds checks, and one-dimensional manufactured-solution results are assigned to the separable drag-only example. The compiled figures agree with the frozen archived records. The paper limits its claims about the logarithmic law to local constitutive checks and gives the crack-flow result as an analytic power and single-fluid limit. The crack-flow and logarithmic tests make no spatial viscous or physical-validation claim.

MINOR REVISION
