# Active model contract — 3 December 2026

The user selected only the revised finite-deformation pressure-coupling damage
law. The active manuscript is rooted at main.tex; its constituent energy is
in sections/constituent_extension.tex, with single-solid derivation in
sections/coupled_theory.tex. The initial accepted single-solid source snapshot
is identified in GOAL.md. The multicomponent parent supplies balance laws and
transfer conventions; old constitutive examples are not alternatives.

Each solid selects its reference G, K, K_s, calibration phi_s0 and intrinsic
reference density. Its specific energy is the reference-mixture energy divided
by phi_s0*rho_bar_s0. The actual contribution uses current reference mass
J*rho_s. Those two weights must never be silently identified when masses change.
Both solids share displacement and damage, while retaining separate fracture
energies. Fluid pressures obey the capillary energy derivatives; both phase
masses are reconstructed and differenced in time separately.

Implementation entry points are moose_app/EQUATION_MAP.md and
validation/theory_traceability.yml. Only ADReferenceDamageEnergy is the active
solid material. Direct small-strain and old logarithmic/separable materials
were retired from compiled source. New benchmark inputs must use this same
material; only the documented flow closure may differ for a matched reference
comparison. The archive and cleanup receipts are under provenance/revision-20261203.
