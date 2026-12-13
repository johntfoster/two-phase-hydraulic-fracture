# Scoped simulated AI scientific review — exposition, notation and claims

Snapshot ID: `2fbe81b895cdc29c3eac1a28715a9075131fcfd0ca03beb40d78b0e5a17a9b2a`.

This review concerns only the hydraulic small-opening increment defined in the immutable `snapshot/REVIEW_SCOPE.md` and `snapshot/REPRODUCE.md`. It is a simulated AI review, not journal acceptance or full-project acceptance. No other reviewer reports were consulted. No manuscript, code, evidence or snapshot files were changed.

## Integrity and inspection

I independently computed SHA-256 of the manifest bytes and obtained the ID above, identical to `snapshot-id.txt` and the assigned ID. I re-hashed **all 421 manifest payloads**: **0 missing files and 0 hash mismatches**. I also checked all **379 archived resolutions** in `snapshot/provenance/hydraulic-small-opening-coupled-six-scale-20261204-r1.json` against their recorded SHA-256 values: **0 missing objects and 0 mismatches**. Historical execution bindings were interpreted using these archived versions, rather than assuming that a current logical filename identifies the executed historical bytes.

The review used immutable manuscript sources, the retained numerical receipts and comparison/plot scripts, and the journal PDF. I inspected rendered manuscript pages 18, 20, 21 and 35–37, including Table 2, Figure 3, the conclusion paragraph and Appendix C.6. I also inspected journal page 289 containing Eq. (C.2). The new displays fit and retain each bracketed expression on one rendered line. Table and figure labels are legible; the caption identifies the compared fields and finite-scale pairs.

## Required changes

None identified within the assigned increment.

## Assessment with stable references

- **EX-01 — Scaling and local definitions are consistent.** `sections/wl_hydraulic_scaling.tex:4–46,74–121` states the single incompressible fluid, fixed physical dynamic viscosity, full-crack volume rate per out-of-plane length, hatted comparison history and finite solid. The displacement, pressure, time, injection, permeability, fracture-energy and cutoff orders give storage and flux divergence of order eta^4, force order eta, energy order eta^2 and power order eta^5. The fixed positive reference porosity and smooth admissible-family assumptions are explicit at lines 91–95. Positive residual row factors are distinguished from a physical model change at lines 103–107. The toughness ratio is dimensionless with Q having dimensions length squared per time, and its invariance follows from toughness proportional to eta and Q proportional to eta^4.

- **EX-02 — The published multiplier and intrinsic closure remain distinct.** `sections/wl_hydraulic_scaling.tex:34–72,123–128` identifies the named relative-flux-gradient comparison and its retained apparent viscosity. Substituting lambda_n = 1 + eta c and lambda_c = 1 + eta delta-hat into the journal's Eq. (C.2) gives the stated cube-root identity in each branch, including the smooth middle branch. The physical viscosity remains fixed while the apparent viscosity grows at order eta^-3. The coefficient c is explicitly an element stretch estimate, not measured aperture. The closing qualification correctly leaves the active intrinsic Newtonian physical-opening study outstanding.

- **EX-03 — Table 2 and Figure 3 support the stated limited claims.** `sections/two_phase_hydraulic_limit_checks.tex:7–71` reports six scales, independently equilibrated initial states and two accepted advances at matched comparison times. All six tabulated mass and work maxima agree with the retained primary receipts to the printed precision. The continuous-row and global maxima also agree. The Figure 3 series agree with the comparison and plot receipts; the last pressure ratios round to 0.508 and 0.508, and the flux ratios to 0.513 and 0.510. The comparison constructs total pressure from continuous corner traces plus the cell enrichment. Panel (a) uses the injection-induced displacement increment, as its caption states; it is not presented as measured crack opening. The caption, adjacent discussion and appendix consistently limit this evidence to startup behavior on the fixed mesh.

- **EX-04 — Failure disclosure and conclusion preserve claim integrity.** `sections/two_phase_hydraulic_limit_checks.tex:75–81` agrees with the two failed-prefix receipts: both executions exited 1 and missed their requested endpoints; accepted saved states include negative corner pore fractions, with the minimum rounding to -3.30e-4. These histories are excluded, with no claimed physical threshold or clipping. `sections/discussion.tex:33–44` states the observed startup result and preserves the outstanding developed KGD, pressure/injection, gas–water and physical-opening requirements. It does not claim completion of all published figures, propagation, GOAL item 9, Foster cycles or final full-manuscript acceptance.

## Optional note

- **EX-O01 — Make the benchmark unit convention easier to locate.** `sections/two_phase_hydraulic_limit_checks.tex:12–17` gives viscosity “in the fixed benchmark units.” A short reference to the adopted pressure, length and time normalization would make these numerical data more convenient for readers reproducing the table without consulting the supplement. This does not alter the internally consistent scaling or the scoped scientific assessment.

ACCEPT
