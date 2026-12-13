# Applicable author corrections

GOAL.md, AGENTS.md and author_style_profile.md retain authority. This register
records the corrections relevant to the current KGD figure update; it does
not replace the governing model or the full verification requirements.

| ID | Source and scope | Required treatment | Rejected regression |
| --- | --- | --- | --- |
| C-SCOPE-20261204 | GOAL.md and AGENTS.md,4December scope amendment | One solid skeleton, gas and water; active exposition has no reactions. | Restoring A/B reactions as the active paper. |
| C-EG-Q2 | User discretization instruction and AGENTS.md | EG pressure and saturation, quadratic displacement. A fixed single-water reduction has no independent saturation solve. | Independent upwind production transport or linear displacement substitution. |
| C-BOTH-EV-20261207 | GOAL.md item11 | Stabilize both mobile phases with the accepted-state shared maximum and own-density-weighted opposite artificial volume fluxes. Verify zero saturation gradients and jumps in single-fluid figure inputs. | Treating unequal-density artificial mass fluxes as canceling in pressure. |
| C-WL-FLOW | AGENTS.md scientific authority and GOAL.md | Retain the named published flow correction and zero damaged-grain compliance for matched Wilson--Landis figures, with the same finite solid law. | Substituting a direct small-strain solid or presenting the benchmark closure as the physical intrinsic-shear study. |
| C-WL-LIMIT-20261210 | User clarification,10 December; reaffirmed 11 December 2026 | Require computational recovery in the matched small-strain limit of the finite equations. Finite-deformation runs with physical grain compliance have their own verification. | Requiring every physical finite case to equal Wilson--Landis, or using finite-deformation/grain differences to excuse an unresolved matched-limit discrepancy. |
| C-OPENING | GOAL.md item9 and OPENING_RESOLUTION.md | Identify physical opening and deformed element spacing independently of damage-band width; compare physical-viscosity resolutions. | Calling reference-height displacement traces a verified physical crack opening. |
| C-KGD-CLOSURE-20261211 | User ruling, 11 December 2026 | KGD benchmarks run the paper's own flow closure (fraction-weighted intrinsic Newtonian shear, (1-alpha)^8 drag and alpha^2 shear weights, low-storage calibration) and are compared with analytic and self-similar KGD solutions. A documented sub-element apparent-viscosity correction is acceptable in the viscosity regime. | Benchmarking KGD with the Wilson--Landis flux-gradient shear closure, which would not test this paper's model. |
| C-BRACKETS | author_style_profile.md, Equation layout | Keep each bracketed expression on one rendered line. | Splitting a single bracketed expression over rendered lines. |

For the all-three-target profile update, the input reduction checks preserve
C-EG-Q2, C-BOTH-EV-20261207 and C-WL-FLOW. The figure and caption retain
reference heights and explicitly leave physical opening agreement and
convergence unverified, satisfying C-OPENING. No reaction exposition or
displayed equation changes were introduced. Existing equation numbers are
unchanged. The new manifest and rendered-page inspection record these checks
alongside the preserved figure and source bindings.

The 11 December clarification reaffirms C-WL-LIMIT-20261210. Wilson--Landis
uses a small-strain poroelastic poro-enthalpy with incompressible grains in
the fully damaged material. The physical studies retain finite deformation
and finite grain compliance. Computational recovery requires both the
small-strain limit and the matched grain-compliance endpoint, together with
the recorded flow and boundary specializations, in the same finite material.
Small strain alone does not eliminate finite grain compliance. Differences
outside that matched limit are expected; differences within it remain
verification discrepancies until quantified and resolved. This clarification
changes no constitutive equation or acceptance status.
