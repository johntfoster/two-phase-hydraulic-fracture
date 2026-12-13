# Simulated AI scoped scientific review — derivation and correctness

Snapshot: `hydraulic-small-opening-20261204-r1`.

I reviewed the immutable snapshot only, under `REVIEW_SCOPE.md` and `REPRODUCE.md`, without consulting other reviewer reports. This is a review of the hydraulic scaling and six startup cases, not whole-project acceptance or journal peer review. The full-project goal remains active.

## Integrity and method

SHA256 of the manifest bytes is `2fbe81b895cdc29c3eac1a28715a9075131fcfd0ca03beb40d78b0e5a17a9b2a`, matching the supplied identifier and `snapshot-id.txt`. I independently re-hashed all **421** manifest payloads: **0 missing files, 0 mismatches**. I also checked all **379** entries in the provenance proof's `resolutions` table against their archived objects: **0 missing objects, 0 digest mismatches**. Historical receipt bindings are interpreted through these resolutions, rather than by assuming a current logical path preserves historical bytes.

I read the new sections, surrounding constitutive limit and storage equations, benchmark flow potential, implementation and corrected auditors, evidence receipts and provenance. I extracted Appendix C directly from the included original journal PDF and independently simplified all three multiplier branches with SymPy. I checked the six primary mass/work/admissibility receipts and their agreement with the manuscript and comparison figure receipt. I did not rerun the coupled MOOSE simulations; the review distinguishes inspection of recorded execution/audit evidence from a new simulation reproduction.

## Required changes

None identified within this scoped increment.

## Scientific findings

**D-01 — Hydraulic orders are consistent.** Locations: `sections/wl_hydraulic_scaling.tex:12–35,74–102,109–121`; `sections/coupled_theory.tex:623–668`; `sections/reference_equations.tex:215–244`.

With displacement and pressure of order eta, fluid-content increments are of order eta. The time transformation makes their physical rate order eta^4, matching the flux and source. Permeability of order eta^3 makes Darcy resistance times flux order eta. The apparent viscosity of order eta^-3 makes the flux-gradient and skeleton-rate viscous stresses order eta. Elastic/fracture energy is order eta^2, its physical rate order eta^5, and both pressure-source power and viscous/drag dissipation have that same order. The inverse frozen resistance gives pressure mobility order eta^3 and penalty flux/work orders eta^4/eta^5. Fixed length, smooth admissible histories, constant intrinsic fluid density, positive fixed reference porosity, quasistatics and rate-independent damage are material assumptions, and are stated. The toughness group is invariant since KIc is order eta and the fourth root of Q is order eta. A physical slit provides a separate compatible cubic-law dimensional check.

**D-02 — Appendix-C identity is exact and implemented consistently.** Locations: `sections/wl_hydraulic_scaling.tex:37–72`; journal PDF, Appendix C, Eq. (C.2), printed p. 289; `moose_app/src/materials/ADFractureFluidBalance.C:237–256`.

Writing stretch as 1+eta*c and cutoff stretch as 1+eta*delta, the three cube-root branches reduce exactly to `eta*V = eta+1/delta`, `eta+4*delta/(c^2+4*delta^2)`, and `eta+1/c`. Independent symbolic residuals are zero for all three. The transition joins agree at c=0 and c=2*delta; therefore an O(eta^2) perturbation of the stretch path preserves the stated leading limit, including at branch boundaries. The implementation's opening-based rational expression is algebraically the printed middle branch. The identity is appropriately limited to a linear stretch path, while the actual element path receives an asymptotic statement. The finite-eta correction is retained.

**D-03 — Constitutive and source distinctions are preserved.** Locations: `sections/wl_hydraulic_scaling.tex:31–46,91–95,123–128`; `sections/eg_discretization.tex:262–345,366–395`; `sections/discussion.tex:34–46`.

The finite solid is retained. The benchmark uses a relative-flux-gradient rate potential, its specified printed trace correction and element-aperture-dependent apparent viscosity. The active intrinsic Newtonian potential remains separate. The corner reconstruction is identified as an element estimate rather than an independently measured physical opening. Positive fixed reference porosity and the finite Biot/storage parameters prevent an inference that this family already realizes the ideal zero-porosity, impermeable source specialization. These limits and the outstanding physical-opening study are explicitly qualified.

**D-04 — Row normalization and startup ledgers support the narrow claims.** Locations: `sections/wl_hydraulic_scaling.tex:103–107`; `validation/reference_model/wilson_landis/circular_kgd.py:37–70,151–158`; `validation/reference_model/wilson_landis/verify_circular_kgd_mass.py:128–144`; `validation/reference_model/wilson_landis/verify_circular_kgd_work.py:92–115`; `sections/two_phase_hydraulic_limit_checks.tex:7–58`.

The input generator applies the prescribed physical time, injection, permeability, toughness and cutoff scalings while keeping viscosity fixed. Positive variable-row factors match the stated residual orders and preserve roots. The corrected mass auditor uses `opening_scale`, independently of local quadrature coordinates, to divide rate defects by eta^4 and accumulated mass defects by eta. The work auditor scales against the actual physical powers, with a floor of order eta^5, and separately retains backward-Euler remainders; its gate is a weak-work check rather than an energy-stability theorem.

All six primary mass receipts record exactly two advances and final comparison time 2e-5. Their cell-rate maxima reproduce every table entry, including 1.435984816185329e-8 at eta=.01 against the unchanged 3e-8 gate. The maximum continuous-row defect is 6.842137629308696e-9 and maximum normalized global defect 2.927494334704648e-13. All six work and sampled-admissibility receipts pass. Maximum work defects reproduce the table. The figure receipt's last pressure ratios, .508222 and .507984, and flux ratios, .512647 and .510159, agree with the rounded prose. These are valid startup comparisons under the stated gates; neither the data nor text establishes developed propagation or spatial convergence.

**D-05 — Failed longer histories are correctly excluded.** Locations: `sections/two_phase_hydraulic_limit_checks.tex:75–81`; `validation/evidence/reference-model/circular-kgd-large-start-failed-prefix-admissibility-r1.json`; `validation/evidence/reference-model/circular-kgd-adaptive-start-failed-prefix-admissibility-r1.json`.

Both diagnostic receipts preserve execution exit code 1 and failed admissibility. Their last accepted times are approximately 2.734375e-4 and 2.67447424e-4, short of requested endpoints. They diagnose accepted prefixes of failed executions and do not turn them into completed histories. Exclusion of those fields, without clipping, supports the manuscript's stated restriction.

## Optional notes

**D-N01 — Preserve the sampled nature of admissibility.** Location: `sections/two_phase_hydraulic_limit_checks.tex:27–29`; `validation/reference_model/wilson_landis/verify_circular_kgd_admissibility.py`, module scope. The existing claim is acceptable because it names volume, face and corner reconstructions. These samples do not certify polynomial positivity everywhere within every quadratic cell; retain that distinction in future expanded results.

**D-N02 — Preserve the evidence boundary.** Locations: `sections/wl_hydraulic_scaling.tex:123–128`; `sections/two_phase_hydraulic_limit_checks.tex:56–58`; `GOAL.md`, items 5–9. Developed KGD profiles, full source-figure recovery, gas–water propagation and the physical-opening resolution requirement remain outstanding project gates. Their absence is not a defect in this explicitly limited startup increment.

ACCEPT
