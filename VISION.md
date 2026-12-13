# Capillary two-phase flow and phase-field fracture at finite deformation

The sole active constitutive model is the revised finite-deformation
pressure-coupling damage extension of the reference logarithmic mineral law.
It preserves the intact reference model exactly. In the 5 December amendment,
fully damaged grains retain their mineral compliance in the physical studies.
Zero fully damaged compliance recovers the Wilson–Landis constitutive
small-opening limit. The original single-solid construction is preserved
in the accepted 3 December 2026 reference-model review snapshot.

The active paper has one solid constituent, gas and water. The two pore fluids
retain separate compressible mass balances, capillary pressure work and flow
resistance. The solid carries one motion and one damage field. The user's
4 December 2026 amendment removes chemical production and conversion from
the active paper and replaces the earlier separate A/B scientific scope.
Establish this specialization in the manuscript before adapting implementation
interfaces; keep archived source and review records unchanged.

The verification sequence begins with constitutive, conservation, capillary
and matrix-flow checks, including Buckley--Leverett displacement. Computational
recovery of the complete Wilson--Landis figures in the stated small-opening
limit is required, with KGD opening profiles and pressure/injection curves a
priority. Gas--water fracture studies follow the single-fluid verification.
Include the relevant validation figures, assumptions and quantitative results
in the paper. Use EG pressure and saturation with the pinned entropy-viscosity
method, quadratic displacement and the active intrinsic Newtonian flow closure.
Both mobile phase mass equations use a common frozen entropy viscosity and
opposite artificial volume fluxes with their own density weights.

Older logarithmic degradation, separable examples and direct Wilson–Landis
small-strain materials are archived history. They are not selectable active
models or evidence for the new implementation. The pinned parent mixture
source remains the source of balance laws and transfer conventions, not an
alternative constitutive closure. No source repository is modified.

See GOAL.md for verification, benchmark and acceptance requirements.
