# Matched loading histories and transverse damage profiles

The early coarse/fine comparison must use the same accepted normalized time
history, the same application library, and the same material and boundary
data. The active coarse replay targets0.09002. Its comparison owner requires
all six original physical audits before comparing pressure, tip indicators
and fracture energy with the existing fine history.

The follow-up owner is
`.agent-runtime/queue-KGD-matched-mesh-damage-wakes-r1.py`. It waits for the
verified comparison process to finish and requires its successful bound
receipt. It then runs the existing
`compare_matched_kgd_damage_wakes_r1.py` on CPU14. It starts no MOOSE solve,
repeats no failed increment and changes no manuscript figure.

At fractions0.1,0.25,0.5,0.75 and0.9 of each measured half-damage tip,
the measurement records transverse damage, damage threshold widths,
deformed normal element spacing and deformed chord length. The widths and
element spacings remain separate quantities. These are matched apparent-
viscosity benchmark fields; they identify no physical crack walls and do
not satisfy the physical-viscosity opening gate in GOAL.md item9.

Inspect `KGD-matched-mesh-damage-wakes-r1.json` and its owner receipt in
`validation/evidence/reference-model/` after completion. Interpret them
together with `KGD-matched-mesh-comparison-r1.json`. Two meshes at one early
stage establish neither a convergence rate nor the cause of the published
pressure discrepancy. A capped or failed prerequisite stops this follow-up
for inspection and must not be relabeled as a completed mesh comparison.

The10December live observation is
`KGD-active-mesh-and-profile-observation-r1.json` in the same evidence
directory. It records actual MPI ranks, process birth times, mapped library
hashes and immutable log snapshots. Its new saved states are not qualified
by observation alone. All208 canonical manuscript bindings matched at that
checkpoint; the current paper remains a74-page intermediate build with15
figures and outstanding KGD, physical-opening and final review conditions.
