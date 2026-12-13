# Continuous pressure cancellation in the KGD mass audit

The pure-water DG kernel reads `eg_pressure_enrichment_w = pressure_cell`.
Its pressure penalty therefore uses the P0 enrichment jump. The continuous
pressure contributes to the constitutive state and mobility, but has exactly
zero trace jump. The previous independent auditor reconstructed total pressure
on both sides and subtracted it. At large mobility, rounding in that subtraction
produced a false local mass defect.

`audit_kgd_stable_enrichment_mass.py` retains total pressure in the material
and mobility evaluations and uses the direct enrichment jump on facets. It
preserves the original audit bytecode and all acceptance limits. This adapter
is restricted to the checked pure-water input contract. It does not qualify
the two-fluid pressure operator.

`KGD-enrichment-cancellation-controls-r1.json` records 70-digit arithmetic
controls, conservative face pairing and positive penalty work, negative
controls, and checks on two completed histories. The original failing receipt
is preserved. On the completed interval ending at normalized time 0.51002,
the raw local defect is 3.46953e-16; the accumulated trace-roundoff diagnostic
explains it within the corrected residual of 8.08762e-19. Global mass,
continuous mass rows, constitutive averages and the minimum pore fraction
are unchanged.

`audit_kgd_with_constraint_work_r3.py CASE` uses this mass receipt, the signed
seed/damage-constraint work audit, and the unchanged damage, admissibility and
storage checks. It writes a new six-stage summary and distinct work receipts.
Neither a corrected checker nor a passing physical audit establishes KGD
profile agreement, temporal accuracy, mesh convergence or resolved physical
opening flow. Those remain separate gates.
