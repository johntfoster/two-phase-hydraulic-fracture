# Foster editorial record

The starting manuscript is preserved in the workspace comparison baseline.
The editorial passes followed the three independent ACCEPT verdicts on scientific
revision 2, snapshot 46f350a2dadebe1c7e87996c64db8bb965e7b34cd595f99a49cfebf8e1271212.
The reviews are simulated AI peer review.

| Pass | Editorial finding and disposition | Check |
| --- | --- | --- |
| 1. Quantity first, then derivative | Connect the reference crack profile to its current gradient, explain the energy normalization from constituent volume to mixture volume, and connect displacement variation to crack-gradient stress. Frame the pressure tangent as an increment at fixed reacted masses. | Rebuilt, reviewed the rendered energy and balance pages, and compared mathematical and numerical content with the accepted scientific snapshot. |
| 2. Flow and power | Motivate the drag and viscosity weights with the intact and damaged limits. Distinguish the selected weights from the entropy restriction, and explain which terms in the viscous power describe transport of traction power and heat generation. | Rebuilt, reviewed the rendered crack-flow pages, and compared content with pass 1. |
| 3. Evidence and conclusions | Separate local constitutive checks, discrete benchmarks and the analytical crack-flow limit. Identify the source of the separable energy and qualify the concluding flow reduction. | Rebuilt, reviewed the rendered verification and conclusion pages, and compared content with pass 2. |

Each comparison checks exact multisets of equation blocks, labels, citation
commands, floats and digit literals. The corresponding invariant records are
included here. The final evidence review requested the more precise term
“skeletal volumetric” for the reference implementation's logarithmic function
of the skeleton Jacobian. The corrected final revision preserves the same math,
notation, and numerical data. All 22 pages were rendered and inspected. The
frozen correction and canonical build render identically page by page.

The local validation runs used the existing MOOSE Python environment. The
matched logarithmic constitutive check, capillary moving-domain power check,
21 fracture-contract checks, and 204 full-constitutive checks passed. The
homogeneous reference reproduced the reported first-order time refinement.
The compiled spatial results are archived verification of the separable
drag-only model.
