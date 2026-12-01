# Presentation revision and disposition

The initial and final reports are simulated AI peer reviews. Each verdict
applies only to the snapshot named in its report.

## Scientific round

| Report | Finding | Disposition |
| --- | --- | --- |
| Initial derivation, exposition, and evidence | The abstract attributed irreversibility to the variational and thermodynamic restrictions. | The abstract now distinguishes the derived microforce balance from the dissipative law that imposes irreversibility. |
| Initial derivation and exposition | Relocation to the appendices put some definitions after their first use. | The main text identifies the volume multiplier, gravity, interphase forces, and reference microtraction and normal alongside the equations. |
| Initial evidence | In the homogeneous benchmark, the absence of transport depends on the phase velocities. | The verification section states that all phase velocities are set to zero. |
| Initial exposition, optional | Identify the separable benchmark energy. | The verification section points to the defining energy implementation. |

The corrected scientific round is archived in
../presentation-20261124-scientific-r2. Its three reviewers returned ACCEPT.

## Foster editorial passes

1. The energetics and balance passages now connect phase volume to mixture
   storage, skeleton displacement to crack-gradient stress, and the
   mineral-volume response to the incremental pressure tangent. Appendix A
   introduces the transported mass before the variational statement.
2. The flow section now moves from physical mechanisms to shear weights,
   then to rate derivatives and viscous heating. It identifies the weights
   as a constitutive choice and describes the phase-fraction gradient work
   alongside the velocity-gradient work.
3. The verification opening identifies which tests apply to each energy
   and to the crack-flow law. The conclusion connects the numerical
   evidence and analytic limits to their respective assumptions.

Each pass was rebuilt and the affected pages inspected. Each retained the
same 66 displayed equation environments, 87 labels, 13 citation commands,
three table or figure environments, and 571 digit literals as the corrected
scientific round. The macro file and bibliography are byte-identical. The
three per-pass inventories accompany this record.

## Final-round dispositions

| Report | Finding | Disposition |
| --- | --- | --- |
| First final evidence review, FE-01 | The separable energy's log-J term was described as solid distension. | The verification section now names it as the skeletal volumetric term, separate from the intrinsic-density term. |
| First final exposition review, optional | Name the conditions of the Stokes and parallel-plate limits in the conclusion. | The conclusion specifies fully damaged single-fluid flow, incompressible source-free creeping conditions, and a stationary no-slip channel. |

The implementation equation map and the constituent contract point to the
main text and appendices using the existing labels. No implementation
equations, code, or numerical results changed.

## Verification

The final PDF builds with latexmk using LuaLaTeX and has no undefined
citations or references. All 22 pages were rendered and inspected.
The final wording corrections change rendered pages 12 and 15.

The matched Biot checker passed. The capillary accounting check completed.
The general fracture and constitutive scripts passed 21 and 204 checks,
respectively. The homogeneous ODE replay reproduced the reported time
refinement. Compiled MOOSE results are the recorded runs for the separable
drag-only law.
