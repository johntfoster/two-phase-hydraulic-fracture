# Active verification matrix

> **Cleanup, 13 December 2026.** Runs, runbooks and scripts from retired code paths and from the opening-resolution, matched Wilson–Landis KGD, grain-compliance and figure-recovery studies were removed from the working tree. Entries below that cite them are kept as history; the files remain in git history at commit `09e8e77`, and `notes/development-history.md` summarizes what each study tried and why it was replaced. Current reproduction recipes are in `examples/`.

## Current checkpoint, 11 December 2026

The current working manuscript has 79 pages and 16 figure placements, bound
by [the viscosity-target50 manuscript manifest](evidence/reference-model/KGD-viscosity-target50-r1-manuscript.json).
Its direct bindings pass. The fixed-state intrinsic-flow verification is included
on page 78. The coupled quadrature result is included on page73.
Figure15 now includes viscosity targets25 and50; all other figure artifacts and existing equation numbers are unchanged.
Figure16 now includes44 qualified pressure observations through0.47143449;
Figure14 retains its qualified fine target25 profile.
The four early matched-history pressure comparisons remain in Table 19 on page 72.
The full coarse toughness history and its unresolved pressure discrepancy are retained.
Historical build links in later entries
identify their recorded snapshots. Each calculation retains its own boundary,
material and verification scope. The KGD six-check suite uses the
[recorded constraint-work extension](reference_model/wilson_landis/audit_kgd_with_constraint_work_r3.py).
It includes endpoint damage-constraint work at the recorded tolerance.
Raw short-run work failures remain separate and preserved; passing this suite
does not relabel those raw reports as passed.

Matched Wilson–Landis recovery uses the same finite material in its small-strain
limit, the explicit zero fully damaged grain compliance, and matched flow and
boundary choices. Physical finite-deformation studies retain mineral compliance
and are assessed separately. Those physical differences do not explain an
unresolved discrepancy in the matched computational limit.

| Gate and category | Current evidence | Scope and outstanding requirement |
| --- | --- | --- |
| Held-field constitutive reduction; analytical diagnostic | [Damage coefficients and Q1 test vectors](evidence/reference-model/KGD-held-field-damage-force-limit-appendix-inheritance-r1.json) and [measured kinematics](evidence/reference-model/KGD-measured-small-strain-kinematics-r1.json) | Three qualified saved states; local derivative controls pass. The late full-vector difference is 0.0278034%. Reaction nodes are included. This supplies no bound on coupled pressure error. |
| Joint small-opening path; analytical diagnostic | [Damage energy](evidence/reference-model/KGD-joint-path-energy-through0p51002-r1.json) and [loaded width](evidence/reference-model/KGD-joint-path-damage-width-through0p51002-r1.json) | At matched volume 0.51002 and loading history, the energy ratios remain 1.180517694 and 1.180521948 as the opening parameter halves. Porosity and storage also change; isolated strain convergence and a mesh cause are unverified. |
| KGD propagation; coupled comparison and convergence | [Full toughness-range qualification](evidence/reference-model/KGD-full-toughness-range-qualified-r1.json) and [input-level reduction](evidence/reference-model/KGD-full-toughness-range-input-reduction-r1.json) | All 227 saved states through volume 3.51002 pass six physical checks and fresh native readback. The last accepted state inside the extracted published pressure range is at 3.48779714; pressure is 8.04% above the midpoint and outside its stroke. All three target displacement profiles are unchanged. This is the explicit-zero-compliance, named Wilson–Landis flux-gradient benchmark option with the published apparent-viscosity correction. It does not verify physical intrinsic-shear propagation. Only target 25 is available for the viscosity regime. Agreement and later mesh/time convergence remain open. |
| Early matched-history mesh comparison; spatial sensitivity | [Pressure and energy](evidence/reference-model/KGD-matched-mesh-comparison-r2.json) and [damage wakes and actual spacing](evidence/reference-model/KGD-matched-mesh-damage-wakes-r2.json) | Both meshes pass their six physical checks at identical accepted times through volume 0.09002. Refining h from 0.5 to 0.2 lowers pressure by 7.52388% and changes the half-damage length by +0.0775909%. Stored energy per contour length divided by nominal Gc decreases from 1.11646 to 1.06338. Damage widths and deformed cell spacing are measured separately. Two early meshes supply no convergence rate, late-gap explanation or physical-opening qualification. |
| Later matched-history mesh comparison; spatial sensitivity | [Pressure and energy through volume 0.15002](evidence/reference-model/KGD-matched-mesh-comparison-through0p15002-r1.json), [damage wakes](evidence/reference-model/KGD-matched-mesh-damage-wakes-through0p15002-r1.json), and [two-stage summary](evidence/reference-model/KGD-matched-mesh-two-stage-summary-r1.json) | Both histories pass the six physical checks and endpoint native readback. With identical accepted times, refinement lowers pressure by 7.78929% and increases half-damage length by 0.667624%. Stored energy per contour length divided by nominal Gc decreases from 1.13627 to 1.06754. The fine predictor differs after volume 0.10002; this is a matched-time spatial sensitivity comparison, not an isolated solver comparison. Neither a convergence rate nor the cause of the late pressure gap is established. |
| Third matched-history mesh comparison; spatial sensitivity | [Pressure and energy through volume 0.212743](evidence/reference-model/KGD-matched-mesh-comparison-through0p212743-r1.json), [three-stage summary](evidence/reference-model/KGD-matched-mesh-three-stage-summary-r1.json) and [published-pressure comparison](evidence/reference-model/KGD-matched-mesh-published-pressure-three-stage-r1.json) | Both histories pass the six physical checks and native readback. Refinement lowers pressure by 7.90221% and increases half-damage length by 1.03247%. The fine pressure is 1.71021% below the published midpoint and inside its extracted stroke; the coarse pressure is 6.72329% above it. Improvement is not monotonic across all three early stages. Late mesh convergence and the cause of the full-range pressure gap remain unverified. |
| Field-based four-rank checkpoint conversion; implementation | [Qualified known-step control](evidence/reference-model/KGD-field-based-four-rank-conversion-qualified-r1.json) and [method and scope](../agent_workflows/KGD-field-conversion-qualification.md) | The actual single-water replay passes the six physical checks and exact canonical four-rank native readback. Independent initial DOFs and all target fields are exact. Two interpolated initial damage outputs differ by one ULP; the original strict comparison failure is preserved. The initial-state auditor now selects the verified loaded source state without changing physical arithmetic or tolerances. Native rank-count checking remains enabled. The ordinary four-rank overlap also passes the physical checks and exact native replay; its solve takes 1100.45 s versus 1947.15 s on two ranks. Maximum relative qx/qy differences are 9.86e-9/4.28e-9. The first output failure and its corrected preseed control remain preserved. Production transfer awaits the latest accepted source prefix; gas–water history transfer is not qualified. |
| Accepted native histories; implementation and physical ledgers | [Main 211-state qualification](evidence/reference-model/KGD-main-profile-accepted-prefix-r1-owner-execution.json) and [fine 22-state qualification](evidence/reference-model/KGD-fine-profile-accepted-prefix-r1-owner-execution.json) | All six physical audits and exact independent native readback pass through volumes 3.207797136 and 0.141055156, respectively. Original wall-capped requested endpoints retain their failed execution records. Conditional continuations use the qualified checkpoints; no unfinished increment is accepted. These histories alone establish no mesh convergence. |
| Maintained-app native transfer; implementation | [Physical-water overlap qualification](evidence/reference-model/localwell-moving-water-maintained-overlap-r1-native-qualified-r1.json) | The existing 0.95–1 s interval passes endpoint/gauge parity and the original independent mass, pore-domain, damage and work gates. It retains physical grain compliance and viscosity. It adds no new propagation stage or opening-resolution result. |
| Moving-exterior normal refinement; static prerequisites | [First nested equilibrium](evidence/reference-model/moving-water-normal14-traction-free-preparation-r3-equilibrium-r1.json), [second equilibrium](evidence/reference-model/moving-water-normal106-traction-free-preparation-r1-equilibrium-r1.json) and [second domain check](evidence/reference-model/moving-water-normal106-traction-free-preparation-r1-domain-r1.json) | The 3,552-, 12,384- and [30,048-element preparations](evidence/reference-model/moving-water-normal-bridge3-traction-free-preparation-r1-equilibrium-r1.json) pass independent equilibrium and sampled-domain gates with physical grain compliance and water viscosity. Their exterior is traction-free with rigid pins, matching the moving-water case. Earlier clamped preparations are distinct. The exact 65,376-element equilibrium remains unqualified after bounded coupled solver tests. The second full damage/mechanics sweep passes force balance but fails damage KKT at 0.005901 versus the unchanged 0.0001 gate; static results establish no propagation or achieved current-opening element count. |
| Coupled static energy path; numerical diagnostic | [Second-sweep disposition](evidence/reference-model/moving-water-second-static-sweep-disposition-r1.json), [curvature](evidence/reference-model/moving-water-static-coupled-sweep-curvature-r2.json) and [damage-force signs](evidence/reference-model/moving-water-second-sweep-damage-sign-r1.json) | On the unchanged 65,376-element mesh, a second sweep lowers energy but increases the damage residual by 24.06%. Three difference steps give negative coupled-path midpoint curvature near -2.48073e-7, with endpoint energies reproduced at roundoff. Growth force remains 0.005901 in the original normalization; imposing an initial no-healing history would not remove the failure. These unqualified fixed-pressure states certify neither a Hessian nor closed-mass flow instability. Full physical preparation remains open. |
| Viscosity-regime library compatibility; implementation diagnostic | [Same-rank canonical native readback](evidence/reference-model/KGD-low-storage-viscosity-canonical-native-r1.json) | The canonical app decodes the qualified 75-state source checkpoint through volume 1.31002 with exact solution fields and scalars, keeping one MPI rank. This tests state compatibility only. An ordinary advance and its physical checks are required before replacing the running viscosity app. |
| Exact audit-prefix reuse; implementation control | [Two full-result comparisons](evidence/reference-model/KGD-inherited-raw-work-two-history-qualification-r1.json) | Every original physical raw-work result field is reproduced exactly on fine 18-state and coarse 211-state histories, including the raw failed rows and all exterior checks. Previously audited intervals are retained only after exact field and mass-power prefix equality. The running production audit suites remain unchanged. |
| Fine reference prefix; physical qualification | [Closed 30-state prefix](evidence/reference-model/KGD-fine-third-window-prefix-r1-owner-execution.json) | All saved states through normalized volume 0.2727430834960937 pass the six physical checks and exact two-rank native readback. The unfinished increment at the previous wall cap is excluded. This extends the qualified history, not the demonstrated mesh-convergence range. |
| Fine pressure and kinematics at volume 0.272743; matched-limit diagnostic | [Audited endpoint](evidence/reference-model/KGD-fine-through0p272743-qualified-pressure-and-kinematics-r1.json) and [all-cell sampled kinematics](evidence/reference-model/KGD-fine-through0p272743-measured-kinematics-r1.json) | At normalized volume 0.272743, the qualified fine mesh gives p/sigma0=0.140353893 versus the published stroke midpoint 0.142334743, or -1.39168%, inside its graphical outline. The maximum sampled Frobenius norm of F-I is 5.32885e-4; the maximum quadratic strain correction divided by the maximum linear strain is 0.0266442%. This is the same zero-damaged-compliance benchmark with the published flow correction. Small measured kinematic corrections do not bound coupled pressure error; broad startup stroke footprints do not define resolved midpoint data. The new matched coarse comparison and later mesh/time convergence remain outstanding. |
| Latest four-rank transfer and continuation; execution control | [Qualified conversion](evidence/reference-model/KGD-latest-four-rank-conversion-r1-owner-execution.json) and [ordinary continuation input](evidence/reference-model/KGD-fine-four-rank-forward-to0p51002-r1-input.json) | Independent initial DOFs and scalars and every final field array are exact. Four initial interpolated damage values differ by one ULP, at most 5.30e-23; that strict output comparison remains failed and preserved. The six physical checks and exact canonical native readback pass. Ordinary four-rank propagation toward volume 0.51002 has started with the original tolerances. Its first new interval is qualified separately below. Subsequent intervals still require physical audits; the requested window and full KGD agreement remain incomplete. |
| Unloaded profile reference; observable control | [Full and partial-history controls](evidence/reference-model/KGD-unloaded-profile-reference-controls-r1.json) | The explicit unloaded-reference extractor reproduces every existing full-history result and the converted history's endpoint traces exactly. Subtracting the converted file's loaded initial state instead would bias comparison uy by up to 0.00465173. Native output history remains separate from a plotting history. This control identifies no physical crack surface and establishes no additional KGD agreement. |
| Static damage-update parity; diagnostic | [Reflection decomposition](evidence/reference-model/moving-water-static-damage-sweep-symmetry-r1.json) | The failing second-sweep update is even under both midpoint reflections. Odd squared-L2 fractions are below 2.69e-20. Symmetry reduction therefore would not remove this observed update. The 65,376-element preparation and physical opening range remain unqualified. |
| Partial-history continuation and coverage; implementation controls | [Native input, clock and range controls](evidence/reference-model/KGD-partial-history-and-native-window-controls-r1.json) | The three-state partial native history retains its actual counter and separate unloaded reference. The later-window input passes MOOSE syntax, with the qualified16-ULP endpoint-clock rule and original nonlinear/physical tolerances. A real227-state full history and its205-state late subset share the same final volume; only the full history covers the published abscissa interval. New observable reporting checks both ends. No future advance is qualified by these controls. |
| Backtracking at the later fine step; bounded numerical diagnostic | [Physically qualified control](evidence/reference-model/KGD-late-line-order-control-r2-owner-execution.json), [strict comparison](evidence/reference-model/KGD-late-backtracking-qualified-step-comparison-r1.json) and [difference localization](evidence/reference-model/KGD-late-backtracking-strict-field-tail-diagnostic-r1.json) | Both methods pass the six checks and exact native decoding at volume 0.292743. Order1 backtracking takes16 Newton updates, compared with28 for the default interval. The5e-11 whole-field gate remains failed: maximum damage difference8.35e-9 at reference x=36.9821, ahead of the20.0819 half-damage tip. The maximum at or behind that tip is3.16e-11. Pressure differs by2.74e-18, displacement by at most6.60e-14. Endpoint clocks differ by5.82e-11 in physical time within the qualified clock bound. No production promotion or isolated runtime speedup is established. |
| Fourth matched mesh stage; spatial sensitivity | [Four-stage summary](evidence/reference-model/KGD-matched-mesh-four-stage-summary-r1.json), [published pressure comparison](evidence/reference-model/KGD-matched-mesh-published-pressure-four-stage-r1.json) and [full comparison owner](evidence/reference-model/KGD-matched-mesh-through0p272743-r1-owner-execution.json) | At volume 0.272743, refinement from h/ell0=0.5 to 0.2 lowers pressure from 0.152411925 to 0.140353893, or 7.91148%, and increases the reference half-damage length by 1.36662%. The stored-energy ratio decreases from 1.15917409 to 1.07306634. Both histories pass the six checks and native readback. Coarse/fine pressures differ from the published midpoint by +7.07992%/-1.39168%; the fine value is within its graphical line width. The first three comparison records are exactly preserved. Later convergence and cause attribution remain open. |
| Fine accepted interval while production continues; physical qualification | [Snapshot closure and six checks](evidence/reference-model/KGD-first-four-rank-prefix-qualification-r1-owner-execution.json) and [qualified pressure history](evidence/reference-model/KGD-fine-qualified-pressure-history-through0p292743-r1.json) | The fine interval through volume 0.292743 converged in 28 updates and now passes the six checks and fresh exact four-rank native decoding. Its immutable three-state loaded prefix was copied while the original producer continued, without interruption. The curated pressure history has 31 accepted points from zero, with two exact shared records; this is an analysis artifact, not a native recovery seed. Later increments toward0.51002 remain under verification. |
| Second fine accepted interval while production continues; physical qualification | [Four-state snapshot closure and six checks](evidence/reference-model/KGD-second-four-rank-prefix-qualification-r1-owner-execution.json) and [qualified pressure history](evidence/reference-model/KGD-fine-qualified-pressure-history-through0p312743-r1.json) | The fine interval through volume 0.312743 converged in 34 updates and passes all six checks and fresh exact four-rank native decoding. The immutable loaded native prefix has four saved states and counter0003. The separate pressure analysis retains32 accepted points from zero with exact shared pressures. Its final normalized pressure is0.134034423, about1.27716% below the published midpoint and within its graphical line width. The producer continues unchanged; full pressure-range, profile and convergence recovery remain outstanding. |
| Fourth fine accepted interval while production continues; physical qualification | [Six-state snapshot closure and checks](evidence/reference-model/KGD-fourth-four-rank-prefix-qualification-r1-owner-execution.json) and [qualified pressure history](evidence/reference-model/KGD-fine-qualified-pressure-history-through0p352743-r1.json) | The fine interval through volume0.352743 converged in18 Newton updates. The six-check suite, including endpoint damage-constraint work, and exact native decoding pass. The loaded native prefix has six states and counter0005; the separate pressure analysis contains34 accepted points from zero. Final normalized pressure0.128715531 is1.15272% below the digitized published midpoint and within its line width. The reference half-damage tip is22.6031. Fine25/50/75 profiles and full pressure-range and convergence recovery remain outstanding. Its producer continued during capture and has since reached its declared wall cap; see the recovery row. |
| Fifth fine accepted interval; physical qualification | [Completed qualification and preserved analysis failure](evidence/reference-model/KGD-fifth-four-rank-prefix-qualification-r1-completion.json) and [qualified pressure history](evidence/reference-model/KGD-fine-qualified-pressure-history-through0p372743-r1.json) | The fine interval through volume 0.372743 converged in 14 Newton updates. All six checks, including endpoint damage-constraint work, and exact native decoding pass. The native loaded prefix has seven states and counter0006; the pressure analysis has 35 accepted points from zero. Endpoint normalized pressure 0.126351619 is 1.10149% below the digitized midpoint and within its line width. The half-damage tip is 23.4111; fine25/50/75 profiles and full-range convergence remain outstanding. The original pipeline failed only at its final analysis join; corrected report inputs complete that stage without rerunning or relabeling the original receipt. |
| Fine KGD native recovery after the bounded window; execution control | [Terminal-source certificate](evidence/reference-model/KGD-fine-terminal-source-recovery-r1.json), [prepared recovery](evidence/reference-model/KGD-fine-four-rank-cutback-recovery-to0p51002-r1-input.json), and [exact new-input native check](evidence/reference-model/KGD-fine-cutback-recovery-input-zero-r1.json) | The four-hour producer ended at exit124; its seven saved states equal the qualified prefix exactly and its former MPI workers are gone. The rejected 0.02 increment and unfinished 0.01 retry are preserved. Recovery uses the accepted counter0006 and an initial0.01 increment, with all 21 compared solution fields/scalars reproduced exactly before advancing. The same finite material, physical rows, nonlinear tolerances and later adaptive controls are retained. Four verified ranks are now advancing toward0.51002; no new accepted state or convergence bound follows from restart. Later windows wait for this entire window's six checks and native decoding. |
| First accepted cutback-recovery increment; physical qualification | [Eight-state qualification](evidence/reference-model/KGD-first-cutback-recovery-prefix-qualification-r1-owner-execution.json), [qualified observations](evidence/reference-model/KGD-fine-first-cutback-recovery-accepted-prefix-r1-qualified-observables-r1.json) and [pressure history](evidence/reference-model/KGD-fine-qualified-pressure-history-through0p382743-r1.json) | The increment to volume0.382743 converged in16 Newton updates, residual8.226e-14. All six constraint-work-suite checks and exact native decoding pass. Its loaded native history has eight states and counter0007; the pressure analysis has36 accepted records from zero. Endpoint pressure0.125233088 is1.08505% below the digitized midpoint, within its line width. Half-damage tip23.8091 remains below the first target25. Fine25/50/75 profiles, full-range recovery and convergence remain open. |
| Second recovered fine accepted interval; physical qualification | [Snapshot and six-check qualification](evidence/reference-model/KGD-second-cutback-recovery-prefix-qualification-r1-owner-execution.json), [pressure and reference-height profiles](evidence/reference-model/KGD-fine-second-cutback-recovery-accepted-prefix-r1-qualified-observables-r1.json) and [complete pressure analysis](evidence/reference-model/KGD-fine-qualified-pressure-history-through0p395243-r1.json) | The fine interval through volume0.395243 converged in29 updates at residual8.023982e-14. All six checks, including endpoint damage-constraint work, and exact native decoding pass. The immutable loaded prefix contains nine states and actual native counter0008;37 accepted pressure observations from zero remain a separate analysis artifact. Endpoint normalized pressure0.123894599 is1.07242% below the digitized midpoint and within its graphical line width. The reference half-damage tip24.3042 has not reached target25. Fine25/50/75 profiles, full-range recovery, time/mesh convergence and physical opening resolution remain outstanding. |
| KGD temporal sensitivity; qualified short interval | [All three histories](evidence/reference-model/KGD-coarse-temporal-recovered-qualified-histories-r1.json), [corrected comparison](evidence/reference-model/KGD-coarse-temporal-refinement-recovered-comparison-r2.json), and [preserved serialization failure](evidence/reference-model/KGD-temporal-report-serialization-failure-r1.json) | Increments0.02,0.01 and0.005 reach the same0.292743 endpoint from0.272743; all six checks and explicit native replays pass. The two finest give relative pressure, half-damage length and maximum trace differences9.50e-9,4.40e-9 and6.96e-9. This bounds sensitivity only on this short coarse interval, not late or fine-mesh errors or asymptotic order. The original owner remains failed because its report could not serialize a NumPy boolean; the new report changes serialization only and reruns no solves. |
| Third fine accepted interval while production continues; physical qualification | [Five-state snapshot closure and six checks](evidence/reference-model/KGD-third-four-rank-prefix-qualification-r1-owner-execution.json) and [qualified pressure history](evidence/reference-model/KGD-fine-qualified-pressure-history-through0p332743-r1.json) | The fine interval through volume 0.332743 converged in14 updates and passes all six checks and exact four-rank native decoding. Its loaded native prefix has five states and counter0004; the separate pressure analysis retains33 accepted points from zero. Final normalized pressure is0.131267017, or1.19934% below the digitized published midpoint and within its line width. The reference half-damage tip is21.7807; the fine25/50/75 target profiles and complete pressure range remain outstanding. The default producer continues unchanged. |
| Shared-step comparator; implementation control | [Known two-/four-rank increment](evidence/reference-model/KGD-partial-step-comparator-known-MPI-control-r1.json) | Both source histories pass the six physical checks and native decoding. The comparator retains the5e-11 full-field gate and reproduces the known MPI control with a maximum solution difference3.29e-16. Clock roundoff and interpolated Q1 output are reported separately from independent preceding-state DOFs. The pending backtracking comparison is not qualified by this control. |
| Pressure history assembly; observable control | [Exact inherited and appended-record control](evidence/reference-model/KGD-qualified-pressure-history-new-records-join-control-r1.json) | Joining a 27-state qualified prefix, the 30-state extension and a two-state converted view retains 30 unique accepted pressure records, appends exactly three records and matches both overlapping sets exactly. No solution is interpolated, averaged or written back into a native output file. Both ends of the published abscissa range must be covered before claiming full pressure-history coverage. |
| Numerical proximal initializer; controlled preparation experiment | [Unit-step qualification](evidence/reference-model/moving-water-static-proximal-controls-r1-owner-execution.json), [stronger-step qualification](evidence/reference-model/moving-water-static-proximal-controls-tau1em3-r1-owner-execution.json), [unit-step reference comparison](evidence/reference-model/moving-water-proximal-coarse-control-r1-qualified-reference-comparison-r1.json), [stronger-step reference comparison](evidence/reference-model/moving-water-proximal-coarse-control-tau1em3-r1-qualified-reference-comparison-r1.json) and [stiffness comparison](evidence/reference-model/moving-water-static-proximal-stiffness-comparison-r1.json) | Both five-step12384-element controls pass independent energy, proximal-row and domain checks. After removing the temporary term, both original static solves pass force, damage, energy and domain gates. The reference equilibrium is recovered within6.80e-13/2.35e-14 in damage for the unit/stronger settings; independent energies agree. Unit stiffness leaves the measured fine direction negative; the stronger0.001 step is supported for a bounded fine test. No complete Hessian or physical opening range is certified. |
| Fine physical-water preparation; failed bounded initializer | [Terminal execution](evidence/reference-model/moving-water-normal8-proximal-tau1em3-r1.json), [independent frozen-prefix audit](evidence/reference-model/moving-water-proximal-live-prefix-audit-r1.json), [refined directional derivative control](evidence/reference-model/moving-water-proximal-projected-curvature-fine-r3.json) and [disposition](evidence/reference-model/moving-water-proximal-fine-failure-disposition-r1.json) | The 65376-element trial ended at its declared wall limit with exit124 and one of five numerical steps accepted. Its numerical equations and sampled pore domains pass, and physical stored energy falls by 4.506e-6, but energy plus the proximal penalty rises by 4.236e-6. The original static damage residual is 0.005324 against the 0.0001 gate. Smaller perturbations resolve the directional derivatives and give a positive numerical curvature projection; they certify neither the full Hessian nor the missing equilibrium. Preserve both failed larger-perturbation diagnostics. No physical loading or opening range is qualified. A further initializer needs an energy-globalization or block-minimization control, followed by removal of temporary terms and the original static gates. |
| Energy-globalized static initializer; small numerical controls | [Object and equation map](prototypes/static_energy_merit_r3/TRACEABILITY.md), [fresh rescaled invariant](evidence/reference-model/static-energy-merit-scaled-invariant-r1-independent-audit-r1.json), [two-rank invariant](evidence/reference-model/static-energy-merit-scaled-parallel-invariant-r1-independent-audit-r1.json), [compiled merit](evidence/reference-model/static-energy-merit-scaled-invariant-r1-compiled-merit-r1.json), [zero-rate directional derivative](evidence/reference-model/static-merit-zero-rate-damage-derivative-r2.json), [residual-floor disposition](evidence/reference-model/static-energy-uniform-scale-floor-r1-plan.json), [scaled control plan](evidence/reference-model/static-energy-merit-controls-r3-scaled-r1-plan.json) and [protocol](../agent_workflows/physical-static-energy-globalization.md) | The isolated adapter leaves protected production libraries unchanged. Its fresh3552-element invariant passes independent fields, rows, domain and compiled energy. The unchanged raw residual floor near1e-13 motivated common row/energy scale0.001, derived from an unscaled L2 goal1e-11 below the existing independent component bounds. The numerical norm interpretation changes explicitly; physical gates remain unchanged. A two-by-two Q2/Q1 patch matches the compiled zero-rate energy derivative to the assembled damage row to relative8.73e-12. The five numerical steps and original static polish now pass; the completed controls below define their scope. The fresh two-rank invariant also passes independent fields, rows, bounds, domain and energy. Nonzero-increment penalty work now passes in the separate held-history control below. Original static polish now passes in the restored-static control below. No physical opening range is qualified. |
| Held-history merit derivative; numerical adapter consistency | [Compiled zero/nonzero-rate work](evidence/reference-model/static-merit-held-history-r1.json), [diagnostic source map](prototypes/static_energy_merit_directional_r1/TRACEABILITY.md), [five-step independent audit](evidence/reference-model/static-energy-merit-scaled-coarse-r1-independent-audit-r1.json), [compiled merit/descent](evidence/reference-model/static-energy-merit-scaled-coarse-r1-compiled-merit-r1.json) and [restored static equilibrium](evidence/reference-model/static-energy-merit-scaled-coarse-r1-static-polish-r1-equilibrium-r1.json), [restored domain](evidence/reference-model/static-energy-merit-scaled-coarse-r1-static-polish-r1-domain-r1.json) and [conditional fine plan](evidence/reference-model/moving-water-normal8-energy-globalized-r1-plan.json) | With old damage fixed, centered merit differences match the assembled row to relative5.45e-11 at zero rate and9.68e-13 at rate1. The added penalty energy and residual match the exact reference Q1 mass integral to1.12e-16/1.56e-15. All five coarse numerical steps pass independent force, damage, energy and domain gates. The restored original static solution passes normalized force1.03e-13, damage KKT1.10e-12, energy error6.23e-14 and the separate domain check at unchanged gates. The fresh three-rank invariant passes. The65376-element numerical initializer subsequently reached its60-iteration limit with no numerical step accepted; the direction-control entry below records its preserved terminal evidence. Its original static qualification and physical propagation remain outstanding. Physical mineral compliance is retained; no physical opening range is verified. |
| Uniform-inventory constraint on the failed static direction; diagnostic | [Independent mass-constrained curvature](evidence/reference-model/moving-water-static-closed-inventory-curvature-r2.json) and [derivation and scope](../agent_workflows/physical-static-inventory-curvature.md) | At the nonequilibrium midpoint of the actual two-sweep displacement/damage change, conserving total water mass with one uniform pressure adds2.90112e-8 to the selected energy curvature. It remains negative at approximately-2.19062e-7. Three finite-difference steps reproduce the correction with absolute errors at most6.37e-14; inventory defects are below8.89e-16. This is neither a local mass-balanced flow solve nor an equilibrium stability certificate. Keep the physical boundary conditions and original force/damage gates; a controlled energy-aware initialization remains outstanding. |
| Physical opening; finite-deformation and physical validation | [Recorded moving-water chain](evidence/reference-model/localwell-moving-water-through1s-qualified-chain-r1.json) and [opening protocol](reference_model/wilson_landis/OPENING_RESOLUTION.md) | Resolved physical-water propagation, approximately eight versus finer elements across the measured current opening, and the verified opening range remain outstanding. Capillary gas–water propagation follows that single-fluid gate. Damage-band width does not supply the opening or its element spacing. |
| Fine KGD target25; coupled profile comparison | [Qualified accepted crossing](evidence/reference-model/KGD-fine-first-target25-prefix-qualification-r1-owner-execution.json), [profiles](evidence/reference-model/KGD-fine-first-target25-accepted-prefix-r1-qualified-profiles-r1.json), and [pressure history](evidence/reference-model/KGD-fine-qualified-pressure-history-through-target25-r1.json) | Eleven loaded native states/counter0010 through0.43039933 pass all six checks and exact native readback. The nearest target25 state has half-damage length24.9127 at volume0.41086808. At reference heights1 and2 the plotted L2 differences are5.70% and6.36%; their mixed coarse-to-fine changes do not establish mesh convergence. The39 from-zero pressure points are a separate analysis history. Fine50/75 and full-range recovery remain outstanding; displacement traces are not physical aperture. |
| Fixed-field elastic quadrature; diagnostic | [Bulk order sweep](evidence/reference-model/KGD-temporal-energy-quadrature-r1.json) and [first-row split](evidence/reference-model/KGD-first-row-split-quadrature-r1.json) | At the qualified coarse endpoint, four-point bulk energy is2.24% below twelve-point. In40 first-row cells behind the half-damage tip, four-point compressive energy is45.3% below48-point; mineral and fracture energy are stable. These are fixed-field integrals. The separate one-step coupled comparison below is now complete. Full-history quadrature convergence and the pressure-gap cause remain unverified. |
| Coupled quadrature; qualified one-step sensitivity | [Matched pair](evidence/reference-model/KGD-coarse-coupled-quadrature-step-r1-comparison.json), [independent actual-rule suites](evidence/reference-model/KGD-coupled-quadrature-audits-r1-owner-execution.json), and [scope](../agent_workflows/kgd-coupled-quadrature.md), and [all initial solution unknowns](evidence/reference-model/KGD-coupled-quadrature-all-initial-unknowns-r1.json) | Both controls start from the same accepted0.272743 state and end at0.292743. The three-point case reproduces the canonical endpoint with zero Newton updates; five points converge in five. Both pass six physical checks at their declared rules and exact native replay. Pressure changes by+0.0550166%, half-damage length by−0.0671346%, and reference-height traces by0.0926–0.1232% in L2. Full-history quadrature convergence and the cause of the late pressure gap remain open. |
| Production-rule coverage; fixed-field diagnostic | [Actual normal-site coverage](evidence/reference-model/KGD-first-row-production-rule-coverage-r1.json) and [true normal line stretches](evidence/reference-model/KGD-first-row-normal-line-stretch-r1.json) | At the qualified0.005-history endpoint, all three-point sites miss normal compression in the40 selected first-row cells. Five and twelve points sample it in37 cells. The first symmetry-edge gradient changes sign at0.897938 of the reference row height, beyond the last three-point site0.887298. This is an integration limitation, not a verified aperture or a quantified late pressure cause. |
| Second fine native recovery; execution control | [Terminal source](evidence/reference-model/KGD-fine-second-terminal-source-recovery-r1.json), [fresh input decode](evidence/reference-model/KGD-fine-second-recovery-input-zero-r1.json), [recovery plan](evidence/reference-model/KGD-fine-second-recovery-r1-plan.json), and [later windows](evidence/reference-model/KGD-fine-later-second-recovery-windows-r1-plan.json), and [first new accepted snapshot](evidence/reference-model/KGD-fine-second-recovery-first-accepted-state-snapshot-r1.json), and [completed first-increment qualification](evidence/reference-model/KGD-fine-second-recovery-first-prefix-qualification-r1-owner-execution.json) | The previous window reached its14400-second cap with no saved state beyond the qualified11-state prefix through0.43039933. Its incomplete0.02 increment is preserved; this is not evidence of nonlinear divergence. Fresh new-input decoding is exact. Four verified ranks resume from native0010 at initial increment0.005 toward0.51002, with unchanged equations and tolerances and an28800-second budget. Later0.2-volume windows require complete physical and native qualification before continuing. The first increment converged in13 Newton updates with residual8.89e-14 and has a frozen12-state snapshot through0.43539933. All six checks, exact endpoint native replay and the analysis pipeline now pass for that prefix. Its40 from-zero pressure points remain a separate analysis artifact; the complete requested window and full KGD agreement remain unverified. |
| Reversed Newton search; numerical preparation control | [Isolated build](evidence/reference-model/static-energy-merit-source-r4-build-r1.json), [coarse execution](evidence/reference-model/static-energy-merit-controls-r4-r1-owner-execution.json), [unchanged physical and gradient sources](evidence/reference-model/static-energy-merit-r4-unchanged-gradient-inheritance-r1.json), [strict reference comparison](evidence/reference-model/static-energy-merit-r4-reverse-control-r1-reference-comparison-r1.json), [difference location](evidence/reference-model/static-energy-merit-r4-reference-difference-localization-r1.json), [original energy transition](evidence/reference-model/static-energy-merit-r4-reverse-control-r1-original-energy-transition-r1.json), [fine initial-state parity](evidence/reference-model/static-energy-merit-r4-fine-initial-parity-r1.json) and [frozen search observation](evidence/reference-model/static-energy-merit-r4-fine-search-prefix-r1.json) | The old fine trial ended with exit1 at60 Newton updates and zero accepted numerical steps. The new numerical search tests a reversed Newton direction before the existing diagonal fallback, at unchanged physical equations, bounds and tolerances. The coarse five-step control and restored original static force, damage, energy and domain gates pass;13 controlled reversals have negative work and satisfy the unchanged energy test. The separate5e-11 field-parity test fails: maximum damage difference5.387e-10 occurs in a tail near9e-9; displacement and energy agree to roundoff, and damage above0.001 differs by at most3.331e-16. This failure is preserved. A fresh three-rank invariant passes. The actual fine initial fields are exact; its frozen observation has two natural reversed search updates passing the energy tests, with no numerical step accepted. Fine equilibrium, physical propagation and opening resolution remain unverified. No speedup is established. |
| Fine KGD through0.47143449; coupled qualification | [Full qualification](evidence/reference-model/KGD-fine-second-recovery-through0p47-qualification-r1-owner-execution.json), [observables](evidence/reference-model/KGD-fine-second-recovery-through0p47-prefix-r1-qualified-observables-r1.json), and [rendered pressure history](evidence/reference-model/KGD-full-coarse-and-fine-through0p47-history-paper-r1.json) | All six physical checks and exact fresh native readback pass for16 loaded saved states/counter0015. The separate analysis history contains44 pressure observations from zero. Final pressure0.11677329 is0.937001% below the published midpoint, inside its graphical stroke. The16-state snapshot was captured without interrupting propagation. Only fine target25 is available; the later targets, complete fine loading range, mesh/time convergence and physical opening remain unverified. Figure16 contains the new qualified prefix; Figures1–15 are unchanged. |
| Future-window audit reuse; implementation control | [Previous two-history comparison](evidence/reference-model/KGD-inherited-raw-work-two-history-qualification-r1.json), [new full-result integration check](evidence/reference-model/KGD-inherited-raw-work-r2-integration-control-r1.json), [future queue plan](evidence/reference-model/KGD-fine-later-second-recovery-windows-r5-plan.json), and [preserved preflight failure](evidence/reference-model/KGD-fine-later-second-recovery-windows-r3-preflight-failure-r1.json) | Every physical result of the raw-work integration check matches the completed full reassembly exactly, including failed raw-work rows. The future queue reuses bulk work only after exact field, mask, time and independently assembled mass-power comparisons. All new intervals, all exterior work, full mass/domain/storage and signed constraint work remain checked at unchanged gates. The first new queue preflight mistook the preserved raw failure for failed optimization; it started no solve. The corrected idle queue retains that failure and waits for the complete source window. No production solve was interrupted and no speedup is claimed. |
| Prescribed-damage intrinsic flow; operator and analytical verification | [Six momentum solves](evidence/reference-model/intrinsic-damage-layer-localization-r2.json), [saved-state endpoint scope](evidence/reference-model/intrinsic-damage-layer-localization-r2-endpoint-scope-r1.json), [independent normal reference](reference_model/intrinsic_damage_layer_reference_r1.py), and [preserved setup failure](evidence/reference-model/intrinsic-damage-layer-localization-r1.json) | Three permeabilities, each at eight and sixteen cells per coefficient-derived localization length. Fine excess-flux error is at most 0.0037923%, profile L2 error at most 0.0040140%, and maximum relative work defect is 3.8e-14. Only momentum is solved; damage, pressure, saturation and displacement are prescribed. Mechanical opening is zero. This does not verify coupled fracture mass, physical aperture resolution, or propagation. The initial setup failure requested an unavailable fraction-gradient property; the corrected fixture enables its existing calculation without changing the physical operator or gates. |
| Wall-capped matched-history recovery; qualified partial comparison | [Completed recovery](evidence/reference-model/KGD-matched-mesh-cap-completion-r2-owner-execution.json), [matched comparison](evidence/reference-model/KGD-matched-mesh-capped-prefix-comparison-r1.json), [damage wakes](evidence/reference-model/KGD-matched-mesh-capped-prefix-wakes-r1.json), and [unchanged work-contract integration](evidence/reference-model/KGD-inherited-raw-work-contract-r3-integration-r1.json) | The actual wall-capped source preserves34 combined states through0.35274308, including four newly accepted intervals. All six physical checks and explicit native replay pass. The earlier metadata-contract failure and failed raw-work rows remain preserved; only the missing bytecode-identity field was supplied. The requested matched range through0.47143449 and convergence remain outstanding. |
| Actual low-storage canonical overlap; qualified implementation control | [Completed overlap qualification](evidence/reference-model/KGD-low-storage-canonical-overlap0p51-r1-owner-execution.json), [entire-input equivalence](evidence/reference-model/KGD-low-storage-canonical-overlap0p51-r1-input-equivalence-r1.json), and [scope](../agent_workflows/low-storage-canonical-overlap.md) | The canonical ordinary advance from0.51002 to0.5221170964431743 matches every compared field exactly and passes all six physical checks and fresh native decoding. This qualifies this interval only. The original producer is unchanged; later-checkpoint transfer and performance improvement remain unverified. |
| Viscosity KGD fifty-length crossing; qualified coupled history | [Completed qualification](evidence/reference-model/KGD-viscosity-target50-prefix-qualification-r1-owner-execution.json), [target profiles](evidence/reference-model/KGD-viscosity-target50-accepted-prefix-r1-target-profile-comparison-r1.json), and [clipping-aware pressure comparison](evidence/reference-model/KGD-viscosity-pressure-statistics-through-target50-qualified-strokes-r1.json) | All129 saved states through2.11883776 pass six physical checks and fresh native readback. The nearest target50 half-length is49.8957; reference-height profile L2 differences are8.53%,8.02%,7.85%. The final pressure is0.0263% below the published stroke midpoint and inside its footprint. Seven clipped startup source points cannot supply point-error scores;121 comparisons remain. Target75, convergence and physical opening resolution remain outstanding. |
| Continued matched KGD history; active coupled comparison | [Exact-source schedule](evidence/reference-model/KGD-matched-partial-schedule-from0p352743-r1.json) and [continuation plan](evidence/reference-model/KGD-coarse-fine-history-through0p471434-r2-plan.json) | Continue the qualified34-state coarse prefix through0.35274308 to the fine endpoint0.47143449 using ten remaining accepted times. The actual two-rank canonical zero-advance replay is exact. Two released physical cores and a24000s bound replace the earlier shared-thread allocation and7200s cap; equations, physical gates, nonlinear budget and source trajectory are unchanged. All six checks, explicit native replay and matched pressure/energy/wake comparisons remain required at the new endpoint. |
| Physical initializer; terminal numerical failure and frozen-direction diagnosis | [Terminal disposition](evidence/reference-model/static-energy-merit-r4-fine-terminal-disposition-r1.json), [diagnostic plan](evidence/reference-model/static-frozen-direction-diagnosis-r1-plan.json), and [scope](../agent_workflows/static-frozen-direction-diagnostic.md) | The fourth fine search ended at60 iterations with no numerical step accepted. Sixty energy-decreasing search updates reduce the merit by0.6564%; the final residual is5.908646e-5. Negative-pore trial states were rejected. An isolated diagnostic compares raw Newton, reversed and diagonal-metric directions with bound-projected work, tangent curvature and direct merit samples at the original saved initial state. The unsaved terminal Newton state is not reconstructed. The diagnostic accepts no update and does not qualify equilibrium, flow or physical opening resolution. |
| Working manuscript; artifact consistency | [Current manuscript binding](evidence/reference-model/KGD-viscosity-target50-r1-manuscript.json) | All 16 placements are bound and the changed pages have been inspected; final scientific acceptance remains pending. Artifact checks do not establish physical validation. |

The corrected matched-history replay and its early energy/wake comparisons
have passed. The separate
[fracture restart-overlap control](evidence/reference-model/KGD-restart-overlap-explicit-native-qualified-r1.json)
also passes its original physical checks and fresh native readback; the later
third matched-history extension has passed. The finer propagation window remains
under verification. The bounded
[line-search control](evidence/reference-model/KGD-fine-linear-backtracking-one-step-r1-owner-execution.json)
passed its own physical checks and native replay, but failed the unchanged
strict field-parity gate. It has no production promotion. The separate
[CPU-placement trial](evidence/reference-model/KGD-replay-viscosity-placement-r1.json)
was inconclusive under its joint retention rule, and
[all original thread masks were restored](evidence/reference-model/KGD-replay-viscosity-placement-r1-restore.json).
These operational controls satisfy no scientific gate. The full goal remains
active, with the existing tolerances and acceptance requirements retained.


## Recorded verification families

The unit-density Buckley–Leverett core uses an exact saturation trace
constraint. The gas and water one-sided traces agree at every interior face
at every saved time on 16, 32 and 64 cells for both the flood and the smooth
pulse. Both cell-mass audits include the multiplier flux. The unconstrained
parent flood supplies the finite-penalty control. The separate fracture
cohort uses the parent formulation.
[Raw traces, conservation and convergence](evidence/reference-model/continuous-core-flood-r1.json)
and [finite-penalty comparison](evidence/reference-model/lee-wheeler-core-flood-finite-penalties-r1.json).

The physical matrix/fracture capillary activation gate passes nine compiled
states: gas saturations 0.1, 0.25 and 0.7 at damage 0, 0.5 and 1. For the
100 kPa quadratic curvature, the pressure gap at saturation 0.25 is 25 kPa
at every damage level. Capillary energy has no damage-degradation multiplier.
This material check establishes regional activation, while propagating
capillary flow remains a separate physical-validation gate. See
[the activation evidence](evidence/reference-model/intrinsic-capillary-matrix-and-full-damage-r1.json)
and [the coupled qualification](../provenance/capillary-matrix-and-fracture-activation-20261207-r1.json).

The current graded target8 static preparation passes the original independent
force, damage and energy gates: normalized free force 1.43e-12, damage KKT
5.48e-11 and relative energy discrepancy 3.56e-14. All 1880 saved boundary
nodes have exactly zero displacement. Fresh four-rank physical-water loading
uses this state with new inventories and physical grain compliance; its full
loading remains unaccepted: direct trials failed at the first loaded step or
exceeded their factor-memory budget. The finer target16 preparation uses this
verified state only as an initial guess and passes its own original gates:
normalized free force 9.14e-13, damage KKT 1.72e-10 and relative energy
discrepancy 1.06e-13, with the full sampled admissibility audit passed.
Its generated physical, mesh, boundary and solver input is unchanged after
restoring only the initial-field file and source subdomain name. These are
implementation/equilibrium checks, not opening-resolution acceptance. See
[the handoff](../provenance/graded-static-equilibrium-and-physical-forward-handoff-20261208-r2.json)
and [the actual finer input contract](evidence/reference-model/graded-finer-verified-static-guess-input-contract-r1.json).
The first-loaded matrix exporter passes small actual-system controls, including
an independent solution at the unchanged true-residual tolerance. The refined
capture requests no LU factorization and is a diagnostic, not accepted loading.
See [its equation and acceptance map](saved_linear_system_traceability.yml).
The verified propagating physical-opening range and near-tip resolution
limit remain unavailable for both single-water and capillary gas--water flow.

The additional joint material/small-opening KGD parameter family retains the
same finite energy and chooses initial porosity proportional to the square
root of the opening scale, with intact storage proportional to that scale.
The independent high-precision constitutive calculation recovers the
impermeable limiting volume and centered pressure potential with measured
orders 0.500006 and 0.501935. A separate compiled-material check passes 36
homogeneous states at opening scales 1e-2, 1e-4 and 1e-6, including intact,
partial and full damage, mixed principal strains, pressure and suction.
The largest discrepancy normalized by the applicable opening scale is
2.21e-10 against the 2e-6 material gate. All tested pore fractions are positive.
These are analytical and implementation checks; coupled KGD propagation,
transient storage and convergence of this parameter family remain unverified.
See [the joint limit](evidence/reference-model/KGD-joint-material-small-opening-constitutive-limit-r1.json),
[the compiled values and forces](evidence/reference-model/KGD-joint-material-compiled-values-and-forces-r3.json)
and [the benchmark parameter recipe](../agent_workflows/joint-impermeable-benchmark-limit.md).

That parameter path assumes bounded pressure divided by the opening scale.
Under sealed compression it retains a nonzero undrained stiffness correction:
the calibrated limiting modulus is 0.725100726 rather than the drained 0.625.
A separate path keeps B0 divided by initial porosity fixed and derives storage
from the same reference material law. It removes the undrained correction
while retaining positive mineral compliance at each finite scale. The exact
sealed response passes 70-digit checks and 12 compiled material probes;
the latter reproduce finite mean-stress secants within 1.74e-12 and sealed
water volume within 1.92e-12 relative error. Its bounded-field volume/energy
limit passes 224 states, and 36 compiled energy, pore, stress and damage-force
probes pass with maximum normalized defect 2.11e-10 against 2e-6. These are
material checks. The completed eta=0.005 coupled startup remains on its
original bounded-pressure path and does not verify the new path or general
sealed-limit convergence. See
[the sealed-limit evidence](evidence/reference-model/KGD-joint-material-undrained-limit-r1.json),
[compiled sealed probes](evidence/reference-model/KGD-joint-material-compiled-undrained-limit-r1.json),
[the revised bounded-field limit](evidence/reference-model/KGD-porosity-scaled-storage-energy-volume-limit-r1.json),
[compiled values and forces](evidence/reference-model/KGD-porosity-scaled-storage-compiled-values-and-forces-r1.json)
and [the conditional startup disposition](evidence/reference-model/KGD-eta0p005-conditional-path-disposition-r1.json).
Appendix C.9 and Table 15 incorporate the derivation and material evidence in
the [66-page manuscript](evidence/reference-model/joint-undrained-limit-r1-manuscript.json).

A fresh eta=0.005 calculation now tests the fixed-B0/porosity path with its
own equilibrated initial state. Both loaded startup steps pass all six original
damage, damage-history, phase-mass, sampled-admissibility, work and storage
checks. At matched normalized time 2e-5, comparison with eta=0.01 gives
relative reference-volume L2 differences of 3.9115 percent in normalized
displacement increments, 0.6380 percent in total EG pressure, 0.2535 percent
in relative volume flux and 0.2766 percent in fluid-volume increments.
The damage-increment difference is 13.1316 percent relative and 1.52e-8
maximum absolute. The mesh is identical. These are two-scale startup
differences, without a measured asymptotic rate or propagating KGD agreement.
See [the original physical checks](evidence/reference-model/KGD-porosity-path-eta0p005-startup-original-audits-r1-execution.json)
and [the matched fields](evidence/reference-model/KGD-porosity-path-startup-field-differences-r1.json).

The nearby fixed-data KGD trial preserves initial porosity 0.001 while
reducing the intact storage to 9.9899375e-6. Both startup injection steps
complete and pass the original independent damage, complete damage-history,
phase mass, sampled admissibility, work and storage-accounting checks.
Pressure-row scaling changes numerical weights; the physical gates remain
unchanged. The endpoint inactive damage norm is 7.62413e-13 against 1e-12.
This short trial qualifies continuation with these settings; full pressure,
opening and crack-length agreement remains outstanding. See
[the six original checks](evidence/reference-model/KGD-preserved-porosity-short-original-audits-r1-execution.json).

From the same audited native state, one fixed step of 1e-3 and two steps of
5e-4 reach the same injected volume and pass all six original physical checks.
The relative reference-volume L2 differences are 1.1364e-7 for total EG pressure,
1.4236e-8 for displacement increments and 1.0809e-5 for water volume flux.
The maximum absolute damage difference is 1.8604e-9. These satisfy the
predeclared startup targets of 0.5 percent and 0.001 absolute damage.
The original execution metadata accidentally stored a checkpoint tag as the
timestep; the corrected reader verifies the hashed inputs and every new saved
interval, preserving all original records. This is a startup temporal check;
propagation accuracy and an asymptotic temporal order remain outstanding.
See [the matched endpoints](evidence/reference-model/KGD-startup-fixed-step-comparison-r3.json),
[the metadata disposition](evidence/reference-model/KGD-startup-timestep-metadata-disposition-r1.json)
and [the continuation recipe](../agent_workflows/kgd-startup-time-qualification.md).

The illustrative compliant-skeleton water history reaches 1 s and passes the
active mass, admissibility and constraint-accounted work checks. Its original
raw mechanical diagnostic is preserved separately. There is no reference-tip
advance. Current-normal candidates span 0.573--3.82 micrometers against
251--253 micrometer element spacing, and 98.0--99.8% of sampled relative-flux
magnitude lies outside them. These measurements distinguish candidate opening,
strain localization and damage width; they do not identify physical walls or
verify slit conductance. The [bound summary](evidence/reference-model/pressure-work-compliant-skeleton-low-permeability-n24-t1-r1-loading-and-current-sections-summary-r1.json)
is incorporated on pages 42--43 of the
[current manuscript manifest](evidence/reference-model/compliant-water-current-sections-r1-manuscript.json).

The unconstrained 7 December both-phase EG amendment passes the rigid flood on 16, 32
and 64 cells. The smooth saturation pulse has successive $L^2$ orders
2.04 and 2.00. At unequal constant fluid densities the nonzero total-row
artificial mass flux and both local and global phase balances pass. Native
restart reproduces the active gas and water coefficients. The new evidence
is [the flood](evidence/reference-model/two-phase-EV-core-flood-r1.json),
[the pulse and density control](evidence/reference-model/two-phase-EV-pulse-density-r1.json)
and [the restart](evidence/reference-model/two-phase-EV-pulse-restart-r1.json).
Earlier gas-only transport records retain their original scope.

The circular normal-flow boundary passes fixed-state assembly, active-state
Jacobian and two-rank boundary checks after early Hessian registration resolves
the pinned lower-FE mapping failure. Actual pure-water flow passes cell/CG mass
and full power checks on 20, 80 and 320 cells; the 80-cell two-rank replay also passes.
The measured normal-to-total boundary velocity L2 ratio falls from 9.884% to
1.484% to 0.1808%; this is a face-mean constraint, not pointwise zero flux at
finite resolution. See `circular-water-boundary-trace-refinement-r1.json`.
Fixed-reference compressible gas–water transport now also passes separate
phase storage, every cell/CG mass row, intrinsic heating, full weak momentum
work, complete-inventory entropy detection, a transient Jacobian and MPI.
Uniform incompressible fractions recover the pure-water solution with the
expected viscosity scaling. See `circular-gas-water-boundary-comparison-r2.json`.
Moving-solid transport, combined circular exterior work and scientific
acceptance remain pending before source-figure adoption.


Opt-in residual-domain recovery passes eight known-solution numerical
controls: serial/two-rank backtracking, fixed-damage VI, preserved benign
iteration history, and expected failure of default/basic/inadmissible-start
controls. The default coupled EG/EV Jacobian remains below2.14e-8. A fresh
four-rank Lobatto7 KGD control changes only that one solver option; its
coupled audits are pending. Neither the physical law nor EG stabilization
changes. The known log-density fixture is not a phase mass balance.

An opt-in Jacobian-action diagnostic passes two independent Q1 mass-matrix
controls (action-norm errors below 1e-13, centered-difference relative errors
below 1.82e-9). The loaded four-rank test completes: flux errors are below 1.24e-10,
pressure errors below 5.85e-7, and the smallest-increment displacement
errors initially reach 1.21e-5 and 8.07e-5; smaller increments reduce them
to 6.99e-6 and 2.28e-5. Row-level localization is running, after two
independent Q1 row-report controls pass. Larger pressure increments give
relative errors below 8.30e-9.
It measures displacement, flux and pressure blocks at a loaded crack state. It deliberately terminates after measurements and
does not count as a successful physical run. All 61 pre-existing application
sources and headers match the frozen production cohort byte for byte.

Figures 8/9 now have labeled recovered-prefix fields and pressure comparisons.
Their original handles are missing and exit/library-binding observations are
unavailable. Frozen input reconstruction and restart fields agree exactly;
all saved-time sampled pore fractions remain positive (minimum0.098665 and
0.098719). The prefixes end at0.350/0.284, with inlet pressure at0.1 below
the source by64.1%/46.4%. The sigma0 full cell ledger fails6.0688e-8 versus
the unchanged3e-8 limit. That queue stopped before the other audit and fresh
printed runs. Its failure is localized below; a corrective control is pending.
The completed component diagnostic now locates that defect at step 81,
time 0.33015625, element 2. Independent inventories agree to 1.18e-15.
The logged final nonlinear residual 9.38e-8 passes its relative stopping
criterion; the pressure-enrichment norm is 8.99e-8. A paired saved-state
one-step replay tests tighter nonlinear tolerances with the unchanged cell
audit limit. The original replay fails at 6.14e-8; tightening the two
nonlinear tolerances reduces the defect to 6.60e-10 and passes, with initial
field mismatch below 3.56e-15. Both pore-sample checks pass. This one-step
correction does not validate the original trajectory. Fresh printed-trace
controls are staged separately with the tighter tolerances.
Fresh printed-trace h2 controls retain the same finite law and EG/Q2 spaces;
sourceh0.5, later snapshots and full-range merger remain incomplete.

Figure 5 mesh and length-series histories fail sampled pore admissibility
before their reported peaks. Their volume Gauss samples stay positive but
faces/corners are negative; prior apparent LEFM convergence cannot establish
physically admissible agreement. The all-saved-time mineral reconstructions
agree with independent Brent roots below1.3e-15. The updated plots bind the
failed checks, and a new diagnostic page shows the compression layer. A fresh
a5/h0.2 Lobatto7 prefix through loading time0.25 retains the law, mesh and
loading ramp. It completes with minimum sampled pore fraction 0.000816742;
the matched Gauss prefix reaches -0.000390368. Final pressure changes by
+0.4561%, without propagation at the fixed probe. Five default input families
are byte-preserved. The fresh Lobatto9 prefix also passes through load0.25,
with minimum sampled pore fraction 0.000724337. Its endpoint pressure is
0.013526% below Lobatto7; the maximum history change is 0.044141% of the
Lobatto7 prefix peak. The three-rule comparison is labeled and source-bound.
The Lobatto7 continuation now completes through load 0.625 with positive
sampled pore volume, a pressure reversal and damage growth. Its numerical
peak is 0.074666% below the published LEFM reference at a/ell0=5. No retained
digitized marker exists at this length. Lobatto9, equilibrium, boundary,
mesh, load-step and asymptotic quadrature convergence remain open. A fresh
current-evaluator a=10 control is queued to address a published-marker length.

The fresh three-/six-point Gauss KGD controls both fail all-time corner
admissibility despite passing their mass/work audits. Their continuations
are stopped. Minimum pore fractions are -0.001152626 and -0.000886925.
The new boundary-inclusive Lobatto7 control retains the finite material and
EG/Q2 spaces. Its positive weights, polynomial moments and compiled 1D/2D
integration are verified. The basic run failed at volume 0.000189453125;
its accepted states retain positive sampled porosity. The matched backtracking
control stopped at the same volume, also with positive accepted samples; its
prefix mass/work audit passes. The default framework exception handling fails the
whole nonlinear solve rather than allowing a fresh residual within that
line-search attempt. Higher-rule convergence remains open. The low-storage
toughness backtracking run reached 0.01 but failed corner admissibility;
continuation is stopped. No physical correction or fraction floor is introduced.

Figure 6 has a demonstrated Q2 seed integration/admissibility issue. The
failed h0.2 legacy prefix conserves its quadrature cell masses, while a
sampled corner has negative pore volume. Increasing the integration points
on the same saved seed field changes retained compressive energy by about
126-fold. A fresh three-point printed control also passes its mass audit
but has negative corner porosity in its accepted history; continuation was
stopped. The six-point control was subsequently rejected too. No corrected trajectory or
source agreement is claimed. Higher-order and actual time-grid controls
remain required. See the new admissibility/seed-quadrature receipts and
`figure-06-kgd-quadrature-diagnostic-labeled.json`.

The selected same-mesh reservoir 400/80, 400/160 and 800/160 studies passed
their cell audits. The 800/160 normalized source discrepancies are
0.005842/0.008639 for settlement/pressure. The spatial sensitivity at 160
steps is 0.0001884/2.84e-5; temporal sensitivity at 400 cells is
0.002815/0.009062. Separate third levels 400/320 and 1600/160 are complete
and audited: successive temporal changes decrease to 0.001457/0.004691,
and spatial changes to 8.9344e-5/7.0992e-6. The 400/320 source discrepancies
are 0.006214/0.012948; no combined finest-mesh/finest-time run is asserted.

The independent Q2/Q1 seed-geometry diagnostic verifies cell area by a
separate boundary integral and analytic bowed-edge controls. The old failed
h0.2 seed has only 0.0353% mean-area difference but actual corner J=0.989434
versus Q1 reconstructed J=1.035133. Mean-area agreement does not establish
local admissibility or a flux-error attribution (`*-geometry.json`).

The explicit negative-X reservoir for Figure 4 now has three completed coarse
printed-stress controls: widths 10 and 20, and motion equality penalties 1 and
10. Each passes the full solid-cell EG mass ledger. The baseline global/cell
defects are 1.36e-13/1.51e-14; omitting the pressure penalty gives 1.59e-5.
Observable changes in both controls are below 2e-13. Prescribed reservoir
pressure/damage, positive fractions and constant reservoir motion are checked
independently. See `consolidation-reservoir-coarse-controls.json` and the
associated `*-mass-reservoir.json` receipts. Fine printed/deviatoric and
separate time/space studies are running from frozen sources. The printed
400/80 case has since passed: global/cell mass defects 4.29e-8/8.89e-14;
maximum differences from digitized published diffuse curves are 0.005712
settlement and 0.005995 pressure, in their plotted normalized units. It is
included in the current labeled PDF. The failed
kinematic-constraint attempt and its measured coupled Jacobian defect are
preserved; it accepted no step and supplies no physics evidence.

December 4 continuation: `evolving_consolidation.py` now solves the existing
damage residual with accepted-state irreversibility bounds in the solid-side
condensed-reservoir Figure 4 diagnostic. Both 80-cell/12-step and
400-cell/80-step runs completed. Water defects are 9.54e-13 and 4.29e-8,
respectively. Both independent final bound-force checks passed. A second
400-cell/80-step case with constituent toughness 1e-8 also passed, with
maximum settlement/pressure differences 0.01262/0.01011 against the Biot
series. No tested case exhibits resolved damage growth. Explicit
reservoir refinement, free damage equilibrium and source parameter matching
remain open. The new explicit-reservoir cohort is distinct from these
condensed-boundary diagnostics.

The printed-stress coarse KGD viscosity case completed V=0.1 and passed full
cell-mass and measured power accounting (`kgd-printed-viscosity-corner-R40-h0p5-mpi2-t0p1-mass-power.json`).
Pressure/opening discrepancies at that endpoint are +10.02%/+5.26% against
digitized source curves. The old deviatoric values are +7.48%/+4.99%, with a
different nominal time step; this does not isolate a stress-trace error.
The legacy h0.2 case failed at V=0.05684375 after inadmissible Newton states;
its accepted-prefix audit passed (global3.12e-11, cell rate3.45e-10), and
spatial convergence remains unproven. The failed trajectory was not restarted.

The completed water injection studies remain spatially unresolved. At fixed
physical source switch time 0.01, reducing dt from 0.01 to 0.005 on n8 changes
final point-source pressure by +0.00406%. Refining n8 to n16 at dt=0.01 changes
it by +130.79%. The corresponding fixed-size source changes by +23.63%.
See `water-injection-refinements-labeled.json` and the standalone labeled PDF;
the fixed-size-source n32 water run now passes its full ledger. The final
source-pressure change from n16 to n32 is +2.30%, while maximum damage
increase changes +8.17% and the displacement trend is nonmonotonic. The
matching gas-water n32 run is active; spatial convergence remains open. The rigid Darcy logarithmic
point-source pressure in `references/notes/point-injection-pressure.md` is a
limiting interpretation, not an explanation of every coupled-field error.

Every numerical receipt below belongs to the new reference-model law. Archived
runs provide historical evidence only. Final benchmark and review gates remain
open.

| Requirement | Active driver / evidence in `evidence/reference-model/` | Status |
| --- | --- | --- |
| Exact intact finite reference and Wilson–Landis constitutive limit | `reference_model/reduction/` | Replayed successfully after migration |
| Local elastic gradient and Hessian | `reference_model/check_local_hessian.cpp` | Passed; defects below 4e-10 |
| Compiled stress, crack forces, volumes, masses and calibration scaling | `reference_model/verify_material.py`; `compiled-material.json` | Fifteen cases passed; 3D, rotations, full damage and nonuniform fields included |
| Equivalent solids and absent fixed phases | Compiled material suite | Equal-material and calibration-rescaling defects zero |
| Volume FE Jacobian with EG pressure/saturation | `reference_model/verify_volume_jacobian.py`; `volume-jacobian.json` | Relative Frobenius defect below 6.4e-8 |
| Separate backward Euler material mass history | `reference_model/verify_storage_history.py`; `storage-history.json` | Passed; prescribed material history, not a coupled PDE test |
| Same-library native storage and EG/EV restart | `reference_model/verify_storage_native_restart.py`; `storage-native-restart-preserved-entropy.json` | Four-step gas-water smoke split after step2: all saved nodal/element/scalar outputs agree within1.74e-18. Accepted viscosity/diagnostics retained at native initialization; fresh outputs unchanged and full phase/cell ledger passes. Older layouts and failed-run recovery are outside this test |
| Batched KGD/merger inventory and work auditor | `reference_model/wilson_landis/verify_batched_transport_auditor.py`; `batched-kgd-auditor-regression-r3.json` | 400 scalar-Brent constitutive comparisons agree within8.89e-16; eight full saved-data ledger/work comparisons pass unchanged inventory/global/cell bounds. Includes compressible water, legacy/printed shear, low porosity and Lobatto7. Scalar/batched coarse timing12.90s/0.25s; no simulation completion or propagation agreement follows |
| Buckley–Leverett convergence and elemental mass | `reference_model/verify_core_flood.py`; `core-flood-eg-ev.json` | Parent centered EG/entropy-viscosity passed at 16/32/64 cells: saturation L1 errors 0.05376/0.03028/0.01701; accumulated phase-mass defects below 3.7e-14 and elemental rates below 1e-11. Raw saturation bounds passed; independent viscosity reconstruction below 2.1e-15 |
| Entropy detector and accepted-state coefficient | `reference_model/verify_entropy_detector.py`; `entropy-detector.json`; core-flood audit | Exact affine source cancellation, nonzero unresolved residual and stationary saturation-jump signals passed; full inventory/facet coefficient independently reconstructed |
| Intrinsic Brinkman numerical pressure and transport scale | `reference_model/verify_brinkman_transport.py`; `brinkman-transport.json` | Nine operator cases passed: independent Fourier-rate Hessian and saturation-response differentiation; Darcy/open/dilute limits, deformation and rotation |
| Q2-velocity/EG-pressure mixed PDE | `reference_model/verify_brinkman_eg_mms.py`; `brinkman-eg-mms.json` | 4/8/16 meshes converge in Darcy, Brinkman and Stokes limits; independent element mass and aggregate power include numerical pressure work |
| Arithmetic point injection and entropy source | `reference_model/verify_arithmetic_point_source.py`, `reference_model/verify_point_source_3d.py`; `arithmetic-point-mass-source.json`, `point-source-3d.json` | Twenty 2D and four 3D storage tests pass on one/two MPI ranks, including legacy and omitted-source controls. Global defects below 8e-16; source-detector defects below 3e-14. Arithmetic numbering defects below 7.2e-15; the legacy fixture changes by 9.6 |
| Fixed-size reference mass injection | `reference_model/verify_finite_well_transport.py`; `finite-well-water-n8-smoke-mass.json`, `finite-well-gas-water-n8-smoke-mass.json` | Analytic compact-source integrals sum to one. Water and gas–water four-step cases pass independent inventories and complete EG cell ledgers; maximum global defect 3.4e-12 and cell-rate defect 8.2e-11. Existing point-source inputs remain byte-identical. Separate finite-size-source mesh studies are running |
| Nonconstant source in entropy detector | `reference_model/verify_finite_well_detector.py`; `finite-well-detector.json` | Prescribed affine physical flux with a polynomial source isolates the volume-source path. Independent quadrature reproduces the positive prepared viscosity and residual; this does not establish a coupled fracture convergence result |
| Injection-source reflection symmetry | `reference_model/diagnose_injection_symmetry.py --point-traces`; `point-source-trace-correction.json` | Same point, rates, material and library; all other input bytes identical. Legacy displacement reflection defects 0.9923/0.8989 persist. Arithmetic traces restore all measured field symmetries below 3e-12. This isolates trace effects; longer propagation and convergence remain open |
| Fixed physical injection history across time grids | `reference_model/verify_injection_time_protocol.py`; `injection-time-protocol.json` | Independent backward-Euler source integrals agree at common times for dt=.01/.005/.0025 with the same switch time .01. Four prior point/finite-size water/gas input decks remain byte-identical under the default. Coupled time-refinement comparisons remain open |
| Matched-start early coupled time sensitivity | `reference_model/compare_injection_refinement.py`; `arithmetic-water-fixed-start-early-time-sensitivity.json`, `arithmetic-gas-water-fixed-start-early-time-sensitivity.json` | Full mass-audited dt=.01/.005 histories compared through .04 with source start .01 and identical library. Final source pressures change by −0.0396%/−0.0317%; final maximum damage growth changes by +2.2547% in both. Interpolated startup histories remain sensitive; this does not establish time convergence. Full-length and spatial comparisons are gated on their live mass audits |
| Source-weighted pressure and injected volume | `reference_model/verify_source_observables.py`; `source-observables-verification.json` | Bi-quartic source quadrature agrees with independent adaptive integrals below 3e-14. Actual injected volume averages inverse intrinsic density before time integration; a negative control rejects inversion after averaging. Prior legacy point observables are preserved below 1e-12 |
| Coarse corrected-source gas effects | `reference_model/compare_gas_injection.py`; `gas-injection-coarse-source-comparison.json` | Arithmetic-point and fixed-size-source water/gas runs reach t=3.2 and pass full mass ledgers. Equal reference injection gives source-pressure changes of −1.85% and −3.19%, respectively. These are separate forcing scenarios; actual EOS volumes differ and mesh/time convergence remains open |
| Prescribed volume point source | `reference_model/verify_volume_source.py`, `reference_model/verify_arithmetic_volume_source.py`; `volume-source-arithmetic-one-cell.json`, `arithmetic-volume-point-source.json` | Constant-density mass/volume operators agree exactly. Four-cell nonuniform-density tests pass both traces: cell mass defects below 4e-15, weak pressure-work defects below 6e-15, maximum Jacobian defect 4.35e-8. The earlier higher-rate failed legacy storage fixture is preserved. Multiphase entropy-detector conversion remains outside this source's enabled scope |
| Fully coupled EG/EV transport Jacobian | `reference_model/verify_eg_transport_jacobian.py`; `arithmetic-point-eg-jacobian.json` | Smooth finite-strain, fixed-damage case with arithmetic point sources passed; maximum defect 2.14e-8, nonzero pressure/saturation jumps and viscosity |
| Coupled arithmetic/legacy source mass ledgers | `reference_model/verify_weighted_fracture_transport.py`; `arithmetic-point-fracture-mass.json` | Four water/gas–water cases pass independent actual inventories and complete cell fluxes. Maximum global defect below 3e-11 and cell rate defect below 1.6e-9. The short source comparison does not establish propagation convergence |
| Evolving-damage intrinsic fracture transport | `reference_model/fracture_injection.py`; `reference_model/verify_fracture_transport.py`; `fracture-eg-ev-mass.json`, `fracture-eg-ev-t8-coinjection-water-mass.json` | Water-only and gas–water 20-step smoke cases and 800-step runs passed independent actual-mass and complete element phase ledgers. Long-run maximum global defect below 4e-11 and element rate below 1.6e-9. Gas–water raw saturation range [0.0301,0.1651]. Mesh/time refinement is running; earlier near-depletion failure remains preserved |
| Intrinsic Poiseuille fraction sweep and pure fluids | `reference_model/fixed_channel.py`; `fixed-channels.json` | Ten cases passed; includes both pure fluids and finite-damage Brinkman blend |
| Variable-fraction aggregate work/heating | Same fixed-channel suite | Moving-solid and both phase work identities passed; defects below 2e-14 |
| Constant-pressure discontinuous-fraction patch | `reference_model/verify_pressure_fraction_face.py`; `pressure-fraction-face.json` | Zero flow with face term; missing-term negative control gives predicted artificial heating 0.050625 |
| Coupled moving-solid two-fluid box | `reference_model/closed_box.py --jacobian --condense-solid-velocity`; `closed-box-eg-condensed.json` | Parent EG/EV: both phase masses, independent 0D reference, aggregate viscous energy balance and full Jacobian passed; condensed intrinsic/relative forms verified |
| Damage evolution and irreversibility | `reference_model/verify_damage_history.py`; `damage-history.json` | Passed against independent scalar minimization; growth and irreversible unloading |
| Oblique/bent channel geometry | `reference_model/verify_oblique_channel.py`; `oblique-channels.json` | Both fluids passed aligned/oblique nonorthogonal-mesh patches; propagating geometry remains separate |
| Wilson–Landis explicit-surface Figure 4(c,d), parent EG | `reference_model/wilson_landis/consolidation.py`; `figure4-eg-explicit-comparison.json` | Fresh 100/40,200/80,400/160 runs passed global mass ledgers. Finest normalized max series errors: settlement0.002966, pressure0.009422; max differences from digitized published curves0.001685 and0.002795. Listed storage matched using explicitly compressible water |
| Prescribed diffuse-surface Figure 4 counterpart | `reference_model/wilson_landis/diffuse_consolidation.py`; `diffuse-consolidation-refinement.json`, `diffuse-consolidation-sensitivity.json` | Full initial Q2 projection and global mass checks passed through 1600 cells/320 steps. At 320 steps, doubling 800 to 1600 cells changes normalized settlement by 5.69e-5 and pressure by 7.17e-6. Held damage and condensed reservoir differ from the complete source fixture |
| Figure 5 sampled pressure peaks | `reference_model/wilson_landis/analyze_pressurized_crack.py`; all-state admissibility receipts | Historical pressure reversals occur after sampled pore-domain failure. Numerical LEFM differences are preserved as diagnostics and do not establish physically admissible agreement |
| Figure 5 line-seeded mesh refinement | `figure-05-line-seed-three-meshes-labeled.json` | All three meshes fail sampled pore admissibility before their peaks. Apparent LEFM errors of 13.35%/3.89%/1.11% are numerical diagnostics; physical, integration, load-step and domain convergence remain open |
| Figure 5 integration prefix | `figure-05-integration-prefix-labeled.json` | Matched a5/h0.2 Lobatto7 prefix through load 0.25 passes all saved volume/face/corner samples, minimum 0.000816742. Pressure changes +0.4561% versus the domain-failed Gauss baseline; no peak or propagation-convergence claim |
| KGD admissible small-storage calibration | `reference_model/wilson_landis/verify_kgd_calibration.py`; `kgd-calibration.json` | Two 24-probe families check intact/damaged/broken states, pressure storage and undrained stiffness. They expose stiffening in the proposed near-zero-storage calibration. Hydraulic calibration and convergence remain explicit benchmark requirements |
| KGD independent toughness reference | `reference_model/wilson_landis/kgd_reference.py`; `kgd-toughness-reference.json` | Crack-volume, toughness and fixed-volume energy-release checks passed with the rendered caption's squared toughness ratio 1e-6; labeled analytic/published comparison is separate from new MOOSE results |
| KGD graded-mesh EG water ledger | `reference_model/wilson_landis/verify_kgd_transport.py`; `kgd-viscosity-phi0p01-B0p02-R40-mass-audit.json`, `kgd-water-t0p1-mass-power.json` | Initial transient and continuation to V=.1 passed independent constitutive inventory and complete element flux ledgers. Continuation maximum element rate defect 2.84e-10, global defect 2.64e-11; numerical pressure work is 1.10% of injected work and measured integrated energy defect is 7.66e-8. Earlier failed prefixes remain preserved. Full propagation comparison remains open |
| Legacy corner-aperture estimate with physical Q2 deformation | `reference_model/verify_corner_aperture.py`; `corner-aperture.json` | Geometry, rotations, affine openings and interior Q2 variation passed. Interior bubble changes actual energy while retaining vertex estimate; coupled Jacobian maximum defect 6.67e-8. Isolated cohort library only |
| Printed Wilson–Landis trace stress and EG weight | `reference_model/wilson_landis/verify_printed_trace.py`; `reference_model/verify_printed_wl_transport.py`; `printed-wl-transport.json`, `printed-wl-eg-transport-jacobian.json` | Exact symbolic variations, aggregate work, variable-fraction force cancellation and pullback passed. Six compiled cases reproduce stress, heating and independent rate-Hessian resistance to scaled tensor defects below 2e-14; coupled Jacobian maximum 5.59e-7. Explicit opt-in; active intrinsic selection rejects it. Fourteen legacy coefficient cases, fifteen material cases and active intrinsic Jacobian replay passed with the new library. Three same-mesh orientation cases at a=.01024 passed independent mass/work audits; printed stress changes oblique flow by −3.14%/−5.79% but leaves source discrepancies unresolved |
| KGD corner-aperture refinement preflight | `reference_model/wilson_landis/verify_kgd_transport.py`; `kgd-corner-preflight-mass-power.json`, `kgd-corner-h0p25-mass-power.json` | Eight steps at h=.5/.25 pass complete element mass ledgers. Numerical pressure work fractions 3.56%/1.56% are measured; time-dependent physical energy defects remain explicit. Longer propagation pending |
| Same-volume aperture-estimator comparison | `reference_model/wilson_landis/compare_aperture_estimators.py`; `figure-06-aperture-estimator-t0p01-labeled.json` | At volume .01, the corner estimate reduces inlet pressure 45.6% and shear heating 44.5% relative to pointwise stretch. Both histories pass independent mass audits. Same-time volume .1 comparison is being audited; full source range remains open |
| Damage interpolation at its bounds | `reference_model/check_damage_roundoff.cpp`; `provenance/revision-20261203/damage-interpolation-roundoff.json` | Initial witness d−1=4.44e-16 is accepted without clipping. Raw nonzero derivatives and rejection of finite bound violations verified; existing local Hessian defect remains 3.58e-10 |
| Figure 6 initial transient and spatial pressure | `reference_model/wilson_landis/analyze_kgd.py`; `figure-06-viscosity-initial-transient-labeled.json` | Pointwise aperture run completed to V=.1; all restart nodal/element fields match exactly. Inlet pressure remains substantially above published values. Explicit damage-contour extents and pressure profiles prevent an interior pressure from being substituted for inlet pressure; full figure remains open |
| Figure 7 reference profiles and target convention | `reference_model/wilson_landis/compare_opening_reference.py`; `figure-07-reference-targets-labeled.json` | Source legend verified at journal page 284: nominal half-lengths 25/50/75, with upper-face displacement. Independent inviscid toughness profiles integrate to their full volumes within 1e-11. Published viscosity curves retained as targets. Coupled finite-deformation profiles remain pending |
| KGD intact storage and domain scales | `reference_model/wilson_landis/diagnose_storage_scale.py`; `kgd-intact-storage-scales.json` | Uniform-pressure, intact linear estimate at initial crack length 5 gives stored/injected volume ratios 0.639 and 63.9 for R40/R400 with porosity .01 and B=.02. The independently compiled porosity .0001, B=.000101 family reduces these estimates to 6.52e-5 and .00652. This isolates a calibration/domain scale; measured viscosity partitions are recorded below. Toughness partition and low-storage propagation remain unverified |
| Actual finite KGD inventory partition | `reference_model/wilson_landis/diagnose_kgd_inventory.py`; `kgd-*-inventory-partition.json`; `references/notes/kgd-fluid-inventory.md` | Three completed viscosity cases satisfy the pointwise water/total/mineral-volume identity within 5.6e-17 and compiled element inventories within 1.1e-15. Total domain-volume change is negligible. Water increment outside the fixed initial-damage 0.1 neighborhood is 0.00318% at V=.01, R40, and 0.000455% at V=.001, R400. Uniform-pressure storage estimates do not describe these measured viscosity fields; toughness partition and isolated domain convergence remain open |
| Wilson–Landis Figures 1–11 with the new finite solid law | Fresh matched benchmark inputs | Pending |
| Independent fixed-geometry orientation flow reference | `reference_model/wilson_landis/orientation_taylor_hood_reference.py`; `figure-11-discretization-reference-labeled.json` | Six Q2/Q1 reference solves pass residual, continuous-pressure mass and power checks; aligned error from Poiseuille below 4.35e-5 relative. EG/reference flow differences below 0.408% for both trace choices. Larger published orientation discrepancies persist. This is an independent reference, not an active application discretization; reservoir enforcement also differs |
| Periodic orientation reference and opening kinematics | `orientation_taylor_hood_reference.py --periodic`; `figure-11-periodic-reference-labeled.json`, `orientation-prescribed-opening-strains.json` | Three periodic Q2/Q1 references pass mass/power checks; finite-reservoir changes are below 0.879%. Rotated prescribed openings retain compressive principal strains in fully damaged cells. Static relaxation is recorded below; coupled pressure-driven opening and the complete source geometry remain unverified |
| Fixed-damage opening relaxation and transferred EG flow | `relax_orientation_opening.py`; `verify_orientation_relaxation.py`; `figure-11-mechanical-opening-diagnostic-labeled.json` | Three static zero-pressure, zero-toughness cases pass independent energy, free-direction, periodicity and transfer checks. Three subsequent EG flow cases pass complete mass/work audits, with cell defects below 6.8e-20 and relative work defects below 4.7e-13. Aligned flow is unchanged; oblique band/far opening ratios are .87687/.89985. This is a geometry diagnostic, not coupled fracture propagation or published-geometry equivalence |
| Initial toughness mass/work and actual inventory | `kgd-printed-toughness-corner-R40-h0p5-mpi2-workspace400-basic-preflight-mass-power.json`; associated inventory partition | Eight steps complete through V=.001, global defect 4.92e-13 and element-rate defect 7.39e-11. Outside the initial-damage 0.1 neighborhood, added water is 33.0483% of injection. Lower-storage coupled test and full propagation remain pending |
| Fixed-size-source water spatial sensitivity | `finite-well-water-three-mesh-adjacent-changes.json` | All n8/n16/n32 trajectories pass full phase/cell ledgers through t3.2. Final inlet-pressure changes are +23.63% then +2.30%; final damage increase changes +8.17% from n16 to n32 (maximum history difference 12.94% of the n16 peak). Displacement is nonmonotonic. The gas-water n32 run is active; asymptotic convergence remains unproved |
| Scientific review and three editorial cycles | GOAL.md acceptance gates | Intermediate EG numerical snapshot has three exact independent ACCEPTs; final full-project gates remain pending |

The n16,dt=.005 water-only intrinsic fracture refinement stopped at t=2.9790625
after negative pore-volume Newton trials. At the final accepted injected
reference volume 0.029740625, inlet pressure differs by 118.4%, the displacement
probe by −47.3% and maximum damage growth by 172.7% from the interpolated coarse
trajectory. These are failed-prefix sensitivity measurements, not convergence
evidence. See `water-fracture-n16-failed-prefix-comparison.json`. The coarse
gas–water comparison therefore remains a mesh-dependent diagnostic. A native
restart with smaller steps, backtracking and limited increments failed to
advance and retains its actual exit 1 receipt.

Independent volume/facet reconstruction localizes the water-refinement limit
to an element face: at t=2.9790625 the minimum volume-quadrature pore fraction
is 0.0659103 and the minimum face value is 6.71994e-8, with J=0.799672 and
d=0.956392 at that face. The final accepted face value decreased monotonically
over the last saved steps. This is an admissibility boundary of the discrete
trajectory; it does not prove physical pore closure or a converged solution.
See `fracture-eg-ev-water-only-n16-dt0p005-mpi4-t8-roundoff-admissibility.json`.
A n32 spatial study at the same nominal dt=.005 has been launched separately.

The n16 gas–water refinement also terminated with exit 1, at t=2.60484375.
Its independently reconstructed minimum pore fraction is 0.0750147 at volume
quadrature and 4.73206e-7 at a face, with J=0.799645 and gas saturation
0.130931 at that face. The face margin decreased over the final saved steps;
subsequent Newton trials produced negative pore volume. The accepted-prefix
audit passes both phase inventories and all cell ledgers: maximum global
defect 3.1e-11, cell rate defect 1.8e-9 and independent material inventory
defect 5.6e-16 over 525 accepted steps. Neither finer trajectory establishes
a converged gas-effect prediction; no failed run was silently restarted.

The n32 water-only point-source run terminated with exit 1 at t=0.6396484375.
Independent reconstruction gives minimum pore fractions 0.0682979 at volume
quadrature and 2.19328e-6 at a face, with J=0.799855 and p=-0.278079 at that
face. This earlier failure under refinement reinforces the lack of a
converged point-source fracture trajectory. The finite-size source fixture
keeps its physical half-width fixed across meshes and is reported separately;
its smoke tests do not show that the point-source admissibility issue is resolved.

The finite-reservoir orientation fixture passes its aligned preflight at
a=.01,h=.25,width8,length12 with the sole active material and named legacy
comparison flow. Independent cell mass defect is 2.63e-20 and relative
reservoir-work/heating/numerical-work defect is 1.20e-13. The physical heating
integral uses the current/reference J factor. Flow differs from a^3/12 by
4.76e-5 relative. This is a boundary/operator check; rotated length/width/mesh
studies and the complete published aperture sweep remain open. See
`orientation-aligned-a0p01-L12-workspace-mass-work.json`.

The six orientation length-study cases pass independent mass/work audits:
maximum cell defect 1.41e-19 and maximum relative work defect 5.51e-13.
The rotated flow discrepancies remain substantial and are explicitly plotted
in `figure-11-orientation-length-diagnostic-labeled.pdf`. Passing conservation
is not evidence that the published orientation errors are reproduced.

The basic toughness trajectory requested through volume 0.1 stops at
0.02615625 with nonlinear maximum-iteration/dtmin failure. All accepted
volume/face/corner samples remain positive, minimum 0.00894650. Its full
accepted-prefix mass/work audit passes (global mass defect 4.74e-13,
maximum cell rate defect 3.28e-10). This verifies the numerical ledger of
that prefix, not a completed toughness benchmark. The low-storage basic
case reaches 0.01 but has negative corner pore fraction -0.000514814;
its continuation stays stopped. Its independent prefix mass/work audit
passes, with global mass defect 3.11e-13 and cell rate defect 5.97e-10.
Passing that ledger does not repair the negative pore fraction.

The fresh printed-trace, tighter-tolerance sigma0 merger preflight completes
through volume 0.01. Its complete mass/work audit and all-saved-time
volume/face/corner pore checks pass: global mass defect 3.59e-13, maximum
cell mass-rate defect 8.39e-12, minimum pore fraction 0.09994624. This new
trajectory remains separate from the failed historical prefixes. Both stress-
unit interpretations now complete through volume 0.1 with positive sampled
pore fractions and full mass/work audits: maximum cell defects are 1.86e-12
for sigma0 and 1.48e-12 for Eprime. The sigma0 stage through 0.85 is running;
full-range and source-resolution comparisons remain incomplete.
The separate `figure-09-audited-printed-prefix-labeled.json` binds both
complete parent chains and their ledgers. At volume 0.1 their pressures
remain 63.98% and 46.36% below the interpolated digitized Figure 9 value.
These are coarse-prefix discrepancies, not an isolated closure-error
measurement or a completed source-figure comparison.
The compressible-water inventory reconstruction additionally matches
compiled cell masses within 1.25e-16. Fluid-density change supplies 55.9462%
of added mass in the sigma0 convention and 0.248274% in the Eprime convention.
Using inlet pressure uniformly over the final pore volume overestimates
this contribution by factors 33.07 and 10.76. These are measured storage
partitions, not a causal explanation of the source-pressure discrepancy;
see `references/notes/merger-inventory.md`.

The near-zero-strain numerical material checks identify and correct a
zero/nonzero-branch spectral lift and cancellation in the exponential
remainder. The stable rebuilt application passes all 15 material cases,
two known-solution row checks, 2D/3D near-identity controls and both smooth
coupled Jacobian suites (intrinsic maximum 2.14e-8; printed benchmark maximum
5.59e-7). Independent 90-digit differentiation of 36 principal-coordinate
states verifies the stable remainder. The first branch correction leaves
the loaded-crack row measurements unchanged. Its full tangent and nonlinear
convergence remain separate open checks; see `references/notes/newton-domain-recovery.md`.
The stable-remainder loaded replay completes with six unique directions/
increments and 48 row records, four library bindings and zero field-restore
defect. Its global relative differences change by less than 4.21e-13.
Neither isolated numerical defect explains this loaded finite-difference
result. A staged h1 merger control keeps material/loading coefficients
fixed while reducing the recipe's seed half-width with the mesh; source
h0.5 and isolated mesh/seed effects remain open.
An additional diagnostic exports the exact displacement directions, verified
against an independent Q1 mass matrix and complete four-rank nodal coverage.
At the saved sharp state, shrinking increments from 1e-9 to 1e-11 reduces
mechanical-row differences by factors 58.20 and 201.38, while pressure-row
differences grow by factors 53.54 and 75.54. Explicit strain-branch crossings
also decrease substantially. These trends bound interpretation of the
whole-vector finite-difference error; they do not establish a missing
derivative, complete tangent accuracy or nonlinear propagation convergence.

The tiny prescribed-strain storage probe exposed an arithmetic
limit in the former material evaluation. At fixed intact damage, water-rate error was
61.3% for strain increment1e-14, and all active fluid rates are zero at
increment1e-16 despite nonzero exact finite-law increments. The nine cases
include single water and gas-water reductions with independent90-digit
references. The general replacement now uses exact determinant increments,
the difference of the implicit mineral equations and telescoping phase-mass
products. All nine cases agree within3.08e-13 relative error. A varying
3D two-solid/two-fluid history agrees within2.78e-15 absolute error; all
15 material cases, intrinsic/printed coupled Jacobians and a damage-active
storage Jacobian pass. New water/gas-water phase-cell ledgers pass, with
maximum cell defects2.43e-13/4.23e-14. The 16/32/64 EG/EV core flood also
passes with the new library. The solver-stall connection remains unproved. See
`references/notes/storage-increment-precision.md`; all conservation thresholds
and previous run statuses remain unchanged.

The subsequent large-change arithmetic check preserves the same finite
mineral law and backward-Euler masses. The original incremental evaluator
fails an admissible prescribed isotropic compression to stretch1e-6.
Equivalent absolute logarithms and mineral roots handle large changes;
small changes retain the accurate increment equations. All three compression
cases agree with90-digit reference mass rates within7.28e-11, the nine tiny
increments remain within3.08e-13, and the 3D history remains within2.78e-15.
Damage/storage and large-pressure-ramp Jacobian defects are6.30e-8 and1.78e-7.
The new four-step intrinsic water/gas-water histories reproduce every saved
scalar report of the previous evaluator exactly and pass both phase/cell
ledgers. These results are separately named `storage-wide-*` and
`finite-storage-compression-wide`; the extreme compression fixture is an
arithmetic test, not a physical fracture benchmark.

The coarse printed-stress Figure9 continuation with sigma0-unit fluid
modulus fails at minimum time step after volume0.329765625, before its
requested0.85. Its57 accepted continuation steps pass the water mass/work
audit, with maximum global/cell-rate defects6.77e-14/8.69e-12; every saved
volume, face and corner sample has positive pore fraction, minimum0.0986661.
Endpoint pressure0.262421 sigma0 is13.86% above the interpolated digitized
source value0.230473 sigma0. This is a verified prefix of a failed run,
with h=2 versus source h=0.5; full merger agreement remains unverified.
See `merger-printed-spectralfix-h2-sigma0-failed-prefix-comparison.json`.

The fixed-seed merger startup comparison now includes h=2,1,0.5 at
injected volume0.001, with the same physical seed half-width1 and frozen
library. All three executions and full mass/work and sampled pore audits
pass. Inlet pressure rises26.62% and187.26% on successive refinements;
the common-position opening changes-3.19% and+3.95%. The source point
pressure is unconverged and opening is nonmonotonic. Common-position
enriched pressure traces and their one-sided ranges are retained in
`merger-fixed-seed-three-mesh-startup.json`; the labeled Figure9 diagnostic
does not establish a full merger or published-curve match.

The R400 h0.5 stable-storage Figure6 control completes volume0.01 with
exit0. Its independent full mass/work audit gives global defect1.55e-12
and maximum cell mass-rate defect1.99e-9; all saved volume/face/corner
pore samples are positive, minimum0.00360219. The same-library zero-step
native restart preserves physical fields exactly on four ranks. Adaptive
continuation toward volume0.1 is live; temporal convergence remains open.
The published startup pressure stroke is clipped at the plot ceiling, so
the raw digitized center near volume0.01 cannot support a pointwise
pressure error score. The new labeled page qualifies this comparison.

The gas-water n32 fixed-support case completes320 steps through time3.2.
`finite-well-gas-water-n32-saved-bounds-global-mass.json` verifies the full
saved Q1+P0 saturation range[0.09562670,0.10062954] and compiled global
phase inventory defects below7e-13. This is a narrower check than the
independent constitutive and complete element-flux audit still running.
It does not establish a converged gas effect or full constitutive audit.

The independent batched intrinsic finite-well auditor passes360
constituent mass/fraction comparisons against scalar Brent roots, with
maximum absolute difference5.00e-16. Five complete saved-data regressions
against completed scalar audits (water/gas-water n8 and n16, water n32)
agree within8.89e-16 across inventory defects, both phase ledgers, raw
saturation bounds and numerical pressure work. Source, quadrature, frozen
entropy coefficients and all acceptance thresholds are unchanged. The
original scalar verifier and its live n32 gas-water audit are preserved.
See `batched-finite-well-auditor-regression-r1.json`.

The n32 gas-water batched full audit completes with independent constituent
mass defect3.89e-16 and maximum gas/water element mass-rate defects
5.36e-12/1.12e-11; global defects remain below7e-13. The original scalar
audit is preserved and still live. All six fixed-support n8/n16/n32
water/gas-water trajectories now have passing full phase/cell audits.
`finite-well-water-gas-three-mesh-comparison.json` quantifies the remaining
sensitivity: gas-water final source pressure changes+23.67%,+2.42% and
maximum damage growth+1093.09%,+10.66% on successive refinements. The n32
gas effect is-3.04% in source pressure and-4.54% in maximum damage growth.
No asymptotic convergence or converged gas effect is established.

The fixed-physical-start temporal fixture preserves all n16 physical and
spatial input bytes, changing only dt and proportional dtmin. Both dt0.01
and0.005 inject reference mass0.0319 by time3.2 after the same switch at0.01.
The four-step coupled gas-water witness passes phase ledgers, with maximum
cell rate defect1.83e-11. The deliberately incorrect dt-based source rule
produces a gas inventory error5.00e-6 and is rejected. Full water/gas n16
baseline audits agree within8.89e-16. See
`finite-well-fixed-start-audit-verification.json`; full time refinements are
running or queued, without a convergence claim.

The first adaptive R400 continuation was interrupted after its last accepted
volume0.022359375; its exit status is unknown and all original simulation
handles are absent. The preserved prefix passes full mass/work and all-saved
volume/face/corner pore audits: maximum cell rate defect1.25e-9 and minimum
sampled pore fraction0.00576096. A new same-library native restart probe
preserves all physical fields exactly on four actual bound ranks. Its
continuation is live under a distinct case name; the interrupted execution
is not relabeled as successful. See the interrupted-prefix restart gate
and `kgd-printed-viscosity-R400-h0p5-storage-adaptive-restart1-t0p1-restart-probe.json`.

All six n8/n16/n32 finite-well water/gas-water dt0.01 trajectories pass
the all-saved-state admissibility diagnostic:321 states each, with9 volume,
12 one-sided face and4 corner samples per cell. The smallest sampled pore
fraction is0.190202 and the smallest deformation determinant is0.987901.
Scalar Brent pore reconstructions agree within1.12e-15 and compiled phase
inventories within4.45e-16. This is a separate physical-admissibility gate;
positivity between samples and propagation convergence are not certified.
See `finite-well-six-cases-all-state-admissibility.json` and its labeled
margin-history PDF.

The original full scalar audit of the completed R400 volume0.01 control
has now finished independently. It reproduces the batched cell-rate defect
within8.28e-25, global mass defect exactly and pressure-work measurements
within7.95e-19. Constitutive mass reconstruction differences remain below
6.86e-16. The scheduling coordinator released its allocation and resumed
all six stored old worker identities; they are no longer suspended.

The superseded old-arithmetic R400 control is subsequently retired
intentionally at volume0.007, after preserving29 output/input/checkpoint
files and its terminal receipt and scientific audits. The accepted prefix
passes full mass/work (global9.21e-13, cell-rate9.24e-10) and all-saved
sampled pore checks (minimum0.00360219). Its nonzero exit is retained with
the intentional-retirement explanation; it is not a completed benchmark
or a solver-reported failure. The two advancing toughness workers remain
active. The old absent h1 queue is replaced by a detached two-rank
wide-storage h1 study; its Eprime staged input matches the earlier recipe
byte for byte. Full coupled results remain pending.

The new Figure11 prescribed-localization gate preserves six earlier default
inputs and meshes exactly. Both localization patterns have opening volume
per reference length0.01024 within3.30e-17 in direct mesh integration. A
fresh same-library aligned pair passes complete EG cell mass/work and
saved-Q2 opening-volume audits. Conductances relative to the ideal slit
are1.000043514 and1.003125365, a0.30817% pattern difference. These are
fixed-geometry implementation/flow checks; node position, damage support
and discrete outer truncation change together. All six cases now pass their audits:26.57° orientation changes are-27.276%
and-25.459%;45° changes are+11.376% and-26.547%. Neither pattern recovers
both source markers. Maximum cell/work defects are9.33e-20/7.92e-13.
Source identification and the full aperture sweep remain unresolved. The earlier
v1 monitoring-path failure is preserved separately and supplies no verified
loader-bound result. Production remains parent EG with quadratic displacement.

The batched orientation auditor preserves the scalar three-point cell/face
flux, pressure-penalty work and heating reconstruction. Twelve bound complete
saved-field comparisons pass across both trace conventions, three angles,
penalty variants, node-centered openings and relaxed displacement fields;
maximum relative physical-integral difference3.34e-12. Production cell/work
tolerances are unchanged. Evidence:
`batched-orientation-auditor-regression-r2.json`. These comparisons verify
array evaluation, not new PDE solutions or published-figure agreement.

The full Figure11 aperture-range counterpart has78 explicitly staged cases
(26 apertures, three angles), gated behind completion of the six-case
localization study. It retains the recorded finite strip and between-node
geometry, printed benchmark stress, sole finite solid law, EG pressure and
Q2 displacement. Every case requires actual library binding, successful
execution, full cell/work and saved-opening audits. The controller has begun the first
solve after all six prerequisite cases passed. This is incomplete
source-figure verification; source mesh/domain matching
remains unresolved. See `orientation-fullrange-v1-staging.json`.

The interrupted R40 h=0.2 Lobatto7 recovery-ready prefix is now independently
audited through0.0001875 (two accepted steps, target0.001): global/cell mass
defects6.00e-15/5.09e-11, sampled minimum pore fraction2.56668e-4 and mineral
root difference8.89e-16. Its null exit and missing original terminal loader
receipt remain explicit. Integrated time-discrete energy defect is29.99%
of injected work; no energy-convergence claim follows. A same-theory
physical-field continuation is staged with fresh numerical material history;
four-rank zero-step continuity and full subsequent audits remain required.
See `recovery-ready-r40-physical-restart-staging.json` and the interrupted
prefix mass/pore receipts. No duplicate simulation has been launched.

The h1 Eprime merger preflight completes0.01 with mass/cell defects
6.91e-14/2.28e-13 and all-saved sampled pore minimum0.0998507. The discrete
energy defect is5.46% of injected work; it remains a diagnostic. A same-
first-step comparison of seed half-width1 and0.5 at h1 gives+61.18% inlet
pressure and+10.86% common-position2u_y(0,1), with different actual grids,
damage support, original probe positions and MPI count explicitly recorded.
This is a combined geometry sensitivity, not isolated seed effects or mesh
convergence. The labeled comparison is included in the45-page dossier.

The recovered R40 fine-prefix runner is now frozen and queued against
actual four-worker availability, with one slot reserved for orientation.
It requires a four-rank zero-step continuity and actual-loader gate before
coupled advance. No new fine-prefix application has yet been launched;
queue state is not scientific verification.

The compiled transient equivalent-solid reduction now passes four16-cell
startup runs (water-only and gas–water, each single A and calibrated A/B).
Same finite law, intrinsic shear, parent EG/EV and Q2 displacement; all saved
nodal/element fields agree within3.69e-14. Actual-constituent scalar cell
inventories agree within3.61e-16. Global/element phase defects are at most
3.55e-13/1.74e-11. Damage remains constrained at its initial value; this is
not growing-crack, large-deformation or mesh/time-convergence evidence.
Receipt: `transient-equivalent-solid-reduction-r2.json`.

The active-damage equivalent-solid reduction passes four new coarse cases
with declared rate1 and Gc2.5e-5. Damage grows3.63e-5–4.55e-5 monotonically;
single A and equivalent A/B damage histories match exactly. All-field
difference is at most6.95e-14; independent scalar inventory defect4.17e-16;
global/cell phase defects6.57e-11/1.36e-9. These are short coupled
implementation checks, not resolved propagation or convergence. Explicit
material-data auditing reproduces four old ledgers exactly and rejects
wrong toughness with3.56e-5 inventory error (required2e-10).
See `transient-growing-damage-solid-reduction-r2.json`.

The unrequested-elastic-work optimization passes15 independent material
probes, volume/coupled box Jacobians (max6.36e-8/5.77e-8), direct old/current
energy initialization, six old/new prescribed-flow consumer masks, one16-cell
EG/EV core flood and a same-input evolving-damage gas/water replay. All
steady-flow and evolving-damage replay fields match exactly; core physical
fields differ at roundoff. Initialization always computes the full response.
This is evaluation-work verification, not new figure matching or convergence.
See `active-property-evaluation-verification.json` under provenance.

The compressible-water merger's derived undrained metadata now includes
fluid storage. Six reference-state sealed-compression HEX27 probes give
maximum relative bulk-tangent defect1.71e-10 and water-mass defect9.72e-16.
Both generated propagation inputs remain byte-identical. Historical22
receipt corrections are recorded as sidecars; original receipts and frozen
running cohorts are unchanged. This is an analytical/material gate, not
propagation or figure agreement. See `merger-fluid-storage-metadata-r1.json`
and `references/notes/merger-undrained-metadata.md`.

The circular exterior reference has an exact symbolic equilibrium/traction
check,72 independent exterior volume-energy versus boundary-work checks
(maximum defect7.58e-14), and144 finite-annulus convergence checks. Removing
modal cross-coupling gives at least4.97% work error and is rejected. This is
an analytical boundary reference, not the published source algorithm or an
implemented MOOSE boundary. Its single-mesh QUAD9 prerequisite passes three
geometry refinements and two compiled four-phase constant-material probes;
volume differences are below1.47e-14. See `circular-exterior-reference-r1.json`,
`circular-mesh-material-r1.json` and `references/notes/circular-exterior-boundary.md`.
Manuscript traceability, exterior pressure/loading selection, consistent
boundary residual/Jacobian and coupled modal/radius convergence remain open.

The circular exterior now has manuscript traceability and three implemented
objects. The corrected cf1 build passes four independent discrete saddle
systems (all-field defect2.54e-14, boundary work1.89e-14, full Jacobian1.65e-8),
another G/K calibration, and a two-rank replay (field difference1.78e-15).
Four actual finite-material mechanical patches pass independent energy,
volume, modal projection and virtual work (max9.48e-12). Geometric refinement
reduces normalized affine displacement error1.8181e-4 to2.3613e-5. These
prescribed-pressure/damage patches do not test phase transport or fracture.
The failed first unsigned-sign candidate remains archived and was never used
by a figure run. Scientific review, exterior loading/state selection, circular
no-normal-flow constraints, complete coupled work/ledgers and modal/radius
convergence remain required before hydraulic adoption.

The native R400 continuation now completes volume0.1 with39 audited steps,
global/cell mass defects1.48e-11/6.02e-10 and all-saved sampled pore minimum
0.00452233. Its integrated energy defect is0.6114% of injected chemical work;
numerical pressure work is0.0618%. A newly labeled R40/R400 comparison shows
3.81% lower endpoint pressure and0.0711% greater opening in R400. Refined
intervals, steps, restart history and frozen libraries differ, so this is not
an isolated domain study. Raw endpoint pressure differences from digitized
source centers are+10.02%/+5.83%, both within broad retained stroke bounds.
Full source range and boundary matching remain open. The46-page comparison
dossier now includes this completed-segment page.

The original Figure11 full-range controller stopped after64 audited cases:
the next solve exits0 but fails the3e-11 cell-mass gate at1.2034e-10.
Stricter Newton/MUMPS refinement fails to converge. Decimal-load trials pass
mass/work but fail the unchanged1e-8 full pressure homogeneity gate.
Those failures remain preserved. Exact binary loading, with consistent
absolute nonlinear scaling, passes flux/CG-pressure/P0-pressure/heating
homogeneity to roundoff, the original cell/work/geometry gates, and a largest-
aperture guard. A continuously mapped first replay passes before a new frozen
controller advances the14-case upper range. These are normalized actual-load
ledgers; unit-load absolute residuals are not back-certified. See
`orientation-binary-qualification-r4.json`,
`orientation-binary-tail-v1-staging.json` and
`references/notes/orientation-pressure-normalization.md`.
The47-page dossier includes the original64-case accepted prefix. Source
geometry, pressure accuracy and complete figure agreement remain open.

The first circular DG1 multiplier trace candidate fails its preliminary0.05
conditioning gate at subdivision16. A separate diagnostic retains that
failure. A replacement DG0 reaction multiplier with explicit phase-pressure
lifting passes the same threshold (minimum0.94291) and boundary pressure/mass
and reaction work checks on four meshes and two deformation states. This is
an analytical boundary-space gate, not a MOOSE or coupled-flow result.
See `normal-flux-pressure-lift-reference-r1.json` and
`references/notes/circular-normal-flow.md`. Trace the replacement in the
manuscript before implementing it; then require full phase ledgers, work,
manufactured slip, Jacobian, serial/MPI and mesh/radius checks.


The completed Figure5 controls now compare a5 L7/L9 and a10 L7, using the
actual clamped finite-square boundary. The a5 pressure peaks differ by
0.001724%; the a10 peak is 4.24% above LEFM and 6.75% above the nearby source
marker. Different libraries, load controls and exterior assumptions prevent
a convergence or published-figure reproduction claim. The corrected labeled
49-page dossier and input-bound evidence are recorded in
`completed-figure5-and-finite-well-time-controls.json` under provenance.
Both n16 half-step finite-well trajectories pass 641 saved-state sampled pore
checks. Final pressure changes are below 0.0009%; startup differences reach
0.86% of peak. Rank count changes 4 to 2 with the time step; spatial gas-effect
convergence remains open.

The new moving circular A/B gas/water fixture solves actual finite aggregate
equilibrium with separate compressible fluids and the conservative circular
exterior. At 20 cells over two accepted advances, separate global inventories
and aggregate interior/exterior weak power pass. The independent material
chemical-conjugacy identity also passes. These are implementation and
material-identity gates, not moving-cell mass, numerical chemical-work or
physical fracture validation. The first two work-auditor failures are
preserved: an absent INITIAL volume output and an incorrect reference
exterior off-diagonal coefficient. Correcting that coefficient leaves the
production equations and 2e-8 power gate unchanged. See
`CIRCULAR_MOVING_TWO_FLUID.md` and the new receipts. Full-matrix finite
differences at the initial tension/compression switch are distinguished from
tests at later strained iterates; global initial-switch agreement is not
claimed. Moving phase ledgers, numerical work, detector checks, convergence
and scientific review remain open before hydraulic-figure adoption.


The moving circular EG phase audit now reconstructs full reference fluxes,
tensor pressure penalties, separate CG/cell mass rows, the same-state entropy
detector, accepted-state viscosity, relative phase momentum and normal
boundary work. Six serial/MPI/mesh/time cases pass their positive checks:
maximum cell/CG residuals 6.61e-13/2.23e-13, sensor error 5.05e-9, relative
phase-work error 2.03e-13 and absolute combined energy defect 1.18e-13.
Signed numerical chemical work and measured backward Euler material/exterior
defects are recorded separately from intrinsic/Darcy heating.

The original 320-cell audit stops because the omitted continuous-adjoint
signal 2.69e-12 is below the unchanged 3e-11 mass gate. The failed log and
source remain intact. Its final positive-check receipt explicitly binds the
coarse-case omission witness; all four coarse omissions exceed their
original thresholds. Positive fine-mesh tolerances are unchanged. This is a
scoped omission witness, not a claim that every refined case detects every
omission at the same absolute scale.

The standalone labeled `circular-moving-mesh-time-controls-r2.pdf` records
20/80/320-cell and 2/4/8-step comparisons. The last mesh refinement changes
radial/tangential nonuniform modes 0.00721%/0.1026%. The last time refinement
changes them 2.72%/4.01% and heating 3.57%, despite a mean-pressure change of
only 0.000494%. Temporal accuracy remains unresolved. Circle geometry changes
with mesh. These tests do not establish radius/mode/source-loading accuracy,
fracture growth or hydraulic-figure adoption. See
`references/notes/moving-circular-eg.md` and the active equation map.


Nonzero exterior loading now has nine finite-pressure mechanical patches,
using the parent phase-volume weights. Prescribed-pressure A/water and
A/B/gas/water cases pass independent pressure-transform virtual work, stored
energy and volume checks. Their finite/linear dilation differences halve
with pressure: A/water 0.3934%/0.1964%/0.09809%, A/B 0.4295%/0.2142%/0.1070%.
Two curved meshes approach the nonlinear ideal-circle reference. These
intact patches do not solve phase transport or verify crack propagation.

Three fully coupled closed A/B gas/water ramps with prescribed exterior
pressure and remote nominal stress pass both EG phase ledgers, frozen EV,
normal/relative phase work and the combined energy ledger. The far-motion
and remote-stress source powers are retained separately; omitting either
fails the original 2e-8 absolute energy gate. The exterior backward Euler
defect agrees with the positive quadratic change of perturbation modes.
Serial/MPI fields agree within 7.73e-16 scaled error. The largest combined
energy defect is 9.49e-14. The half-step total nonuniform radial/tangential
amplitudes change 4.93%/4.40%; raw perturbation coefficients change about 8.1%.
The labeled comparison and receipt distinguish those frames. Time accuracy,
radius/mode and source-loading convergence remain open before source-figure
adoption. Scoped C6/C7 acceptance is recorded below. See `LOADED_EXTERIOR.md` and
`loaded-exterior-finite-and-coupled-checks-r3.json`.


C6/C7 now has three independent exact ACCEPT simulated reviews on
snapshot 336a354846b4e0cb2d5ab7c3c59571e3769113abd308bd7b83428923bc2c3fdc.
Three subsequent Foster checks required no source edits; scientific source,
structural/digit invariants and PDF identity preserve that scoped acceptance.
The review response fixes executable-relative resources, the live absolute
mesh path and dependency records. A relocated frozen coupled replay reproduces
all saved fields exactly and passes fresh independent mass/work audits.
See `circular-boundary-scoped-acceptance.json` in provenance.

The supplemental quarter-step and 80-cell prescribed ramps pass the original
ledger gates. The next time halving changes total nonuniform modes 2.97%/2.61%;
the 20-to-80-cell change at dt 0.005 is 0.178%/0.856%. These are sensitivity
controls, not established time accuracy. New rectangular-core circular mesh
geometry has sampled positive Jacobians and conforming complete boundaries.
Its coarse h = 1 case fails the unchanged 1e-4 relative-radius target; h = 0.5 and
h = 0.2 pass. Geometry alone does not verify a fracture field or growth threshold.


Six new fixed-damage circular crack cases pass independent scalar-potential
mechanical work, reference energy, volume and sampled positive-pore checks.
They use the sole finite material with A/water, prescribed uniform pressure,
Q2 displacement and explicit parent-weighted exterior coefficients. No flow,
phase-mass or damage equation is solved in these mechanical controls.
The u_y(0,2) probe changes -0.00184% for radius 30 to 60, below 1e-9% for
four to eight modes, +25.02% for h = 0.5 to 0.2, and -49.70% between zero
remote total stress and zero far-field strain. The last choice changes
prescribed physical loading and is not a discretization error. Radius
changes the graded ring; mesh refinement changes the circle approximation.
These are sensitivity controls, not spatial convergence or source matching.
See `FIXED_CIRCULAR_CRACK.md` and
`circular-fixed-crack-boundary-mesh-controls-r2.json`. A further h = 0.1
calculation is separate and must pass its audit before use.


The h = 0.1 fixed-profile calculation reached the 16-iteration limit without
convergence. The failed receipt and log remain preserved. Increasing only
the iteration budget to 80 gives a converged state with the same equations,
load, tolerances and library; its independent mechanical audit passes.
The u_y(0,2) sequence is 0.0006962054, 0.0008704074 and 0.0009659976 on
h = 0.5, 0.2 and 0.1. The last change is 10.98%, so spatial convergence
remains unresolved. The maximum sampled displacement-gradient norm increases
from 0.00265 to 0.00808 and 0.01790. The labeled three-mesh plot is separate
from the published-figure comparison dossier.

Zero-pressure finite preparation now solves displacement and damage from a
prescribed damaged line. The exponential profile is only a solver guess;
irreversible history begins after this prepared state. Independent scalar-
potential initial and loaded phase KKT checks pass, including gradient and
wrong-pressure negative controls. The prepared native checkpoint reproduces
all initial fields and boundary amplitudes exactly during a two-step pressure
loading preflight. Damage never decreases. All saved-state pressure, energy,
volume and sampled pore/J checks pass. Independent directional work retains
both water-pressure-volume work and prescribed far-field motion, with measured
signed material finite-step and positive quadratic exterior remainders.
Both source omissions fail the original relative work gate. See
`PREPARED_CIRCULAR_CRACK.md` and
`circular-prepared-crack-and-pressure-prefix-r1.json` in provenance. These are
mechanical pressure-bath checks; they do not solve phase transport or establish
a propagation pressure, spatial/time convergence or Figure 5 agreement.

The finer h = 0.2 preparations for half-lengths 5 and 10 now pass initial
damage and mechanical-work audits. The a = 5 eight-advance continuation to
pressure 4e-5 passes all four independent checks, including a zero-pressure
omission signal 1.90e-4 above the unchanged 1e-5 phase gate. Its primary damage
receipt is `circular-prepared-pressure-a5-h0p2-R30-m8-t1p1-phase-r2`;
the source-ambiguous `phase-r1` is excluded. See
`circular-fine-pressure-eight-advance-qualified-r1.json` in provenance.
The fixed-history KKT correction and eight analytic box-minimizer checks are
recorded separately in `loaded-phase-fixed-history-KKT-r1.json`. The labeled
opening/contour plot is a saved-path diagnostic, not a critical-pressure result.

The fixed-pressure stability protocol is recorded in
`references/notes/pressure-controlled-propagation-criterion.md`. Exact algebra
checks in `prescribed-pressure-stability-algebra-r1.json` verify the affine
exterior contribution to the pressure conjugate and the modal correction
needed when comparing successive pressure steps. A positive-definite quadratic
control has a negative load-conjugate slope, demonstrating why that slope alone
cannot certify instability with this prescribed affine background. This is a
finite-dimensional algebra check; no fracture eigenmode or propagation pressure
is established by it.

The scalar finite potential now supplies a fixed-pressure curvature check in
the saved displacement direction and the damage direction restricted to free
vertices. Both tested accepted states pass three difference-size checks and
have positive curvature in this two-dimensional subspace; six exact quadratic
controls include an indefinite Hessian. The fixed affine-background correction
is retained. See `fixed-pressure-two-direction-curvature-r1.json` in provenance.
These states have different pressures and resolutions; the check establishes
neither spatial convergence nor full constrained stability.

The length10 five-step pressure prefix passes native history, phase equilibrium,
mechanical and source-power audits. The length15 zero-pressure preparation also
passes phase and mechanical checks. Their provenance records are
`circular-a10-pressure-five-advance-qualified-r1.json` and
`circular-a15-prepared-crack-r1.json`; longer pressure paths remain separate.

Explicit `--allow-failed-prefix` support retains failed execution status while
auditing only accepted saved states, with both requested and accepted endpoints
recorded. Ten synthetic guard controls pass. A completed coarse-run regression
reproduces every common result of the four original audits exactly, with
unchanged numerical gates. See `explicit-pressure-prefix-reader-verified-r1.json`.
An audit pass on a prefix does not establish completion of its failed run or
identify a critical pressure. Physical failed-prefix audits remain pending.


## GOAL item 9: flow resolution in a propagating opening

Status: **outstanding** for both the single-fluid and capillary gas--water
cases. Protocol: `reference_model/wilson_landis/OPENING_RESOLUTION.md`.

| Gate | Category | Required evidence | Current status |
| --- | --- | --- | --- |
| Objective opening and current-cell measurement | Implementation / finite deformation | Common-coordinate solid-side trace extrapolation, affine/rigid-motion controls, known localized opening, actual quadratic-map cut spacings and cell counts | Geometry controls pass (`opening-current-geometry-controls-r4.json`); first saved-field diagnostic recorded; physical side acceptance and localization/flow extraction pending |
| Fixed-width baseline | Analytical | Applicable pure-fluid and uniform-fraction slit profiles and cubic conductance with independent aperture | Existing scoped evidence; not a propagating-opening pass |
| Single-fluid moving opening, physical viscosity | Coupled convergence / physical validation | About 8 actual current elements versus 16, then 32 where needed; matched stages and distances; separate opening/damage/velocity-gradient localization; profiles, integrated flux and applicable conductance | Outstanding |
| Capillary gas--water moving opening, physical viscosities | Coupled convergence / physical validation | Repeat after single-fluid acceptance; both intrinsic velocities, phase fluxes and mass ledgers, capillary work and appropriate conductance reference | Outstanding |
| Resolved range and tip limit | Convergence / reporting | Measured opening interval and uncertainty, smallest verified opening, closest verified distance behind tip, unresolved/failed stations, material/loading range and refinement differences | No range established |
| Matched Wilson--Landis correction | Source fidelity | Retain and label the published apparent-viscosity correction in the matched benchmark branch | Retained; separate from physical-viscosity evidence |

Working spatial targets are 2% opening and phase-flux differences, and 5%
relative L2 profile-difference and peak-speed errors. Record raw errors and
sensitivity to 2%/5% accuracy levels. Preserve the existing conservation,
positivity, Jacobian and weak-work gates. Control longitudinal/time error and
stabilization influence. Eight is tested, not presumed sufficient. A fixed
slit, a pressure-bath mechanical prefix or a damage-band element count does
not close either propagating-flow gate.


## One-solid conservative manuscript specialization

The active equations now use one solid and separate conservative gas and water
masses. Solid reference mass is fixed. The action, thermodynamic identities,
weak forms and entropy detector contain no chemical source or transfer-potential
terms. The finite constitutive law and small-opening reduction are retained.
The equation-map header records the label migration and interface status.

| Gate | Evidence | Status and scope |
| --- | --- | --- |
| Accepted finite energy and reduction displays | Twelve normalized source-display comparisons against the archived pre-specialization source | Unchanged; no claim of complete hydraulic recovery |
| Exact constitutive reduction | `reference_model/reduction/proof.py`; `build/reference-model/reduction/symbolic.json` | Ten exact identities pass |
| Numerical constitutive reduction | `reference_model/reduction/check.py`; `build/reference-model/reduction/evidence.json` | Energy, stress, fluid content, damage and microstress converge under the prescribed small-opening scaling; finite intact law, compression split and frame indifference pass |
| Conservative two-fluid power and variable-fraction tests | `reference_model/reduction/verify_two_fluid_power.py`; `one-solid-two-fluid-power-r1.json` | Exact intrinsic-gradient, flux/solid variation and aggregate-heating identities pass; integrated omission controls detect missing fraction-gradient work for moving and stationary solids |
| Source and rendered manuscript | `provenance/one-solid-conservative-specialization-20261204-r1.json` | Build, cross-references and delimiter layout pass; pages 2, 13 and 20 inspected |
| One-solid interface and coupled checks | Current one-solid receipts below | Material, Jacobian, storage, matrix EG, capillary box and intrinsic slits pass; full propagation and spatial capillary transport pending |
| Scoped scientific acceptance | `reviews/one-solid-conservative-20261204-r2/acceptance-summary.json` | Three exact ACCEPTs for the specialized equations; later new results and whole-project final review remain outstanding |
| Moving-opening resolution | GOAL.md item 9 | Outstanding |

The power check uses prescribed analytic fields. It verifies the derived work
identities, not a coupled MOOSE solution, transport convergence or an opening
resolution range.


## One-solid implementation and core-flood baseline

The material accepts one solid datum and intrinsic densities in s/g/w order.
The solid reference mass is fixed. Aggregate momentum consumes that single
mass. There is no selectable second solid or variable solid-mass evolution.

| Gate | Fresh evidence | Outcome |
| --- | --- | --- |
| Compiled finite material | `one-solid-compiled-material-r1.json` | Ten finite, nonuniform, capillary/compressible and single-water cases pass independent scalar-energy expectations; multi-solid input rejected |
| Variable solid-mass rejection | `one-solid-retired-variable-mass-r1.json` | Fails explicitly before computation |
| Volume FE Jacobian | `one-solid-volume-jacobian-r1.json` | Relative Frobenius defects 6.38e-8; local mass constraints, not transport evidence |
| Complete phase storage | `one-solid-storage-history-r1.json` | Four prescribed states pass reconstructed gas/water backward-Euler differences and constant solid mass |
| Matrix centered EG/entropy-viscosity flood | `one-solid-core-flood-eg-ev-r1.json` | 16/32/64-cell L1 errors 0.05376/0.03028/0.01701 under joint mesh/time refinement; phase mass and independent coefficient/freeze reconstruction pass |
| Core-flood figure | `one-solid-core-flood-eg-ev-r1-figure.json` | Profiles, pressure, breakthrough and errors included in active manuscript; raw undershoots reported |
| Prepared-pressure work diagnostic | `pressure-envelope-work-diagnosis-r1.json` in provenance | Analytic envelope derivative and refined differences resolve old fixed-step failure without relaxing gates; failed executions remain failed |

The one-solid interface proof and source bindings are in
`provenance/one-solid-interface-and-core-flood-20261204-r1.json`.
Spatial capillary matrix flow, circular fracture input adapters, full
KGD/Wilson--Landis comparisons and item 9 remain outstanding. Older receipts
retain their old interface and scope. No matrix result closes a fracture gate.

## One-solid capillary, closure and coupled-input checks

The archived bindings and exclusions are in
`provenance/one-solid-coupled-capillary-slits-and-source-allocation-20261204-r1.json`.
These results extend the implementation baseline; they do not complete item 9.

| Gate | Category and evidence | Outcome and limit |
| --- | --- | --- |
| Homogeneous capillary storage/work | Implementation; two `one-solid-capillary-box-*-r2.json` receipts and `one-solid-capillary-box-field-reference-r1.json` | Both phase masses, all saved fields and weak work pass in intrinsic/relative variables; maximum Jacobian defect 5.89e-8; no spatial capillary transport |
| Intrinsic fixed-opening flow | Analytical / implementation; `one-solid-intrinsic-fixed-channels-r2.json` | Twenty cases pass actual phase-fraction and width sweeps, both pure-fluid limits and variable-fraction work; maximum flux defect 5.93e-9 and weak-work defect 5.01e-15 |
| Point source with auxiliary boundary faces | Implementation; completed old-library r2 and fixed serial/MPI2/relocated receipts | Old boundary dilution reproduced; corrected arithmetic bulk-cell allocation passes eighteen cases; initial bootstrap-failed r1 excluded |
| Single-water coupled KGD input port | Implementation; `one-solid-kgd-printed-corner-R40-h0p5-port-r2.json`, mass/work and endpoint-work audits | Two accepted steps; global mass 5.97e-15, cell mass-rate 2.27e-10, relative endpoint work 1.14e-7 against unchanged 2e-6 gate; finite square, no figure or propagation agreement |
| Source-fix KGD replay | Regression; `one-solid-kgd-point-source-bulk-filter-replay-r1.json` | Identical inputs and exactly identical saved fields before/after bulk-source fix; cannot explain earlier KGD differences |

The finite-step energy difference has a measured signed material backward-
Euler remainder. Endpoint weak work passes after accounting for that remainder;
no energy-stability theorem or zero raw energy defect is claimed. The published
apparent-viscosity correction remains in the source-matched preflight. Physical-
viscosity propagating-opening convergence remains a separate outstanding gate.

## Opening and actual current-cell measurement controls

`opening-current-geometry-controls-r4.json` passes seven groups of independent
geometry checks. The known localized-jump traces are objective under finite
rotation and common deformation. Exact curved-edge lengths and bubble inverse
maps detect loss of quadratic geometry. Known uniform current meshes recover
8, 16 and 32 elements. In a deliberately localized opening, nominal reference
counts 8/16/32 still give only two intersected current cells and effective
counts 1.60/1.78/1.88. Invalid/ambiguous geometry is rejected.

`one-solid-kgd-current-opening-diagnostic-r4.json` applies the measurement to
two sections of the accepted short, source-corrected finite-square preflight.
Candidate openings depend on side-fit choices, and current cell sizes greatly
exceed those candidates. No physical sides or resolved range are accepted.
The first reader attempt failed on masked-array handling before measurements;
its failure receipt and source are preserved. These diagnostics supply no
new propagating-crack, physical-viscosity or figure-reproduction pass.

## One-solid circular KGD coupled baseline

The circular adapter uses the finite solid, a zero-width damaged seed line,
zero-pressure mechanical preparation, explicit linear exterior moduli, EG
pressure and quadratic displacement/relative volume flux. The named source
comparison retains the printed trace and published viscosity correction.

| Gate | Evidence | Outcome |
| --- | --- | --- |
| Preparation and transfer | `one-solid-circular-kgd-R30-h0p5-m4-r3-prepare.json`; mass audit below | Equilibrated finite-material state; Q2 displacement/Q1 damage match within 5.56e-17; non-DOF boundary output differences recorded separately |
| Curved-mesh constitutive inventory and every CG/P0 mass row | `one-solid-circular-kgd-mass-r3.json` | Two advances; constitutive average 2.42e-16, global mass 6.52e-15, cell rate 7.38e-11, continuous rate 4.50e-11 |
| Combined interior/fluid/exterior endpoint work | `one-solid-circular-kgd-endpoint-work-r2.json` | Maximum relative defect 1.56e-10 against unchanged 2e-6; material/exterior remainders measured separately |
| Exterior modal and normal-flow constraint | Same work receipt | Modal defect 8.05e-20, face-mean reference normal volume flux 2.95e-26; current normal/total flux L2 ratio about 1.4%, so no pointwise finite-mesh constraint claim |
| Nonlinear stopping control | Earlier `one-solid-circular-kgd-endpoint-work-r1.json` and tighter replay | Initial 2.93e-6 defect fails; changing only nonlinear tolerances passes; failed receipt preserved |

Full time histories, mode/radius/mesh and hydraulic source-limit convergence
remain outstanding. A longer run is tracked in the live checkpoint. These
short corrected-viscosity states do not close physical-viscosity item 9.

## Circular KGD continuation and startup controls

| Gate | Evidence | Outcome and scope |
| --- | --- | --- |
| Native material/variable history and checkpoint preservation | `one-solid-circular-kgd-native-field-replay-r1.json` | Exactly zero difference in all saved fields at restart and final state versus the uninterrupted three-step solve; parent checkpoint unchanged |
| Independent native/fresh phase and work checks | `one-solid-circular-kgd-native-mass-r1.json`, `one-solid-circular-kgd-native-work-r1.json`, corresponding fresh-three-step receipts | All CG/P0 phase rows and combined interior/exterior endpoint work pass; not a long-history accuracy result |
| Restart guards | `one-solid-circular-kgd-native-guards-r1.json` | Four intentional changes to radius, material, mode count and controller rejected before MOOSE launches |
| Volume/face/corner admissibility | `one-solid-circular-kgd-three-step-admissibility-r1.json` | All 25 independent samples per bulk cell/state pass; minimum pore fraction 8.45e-4 at final corner samples; no global positivity certificate |
| Gradual adaptive startup | Live checkpoint and frozen adaptive-startup cohort | Starts at 1e-5 with growth factor 1.2; accepted advances observed; final completion and full audits pending |

The simultaneous large-step control remains a distinct numerical experiment.
Do not infer that either live run has completed or passed admissibility at all
saved states. A terminal execution receipt and complete audits are required
before adopting either history.

## Consistent hydraulic small-opening family

The manuscript derives the fixed-physical-viscosity family in
`sec:wl-hydraulic-scaling`. This is the named comparison with the full source
apparent-viscosity correction, not the active intrinsic-shear opening study.

| Gate | Evidence | Outcome and limit |
| --- | --- | --- |
| Exact balances and smooth viscosity scaling | `hydraulic-small-opening-exact-and-viscosity-r3.json` | Exact branch identities, source toughness invariant and mass/force/power orders pass; missing cutoff/permeability scaling detected |
| Six coupled finite scales | `hydraulic-small-opening-coupled-six-scale-comparison-r2.json` and per-scale mass/work/admissibility receipts | eta=1, .5, .25, .125, .0625, .01; two accepted comparison advances; normalized cell/CG ledgers and work pass without weakened gates |
| Pressure and flux differences | Same comparison and `hydraulic-small-opening-coupled-prefix-figure-r4.json` | Last two pressure halving ratios .508/.508 and flux .513/.510; fixed-mesh startup trend, not a developed KGD or source-figure comparison |
| Failed unscaled longer paths | `circular-kgd-large-start-failed-prefix-admissibility-r1.json`, `circular-kgd-adaptive-start-failed-prefix-admissibility-r1.json` | Both actual execution codes remain 1; accepted corner fractions reach -3.30e-4 while volume samples stay positive; excluded from physical verification |
| Longer reduced-opening path | Live checkpoint | eta=.01, fixed physical viscosity and consistent input/time scales; completion and full-history gates pending |

The first raw-formula numerical check lost reference precision; its extended-
precision correction retains the same identity gate. A subsequent receipt
serialization failure and the first normalized-auditor coordinate-shadowing
failure are preserved. None changed a physical equation, simulation field or
verification tolerance. The corrected r2 hydraulic cohort has the current
normalization audits. Scientific review of the new derivation and results is
pending; old scoped acceptance does not cover this addition.


### Current-section profile measurement support

The primary control receipt `current-section-profiles-controls-r3.json` verifies
current-map integration, intrinsic velocities without phase weighting, two-phase
nonuniform-fraction profiles, moving-solid flux conversion and retained interface
velocity jumps. Eighteen rotated slit controls pass. A saved corrected-viscosity
startup field exercise agrees at quadrature orders 8/16; its prescribed sampling
extent is not a measured opening. Signed localization is controlled only on
manufactured samples; field localization and its quadrature convergence remain
pending. See `provenance/current-section-profiles-controls-and-saved-fields-20261204-r1.json`.
These measurement checks do not close either propagating physical-viscosity gate
or establish an opening interval or near-tip resolution limit.


### One-solid intrinsic fracture port and field localization

Two six-step sealed intrinsic-flow cases (single water and capillary gas--water)
now complete on the one-solid interface. Independent constitutive inventory,
centered EG phase-cell ledgers and all saved volume/face/corner samples pass.
Maximum phase-cell rate defect is 7.85e-11. These are implementation/admissibility
checks, not propagating-opening convergence. Combined endpoint weak work remains
pending for the ported decks.

Actual current-section phase gradients pass an inverse-map finite-difference
check. Physical shear-heating and flux integrals agree under section quadrature
8/16, but sampled localization widths differ by up to 10.8% and are unresolved.
The prescribed section extent is not physical aperture. Independent physical
side selection, excess-strain localization, converged localization quantiles,
matched-tip stages and 8/16/32 actual current-element studies remain required.
Proof: `provenance/one-solid-intrinsic-fracture-port-and-profiles-20261204-r1.json`.


### Current disposition of localization and mechanical work

The earlier weighted-node localization width failure remains preserved.
Cellwise cumulative integration now passes analytic signed/jump controls and
a tighter-tolerance comparison in the actual short capillary fields. Cumulative
positions agree at tolerances 1e-9/1e-11; spatial localization and physical
aperture resolution remain outstanding.

Both one-solid six-step fracture ports pass independent aggregate mechanical
weak work, including damage viscosity, Darcy drag, intrinsic shear heating
and pressure fraction-face work. Maximum relative defects are 1.11e-7
(water) and 9.22e-8 (capillary gas--water), against the unchanged 2e-6 gate.
The original volume quadrature is used; scalar fraction-gradient differences
and a separate integration-by-parts diagnostic control the reconstruction.
This does not establish the compressible-fluid free-energy/source-work ledger,
propagation convergence or item 9.
Proof: `provenance/cumulative-localization-and-intrinsic-mechanical-work-20261204-r1.json`.


### Current reconciliation and outstanding opening gates

The four-point capillary case passes quadrature-aware phase conservation and
all saved volume/face/corner samples. Maximum phase-cell rate defect is
3.03e-13. A hydrostatic analytic control and loaded-water replay verify the
new FE-increment work directions; preserved near-rest work failures remain
unresolved. No full-work acceptance follows from stationarity alone.

The coarse higher-load intrinsic run fails both execution and saved corner
admissibility. First negative corner fraction occurs at time 0.87, while its
volume and facet samples remain positive. A reference-mesh refinement is
pending. No physical pore-closure threshold is inferred. The completed 800-step
water run has zero reference advance at all three damage-tip thresholds and
cannot satisfy the propagating-opening gate. The patch-fit opening ambiguity,
actual cell counts and separate strain/damage widths remain required evidence.
Item 9, a verified opening interval and a near-tip resolution limit remain
outstanding. Latest proof:
`provenance/quadrature-aware-audits-and-FE-work-precision-20261205-r1.json`.

### Propagating-opening gate: current sequence

Completion item 9 remains outstanding for both single-fluid and capillary
gas--water cracks. Use the active intrinsic shear with fixed physical
viscosities and record the unit conversion. First qualify the single-fluid
propagation; then repeat with capillarity and separate phase inventories.
At matched injection stages and current distances behind each measured tip,
compare approximately 8, 16 and, where needed, 32 actual deformed elements
across the independently measured opening. Reference mesh spacing and damage
width do not establish this count.

Retain transverse intrinsic and relative phase velocities, phase fluxes inside
and outside the opening, excess-strain and heating localization, full deformed
normal chords, and separate damage widths. Apply slit conductance only where
its assumptions hold. Report the accepted opening interval and unresolved
near-tip extent; neither is established yet. The unchanged working targets
are 2% for opening/phase flux and 5% for velocity profiles/peaks, alongside
the existing conservation and work gates. The published apparent-viscosity
correction remains active in matched Wilson--Landis comparisons, whose
evidence is separate. Follow `reference_model/wilson_landis/OPENING_RESOLUTION.md`.

The prepared water and capillary startup cases now impose exact homogeneous
displacement boundary values before initializing the old state. Both pass
strict transfer, source-free stationarity, phase-cell ledgers and all saved
volume/facet/corner samples. Source-free mechanical work is exactly zero;
maximum loaded relative work defects are 1.10e-9 and 2.03e-10 against 2e-6.
The earlier interpolated boundary values fail the new exact-boundary negative
control, and their failed work evidence is preserved. These checks resolve
the prepared startup boundary-test defect; they do not establish propagation
or the compressible-fluid free-energy/source-work balance.

The circular matched-source driver now selects the published Darcy exponents
4, 6 or 8, retaining 8 as its byte-compatible default. Both new two-step
exponent-4/6 preflights pass mass, sampled admissibility and mechanical work.
They are startup controls, not Figure 6 agreement. The source audit retains
the uncertainty in the KGD starter's transverse damage width.
Proof: `provenance/essential-boundary-and-published-Darcy-controls-20261205-r1.json`.

The higher-load 16-cell intrinsic run exits with failure at accepted time
0.297890625. All saved states were sampled; negative corner pore fraction
first occurs at time 0.26. The run is excluded from physical verification,
as is the earlier 8-cell higher-load run. This is not an identified physical
pore-closure threshold or an opening-convergence comparison. Proof:
`provenance/refined-intrinsic-fracture-exclusion-20261205-r1.json`.

The prepared fixed-size-inlet six-step control passes source normalization,
strict transfer, all saved sampled admissibility, phase-cell ledgers and
mechanical weak work. The reference half-width is 0.75; maximum cell mass-rate
defect is 3.03e-10 and relative work defect is 9.04e-8. Longer 8/16 reference-mesh
cases use the same inlet support and rate to test source sensitivity of the
earlier pore-fraction failure. Their execution, admissibility and propagation
are pending; these counts do not refer to elements across a physical opening.
Proof: `provenance/prepared-intrinsic-finite-source-control-20261205-r1.json`.

Independent reconstruction of the first and last invalid point-inlet states
on both meshes identifies fully damaged corners with mineral volume ratio
one. The accepted constrained mineral law gives pore fraction
`1 - phi_s0/J` there. At `phi_s0 = 0.8`, the first invalid local volume ratios
are 0.7982804 (8 cells) and 0.7996098 (16 cells). Holding the deformation,
damage and fracture density fixed while setting pressure to zero leaves
these fractions unchanged. Substituting the initial local volume ratio gives
positive fractions. These substitutions are local diagnostics, not coupled
solutions or a physical pore-closure threshold. All 54 analytic full-damage
controls pass with zero measured defect. The cause of the localized
compression and its source/quadrature/spatial dependence remain to be resolved.
Proof: `provenance/intrinsic-pore-closure-local-diagnostic-20261205-r1.json`.

The local Helmholtz/mass chain rule passes seven one-solid cases, including
capillarity, suction, full damage and both incompressible reductions. An
independent five-point scalar difference at two step sizes agrees with the
analytic mechanical pressure-potential direction plus chemical mass work;
maximum relative defect is 7.60e-10 against 1e-7. This does not audit the
transient FE energy/source balance. Endpoint temporal chain remainders,
the EG chemical-potential test/projection discrepancy, centered mass facets,
pressure penalty, paired entropy diffusion and source/boundary work remain
required. See `references/notes/fluid-energy-ledger-chain-20261205.md` and
`provenance/local-fluid-energy-chain-20261205-r1.json`.

The six-step prepared water and capillary cases now pass the independent
EG chemical-mass test, with maximum relative residuals 1.76e-11 and 8.79e-10
against 2e-6. Reconstructed stored energy agrees with the compiled average
within 4.07e-19. Energy accounting retains exact inlet mass-potential work,
its EG source projection, the combined temporal chain remainder, chemical
test projection, pressure-transport discrepancy, centered facets, pressure
penalty, paired entropy diffusion and gauges. The reconstruction is an
accounting identity; the independent mass/mechanical residuals and compiled
energy comparison are its checks. These short cases establish neither
energy decay nor a propagating-fracture energy result. Matched-source
half-step cases are being audited. Proof:
`provenance/exact-source-fluid-energy-ledger-20261205-r1.json`.

The coarse fixed-inlet time-2 run passes all 201 saved-state volume/facet/
corner samples; minimum pore fraction is 0.15904. Full constituent mass
and phase-cell ledgers pass, with maximum cell rate defect 4.26e-10.
Mechanical work passes all 200 time steps with maximum relative defect
9.04e-8 against 2e-6. Its opening is unresolved and its small
damage-threshold advance is not spatial convergence. Proof:
`provenance/fixed-inlet-long-admissibility-and-mass-20261205-r1.json`.
Mechanical proof:
`provenance/fixed-inlet-long-mechanical-work-20261205-r1.json`.

The first time refinement fixes source start at 0.01 while reducing the step
from 0.01 to 0.005 and retaining final time 0.06. Water and capillary cases
both pass transfer over all three source-free states, mass, sampled
admissibility and mechanical work. Water's final and integrated temporal
energy remainders fall to 0.492 and 0.525 of their coarse-step magnitudes.
Capillary's final and integrated remainders fall to 0.498 and 0.524.
These are matched-source time controls,
not an asymptotic-order or energy-decay result. Proof:
`provenance/fixed-source-time-refinement-20261205-r2.json`.

The completed 800-step low-load water run passes aggregate mechanical
weak work at every step; the maximum relative defect is 1.11e-7 against
the unchanged 2e-6 gate. Its previously measured reference damage tips do
not advance, so it supplies no propagating-opening acceptance. The full
fluid energy ledger on that history remains pending. Proof:
`provenance/intrinsic-water800-mechanical-work-20261205-r1.json`.

Graded QUAD9 geometry/source controls and MOOSE mesh-only import pass.
A prescribed-width affine stretch/rotation fixture measures 8.15/16.29/32.58
effective current cells; it supplies no coupled aperture evidence.
Actual-reference-map admissibility, rectangular phase-cell measures and
opening lookup preserve the uniform water/capillary/fixed-inlet results.
The manufactured affine-flux defect is below 2e-14, while substituting `hmin`
for facet length produces a 0.0988 defect. Two adapter bootstrap errors
were corrected and preserved before these passing replays; no gates changed.
Mechanical/energy/tip/preparation adapters remain to be ported before coupled
graded-field adoption. Item 9 is outstanding. Proofs:
`provenance/transverse-geometry-and-reference-map-20261205-r1.json` and
`provenance/rectangle-field-audits-and-replays-20261205-r1.json`.

The full coarse finite-inlet energy audit first stopped on a masked-coordinate
array conversion before producing a numerical verdict. That failed frozen
source is preserved. The corrected finite-inlet path passes the six-step
chemical-mass/energy preflight at maximum relative mass-test defect 3.25e-8
against 2e-6; the full history is being audited with a new frozen copy.
Proofs: `provenance/finite-inlet-energy-audit-bootstrap-failure-20261205-r1.json`
and `provenance/finite-inlet-energy-preflight-20261205-r1.json`.

The intact/damaged mineral-source audit passes 63 scalar states, including
nine intact reference comparisons and the damaged coupling/storage limit.
Maximum absolute root-derivative discrepancy is 4.67e-12 against 2e-8;
the maximum intact source residual is 6.58e-15. The original finite source
retains compressible mineral volume. Wilson--Landis Eq. (2.57b) and printed
page 275 explicitly give the fully fractured pore-volume relation that,
with fixed solid mass, yields `bar J = 1`. The active manuscript now states
this source matching and the restriction `J > phi_s0`, rather than treating
mineral incompressibility as a general mass-conservation consequence.
The paper was rebuilt and rendered page 10 inspected. No compaction
closure, pointwise positivity guarantee or item-9 result follows. Proof:
`provenance/full-damage-mineral-source-audit-20261205-r1.json`.

The finer fixed-inlet time-2 run passes all 201 saved-state volume/facet/
corner samples and phase-cell mass ledgers. Minimum sampled pore fraction
is 0.18674 and maximum water cell rate defect is 1.06e-10. Mechanical work
remains live; aperture resolution is unverified. Proof:
`provenance/fixed-inlet-fine-admissibility-and-mass-20261205-r1.json`.

Same-material mechanical preparation now supports mesh continuation through
normal levels 8, 16, 32 and an intermediate level 48. Independent assembly
of the static displacement residual and damage KKT conditions passes the
unchanged absolute 1e-10 gate, with reference energy agreeing within 1e-12.
Volume/facet/corner pore samples pass. These checks establish stationary
preparations, not stability or a continuous positivity certificate. The
level-64 solve initialized directly from level 32 failed its line search;
that failed execution is preserved. Level 48 converged from level 32 without
changing the material parameters or convergence tolerances.

At reference station 3.5, the four static primary opening candidates are
0.00857, 0.00991, 0.01099 and 0.01166. The effective counts based on actual
deformed chords are only 0.088, 0.193, 0.389 and 0.566. Physical side
identification remains unaccepted, and these are zero-pressure preparations,
not propagating flow. They do not establish the item-9 opening range.
Proofs: `provenance/mesh-continuation-static-equilibrium-20261205-r1.json`
and `provenance/mesh-continuation-intermediate48-20261205-r1.json`.

Normal64 subsequently converged from level48 at unchanged tolerances and
passed independent static equilibrium and sampled admissibility. Its primary
opening candidate is 0.01216 with 0.723 effective current elements; physical
side identification remains unaccepted. This successful initial-guess path
does not erase the failed direct initialization or supply flow convergence.
Proof: `provenance/mesh-continuation64-via48-20261205-r1.json`.

Normal84 prepared through level64 passes the independent static residual,
damage KKT and sampled admissibility checks. Its final sampled pore minimum
is 0.18793; the primary opening candidate is 0.01265 with 0.893 effective
current elements. Physical side identification remains unaccepted. This is
still substantially below the required current-opening resolution. Proof:
`provenance/mesh-continuation84-via64-20261205-r1.json`.

The graded32 six-step water history passes strict transfer, all saved-state
pore/J/damage/saturation/density samples, phase-cell ledgers and aggregate
mechanical weak work. Maximum water cell mass-rate defect is 8.70e-14 and
maximum relative mechanical-work defect is 2.65e-10 against 2e-6. The new
`measure_intrinsic_flow_profiles.py` reconstructs intrinsic phase velocities,
solid-relative phase fluxes, EOS densities, shear heating and current normal
velocity gradients on exact inverse-map section points. Affine-deformation,
EG-enrichment and quadratic-shear controls for water and gas-water give a
maximum absolute discrepancy of 5.56e-17 against 1e-12. Section quadrature
orders 8 and 16 are compared. Candidate-opening and full sampling-window
integrals remain separate, with interface traces retained.

The labeled diagnostic figure is
`build/reference-model/graded32-water-six-step-profile-figure-r1-section1.pdf`.
At reference x=3.5 and time0.06 the full-window relative water flux is
-1.5746e-5, while the fluid intrinsic velocity is positive. At a near-center
sample the solid velocity is 0.02258 and water velocity is 0.02066, consistent
with the negative relative flux. The section intersects the reference inlet
support. Physical sides, developed slit conditions, propagation and physical
viscosity resolution remain unverified. Conditional cubic-law values are
reported as diagnostics only. Proof:
`provenance/graded32-flow-profiles-and-mechanical-work-20261205-r1.json`.

Normal126 converged static equilibrium passes the terminal-state sampled
admissibility gates, with final minimum pore fraction0.18639, and independent
weak equilibrium/KKT checks. Its projected initial solver guess has minimum
corner pore fraction -0.15756 and fails the unchanged all-state audit. Both
verdicts are retained. `verify_static_preparation_endpoint.py` checks only the
converged static state; it requires the bound equilibrium receipt and the
explicit declaration that the guess is not a loading history. This exception
in sampling scope applies only to static preparation. All saved coupled
loading states must remain admissible. Proof:
`provenance/static126-endpoint-and-initial-guess-exclusion-20261205-r1.json`.

The graded32 six-step water fluid-energy audit passes with maximum relative
chemical-mass residual 6.17e-13 and maximum compiled mean-energy discrepancy
7.59e-19. Temporal and projection remainders are retained; this is accounting,
not energy stability. The verified balance results and explicit unresolved
aperture measurement now appear in the active manuscript's graded deforming
mesh subsection and table. The 42-page PDF builds cleanly, and rendered
pages18-19 were inspected. Proofs:
`provenance/graded32-fluid-energy-20261205-r1.json` and
`provenance/graded-mesh-verification-manuscript-20261205-r1.json`.

Static168 independently passes equilibrium and its converged endpoint's
sampled admissibility. The projected initial guess fails pore positivity;
its all-state failure remains preserved. Final minimum pore fraction is
0.18674. The primary static opening candidate is 0.01372 with 1.356 effective
current elements and unaccepted sides. These results do not establish flow
resolution. Proof:
`provenance/static168-endpoint-and-initial-guess-exclusion-20261205-r1.json`.

The fine uniform 200-step fixed-inlet history passes aggregate mechanical weak
work with maximum relative defect 5.63e-8 against 2e-6. Its fluid-energy ledger
is running from frozen actual-rectangle auditor sources. The graded level-84 six-step
water completes and passes strict transfer, all saved sampled admissibility
and phase mass; maximum water cell mass-rate defect is 7.37e-12. At reference
station3.5 its final candidate opening is 0.01440 with 1.016 effective current
elements, while the outside-source station3.875 has candidate0.00914 with
0.940 effective current elements. Physical sides remain unaccepted, and
mechanical work/propagation resolution are not adopted from these measurements.
Proof: `provenance/fine200-work-and-graded84-mass-20261205-r1.json`.

The nonmatching static transfer from level168 to level252 fails the mineral pore domain before
an equilibrium is reached. Independent volume-point reconstruction finds a
witness with source J=0.99560 and transferred J=0.63591 at the same reference
point. This isolates an initial-gradient transfer defect rather than a
negative-pore equilibrium of the source field. The first nested-central336
wrapper terminated with code143, leaving only the initial saved state; its
application exit is unknown and that prefix is excluded. The fresh336 retry
completed, with independent audits pending. The measured static reference/
current-spacing summary remains below the eight-element target and cannot
supply a propagating resolution limit. Proof:
`provenance/static-transfer252-and-interrupted336-20261205-r1.json`.

Static336 retry passes independent equilibrium and all saved volume/facet/
corner samples. The nested initial-transfer minimum-J witness agrees with
the source to 2.1e-15 at the same point. Its primary opening candidate is
0.01368 with 2.653 effective current elements. Local nested subdivision of
parent rows within reference distance0.05 from the crack preserves all parent
and source-support edges. Restricting the unchanged parent Q2 current map
predicts7.64/15.14/30.13 effective current elements on6496/7600/9808-cell meshes.
These are geometry predictions, not new coupled or propagating measurements.
The first target preparation converged and is under independent audit. Proof:
`provenance/nested-current-opening-targets-20261205-r1.json`.

The independent mechanical-work audit now uses the analytic implicit mineral
root gradient, including F gradients and the damage Hessian. Twenty-seven
complex-step controls agree within 1.09e-17, with affine-reference polynomial
Hessian errors below 1.26e-12. Water and capillary work replays pass the
unchanged 2e-6 relative gate; work differences from the prior scalar audit
are below 1.45e-18. The old graded84 failure remains a negative control.
Exact fixed-seed damage initialization makes the source-free seed increment
and weak-work residual exactly zero. Only that IC block changes the previous
flow input bytes. Proofs:
`provenance/exact-seed-and-analytic-fraction-gradient-20261205-r1.json` and
`provenance/analytic-work-replays-and-seed-negative-control-20261205-r1.json`.

Re-equilibrated nested static preparations pass all saved admissibility
samples and independent equilibrium at 7.973 and 16.024 effective current
elements. Their opening candidates are0.01367262 and0.01367151; physical
sides remain unaccepted. Proof:
`provenance/nested-static8-and16-measurements-20261205-r1.json`.

Coupled starts on those two meshes stop during INITIAL evaluation at raw
quadrature damage1+9.99e-15, above the unchanged material roundoff guard.
Passive probes show bounded nodal damage for both reader-order layouts and
no own-side Q1/AD-material overshoot. A neighbor face physical-to-reference
inverse-map error is a hypothesis to test. No constitutive tolerance was
relaxed and no damage or pore fraction was clipped. Probe JIT/preload and
property-name bootstrap failures are preserved separately from the successful
passive probe. Proof:
`provenance/nested-initialization-and-reader-probes-20261205-r1.json`.

The fine200-step fixed-inlet fluid-energy ledger passes at maximum relative
chemical-mass residual6.82e-9. Strict seeded-damage and displacement IC data
also pass. These results are now in the manuscript, which builds to42 pages;
rendered page18 was inspected. This remains balance verification rather than
resolved propagation. Proof:
`provenance/fine200-energy-and-manuscript-20261205-r1.json`.

The conforming QUAD9 reference-face correction passes the same-field off/on
initialization control: off reproduces damage1+9.99e-15 and stops; on saves
two states and converges the source-free step. Exact starter damage and
displacement data pass, with zero source-free field increments. The modified
FractureProblem capillary box has maximum relative Jacobian defect5.69e-8
against3e-6; genuinely out-of-range nodal damage remains rejected. Neither
material guards nor phase fractions are clipped or relaxed. The first
cohort attempt failed runtime data-path setup and supplies no numerical
evidence. Independent fine raw-state, work and phase-ledger audits are running.
The old graded168 history fails exact starter damage and remains excluded
despite its completed mass/admissibility checks. A fresh nested8 preparation
and loading run uses the new library without reusing an old-library
equilibrium. No propagation or physical-viscosity opening range is accepted.
Proof: `provenance/conforming-reference-face-controls-20261205-r1.json`.

Explicit physical case data now supplies all three intrinsic reference
densities, both fluid EOS moduli, physical viscosities, skeleton/fracture
data, permeability and damage viscosity to the existing prepared EG workflow.
Eighteen SI/nondimensional scalar states pass, including nonuniform phase
gradients and relative heating/flux comparisons; four default decks remain
byte-identical. Six compiled SI/normalized material pairs agree within3.87e-12.
Analytically zero compiled fraction gradients use a stated absolute scaled
gate; failed bootstrap/finite-difference attempts remain preserved.
The physical water coarse preflight uses mu_w=0.001Pa s, with no aperture
correction. Mass, admissibility and exact transfer pass, but its initial work
audit fails. A tighter flow solve passes injection work at2.90e-8 against2e-6;
a tiny source-free re-equilibration still fails the complete history gate.
The next retry tightens preparation as well and is under independent audit.
These prescribed illustrative data and coarse preflights establish no
resolved opening, propagation or empirical calibration. The default work
replay passes after auditors read explicit EOS/capillary/damage-viscosity
data. The new-library fine static preparation also passes equilibrium; its
loading run continues. Proof:
`provenance/physical-case-data-and-preflights-20261205-r1.json`.

The physical water retry with tighter preparation passes complete weak work
(maximum relative defect2.90e-8 against2e-6), exact source-free field
increments, phase mass, raw sampled admissibility and the fluid-energy
ledger (relative chemical-mass residual1.16e-10). The default work replay
records remain exactly equal after the explicit-data auditor changes. This
is a three-state coarse preflight. The finer11328-cell water run is live,
with mu_w=0.001Pa s, explicit units and no aperture correction; actual
opening/spacing, growth and inertia regime have not been accepted. Proof:
`provenance/physical-water-preflight-accepted-20261205-r1.json`.

Opening patches now scale with the stated regularization length: normal
windows3--4,3.5--4.5 and4--5.5 times ell_s, with independent damage/fit
checks. Synthetic opening and length covariance controls pass at6.08e-14
in opening/ell_s against2e-12. Old ell_s=0.5 graded32 records are exactly
unchanged. Damage contour widths remain measurable without an aperture fit;
exact sampling-node roots are retained and flat contours remain ambiguous.
The coarse physical-water run has no accepted intact-side candidate at the
tested stations. At station3.5 its damage widths are1.35,0.75,0.15mm for
d=0.1,0.5,0.9; these are not apertures. The station3 current-cell-edge
geometry failure is retained as unavailable rather than silently offset.
Proof: `provenance/opening-length-and-independent-damage-band-20261205-r1.json`.

Seed-connected centerline tip candidates now use damage thresholds0.25,0.5,
0.75 and current-arclength distances0.25,0.5,1,2,5 times ell_s behind the
right tip. Controls exclude disconnected islands, retain truncated/flat
contours, and verify finite stretch, rotation and curved arclength. The
coarse physical-water and old graded32 prefixes have zero reference tip
advance; current endpoint motion is not labeled growth. The graded32 global
normal-ridge witness lies outside the connected intervals; component ridge
checks pass while that broader diagnostic remains recorded. Own-tip opening
and profile adapters retain five unavailable coarse physical profiles because
there are no intact-side aperture fits. This does not establish propagation,
physical sides or near-tip resolution. Proof:
`provenance/seed-connected-tip-and-current-distance-20261205-r1.json`.

The physical-data unit conversions, table, compiled/scalar checks and coarse
water work/mass/energy discrepancies are now in the manuscript, alongside
the absent aperture fit and zero reference tip advance. The43-page build
passes with no undefined references or overfull boxes; pages19--20 were
rendered and inspected. Four separately labeled own-tip profile diagnostics
show intrinsic velocity, relative phase volume flux and current-volume shear
heating at current distances0.125,0.25,0.5,1 behind the old graded32 tip.
Eight-/sixteen-point section-integral differences are below2.70e-15. These
remain verification-unit, unaccepted-side, nonpropagating diagnostics.
Proof: `provenance/physical-data-paper-and-tip-profile-figures-20261205-r1.json`.

A directional Jacobian control at the nested8 first injected state completes
with its deliberate diagnostic exit. The pressure-column relative errors
are3.94e-12,3.88e-11,3.88e-10 at increments1e-7,1e-8,1e-9. Displacement
errors decrease with increment size but remain larger: the smallest-step
whole-action errors are1.87e-5 for ux and4.39e-4 for uy, dominated by
mechanical rows. A smaller-step control remains live; neither tangent
correctness nor a defect is inferred from these values alone. The physical
cold/coarse-equilibrium-guess preparation decks are byte-identical after
removing ICs and UserObjects. Their static equations, mesh, data and gates
are unchanged. Proof:
`provenance/fine-injection-tangent-and-preparation-paths-20261205-r1.json`.

The smaller-step nested8 directional check reaches relative ux/uy action
differences4.14e-9/1.06e-8 at increment1e-11; both increase at1e-12. Together
with the pressure-column comparison, this demonstrates no tangent defect
in those tested columns at the first-injection state. It is not a full
Jacobian or trajectory certificate. The physical cold preparation ends
with DIVERGED_MAX_IT at60 iterations and is excluded. The same fine mesh
and material initialized from the verified coarse equilibrium converges
in30 iterations to scaled residual2.13e-16; independent displacement and
damage-KKT residuals are1.37e-14 and3.80e-15. Its initial station3.5 opening
candidate is58.4nm, with maximum actual normal spacing1.589micrometres
and0.0368 effective current elements. Physical sides remain unaccepted.
Static raw admissibility and short/long loading controls remain live.
Proof: `provenance/physical-fine-preparation-and-small-step-tangent-20261205-r1.json`.

The four-rank physical-water coarse replay has identical input/library hashes,
verified loaded libraries on all ranks, and maximum saved nodal/cell difference
1.46e-17 from serial. Independent phase mass and weak work pass.
The first11328-cell physical fine mesh omitted well-support faces: its
three-point source integral is0.9999040109824611 and maximum cell-weight
error3.74e-6. Both serial fine flows and the fine MPI replay were explicitly
stopped for this demonstrated defect; operator-stop receipts are preserved
and those flow histories are excluded. Their mechanical preparation has no
source kernels and remains an initial-guess fixture. Inserting only the two
missing normal support edges gives11520 cells, retains every parent edge
and the central spacing, and restores source integral1.0 with maximum
cell-weight error8.03e-18. A prelaunch guard rejects the bad mesh. The
corrected MPI preparation converged; its audits and short flow control are
running. Physical data and the work/conservation gates are unchanged.
Proof: `provenance/mpi-replay-and-source-edge-correction-20261205-r1.json`.

The corrected11520-cell physical-water MPI control completes its source-free
and first injection steps. Independent phase mass passes with maximum cell
rate defect1.62e-14 and global defect2.78e-16; sampled admissibility and
preparation transfer pass. The aggregate mechanical audit remains FAILED:
although its computed relative work defect is6.31e-12, an outer displacement
increment5.71e-26 violates its exact homogeneous-essential-test assumption.
The boundary witness is retained; no fields or audit tolerances are changed.
The dependent fluid-energy check is withheld. Damage-contour movement is
smaller than one local cell and supplies no resolved propagation evidence.

Applying the prescribed unit starter damage before static initialization
adds only that ConstantIC block to the preparation deck. The new standalone
preparation passes independent equilibrium/KKT, exact boundary data and
all saved-state admissibility checks. Its maximum free displacement residual
is3.31e-16 and damage-KKT defect3.80e-15. The previous static initial-guess
overshoot failure remains preserved. Longer four-rank physical loading uses
this verified equilibrium with an exact preparation-input reuse check.
Item9, the physical opening range and capillary fracture verification remain
outstanding. Proof:
`provenance/physical-exact-seed-preparation-and-short-flow-audits-20261205-r1.json`.

The additional homogeneous-test audit constructs a quadratic boundary lift
without changing the saved fields. It evaluates the removed mixture and
relative-phase work, including pressure fraction gradients, centered facets
and drag. Intrinsic viscous lift terms cancel. The corrected physical short
history passes the unchanged2e-6 work gate at maximum relative defect6.31e-12;
the sum of absolute lift-work terms is bounded by1.03e-23 of the original
work scale. The original exact-zero FAILED audit remains unchanged. Independent
variable/discontinuous-fraction pressure, drag and finite-material controls
pass; missing-gradient and wrong-facet-sign controls fail. The zero-lift
coarse replay reproduces every previous fluid-energy numerical record exactly.
The physical fine fluid-energy audit remains running.

Five own-tip physical-water profile sections now have labeled velocity,
relative-volume-flux and shear-heating figures. Candidate openings16–73nm
span0.0104–0.0459 effective current elements with actual normal spacings
1.56–1.60micrometres. Across the full sampling window, the flux5–95percent
span is823–904micrometres and the shear-heating span is10.8–13.0micrometres.
These are separate diagnostics, not accepted physical sides or a slit-flow
resolution result. Item9 remains outstanding. Derivation and evidence:
`validation/reference_model/ESSENTIAL_WORK.md` and
`provenance/homogeneous-essential-work-and-physical-profiles-20261205-r1.json`.

The exact-deck circular KGD eta0.01 four-rank replay completes with the
original published apparent-viscosity correction and frozen207 library.
All four loaded libraries are verified. Independent CG/cell mass, combined
interior/exterior weak work and all saved-state pore samples pass. The strict
all-field rank comparison FAILS: maximum damage difference8.63e-8 occurs at
a true Q1 vertex at reference(7,1.5); pressure and displacement differences
are below7e-16. The tip-damage difference8.42e-9 also exceeds the unchanged
field comparison gate. Initial-state damage differences are below5.56e-17.
No rank-equivalence or propagation claim follows. Paired one-/four-rank
controls change only the two nonlinear stopping tolerances and are still
running. The original long serial KGD process remains live. Proof:
`provenance/circular-kgd-mpi-work-and-rank-difference-20261205-r1.json`.

The corrected11520-cell physical-water fluid-energy ledger now passes, with
maximum relative chemical-mass residual1.88e-13 and stored-energy average
defect2.45e-20. Together with the previously bound mass, sampled admissibility,
transfer and explicit homogeneous-test work checks, this verifies the
source-free and first-injection states. The original exact-zero work failure
remains preserved. These balance results and the unresolved own-tip opening,
deformed spacing and separate localization measurements are now in the paper.
The44-page manuscript builds cleanly and rendered page20 was inspected.
Proofs: `provenance/physical-fine-fluid-energy-accepted-20261205-r1.json` and
`provenance/physical-fine-balance-paper-20261205-r1.json`.

A numerical precision control prescribes displacement gradients directly
instead of forming them by subtracting I from a rounded F. At gradient1e-12,
the old material has relative stress error8.90e-5 against a ninety-digit
analytic finite neo-Hookean reference. The isolated candidate diagonalizes
H+H^T+H^T H=F^T F-I and uses log1p of the shifted eigenvalues. It retains
the same finite energy, spectral split and AD derivatives. Fifteen uniaxial,
biaxial and signed-shear cases over gradients1e-18–1e-4 pass: maximum relative
stress and energy errors are6.67e-13 and7.41e-14. Ten finite material replays
and the volume FE Jacobian also pass, with maximum Jacobian defect6.38e-8.
Bootstrap/data-path and artifact-name failures remain excluded and preserved.
Only ADReferenceDamageEnergy.C differs from the preceding fine cohort.
Existing mapped libraries are unchanged. Coupled replays and any solver-floor
or propagation benefit remain unverified. Proof:
`provenance/shifted-elastic-spectrum-material-controls-20261205-r1.json`.

The shifted-spectrum circular one-/four-rank controls both complete the two
fixed steps at nonlinear tolerances1e-14/1e-13 and pass independent phase mass,
combined weak work and sampled admissibility. The strict rank comparison still
FAILS on nodal damage4.36e-9 against1.01e-9; every other compared nodal,
element-block, global and CSV field passes. The failed original comparison is
preserved. Both old-spectrum tighter controls failed the first dt10 solve
at40 iterations; further adaptive retries were explicitly stopped after those
demonstrated failures, with operator-stop records retained.

A fresh candidate-library physical-water coarse preparation passes independent
equilibrium and all saved admissibility. Its intrinsic-flow history passes
strict transfer, sampled admissibility, cell/CG phase mass, exact homogeneous
mechanical work and fluid-energy ledgers. Maximum cell water mass-rate defect
is9.79e-15, relative work2.94e-8 and relative chemical-mass residual3.06e-10.
This remains a coarse control. The candidate's11520-cell preparation is now
running from this same-library coarse initial guess. Full physical opening
resolution and Wilson–Landis figure recovery remain outstanding.

The independent prescribed diffuse-strip reference recovers uniform-weight
Poiseuille and Brinkman limits. For exponential damage, uniform current phase
fraction and stationary solid, the active drag vanishes quadratically near
the center. Its drag/shear scale is
`(kappa*k_rel*ell_s^2/(shape*log(shape/(shape-1))*phi))^(1/4)`.
The inner equation `-U''+z^2 U=1` has half integral2.32373800470048;
independent truncated-domain and tail checks agree within2.7e-12 relative.
The compiled intrinsic-shear row on512/1024/2048 quadratic meshes converges
to the full boundary-value solution. Finest relative flux/profile errors
are3.31e-7/8.82e-7; maximum weak-work defect is1.70e-14 including boundary
traction. A duplicate-IC initialization failure remains preserved and excluded.

These fixed-state checks prescribe fractions, continuous damage weights and
deformation, with no solid or phase-mass solve. They establish a flow scale
in the prescribed diffuse channel, without measuring a mechanical opening.
They do not resolve the propagating aperture or verify a physical-viscosity
opening range. The derivation, assumptions and labeled three-panel comparison
are in the paper. The45-page manuscript builds cleanly; rendered pages21/22
were inspected. Evidence:
`provenance/diffuse-strip-flow-scale-and-paper-20261205-r1.json`.

The shifted-spectrum11520-cell physical preparation completes and passes
independent equilibrium/KKT and all saved volume/facet/corner admissibility.
Maximum free displacement and damage-KKT residuals are1.35e-14 and3.80e-15;
minimum sampled pore fraction is0.1980565. The initial raw damage minimum
-5.56e-16 remains recorded within the unchanged roundoff guard. Its primary
opening candidate58.4nm spans0.0368 effective current elements with actual
maximum normal spacing1.589micrometres; sides remain unaccepted. The short
coupled loading control is live from this same-library preparation, with an
exact preparation-input reuse check. No propagating range is accepted.
Evidence: `provenance/shifted-physical-fine-static-verification-20261205-r1.json`.


### Constant-pressure quadrature and fresh four-point preparation

The fixed-state intrinsic phase-momentum diagnostic identifies a nonzero
constant-pressure integration error for a sinusoidal current fraction.
On four quadratic cells, maximum velocity errors with three/four/five Gauss
points are1.049e-5/4.929e-8/1.287e-10. Refining to32 cells reduces these to
4.499e-11/3.355e-15/computed zero at the unchanged1e-14 absolute stopping
tolerance. Independent finite-element assembly reproduces every field within
4.37e-16. This completes an implementation/convergence diagnostic; the exact
zero-flow property FAILS at finite underintegration. The nonzero velocities
are errors, not a validated physical flow.

A compiled discontinuous-fraction control preserves zero velocity with the
existing paired fraction facet. Omitting that facet gives0.1949909 maximum
velocity. A separate finite-affine-map Piola/facet assembly control has maximum
free pressure force1.54e-15 and omitted-facet defect0.0044. Saved physical
fine-state reconstruction agrees with scalar evaluation within2.81e-13.
Its constant-mean-pressure work component with three/four/five Gauss points
is3.603e-13/-4.895e-17/8.750e-19. The guarded reconstruction replay retains
all original numerical records exactly. These tests change no production
pressure terms and do not establish coupled quadrature independence.

The fresh four-point,11520-cell candidate-library preparation passes static
equilibrium/KKT and all-saved sampled admissibility. Maximum free displacement
and damage-KKT defects are2.13e-15 and3.80e-15. Its primary opening candidate
58.36nm spans0.03675 effective current elements; identification of physical
sides remains unaccepted. Both three- and four-point short coupled loading
runs remain live at this checkpoint. No fresh coupled acceptance is inferred
from these preparations. Item9 and full Wilson--Landis recovery are outstanding;
the published benchmark correction is unchanged.

Evidence and assumptions: `validation/reference_model/PRESSURE_QUADRATURE.md`
and `provenance/pressure-quadrature-diagnostics-and-paper-20261205-r1.json`.
The46-page manuscript builds; rendered pages21/22 were inspected, including
the labeled velocity-error table. These are simulated/computational checks,
not experimental validation.


### Circular KGD preparation independent equilibrium

The saved eta=.01 circular preparation passes a fresh independent finite
energy, full displacement, damage KKT and conservative modal exterior audit.
Comparison-normalized displacement/modal defects are4.77e-14/7.10e-25;
damage KKT/Gc is3.37e-15 and relative energy difference2.71e-15. Removing
local or gradient damage work yields a0.0981 normalized defect. Actual solver
rows were already scaled by1/eta and1/eta^2, so the printed absolute tolerance
does not imply a loose raw damage solve. This initial-state implementation
gate is separate from propagation, rank equivalence and full source figures.
Evidence: `provenance/circular-preparation-equilibrium-20261205-r1.json` and
`validation/reference_model/wilson_landis/PREPARATION_EQUILIBRIUM.md`.


### Full KGD domain coverage and full-range toughness launch

Rendered journal pages20/21 establish Figure6 endpoints3.5 (toughness) and6
(viscosity), and Figure7 target half-lengths25/50/75 with x through100.
Geometry staging `full-kgd-domain-staging-r2` passes positive sampled maps,
shared midside conformity, complete boundary coverage and area/radius gates
for h=.5/R160 and h=.2/R160,R320, all with core half-width120. Counts are
7872 and26880 bulk cells. These are candidate geometry checks, not coupled
accuracy or source-profile recovery. The fixed transverse core height4 and
outer grading require separate normal-tail sensitivity; Cartesian h refinement
alone is insufficient. The r1 viscosity endpoint3.5 proposal is superseded by
r2 endpoint6; neither loading template was executed.

A fresh full-range toughness h=.5/R160/eta=.01 four-rank run is now in
mechanical preparation, with endpoint3.5, comparison dtmax=.01, the active
finite law and published apparent-viscosity correction. Its mesh is byte
identical to the qualified staging mesh. The new MPI entry binds that mesh
for exact future reuse. No static or coupled acceptance is inferred while
this stage is live. See `validation/reference_model/wilson_landis/FULL_KGD_SEQUENCE.md`
and `provenance/full-kgd-domain-staging-and-launch-20261205-r1.json`.


The full-range coarse toughness preparation now completes on four observed
candidate-library ranks. Independent normalized displacement/modal equilibrium
is1.51e-13/1.73e-25, damage KKT/Gc is5.83e-7 (gate1e-4), and relative energy
difference4.86e-15. Local/gradient omission controls give0.0980. Every saved
preparation state passes raw Q2-motion/Q1-damage volume/face/corner sampling,
with exactly zero auxiliary pressure and no clipping. These initial-state
gates do not verify the newly started coupled hydraulic loading. Evidence:
`provenance/full-range-toughness-static-verification-20261205-r1.json`.


### Interrupted-session reconciliation and native continuity

All formerly live app and wrapper handles are now confirmed absent, and their
tool sessions return Unknown process id. Per-case interruption observations bind
all stopped artifacts with unknown exit codes. Prior live-status checkpoints
are historical observations; none of these interrupted trajectories is relabeled
as a solver failure or successful completion. Fresh detached full-range toughness
r2 and physical G4/G3-debug r2 resume from exact verified preparations. Input
controls pass: the toughness mesh bytes and all other deck text are identical,
G4 deck bytes match exactly, and G3 differs only by output Debug logging.

The candidate circular four-rank native zero-step probe passes with exactly zero
saved-field discrepancy at checkpoint21. Continuation starts there under a fresh
name, with separate future execution/balance gates. Original prefix execution
status and uninterrupted adaptive-history equivalence remain unverified. Old
frozen baseline and normalized prefixes are preserved; they are not automatically
restarted or adopted. Evidence:
`provenance/interruption-recovery-and-profile-extraction-20261205-r1.json`.

The qualified short-case profile extractor reproduces actual Q2 node values
exactly, retains three damage-threshold tip histories, rejects all unavailable
25/50/75 targets and selects an attained target from accepted bracketing states.
This is an implementation check of the measurement pipeline. Its offset traces
are not identified physical surfaces, source-figure agreement, or item9 opening
resolution. Early time2e-5 inlet uy differs between reference heights0.5 and2;
those observables must remain distinct in later comparisons.


### Demonstrated coarse-KGD workspace failure and normal-tail sensitivity

Full-range toughness r2 was deliberately stopped after its initial direct
factorization reported PETSc FACTOR_OUTMEMORY. It accepted no loading step;
terminal exit1 and all failed artifacts remain preserved. A fresh workspace-r3
retry changes only MUMPS workspace allowance to400 percent; exact reverse deck
substitution passes. This is a solver-resource control, not a constitutive
correction or a relaxed acceptance gate. Factorization and coupled success
remain unverified while the retry is live.

The exact Q1 interpolant energy of a prescribed exponential damage profile on
actual x=0 axes has relative excess0.004380 (h.5) and0.002232 (h.2), with fixed
core height4 and R160. A proposed graded height12 tail with the same near-crack
h.2 reduces this diagnostic to0.0004373. It motivates a transverse-tail study;
no 2D mesh, mechanical equilibrium, transport or opening-resolution acceptance
is inferred. Evidence:
`provenance/kgd-workspace-retry-and-transverse-tail-20261205-r1.json`.


The workspace-r3 first factorization now completes: linear residual2.58e-13
and first updated nonlinear residual2.375e-8, down from0.3536. This overcomes
the observed first-factorization resource failure with unchanged equations,
mesh and nonlinear tolerances. A read-only rank0 stack sample confirmed active
AD material Jacobian assembly during the preceding wait. This is first-iteration
evidence only; neither a completed time step nor full trajectory/balance
acceptance is inferred. Snapshot evidence:
`provenance/kgd-workspace-first-factorization-20261205-r1.json`.


### Graded transverse KGD core geometry

`full-kgd-graded-core-geometry-r2` passes all geometry gates on h.5/h.2,
R160/R320 candidates with core y extent12, including exact shared midside
ownership. Uniform near-crack cells continue through y4, followed by1.15
normal grading. Uniform fixture bytes match the original generator exactly.
Counts are10248/35616 cells. The original r1 rejection is retained: one fine
core/ring midpoint acquired two keys1e-12 apart through roundoff in the
zero-radius-parameter evaluation. Exact reuse of the interface point fixes
that construction; no geometry tolerance was relaxed or live source changed.

Actual fine R160 transverse prescribed-exponential energy excess0.0004373
matches the independent axis proposal. These are geometry/interpolation gates,
not new material equilibrium, transport, source-profile agreement or item9
acceptance. A coupled adapter and nonuniform profile lookup remain necessary.
Evidence: `provenance/graded-kgd-core-geometry-20261205-r1.json`.


### GOAL item10 amendment: physical damaged-grain compliance

The5December amendment selects beta_s=1/K_s for new physical-flow studies and
explicit beta_s=0 for matched Wilson-Landis comparisons, within the same amended
energy. The manuscript coefficient C and its root/storage/damage derivatives
are the implementation authority; see `agent_workflows/damaged-grain-compliance.md`.
The current compiled cohorts still implement zero fully damaged compliance.
Their previous evidence retains that scope. Existing physical-viscosity water
G3/G4 and intrinsic-flow results are zero-compliance controls and cannot close
the amended item9 gate. Existing WL/graded preparations keep their original
benchmark scope; mapped inputs and libraries are unchanged.

Item10 is OUTSTANDING. First implementation gate: separately build the amended
material with C, its derivatives and exact transient increment, then compare
compiled mineral equilibrium/storage and pressure/damage/deformation/gradient
tangents independently at intact/partial/full damage, including full-damage
zero-load storage phi_s0*beta_s. Before new physical propagation, require confined
storage/volume, mass/work/admissibility and matched water/gas-water pressure-solver
comparisons, with fresh equilibrium and inventories. Solver improvement is not
inferred from positive storage. Physical opening resolution must be repeated with
physical compliance and viscosity. Adoption and compliance-by-family status are
recorded in `.agent-runtime/goal-checkpoint.json` under `item10_checkpoint`.


### Item10 first compiled material gate

The separate finite-grain-compliance material requires explicit finite,
nonnegative beta_s and uses manuscript C in the equilibrium root, spatial
fraction gradients, relaxed reference energy, damage coefficient and exact
old-to-new Delta C. All16 unrelaxed scalar-energy material/force probes pass
at beta_s0 and1/K_s; maximum scaled discrepancy4.90e-10 against the unchanged
2e-6 material gate. Every probe observes the actual new library mapping.
Missing, negative and nonfinite compliance inputs are rejected. Fully damaged
test mineral volume is1 for beta0 and0.98931417 for the physical choice.
These are prescribed material states, not coupled flow or full AD tangent
verification. Old207/BA/C230 library hashes remain unchanged.

The first build bootstrap failure (stale external framework source path) and
the first probe receipt-serialization failure remain preserved. The guarded
application-only build and fresh r2 material receipt pass; failed artifacts
are not relabeled. First outstanding tests: pressure/storage and mixed AD
tangents, exact tiny transient increments including damage changes at nonzero
pressure, suction and compression admissibility boundaries. Confined-cell
storage, matched pressure solver behavior, phase masses/work and new physical
item9 water/gas-water propagation follow. Evidence:
`provenance/finite-grain-compliance-material-implementation-20261205-r1.json`.


### Item10 volume tangents and precise phase-storage increments

Six volume AD-action cases pass at explicit beta_s0 and1/K_s, with nonuniform,
near-full and exact full damage states. The first coarse FD reference h1e-4
fails the unchanged2e-6 gate near full damage; its error decreases by about100
for each factor10 reduction in h. This rejected reference/source snapshot remains
preserved. All refined h1e-5/1e-6/1e-7 actions and row-block checks pass, maximum
relative action discrepancy4.69e-7. No constitutive code or gate was changed.
Exact full damage fixes that bounded variable while checking all other columns.
These are local-inventory volume fixtures, not coupled transport verification.

All14 prescribed backward-Euler storage histories pass separate phase-rate
checks against90-digit old/new mineral roots. The worst nonzero rate discrepancy
is4.68e-16 relative, including1e-12 damage changes at nonzero pressure, tiny
full-damage pressure increments, mixed capillary/pressure/saturation and suction.
Both compliance choices are explicit, and actual represented endpoints and loaded
library hashes are retained. A full-damage physical water pressure step gives
pore-volume secant0.0299999983125 against zero-load tangent0.03; the beta0 control
has exact zero storage. This is not boundary-supplied volume or PDE conservation.

Item10 remains open: mixed pressure/stress-damage reciprocity, compliance-to-zero
and compression-domain sweeps, confined-water boundary-volume verification and
matched prepared water/gas-water pressure-solver, mass/work and admissibility
comparisons precede new physical item9 propagation. Evidence:
`provenance/finite-grain-compliance-tangents-and-storage-20261205-r1.json`.


### Item10 pressure reciprocity, compliance limit and pore-volume boundary

`finite-grain-compliance-limits-r2` passes six mixed pressure/stress-damage
reciprocity comparisons at intact, partial and full damage for both choices.
Maximum scaled mismatch is1.55e-10. The six-state positive-compliance-to-zero
sweep at fixed deformation approaches mineral volume1 monotonically; maximum
relative response error is4.50e-7 against the unchanged2e-6 material gate.
Eight compression witnesses straddle J=phi_s0*barJ at positive pressure and
suction. Valid states remain positive; the four invalid states are rejected
by the pore-volume material guard with no clipping. Physical compliance changes
the domain but does not guarantee positivity at arbitrary deformation. Actual
library mappings are recorded. The initial decimal-output filename failure
is preserved separately; it is not a material mismatch.

At this checkpoint the confined incompressible-water test was still pending.
Its subsequent result is recorded below; coupled crack comparisons remain open.

The35616-cell published-spacing h.2/R160 graded-core benchmark preparation
also passes independent equilibrium and every saved-state volume/face/corner
admissibility. Normalized displacement residual is1.21e-13, damage KKT/Gc
3.62e-9 and relative energy discrepancy3.29e-14. It retains implicit beta0 in
its frozen C230 executable and remains a Wilson-Landis preparation, not a new
physical-compliance propagation result. Full loading, figure agreement and
item9 resolution remain outstanding. Evidence:
`provenance/grain-compliance-limits-and-source-spacing-equilibrium-20261205-r1.json`.

### Item10 confined incompressible-water pressure and boundary volume

`finite-grain-compliance-confined-cell-r3.json` and its bound diagnostic
reanalysis `finite-grain-compliance-confined-cell-audit-r1.json` pass four
solved EG pressure/quadratic intrinsic-velocity cube cases: explicit beta0 and
1/K_s, with1 and2 HEX20 cells per axis. The mineral root independently predicts
the pore-volume change and exact backward-Euler affine inflow. Pressure is
solved from reservoir traction; no interior pressure or velocity is prescribed.
Physical boundary volume and numerical mass flux including the EG pressure
penalty are measured separately. Maximum pressure error is3.38e-15, volume-rate
error4.60e-15, velocity error7.67e-15 and phase-mass balance defect1.17e-15.
Both energies and endpoint pressure work pass; the nonzero signed BE energy
remainder is retained separately from zero viscous heating.

At pressure .002 the physical pore volume is .20005999325089974, versus .2
for zero compliance. The two time steps need two Newton/direct linear solves
each for physical compliance and one for zero compliance at identical settings.
No time-step cuts occur; line-search rejections are not separately instrumented.
Positive storage does not establish improved solver performance. Viscosity1 is
in material verification units; this is not physical-viscosity propagation or
an item9 opening-resolution result. The HEX27 refined fixture exceeded the
pinned framework128-entry AD capacity; HEX20 retains quadratic fields and the
same exact solution. That failure and an earlier output-reader failure remain
archived. No material, framework library or acceptance tolerance changed.

Next: independently prepare matched single-water and capillary gas-water cracks
for both compliance choices, instrument solver behavior, and verify separate
mass/work ledgers before the physical-compliance item9 resolution studies.

### Item10 prepared crack controls: reader and initial-state gates

The explicit-compliance entry point is `prepared_compliant_fracture.py`; its
recipe and scope are in `agent_workflows/compliant-crack-comparisons.md`.
Four576-cell preparations converge independently for water and capillary
gas-water at beta_s0 and1/K_s. All four pass every-saved-state sampled
admissibility at volume/facet quadrature and corners. Minimum sampled pore
fraction exceeds .19999914. The initial prepared-state reuse guard accepts
each same-choice preparation and rejects all cross-compliance choices.
Normalized preparation and flow inputs agree byte-for-byte within each pair
after replacing only beta_s and the independent prepared-field filename.

`finite-grain-compliance-field-reference-r1` qualifies the new independent
implicit mineral/fraction gradients and envelope work derivative: maximum
bracketed-root discrepancy8.89e-16, directional scaled error1.42e-10 and
fraction-gradient error1.51e-11. The old common drained spectral derivative
is reused with zero mineral load; all new mineral terms use explicit beta_s.
Scalar unrelaxed energy and fraction differences verify those terms.

The monitored two-step coupled runs use physical viscosities, SEVENTH
quadrature and matched VI Newton/direct LU-MUMPS settings. Their source-free
first steps converge at the transferred equilibrium. At this checkpoint the
injection solves remain live: no coupled completion, mass/work acceptance,
solver improvement, propagation or item9 resolution result is asserted.
Backtracking near the residual threshold is retained without tolerance changes.
Preparation-reader r1/r2 failures (missing compatibility key and optional
Exodus element-variable table) are preserved with executed source versions;
the corrected r3 audits pass without changing any solution or scientific gate.

### Interior EG pressure-jump precision

The pinned parent EGSharedLiquidFluxDG evaluates the penalty jump directly
from P0 pressure enrichment. For the active quadratic capillary energy, the
gas jump additionally contains gamma'' times the P0 saturation jump; conforming
CG traces cancel. `prepared_enrichment_jump_fracture.py` supplies these traces
through existing AD parsed properties and the existing mass-flux DG kernel.
It changes no constitutive law, physical pressure or centered/entropy flux.

`EG-enrichment-pressure-jump-compiled-r2` passes eight assembled two-cell facet
controls. All four P0 evaluations match the decimal-exact residual norm to
3.51e-16 relative error. With common pressure1e-4 and a2e-16 water-pressure
jump, full-trace subtraction has relative error2.68e-5; gas controls reach
1.77e-4. These negative controls exceed the unchanged2e-6 gate. An independent
90-digit calculation records the amplified penalty error. This establishes
the cancellation defect in the fixture; it does not establish the cause of
every coupled residual floor or prove a solver improvement.

The first fixture failed because app LD_PRELOAD propagated into the parser's
JIT shell. Its source/log remain archived. The corrected run uses the executable
library search path and verifies actual mapped libraries, as the MPI runner
does; no app or framework binary changed. New water replays retain exact
same-compliance preparation, physical viscosities and solver controls. Their
full mass/work/solver comparisons are pending.

### Accepted direct-P0 water compliance comparison

Both `enrichment-jump-water-n24-two-step-{zero,physical}-r1` runs exit0 on
the same f79 library, and their inputs match except beta_s and the independently
prepared equilibrium path. Transfer/source-free stationarity, raw phase ledgers,
all-saved admissibility, explicit essential-test work and fluid chemical/energy
work pass. The raw exact-zero essential-test failure is retained: solid boundary
increments are about1e-29, while exterior phase velocities are exactly zero.
The explicit lift changes only the virtual test and is bounded at the same
2e-6 relative work gate; no solution clipping or tolerance change occurs.

Maximum independent mass discrepancy is9.72e-16, global water-mass defect
6.12e-16 and element mass-rate defect7.05e-15. Minimum sampled porosity
exceeds.19999914. Mechanical weak-work mismatch is below1.06e-13 relative
and chemical mass-work mismatch below3.51e-13. Backward-Euler chain and
EG projection/pressure-penalty terms are retained in the energy audit.
The bound solver comparison gives source-weighted pressures137.9233155 kPa
at beta0 and137.3792744 kPa at physical beta, with6 versus4 direct Newton
iterations. One accepted quadratic backtrack occurs in the zero case; physical
steps are full. Neither cuts dt. This is one short prepared-crack comparison,
not a general solver-improvement or propagating-opening claim.

The water evidence is now in manuscript Section7.1/Table1; the pressure-jump
identity is Eq.119. The manuscript builds to47 pages and the added pages and
equations have been visually inspected. Direct-P0 capillary gas-water runs
also complete; their independent mass/work/admissibility audits are underway.
Four full-trace numerical controls were deliberately stopped and preserved,
with terminal exit1 records clearly distinguished from converged calculations.

### Accepted direct-P0 capillary gas-water compliance comparison

Both capillary gas-water runs also pass their independent transfer, mass,
admissibility, explicit essential-test work and fluid chemical/energy-work
gates. Initial SG=.25, gas bulk .1MPa and capillary curvature .1MPa are explicit
physical data. The maximum independent mass discrepancy is1.03e-15, global
gas-mass defect4.34e-19 and water-mass defect1.17e-15. Element mass-rate defects
are below3.03e-19 for gas and2.15e-16 for water. Sampled SG lies between.246468
and.250052, with porosity above.19999921. Mechanical relative weak work is
below1.97e-13 and chemical mass-work below1.07e-11, at unchanged2e-6 gates.
Raw exact-zero mechanical flags remain preserved and their explicit lift bounds
pass separately; phase boundary velocities are exactly zero.

The input-matched direct-solver pair gives source-weighted water pressures
.882527 and.882512 kPa at1ms for beta0 and physical beta, and7 versus4 Newton
iterations. No time steps are cut. Both pairs are reported in Section7.1/Table1.
The much shorter storage experiment does not certify physical propagation,
resolved openings, slit conductance or any Wilson-Landis figure match.

Fresh physical-beta water and gas-water preparations have been launched on the
11520-cell source-aligned n96 mesh, using only same-material n24 fields as
initial guesses. Equilibrium/admissibility, then transfer and short-flow checks
precede actual opening/localization/flux refinement. Item9 remains outstanding.

### Current-material finite-compliance checkpoint

| Gate | Evidence under `validation/evidence/reference-model/` | Scope |
| --- | --- | --- |
| Independent preparation energy reader | `compliant-preparation-equilibrium-energy-reader-r1.json` | Passed scalar/vector energy comparison, maximum relative defect2.94e-15 |
| Fine water and capillary preparations | `physical-grain-{water,gas-water}-source-aligned-n96-r1-prepare-{equilibrium,admissibility}-r1.json` | Both passed; static equilibrium and sampled domain only |
| Fresh explicit physical-compliance matrix flood | `explicit-physical-grain-P0-core-flood-r1.json` | Passed16/32/64 entropy convergence, separate masses and frozen coefficient reconstruction; damage fixed intact |
| Core-flood penalty sensitivity and smooth transport | `core-flood-penalty-and-smooth-pulse-r1.json` | Independent cell and continuous-test balances, separate interior penalty changes, and a fixed-mesh time-step check. With the original penalties and $\Delta t=4h^2$, the smooth characteristic solution gives full-field saturation $L^1$ rates of 1.64 and 1.45 on 16, 32 and 64 cells. |
| Rigid core flood with stronger saturation jump control | `core-flood-saturation-penalty-refinement-r1.json` | With $\gamma_\nu=256$ and $\gamma_p=4$, the largest saturation jump on $0.25\le x\le0.5$ falls from 0.00557 to 0.000128 on 64 cells. Separate gas and water inventories and the accepted-state entropy viscosity pass the baseline tolerances. The smooth pulse tests the full-field rate independently of the flood shock. |
| Current explicit-zero circular preparation | `circular-explicit-grain-h0p5-R160-preparation-{equilibrium,admissibility}-r1.json` | Passed; same finite material, published viscosity correction retained for subsequent loading |

The finer water loading and current-material full toughness benchmark remain
in progress. Neither static preparation nor an intact core flood closes the
physical propagating-opening gate or the complete Wilson--Landis comparison.

The physical-beta n96 water preparation's measured candidate openings at
x=3.5/3.875 are58.36/33.84nm versus1.588/1.579um current normal chords,
N_eff0.03675/0.02143. Damage0.5 widths are138.47/134.01um. This is explicit
unresolved static evidence (`physical-grain-water-n96-preparation-opening-r1.json`),
with unaccepted side identification; no physical-viscosity range is claimed.

### Graded circular KGD profile extraction

`graded-core-trace-lookup-controls-r2.json` passes exact Q2 displacement,
Q1/P0 pressure, geometry and one-sided trace controls on uniform and graded
cores with shuffled element numbering. Maximum field discrepancy is1.78e-15
against5e-14; invalid coordinates, missing cells and warped centers are rejected.
The first disconnected synthetic fixture failure and its exact source remain
preserved. `graded-core-saved-mesh-trace-controls-r1.json` checks the actual
h0.2/R160 graded preparation: mapped coordinates differ by at most5.01e-13
against1e-12; Q2 displacement trace discrepancies are below1.21e-23 and Q1
corner damage matches exactly. This retains the original static material scope.

`graded-core-profile-uniform-replay-comparison-r2.json` reports zero differences
from the retained uniform extractor on the same qualified fields, including
tip histories, displacement, pressure and damage. The new reader is
`wilson_landis/extract_graded_circular_kgd_profiles.py`. Missing target lengths
remain unavailable; a trace at fixed reference height is not automatically
a physical crack side. Full KGD profiles and source agreement remain outstanding.

The superseded pre-amendment jobs
`shifted-physical-water-gauss3-debug-two-step-mpi4-r2` and
`circular-kgd-full-toughness-h0p5-R160-eta0p01-mpi4-workspace-r3` were
explicitly stopped after archiving their inputs, accepted fields, logs and
verified process/library identities. Both terminal receipts report exit1
from the intentional SIGINT; all launchers and eight app ranks are absent.
The water control retains two output rows and the circular control nine.
No solver-failure or convergence claim follows. Current explicit-compliance
water and Wilson--Landis replacements remain active; the separate older
native continuation retains its original scope. Provenance:
`provenance/superseded-pre-amendment-controls-stop-terminal-20261205-r1.json`.

### Physical grain checkpoint and workspace controls

The output-only checkpoint prefix
`physical-grain-checkpoint-water-n24-prefix-r1` completes with verified f79
rank libraries and passes strict preparation transfer, phase mass, all-saved
admissibility, essential-test mechanical work and fluid chemical/energy work.
All saved physical fields match the qualified noncheckpointed short run within
3.63e-14 against the existing5e-11 native-field gate. Solver counters are
reported separately; output equivalence does not imply identical iterations.

`physical-grain-checkpoint-water-n24-native-r1` restores the same-library
checkpoint at0.1 and completes loading to0.15. Independent mass, sampled
admissibility and essential-test mechanical work pass. The workspace400 native
control agrees within9.89e-15 in all saved physical fields. The uninterrupted
three-step default-workspace control terminates with exit1 after MUMPS
FACTOR_OUTMEMORY and failed retries. Keep that failure distinct from pore-domain
witnesses. The uninterrupted workspace400 control is live. Full restart
comparison, coupled continuation acceptance and propagation remain outstanding.

The native continuation fluid-work gate now passes at1.82e-13 relative;
mechanical weak work is2.15e-14 and global water mass error6.12e-16.
The uninterrupted workspace400 control encounters a third-step line-search
failure after its successful factorization. A separately named fixed-scaling
control is live. These observations do not qualify full restart equivalence
or a physical-viscosity propagation range.

### Accepted fixed-scaling three-step physical water and native equivalence

`physical-grain-water-n24-fixed-scaling-three-step-r1` completes0/.05/.1/.15
without cuts with MUMPS workspace400 and fixed automatic scaling. All transfer,
phase mass, sampled admissibility, essential-test mechanical and fluid-work
gates pass at unchanged tolerances. Maximum global mass defect3.34e-16,
element mass-rate defect5.05e-16, relative mechanical work5.13e-14 and relative
chemical mass-work1.81e-13. Raw exact-zero boundary flags remain preserved;
the explicit lift is bounded and the saved fields are unmodified.

Native/uninterrupted equivalence passes at3.62e-14 against5e-11 in
`physical-grain-fixed-scaling-native-equivalence-r1.json`; this covers the
loaded single-water history, not gas-water entropy history or propagation.
Both refreshed-scaling controls terminate with exit1 and remain preserved.
The material, mesh, sources and accuracy tolerances are unchanged. The water
result is in the manuscript. A coarse native continuation to10ms is live;
opening resolution, actual growth and physical conductance remain unverified.

### Explicit-compliance current-section profiles

`compliant-intrinsic-flow-reconstruction-r1.json` passes16 exact-field cases
against an independent closed mineral root, including both compliance endpoints,
partial/full damage, water/gas-water, nonuniform enriched fields, affine motion
and both viscosity scales. Maximum relative component error1.26e-15 against
2e-12; the physical-compliance fraction negative control differs by0.0413.
`measure_compliant_flow_profiles.py` supplies these fractions to the retained
intrinsic profile reader. Old zero-compliance sources remain unchanged.

The n24 three-step water diagnostic has no alpha0.5 reference-tip advance.
Opening candidates9.30/7.90nm at3.5/3.875mm are unresolved against250um current
chords. The labeled SI PDF/CSV is
`physical-grain-water-n24-three-step-profile-figure-r4`; its evidence JSON
retains wider-window and candidate signed volume/mass fluxes separately.
Physical sides, conductance and an opening range remain unverified.
Fine n96 water loading now completes and passes strict transfer; mass,
admissibility and work audits are running. No finer gas-water loading is
adopted before those single-water gates.

### Completed10ms water loading and repeated-checkpoint input

The coarse physical-compliance water continuation completes18 saved states
through10ms. Its alpha0.5 reference tip shows zero advance; mean water pressure
reaches2.30672MPa. This is longer loading, not verified propagation. Persistent
mass/admissibility/mechanical audits are running, with fluid work dependent
on mechanical acceptance. The repeated water continuation input passes
byte-exact agreement with an executed qualified first restart and with the
canonical original-physics input at the same new checkpoint. This input gate
is `physical-grain-water-recursive-restart-input-controls-r1.json`; no100ms
PDE execution or growth is claimed.

Fine n96 water mass also passes (`physical-grain-water-n96-two-step-mass-r1.json`):
global defect6.12e-16, elemental rate defect1.14e-14 and independent material
mass discrepancy3.91e-14. Remaining domain/work gates still control finer
gas-water loading. Interrupted first audit executions remain separate records.

### Fine water accepted; capillary preflight and higher water loading live

All fine n96 water transfer, mass, sampled domain, essential-test mechanical
and fluid-work gates pass. Maximum relative mechanical work2.74e-12 and
chemical mass-work6.32e-13 against2e-6; minimum sampled pore fraction0.197500.
Original exact-zero boundary failures and interrupted first audit executions
remain preserved. No fields were clipped. The longer coarse10ms water history
also passes all phase/domain/work gates, with no alpha0.5 reference tip advance.
Its100ms continuation and the finer short capillary gas-water preflight are
now live from qualified checkpoints/preparations.

The matched1ms fine opening candidate74.71nm is only0.04684 of the actual
1.595um current normal chord; damage0.5 width138.5um is a separate quantity.
Neither fixed-reference-station profile establishes physical sides, a slit
conductance or8/16-element propagating resolution. These verified field results
and limits are now in manuscript Section7.1. The complete Wilson--Landis figure
series and both propagating physical-viscosity ranges remain outstanding.

### Separate opening and localization measurements at matched1ms

`physical-grain-water-matched1ms-resolution-summary-r1.json` and its SI CSV
combine the qualified coarse/fine fields at the same time and injected mass.
At x3.5mm the fine candidate opening is74.71nm, maximum current normal
chord1.595um, alpha0.5 band138.5um, positive excess-strain5--95% span4.466um,
and sampled intrinsic-velocity-gradient and heating spans12.953um. The last
two spans use weighted quadrature sample positions and have no quadrature
convergence evidence. Fixed reference stations are not matched distances
behind an advancing tip. Tangential and normal mesh spacings both change.
No physical walls, cubic-law conductance, eight-element opening resolution
or physical-viscosity opening range is accepted by this diagnostic.
These separate measurements and their limitations are included in Section7.1.

### Current-material finer Wilson--Landis preparation and loading

The explicit-zero h0.2/R160 preparation
`circular-explicit-grain-toughness-h0p2-R160-eta0p01-static-r1-prepare`
finishes on the same current finite material as the h0.5 loading run.
Independent equilibrium and admissibility audits pass:
`circular-explicit-grain-h0p2-R160-preparation-equilibrium-r1.json` and
`circular-explicit-grain-h0p2-R160-preparation-admissibility-r1.json`.
Normalized mechanical residual1.201e-13, damage KKT/Gc3.007e-9 and relative
energy discrepancy1.570e-14 satisfy the unchanged gates. The minimum pore
fraction across saved volume/face/corner samples is0.000999999399; no clipping
is used. These checks verify the zero-pressure preparation only.

`circular-explicit-grain-full-toughness-h0p2-R160-eta0p01-r1` starts loading
from that qualified preparation with explicit beta_s0, parent centered EG
pressure flux, the printed benchmark shear and published apparent-viscosity
correction. The target comparison time is3.5, as for h0.5. Graded transverse
core geometry is recorded for each mesh. Loading, matched profiles and mesh
convergence require their own mass/work/domain and comparison evidence.

### Saved physical-water section quadrature refinement

`physical-grain-water-n96-matched1ms-quadrature-summary-r1.json` binds
the original16-point profiles and new32/64-point reconstructions of identical
saved fields and section geometry. At the two wider sections x3.5/3.875mm,
32-to64 changes are below2.41e-13 relative for phase volume flux,7.12e-13
for integrated shear heating and3.95e-6 for sampled peak intrinsic speed.
Sampled velocity-gradient and heating localization widths change by at
most0.265%. The original16-point localization values remain preserved;
Section7.1 now reports this measured quadrature sensitivity. This resolves
the earlier untested integration sensitivity for these sections, not finite
element convergence, physical wall identification or a propagating opening
range. New source adapters preserve the qualified original profile reader.

The older `circular-kgd-shifted-native-continuation-t0p1-mpi4-r1` on the
pre-amendment C230 library is intentionally stopped after preserving inputs,
mapped library and saved outputs. Its terminal exit1 is an administrative
stop, not a solver-failure result. The323-row prefix retains its original
scope and supplies no current-material verification. Current explicit-zero
h0.5 and h0.2 full-range Wilson--Landis loading continues separately.


### Wilson--Landis iteration-target control

`circular-iteration-target-input-controls-r1.json` verifies that target8
reproduces the executing coarse input after runtime-path normalization.
Target12 changes only the existing timestepper iteration target and passes
MOOSE input checking. Final comparison time3.5, maximum step0.01, nonlinear
tolerances, finite material, explicit beta0 and published correction are retained.
The full target12 coarse run replaces the administratively stopped target8
coarse trajectory, whose32 saved states remain preserved. The fine h0.2
run retains target8. Time refinement is required before interpreting mesh
or published-curve differences. See
`agent_workflows/wilson-landis-timestep-controls.md`.

### Completed100ms water loading diagnostics

`physical-grain-water-n24-native-t10-r1` completes181 saved states over
10--100ms, exit0, on two ranks with the verified current f79 library and
physical grain compliance and viscosity. Its final reference-volume mean
water pressure is24.1161MPa. The compiled global water-mass ledger has maximum
defect1.294e-14 in verification units, below the unchanged2e-9 gate.
This compiled ledger does not replace independent local mass/domain/work audits,
which are still running.

`physical-grain-water-n24-t10-centerline-r1.json` shows zero reference-tip
advance over this continuation at damage thresholds0.25,0.5 and0.75.
Each seed-connected component passes the sampled normal-ridge check. The
global ridge check fails outside those components: maximum adjacent-row
excess0.03365 at reference x4.25mm. No general curved-crack tracking is claimed.
The measured own-tip-distance sections have opening candidates116--442nm
against about250um current normal element chords, at most0.00177 effective
current elements. These are unresolved loading diagnostics, not propagation
or the approximately8-versus-finer opening test.

The five-page labeled SI profile PDF/CSV is
`physical-grain-water-n24-t10-own-tip-profile-figure-r1`; first and last pages
were inspected. Wider-window and candidate-interval velocities and phase fluxes
remain separate. `physical-grain-water-n24-t10-loading-diagnostics-r1.json`
binds the numerical summary. Physical walls, cubic-law conductance and a
physical-viscosity opening range remain unverified. Items9--10 are outstanding.


### Fine checkpoint prefix and completed mass gates

The independent181-state water mass audit
`physical-grain-water-n24-t10-mass-r1.json` passes: global defect7.453e-15,
maximum element rate defect8.718e-14 and independent constitutive inventory
defect1.943e-15. Domain and work gates remain in progress.
The fine capillary preflight also finishes exit0 on four verified f79 ranks,
with10 Newton iterations on its injection step. Its strict transfer and both
phase mass gates pass. Global defects are4.337e-19 for gas and6.111e-16 for
water; maximum element rate defects are5.622e-17 and4.035e-16 respectively.
Its independent constitutive inventory defect is2.945e-14. This short preflight
is not a gas--water propagation result; domain and work gates remain separate.

`physical-water-fine-checkpoint-prefix-input-controls-r1.json` qualifies
checkpoint output, fixed automatic scaling, MUMPS workspace400 and one extra
step in the already verified fine single-water input. Reversing those edits
recovers the source exactly, and MOOSE input checking passes. The source's
five independent transfer/mass/domain/mechanical/fluid gates are required.
`physical-grain-water-n96-checkpoint-prefix-r1` is now running on four current
f79 ranks through1.5ms. An overlap comparison with the original fine1ms fields
uses the existing5e-11 gate, followed by the new prefix's own independent
transfer, phase mass, domain and work audits. Longer native continuation is
not authorized by input checking alone. Physical propagation, approximately
8-versus-finer current-opening resolution and all full Wilson--Landis figures
remain outstanding.

### Audited water continuation and fine capillary admissibility

`audited-water-continuation-input-controls-r1.json` verifies the new native
water continuation guard against the already executed100ms deck. Its input-only
output is byte identical, binds the current entrypoint source and rejects a
fluid-work receipt supplied as a mass gate before creating a runtime directory.
Production continuation now requires distinct passing mass, sampled-domain,
mechanical-work and fluid-work receipts bound to the exact source case. A first
checkpoint replay additionally requires the unchanged5e-11 overlapping-field
gate. The frozen earlier adapters and their evidence retain their original
scope. No new nonlinear solve is claimed by this input control.

`physical-grain-gas-water-n96-two-step-admissibility-r1.json` passes sampled
phase-domain checks at every saved state of the physical-compliance fine
capillary preflight. Its minimum sampled J is0.9975512189654006. This adds to
its separate gas and water mass gates; work audits remain outstanding. These
short preflight results do not establish propagation, physical opening walls,
slit conductance or the item9 resolution requirement.

### Mass-only constitutive reader control

`finite-grain-compliance-mass-reader-r1.json` compares512 states with the
independent bracketed-root unrelaxed-energy reader. Both compliance endpoints,
intact/partial/full damage, suction, capillarity, pure-fluid saturations and all
compressible/incompressible fluid combinations are covered. The maximum
absolute difference is1.3323e-15 against1e-12; batched and scalar outputs agree.
The short timing diagnostic gives no demonstrated speed benefit. Production
field auditors remain unchanged.

`finite-grain-compliance-mass-reader-ledger-replay-r1.json` compares the full
coarse physical gas--water EG mass ledger with its existing scalar audit.
Global mass defects and pressure-penalty work agree exactly; the greatest
reported diagnostic difference is2.7756e-16. Both executions retain the original
mass tolerances. Fine anisotropic-mesh replay and performance remain unverified.
These reconstruction controls do not establish propagation or opening resolution.

### Fine capillary mechanical work

The physical-compliance fine gas--water preflight now passes both
`physical-grain-gas-water-n96-two-step-mechanical-r1.json` and
`physical-grain-gas-water-n96-two-step-essential-work-r1.json`. The maximum
relative weak-work defect is7.7719e-10 against the unchanged2e-6 gate. The
prescribed displacement increments are exactly zero in this saved prefix;
the independently reconstructed phase-fraction root differs by at most
8.6043e-16. Fluid-energy acceptance remains a separate outstanding audit.
Read-only current-opening and phase-profile reconstruction at the same1ms
reference stations as the fine-water diagnostic has been started. This does
not establish crack propagation, physical walls, slit conductance or an
opening-resolution range.

### Fine capillary opening diagnostic at 1 ms

`physical-grain-gas-water-n96-matched1ms-opening-SI-r1.json` reports the
physical-compliance capillary preflight at reference stations 3.5 and 3.875 mm.
The primary opening candidates are 58.959 and 34.149 nm; the maximum deformed
normal element chords are 1.5885 and 1.5790 micrometres. Their ratios give only
0.03712 and 0.02163 effective elements across the candidates. The corresponding
5–95% positive excess-normal-strain spans are 3.9924 and 2.5688 micrometres,
while the full widths at damage 0.5 are 138.47 and 134.01 micrometres. These
are separate geometric and localization quantities. The sections are matched
by reference station and time, not by distance behind an advancing tip.
Physical sides and slit conductance remain unaccepted. This preflight does
not satisfy the eight-elements-versus-finer propagation requirement.

### Fine capillary phase-profile reconstruction

`physical-grain-gas-water-n96-matched1ms-profile-figure-r1.pdf` and its bound
CSV show both phase velocities and volume fluxes across the wider sampling
window and the independently reconstructed opening candidates. The saved-field
analysis completed both stages successfully and left the Exodus field unchanged.
At 3.5 mm, the sampling-window relative volume fluxes are 1.02259e-7 m²/s
for gas and 2.64361e-8 m²/s for water. Only 5.63123e-10 and 1.13077e-10 m²/s
lie inside the opening candidate. The signed outside fractions are 99.449%
and 99.572%, respectively. At 3.875 mm they are 99.676% and 99.747%.
These are section integrals, not prescribed source rates. The wide-window
profiles and nearly flat candidate-interval profiles are retained as diagnostics;
the candidates do not identify verified no-slip walls. No slit conductance,
propagating-crack resolution or physical-viscosity opening range is accepted.
Both rendered pages were inspected for labels, units and separate phase curves.

### Water loading to 100 ms: sampled admissibility

`physical-grain-water-n24-t10-admissibility-r1.json` passes at all 181 saved
states of the 10–100 ms physical-compliance water continuation. The minimum
sampled J is 0.9993325074, the minimum pore fraction across volume/facet/corner
samples is 0.2000094791, and the minimum fluid density ratio is 1.0010461008.
Raw saturation remains zero and damage lies in [0,1]. This is a sampled-domain
check; it does not certify positivity between all samples. Its independent
phase-mass audit has passed, while mechanical and fluid-work audits remain
outstanding. The previously measured absence of reference-tip advance and
unresolved opening candidates retain their scope.

### Fine capillary preflight complete; water checkpoint comparison failed

The fine physical-compliance capillary preflight has passed all required
transfer, separate phase-mass, sampled-domain, mechanical/essential-work and
fluid-energy audits. Its maximum relative chemical mass-work residual is
6.8402e-12, retaining the recorded temporal and EG projection remainders.
The results and unresolved opening/flux limits are now included in Section7.1.
The48-page manuscript builds cleanly, and rendered page17 was inspected.

The fixed-scaling/workspace fine-water checkpoint prefix completed, but
`physical-grain-water-n96-checkpoint-prefix-overlap-r1.json` failed the existing
5e-11 field gate: its maximum damage difference is2.16089e-6. Maximum along-
and transverse-flow velocity differences are3.15518e-8 and2.64724e-9. Pressure
and displacement differences are much smaller. This combined-control prefix
is ineligible for production continuation; no gate was relaxed. Its audit
controller stopped at the failed comparison. An output-only checkpoint replay
now retains the baseline end time, scaling, workspace and tolerances exactly;
its own field comparison and complete audits are queued. This isolates the
checkpoint-output change without assigning a cause to the failed comparison.

### Output-only fine-water replay and common damage check

The output-only checkpoint replay completed with seven Newton iterations
and final reported residual2.663134e-15, but its unchanged5e-11 comparison gate
failed. Maximum damage difference is2.14101e-6 at a true Q1 vertex, not solely
an interpolated midside node. Initial and source-free saved damage fields are
bit identical; the difference appears in the injected state. Maximum water
velocity differences are1.91957e-8 and9.10401e-10, while displacement and
pressure differences remain much smaller. This result does not isolate a
cause. Both failed comparisons remain preserved, and neither replay is eligible
for longer native continuation. Fresh viscosity-dominated preparation started
independently after the water replay released its ranks.

`loaded-damage-KKT-preparation-control-r2.json` qualifies the new independent
rate-free circular damage auditor. It exactly reproduces the existing
normalized preparation defect5.899699e-7. Its common scaled inactive damage
norm is5.709077e-13 against1e-12. Omitting either local or gradient work gives
normalized defect0.0979953 against1e-4. This damage-only qualification allows
an independent common criterion for the semismooth solver experiment, whose
reported merit alone will not establish accuracy. Full coupled acceptance is
still separate. The first development execution failed while binding a helper
path; its source and log are preserved, and the corrected execution passed.

### Fresh viscosity preparation and accepted-state damage check

The explicit-zero viscosity-dominated preparation on h0.5/R160 passes its
fresh independent equilibrium and admissibility gates. The normalized free
mechanical residual is1.50219e-13, modal residual1.42123e-25, damage KKT/Gc
5.76221e-7 and relative stored-energy difference5.21760e-15. These gates qualify
preparation only. A short coupled viscosity prefix to comparison time0.001 has
started with the same current finite material and published flow correction.
It must pass loaded-field checks before continuation to the full required time.
The full comparison time3.5 and complete figure series remain outstanding.

`WL-target12-accepted-step23-common-damage-r2.json` checks the accepted coarse
state at internal time3262.368633474616 against its preceding accepted state at
2710.3071945621805. Common scaled inactive damage norm7.44254e-13 passes1e-12;
KKT/Gc7.54241e-7 passes1e-4, with zero bound violation and exact fixed seed.
Omission controls exceed0.0979. The intentionally stopped run retains exit1;
this is evidence for its saved accepted state only. The first loaded-reader
attempt stopped on a boundary-only Exodus variable without a bulk array. The
block-aware adapter reads the bulk pressure field explicitly and leaves the
original source, saved fields and gates unchanged. Failed step24 and the
semismooth experiment remain unaccepted.

### Completed 100 ms water work audits and solver controls

The 181-state physical-compliance water continuation now passes its dependent
mechanical/essential-test and fluid-work gates. The raw exact-zero boundary-test
audit remains failed and preserved; the qualified homogeneous-test lift accounts
for the nonzero roundoff displacement on essential nodes without clipping fields.
The maximum corrected relative mechanical work defect is 6.31868e-11, and the
maximum absolute-sum boundary-lift contribution is 1.18019e-18 relative. The
chemical mass-work defect is at most 1.38511e-10, retaining temporal and EG
projection remainders. Source bindings were rechecked. Section 7.1 now reports
these results together with the 24.12 MPa final mean pressure, absence of
reference-tip advance and unresolved opening candidates. The canonical 49-page
manuscript builds successfully; rendered page 17 was inspected.

`verify_compliant_damage_balance.py` independently assembles the physical
damage residual with the actual current-J viscous rate term. The baseline fine
water state and the output-only replay have normalized weak KKT defects
2.82880e-7 and 3.00147e-7, both below 1e-4, with no healing, bound violation or
fixed-seed error. Their independently integrated viscous damage power equals
the nodal residual power within 1.21e-16 relative. These passing damage checks
do not override either failed field comparison or establish full coupled
accuracy. The exact-input one-rank water replay also fails comparison to the
four-rank baseline: maximum field difference 2.12160e-6 against 5e-11. A paired
one-rank checkpoint-output control is running; no cause has been established.

The completed short viscosity-dominated Wilson--Landis prefix retains the
published flow correction and explicit beta_s=0. Its normalized damage KKT
defect 2.63192e-6 passes 1e-4, but its common scaled inactive damage norm
2.46876e-12 fails the independent 1e-12 absolute gate. The solver accepted its
final step using its relative tolerance; execution success therefore does not
imply this stronger independent absolute check. No extension is accepted.

The semismooth native recovery eventually converged only after timestep
cutbacks, then failed while opening its new Exodus append history. It supplies
no accepted new field. A separate original-interval bounded-Newton control now
strengthens only damage-row scaling, from 1e4 to 1.06667e5. Equations, tolerance
numbers and independent acceptance gates remain unchanged. The new history is
seeded with the matching 24-frame source prefix before native recovery; those
inherited frames are explicitly distinguished from newly solved states. This
is a numerical experiment, not a demonstrated remedy. Items 9 and 10, the full
Wilson--Landis figure series and final scientific acceptance remain open.

### Compiled material values beside loaded-water diagnostic vertices

`physical-water-loaded-material-patch-r2.json` samples the four element-center
states beside baseline vertex 26711, where the lumped damage-force diagnostic
is largest. `physical-water-output-loaded-material-patch-r1.json` repeats the
check beside replay vertex 17447. Each sampled state defines a small affine
reference patch with fixed F and effective pressure, the sampled damage
gradient, and explicit physical beta_s. Compiled local damage force and
reference microstress are compared with independently integrated envelope
derivatives on that same patch. All eight patches pass the unchanged material
value gate; the maximum absolute property difference is 4.64901e-18 in the
verification units. Every execution is bound to the frozen f79 library.

These are material-value checks at representative loaded states, not the
original elements' varying Q2 fields or their assembled weak residuals.
They demonstrate agreement at the sampled states and provide no basis for
changing the constitutive law. The failed field-replay gates remain failed;
their cause and the accuracy of subsequent propagation remain unestablished.
The first reader attempt stopped on a NumPy masked-array matrix product before
any material solve or scientific receipt. Its source and log are preserved in
`.archive/loaded-material-patch-reader-development-r1/`; the successful reader
converts coordinates explicitly to an ordinary numeric array.

### Accepted difficult circular step and full-range recovery

`WL-step24-grain-energy-scaling-r1.json` completed the original step24 interval
from internal time3262.368633474616 to3924.8423601695395 with ten Newton
iterations, no timestep cut and final reported residual7.641069e-13. Only the
damage-row scale changed, from1e4 to1.0666666667e5; the energy, beta_s=0,
published printed-trace/apparent-viscosity correction and tolerance numbers
remain unchanged. Native output recovery succeeds with the explicitly seeded
source history. Its24 inherited frames are bit identical in every reconstructed
nodal, cell and global field; the new accepted state is a25th frame.

The independent common damage audit passes the original1e-12 absolute gate
with norm7.16349e-14, KKT/Gc5.89901e-8, no bound violation and exact fixed seed.
All25 saved states pass volume/facet/corner sampled admissibility, with minimum
pore fraction0.0009999018432. This remains a sampled positivity check.

The first full-history mass audit, `WL-step24-grain-energy-mass-r2.json`, failed
the unchanged local-row gates despite passing global mass and constitutive
averages. It is preserved. `verify_circular_control_mass_precision.py` reuses
the original audit bytecode and gates, reconstructs water volume from nodal
displacement gradients and an independent mineral root in extended precision,
and accumulates the mass/CG matrices in that precision. Fifteen scalar states
cover damage0 through1 and displacement-gradient scales1e-10,1e-7 and1e-3.
Against70-digit roots, maximum extended volume error is5.54594e-20, compared
with1.56377e-16 for ordinary arithmetic. No source field or application tolerance
changes. The new normalized cell and CG mass-rate defects are5.39805e-11 and
2.37791e-11, below the original3e-8 gates; global mass defect is4.92169e-15.
This establishes cancellation in the earlier reference calculation as material
to that failed check. It does not override any unrelated failed field replay.

`WL-step24-grain-energy-work-r1.json` then passes the original finite-material,
fluid and exterior weak-work identity with maximum relative defect2.86679e-8
against2e-6. It retains numerical pressure work, modal exterior traction and
signed material/exterior backward-Euler remainders. The endpoint deformation
derivative retains its original arithmetic. Full figure agreement and
propagation resolution remain unverified.

`continue_energy_scaled_circular.py` requires all four source-bound gates,
freezes the accepted checkpoint, carries the exact25-frame history and removes
only the diagnostic step-count stop. The full comparison range3.5 is now
running as `circular-explicit-grain-full-toughness-h0p5-R160-eta0p01-energy-scale-r1`.
Its strong damage scale, finite material, explicit zero compliance and printed
benchmark flow correction remain fixed. The physical-compliance water and
gas--water sequences retain their separate item9/10 requirements.

### Stricter relative stopping control for the viscosity prefix

`replay_circular_relative_control.py` starts a fresh viscosity-prefix solve
from the same independently qualified initial preparation. Its only input
change is nl_rel_tol1e-11 to1e-13; nl_abs_tol remains1e-12. The one-rank
execution is recorded explicitly, so this is not an isolated four-rank
tolerance comparison. No failed loaded field supplies its initial state.
The material, explicit beta_s=0, mesh, pressure discretization, flow correction,
source, time controls and existing independent absolute gates remain fixed.
A source-bound common-damage audit is queued after execution. The earlier
prefix's failed absolute damage gate remains failed; this new diagnostic
establishes no production eligibility before its independent loaded checks.

The actual source metadata give the same reference-volume fracture coefficient
9.375e-11 in the current toughness and viscosity prefixes. Their viscosity
coefficients are7.7459666924e-19 and7.7459666924e-12, respectively. Their regime
difference must not be attributed to an assumed difference in that fracture
coefficient. Both use the same finite solid law and explicit zero damaged-grain
compliance for the matched benchmark.

### Fixed-state apparent-stretch precision diagnostic

`Q1-apparent-stretch-fixed-state-operator-r3.json` checks the accepted circular
state at internal time3924.8423601695395 on all7872 bulk elements. It compares
the coordinate-based Q1 stretch estimate with the algebraically equivalent
displacement-increment evaluation and selected70-digit scalar calculations.
The largest ordinary-arithmetic opening-increment discrepancy is8.21631e-14;
the displacement-increment evaluation differs from the extended reference by
at most6.32794e-23. With the actual published smooth cutoff, the largest
relative viscosity-factor discrepancy is7.53674e-13.

At these same saved fields, the diagnostic assembles the resulting changes in
relative-flux viscous momentum, mixture viscous momentum and the pressure
penalty, using the existing row scales. Their combined unmasked norm is
1.55924e-14; the pressure penalty dominates. This is below the1e-12 solver
gate at the checked accepted state. It establishes no cause for the separate
live step26 plateau near1.68706e-11. No production material, correction or
solver threshold is changed on this evidence.

The first scalar diagnostic used a distributed subtraction for the weighted
stretch. Revision3 uses the compiled-order weighted stretch and explicit
three-factor multiplication. Revision2's residual assembly covered all7872
elements but misreported its count as9 after loop-variable shadowing; its
receipt remains preserved and revision3 supplies the corrected count. These
diagnostics establish neither a new accepted trajectory nor figure agreement.

### Qualified diagnostic at a later nonlinear state

`FractureLateJacobianProbeProblem` adds an optional assembly-count trigger to
the existing action diagnostic. All preceding Jacobian assemblies delegate to
the original `FractureProblem`; no constitutive or kernel source changes.
A separate build adds only this diagnostic problem and preserves the mapped
f79 production application. `late-jacobian-known-state-r3.json` passes four
algorithmic cases: initial pressures0.25 and1, each diagnosed at the first and
third Jacobian calls. The independently computed uniform Newton sequence for
log(1+p) and exact Q1 consistent mass matrix predict the measured action norms
within1.12e-16. The unchanged1e-13 action and2e-8 finite-difference gates pass.
These are diagnostic qualification tests, not physical mixture validations.

The native checkpoint at the last accepted full-range state, internal time
4587.316086864463, is frozen with its26 saved fields. The source full-range
execution remains live; its status is not rewritten as completed. A separately
qualified diagnostic application restores that checkpoint and requests the
ninth Jacobian assembly of step26. Six displacement/pressure/flux columns and
four perturbation sizes are requested, with all residual row blocks reported.
Damage and scalar-constraint columns are outside this selected-column check.
Initial reported residual1.938935e-2 matches the production step to displayed
precision. Late-state action results remain pending and establish no new
physical trajectory or solver remedy.

Initial fixture attempts stopped before scientific comparison because the new
build lacked its installed framework-data link and because AD parsed materials
require JIT. The data link and fixture setting were corrected; their failed
logs remain preserved. The successful qualification and live diagnostic use
the same separate d921 library; the production library remains f79.

### Late step26 directional log recovery

The diagnostic reaches Jacobian call9 and the intentional completion marker.
Its online receipt parser fails on interleaved MPI text. The preserved log is
recovered read-only by `wilson_landis/recover_late_jacobian_log.py`, producing
`WL-step26-late-jacobian-action-log-recovery-r1`. All24 global actions are
recovered consistently;237 of240 row reports are recoverable. The three
missing reports remain explicit. Lost online rank-monitor data and application
exit status are not reconstructed or asserted. No physical trajectory passes
from this diagnostic termination.

Global pressure-cell and flux directional relative errors are below1e-15;
water-pressure errors range3.3e-16--3.0e-12 over the four perturbations.
Displacement global errors decrease toward1.42e-6 and4.14e-6 at step1e-11.
Individual blocks remain less conclusive: the damage-row error for the uy
direction is2.12e-4 against action norm1.96e-2, and the amplitude-row error is
1.03 against norm53.57 at that step. Neither global dominance by large rows
nor this selected-column check certifies the full coupled tangent. Damage and
constraint columns were omitted. Smaller, bounded directions and individual
block convergence are the next discriminating tangent checks; no production
equation or tolerance is changed from these results.

### Native initial fields in physical200ms loading

`physical-grain-water-n24-t20-native-initial-transfer-r1` passes the existing
5e-11 absolute gate with zero difference between source endpoint and native
initial nodal/element fields on identical meshes. This is infrastructure
verification of initialization, independent of the pending200ms mass/domain/
work gates and of the outstanding propagating-opening physical validation.

### Smaller displacement directions and linear scaling control

`probe_circular_late_jacobian_rank_logs.py` repeats the frozen step26
diagnostic using the same qualified d921 application. It requests ux and uy
directions at increments1e-9 through1e-14. Each MPI rank writes a separate
OS-level log; observed rank identities and mapped-library hashes are saved
while the process is live and the actual exit status is saved before parsing.
The two-rank exact-payload logging check passes in
`mpi-rank-log-wrapper-control-r1`. The smaller-increment actions remain
pending. No constitutive source or production library changes.

After that diagnostic completes with full row reports, a guarded queue requests
`control_circular_diagonal_scaling.py` on the production f79 application.
It restores the same frozen native step25, retains nonlinear tolerances,
residual row scales and adaptive time controls, and adds PETSc linear diagonal
scaling with a step26 stop. This is a numerical control, not a second material
law. Its manifest records the uncut target time; a cut-back acceptance cannot
establish recovery of the original interval. Inherited fields are compared
exactly after execution. Common damage, mass, domain and work gates remain
required before adopting any new continuation. The scaling control is queued,
not yet a completed result.

### Intact matrix pressure-diffusion scale and tighter loading preflight

`verify_intact_pressure_diffusion.py` analytically linearizes the active mineral
root and compressible-water inventory at fixed deformation, intact damage and
zero load. The storage coefficient1.14242e-10 perPa agrees with independent
bracketed-root pressure differences to relative1.96e-9, within the2e-6
derivative gate. `physical-water-intact-diffusion-scale-r1` reports the
confined Darcy estimates for three permeabilities and binds an explicit SI
case whose only changed property is permeability1e-18 m2. These estimates
do not establish coupled fracture behavior.

The fresh physical-compliance, physical-viscosity water preflight is
`physical-grain-tight-water-n24-two-step-r1`. Its independent preparation and
loading are underway; transfer, mass, domain and work gates remain pending.
The launch controller's normalized-permeability literal-comparison error is
retained separately from the application execution. A read-only follow-up
pipeline validates the actual normalized value against the bound SI manifest
and audits the existing fields without rerunning the solve. Original loading
results and all prior failed controls retain their recorded scope.

The tight-matrix preflight later exits1 after exhausting timestep cutbacks.
All mapped rank libraries are verified, but only the initial and source-free
0.5ms frames are saved; no injection step is accepted. Its independent audit
queue stops on that execution failure. The physical case is not verified,
and the failure alone establishes no constitutive limitation or pressure
solver improvement. Original inputs, logs, preparation and terminal receipts
remain unchanged.

`physical-grain-tight-water-n24-dt0p025-r1` is a fresh control using the same
passed mechanical preparation, physical parameters, source rate/start and1ms
endpoint. The initial step is reduced from0.5 to0.25ms, without relaxing any
gate. Its fresh0.75ms first-injection attempt can be compared with the failed
run's retry at that time. This tests timestep sensitivity and failed-step
history effects; it does not reclassify or restart the failed loaded case.
Loading and all independent field gates remain pending.

### Completed small-step displacement reports and launched scaling control

`WL-step26-small-displacement-actions-r1` reaches the ninth Jacobian call
and the intentional diagnostic stop with all four d921 rank libraries
verified. All12 global actions and120 row reports are present in each rank
log. The original driver fails its complete-record comparison because the
trigger message is printed only by rank zero. Numerical action and row data
are identical across ranks. `WL-step26-small-displacement-rank-consensus-r1`
verifies these separately, requires the expected root-only trigger, and
preserves the original failed driver receipt. No diagnostic solve is replayed.

The best global ux directional relative error is2.4262e-8 at step1e-12;
the best uy error is3.0118e-8 at1e-13. Errors increase again at smaller
steps. Small flux-row actions are not certified by these global norms, and
damage/constraint columns remain untested. The results do not establish a
constitutive error or a full Jacobian certificate.

The first `WL-step26-diagonal-scaling-r1` application execution is now
launched after the numerical-consensus gate. The earlier queue stop on
trigger metadata remains recorded; it did not start an application solve.
The f79 production application restores the frozen step25 and reports initial
nonlinear residual1.938935e-2. Convergence, original-interval recovery and
independent damage/mass/domain/work gates remain pending.

### Bounded damage and scalar-direction diagnostic qualification

`FractureBoundedLateJacobianProbeProblem` adds diagnostic directions only.
Bounded coefficients use (u-lower)(upper-u) times the sine direction before
normalization. Endpoint coefficients remain fixed and both signed trial
vectors must stay inside the interval. The raw interior residual is tested;
the projected VI operator and active-bound columns are outside this check.

The separate a903 application preserves every source file and library in the
d921 source cohort. `bounded-late-jacobian-known-states-r2` passes four uniform
Q1 log fixtures at calls1 and3, an affine field touching both bounds, and an
intentional bound-crossing rejection. Independent fourth-order Gaussian
quadrature reconstructs the field mass matrix; a first-order scalar fixture
has exact diagonal action2. Maximum action-norm discrepancy is5.56e-17 at
the unchanged1e-13 gate. All finite-difference actions pass2e-8.

The original higher-order ParsedODEKernel fixture is retained in
`bounded-probe-higher-order-scalar-negative-control-r1`. Its analytic assembly
is2*ones while its component residual differences give2*I, producing the
independently reproduced action-norm mismatch. It is not a production
ADScalarKernel. The failed fixture source and logs are preserved; no
production equation, diagnostic application or tolerance changes to qualify
the corrected fixture.

`WL-step26-bounded-damage-scalar-actions-r1` now requests interior damage,
pressure-gauge, all nine exterior-mode and normal-flow-multiplier directions
at the frozen step26 ninth Jacobian call. Four perturbation sizes and all
residual row blocks are requested. Its coupled results remain pending.

The first bounded late-state attempt subsequently stops without an action
report. Its original interval fails during residual-domain backtracking;
Jacobian call9 is reached on the half-step retry at reported time4918.55,
where a rank rejects a damage coefficient outside the diagnostic's strict
[0,1] interval. The rejected coefficient's magnitude was not printed.
Separately, the frozen accepted field contains37 negative nodal coefficients,
the smallest -5.52e-22, within the material's existing32-epsilon allowance.
These observations do not establish the rejected trial's admissibility.
The incomplete receipt and all rank logs are retained. A separate first-call
scalar-only diagnostic now checks the pressure gauge, nine exterior modes
and normal-flow multiplier without perturbing damage; no diagnostic state is
clipped or accepted as a physical trajectory.

`WL-accepted25-scalar-actions-r1` completes all12 actions and120 row reports
with identical numerical reports from four verified a903 ranks. At the first
step26 Jacobian assembled from accepted25 fields, maximum relative errors
are1.98e-16 for the pressure gauge,2.44e-14 for the nine-component exterior
direction and5.01e-13 for the normal-flow multiplier.

`roundoff-bounded-direction-r1` qualifies the diagnostic interval against the
material's existing32-epsilon allowance. It keeps raw coefficients -1e-20
and1+4epsilon, independently checks their directions and Q1 actions, and still
rejects a crossing step. No base coefficient or physical gate is changed.
`WL-accepted25-roundoff-damage-actions-r1` then completes four damage actions
and40 row reports. Relative global error is1.87e-9 at increments1e-5 and1e-7,
with roundoff growth at smaller increments. At1e-5 every nonzero row agrees
within1.35e-7 relative error; null rows remain at roundoff. This checks one
bounded raw-residual direction, not every matrix column or the projected VI
operator. The prior incomplete late-state attempt remains preserved.

### Tight-matrix linear-accuracy control

The fresh half-step LU case reports a linear residual increase from6.5966e-5
to14.3164 on its first injection solve, while the nonlinear residual stalls.
`prepared_compliant_krylov_control.py` changes only the linear solver and its
monitoring: right-preconditioned FGMRES, the same LU/MUMPS factors,
unpreconditioned rtol1e-12/atol1e-20, at most30 iterations, and a true-residual
monitor. Reversing these solver options reproduces the original loading deck
byte for byte. Material, loads, timestep, full1ms endpoint, EG/EV and nonlinear
gates remain unchanged. `physical-grain-tight-water-n24-krylov-r1` is running.

Its first Krylov solve reports recursive residual2.47e-18 but recomputed true
residual4.49e-11, relative3.41e-7. This residual gap is retained explicitly;
the requested recursive tolerance does not establish true linear accuracy.
Nonlinear convergence and all new field gates remain pending. No linear
solver remedy is adopted from this initial result.

### Complete batched admissibility reconstruction

`diagnose_compliant_admissibility_batched.py` caches the actual Q2 reference
map at every existing sample and batches only the mineral/fraction
reconstruction. It omits unused elastic energy. Volume/facet/corner points,
all saved states, Q1 phase interpolation, EG enrichments and the32-epsilon
damage/saturation bounds remain unchanged. Positive samples remain distinct
from a polynomial positivity certificate.

`compliant-domain-batch-full-history-qualification-r1` compares five complete
histories with their independent bracketed-root scalar audits: preparation
with prescribed Aux fields, capillary flow, explicit-zero compliance,181-state
physical water loading and fine source-aligned capillary flow. Every sampled
entity count is checked against the mesh, time history and quadrature rule.
Maximum absolute diagnostic difference is1.11e-15, within the1e-12 comparison
gate; every original physical predicate agrees. Both signs of pore volume
adjacent to the fully damaged admissibility boundary are reproduced for both
compliance choices. The initial comparison selected an old failed preparation
reader receipt; qualification uses its preserved successful r3 correction.

`audit_qualified_compliant_domain.py` requires this exact source-bound
qualification before auditing a new history. All201 states of the completed
200ms water loading pass in
`physical-grain-water-n24-t20-qualified-batch-domain-r1`:1,852,416 volume,
1,852,416 facet and463,104 corner samples. Minimum J is0.998625, minimum
pore fraction0.200095, minimum intrinsic density ratio1.01096 and raw damage
bounds[0,1]. The audit takes20.3s in this execution. The original scalar audit
remains live and unchanged. Neither reader replaces mass, work, physical
crack-side identification or opening-resolution gates.

A distinct qualified200ms work pipeline now requires the passed mass and
complete-domain receipts before mechanical, essential-test and fluid-work
audits. It uses the unchanged scalar energy/work readers and separate output
names. The original scalar domain audit subsequently also passes all201
states, agreeing with the batched diagnostics to3.33e-16 in
`physical-grain-water-n24-t20-domain-reader-replay-r1`. When both pipelines
start identical mechanical readers on identical fields, only the redundant
qualified copy is interrupted. Its explicit interruption record, logs and
controller status are preserved; the original work pipeline continues. This
is an analysis interruption, not a failed scientific gate. No propagation or
resolved-opening range is inferred.

### 6 December checkpoint: completed compliance histories and next fine loading

The original200ms physical-compliance water audit pipeline now passes its mass,
sampled domain, corrected essential mechanical work and fluid/chemical work
gates. The global water defect is1.7461e-13, maximum cell-rate defect2.2659e-13,
maximum relative mechanical-work defect1.1371e-10 and maximum chemical-mass
residual7.0901e-12. The exact-zero essential-test diagnostic remains preserved;
the accepted correction explicitly bounds its lift work. This result retains
its no-measured-reference-tip-advance and unresolved-opening scope.

The fine serial native history through1.5ms independently passes initial field
transfer, mass, domain, corrected essential work and fluid work. Maximum
cell-rate defect2.2921e-14, relative mechanical-work defect5.0716e-13 and
chemical-mass residual6.9165e-14 do not establish resolved propagation.
Receipts use prefixes `physical-grain-water-n24-t20` and
`physical-grain-water-n96-serial-native-t0p15`.

The fine tight-matrix cold preparation failed after60 Newton iterations at
residual1.1430e-8. A distinct preparation initialized from the passed
same-material coarse equilibrium completed and passed the qualified domain
check (`physical-grain-tight-water-n96-coarse-guess-domain-r1`). It uses the
same fine equations and tolerances. New loading
`physical-grain-tight-water-n96-two-step-r1` starts from that equilibrium with
fresh phase inventory, beta_s=1/K_s, physical viscosities and permeability
1e-18m². All transfer, mass, domain and work gates remain required. The coarse
FGMRES/right-LU control exhausted timestep cuts; linear accuracy alone has not
provided a demonstrated remedy.

The stricter matched viscosity prefix passed the common inactive-damage gate:
8.3868e-13 against1e-12. Its mass, domain and work pipeline is newly started.
`audit_direct_circular_precision.py` reuses the qualified precise water-volume
arithmetic and unchanged audit bytecode with direct completed-run metadata.
The diagonal-scaling control completed only after cuts, reaching4628.720695
rather than the original next time5249.789814. It does not demonstrate recovery
of the original interval or full scientific acceptance.

`fully-damaged-quasistatic-solid-force-limit-r1` is a separate analytical
limitation check. Under homogeneous full damage, tensile deformation, no
inertia/body force and no imposed skeleton reaction, the independent energy
derivative gives aggregate reversible stress−pI for beta_s=0 and1/K_s.
Subtracting single-water momentum from aggregate momentum leaves
−phi_s grad(p). Six positive-solid-fraction states pass the material stress and
force-subtraction checks. This does not establish the cause of any solver
failure or incompatibility of a partially damaged propagating crack. See
`agent_workflows/full-damage-momentum-limit.md` for assumptions.

Item10 remains open. Physical water and capillary gas–water run families use
beta_s=1/K_s; matched Wilson–Landis families retain explicit beta_s=0 and the
published apparent-viscosity correction. The first pending new physical gate
is fine tight-matrix coupled loading with complete balance/admissibility audits.
Item9 still requires propagating water followed by capillary gas–water with
approximately eight actual deformed elements across the measured opening
compared with finer resolution. No verified physical opening range is claimed.

The stricter matched viscosity prefix subsequently passes mass, sampled
admissibility and work. Extended-precision cell mass-rate defect4.9849e-11,
CG defect2.4736e-11 and maximum relative weak-work defect2.9926e-10 retain the
original gates. Its common-damage gate remains8.3868e-13 against1e-12.
`continue_audited_direct_circular_r2.py` starts the distinct serial native family
`circular-explicit-grain-full-viscosity-h0p5-R160-eta0p01-audited-serial-r2`
toward published comparison injection6. It freezes the source checkpoint and
exact inherited Exodus frames and extends only final time. This is a launched
full-range calculation, not an accepted full curve.

`physical-history-full-damage-premise-sampling-r2` samples the actual4x4 volume
points at the terminal coarse200ms and fine1.5ms physical-water states. Maximum
damage is0.939607 and0.998920 respectively, with no exact full-damage sample.
The analytical homogeneous full-damage restriction is therefore not a
supported explanation of these histories. This is not a force audit or a
continuous-field certificate.

The first full-viscosity continuation setup (suffix r1) stopped before launching
MOOSE because its saved-time assertion still used the old final time. Its
source, log and setup-failure receipt are preserved. The distinct r2 helper
checks the extended target and starts MOOSE from the same unchanged verified
checkpoint; no material, field or tolerance changed. The manuscript now
includes the completed200ms and fine1.5ms physical-water audits. The canonical
LuaLaTeX build passes and rendered pages17–18 were inspected.

### Loaded-state normal refinement and conditioned geometry

Infrastructure/analytical gates for item9 now include
`plan_loaded_opening_mesh_r2.py` and `conditioned_opening_geometry.py`.
The first planner reproduces a thin-cell inverse-map ambiguity, retained with
its exact nodal/point witness in
`physical-water-loaded-normal8-16-plan-r1-failure.json`. Center-Jacobian scaling
of physical coordinates resolves that witness and matches an independent
70-digit inverse to1.36e-17 reference-coordinate error. Curved-cell controls
through aspect ratio1e7 have maximum error1.94e-13; invalid center maps remain
rejected and low-aspect chord ledgers are identical. The historical section
reader source is unchanged. This is not a global injectivity certificate.

`loaded-opening-normal-mesh-closed-form-controls-r2` passes independent affine
and quadratic full-chord counts, detects insufficient subdivision16 and checks
parent-edge preservation. The completed, audited physical1ms fine-water state
then produces nested normal meshes with69,120 and126,912 QUAD9 cells. Predicted
N_eff at x3.5/3.875mm is13.7818/8.01635 and27.5625/16.0323. Tangential spacing
and every original row/source edge remain fixed. MOOSE mesh-only import passes
for both grids, including domain and all exterior/initial-segment boundaries:
`physical-water-loaded-normal8-16-import-r1`.

These are frozen-state geometry predictions around unverified opening
candidates in a nonpropagating history. They do not satisfy the coupled item9
comparison. After re-equilibration and loading, actual spacing, localization,
opening sides and profiles must be measured again. The tight-matrix propagating
family requires its own accepted loaded-state plan. The geometry adapter's
saved opening/phase-profile replay is in progress under
`conditioned-physical-sections-replay-r1`; require its result before adoption.
See `agent_workflows/current-opening-refinement.md` for the sequence.

The conditioned saved-field replay has now passed. The opening fits are exactly
unchanged, maximum relative integrated volume/mass flux change is1.32e-12,
and maximum relative sampled velocity/flux change2.35e-11 against the fixed
1e-9 replay gate. `conditioned-physical-sections-replay-r1` binds both original
and new section receipts. The geometry adapter may be used in subsequent
physical section diagnostics; it does not change any application equation,
phase-fraction reconstruction or opening-side acceptance.

### Fresh explicit-zero one-solid Wilson–Landis strip family

`fixed_strip_explicit_grain.py` ports the preserved Figure2/3 generator to
one solid and explicit beta_s=0 in the current finite material. An exact reverse
input check limits physical changes to the material interface. The named
legacy benchmark shear, correction, prescribed fields and original numerical
choices are retained. Two smoke controls, two full-window profiles and78 sweep
cases complete with observed unchanged f79 libraries. Earlier cropped profiles
are preserved; the full-window sampler changes only output endpoints/count.

`explicit-grain-WL-fixed-strip-independent-operator-r1` passes all82 included
cases against an independent quadratic strip assembly using the executed
three-point quadrature. Maximum relative flow error8.55e-12 and sampled-profile
error5.35e-11 are below the fixed1e-8 gates. The new manuscript equations
`eq:wl-fixed-strip-coefficients` and `eq:wl-fixed-strip-weak` state this reference
operator. No coupled mechanics, propagation or physical intrinsic-shear opening
range follows from prescribed fields.

`explicit-grain-WL-figures02-03-labeled-r1` contains labeled full-window profiles
and aperture curves, separately displaying source strokes and the slit law.
All72 nonzero-aperture Figure3 points lie within digitized half-stroke widths;
series median relative differences0.29–0.64%, maximum20.5%. Figure2 remains
unrecovered: peak-normalized maximum errors81.0%/12.0% and relative L2 errors
74.9%/7.13% for closed/open cases. Fitting only the closed-profile cutoff gives
1.04240 but retains40.6% peak-normalized maximum error. This sensitivity is
parameter reconstruction, not source identification or acceptance. The source
caption does not tabulate the cutoff's numerical material group. The cutoff
formula and AppendixC smoothing were checked against the journal source.
See `agent_workflows/wilson-landis-fixed-strip.md`.

The new69,120-cell normal-refinement preparation is executing with physical
beta_s=1/K_s and the default physical material/viscosities. Its own equilibrium
and domain gates precede the126,912-cell preparation in
`physical-water-normal8-16-preparations-r1`. Neither new fluid loading nor item9
resolution is accepted. The independent tight-matrix fine loading remains live.

The full matched viscosity solve remains above nonlinear tolerance at its
first continued interval. A separate
`WL-viscosity-next-interval-energy-scale-r1` control applies the already passed
toughness rule max(old_damage_scale,1e-5/Gc) to that regime, retaining material,
nonlinear tolerances, source checkpoint and scientific gates. Common damage,
mass, sampled domain and work audits are queued after an actual successful
execution. The existing full run is not stopped. No solver improvement or
continued-field acceptance is inferred from this launch.


### Fixed-absent gas domain and fine tight-matrix water

Implementation-domain gate `fixed-absent-gas-matched-water-EOS-r1` passes12
compiled cases with physical grain compliance. At S_g=0 and zero capillary
energy, matching the unused gas bulk to water leaves the checked active
properties exactly unchanged and removes the extra unused density bound.
Independent reduced-water errors are below9.84e-13. Both expected−0.2MPa
rejections with the physical unused gas EOS are retained. This verifies a
fixed-absent reduction; it changes no present-gas EOS and identifies no cause
for the old coupled failures. The guarded input adapter is
`prepared_single_water_reduction.py`. Its coarse coupled control remains
unaccepted pending actual execution and mass/domain/work evidence.

The original fine tight-matrix water loading completed with all ranks bound
to the recorded finite-compliance library. Transfer, sampled domain and mass
stages passed; remaining work audits are required. Its alpha0.5 reference-tip
advance is approximately6.12nm versus62.5micrometre tangential spacing.
This is not resolved crack growth. The10ms native continuation queue requires
all source gates and retains the original physical inputs. GOAL items9 and10
remain outstanding.


`physical-grain-tight-water-n96-own-tip-opening-r1` samples25,50,100,200 and
500micrometres behind its own alpha0.5 current tip at1ms. Primary side-fit
opening candidates range17.9–84.9nm; full deformed normal chords are
1.564–1.609micrometres. Effective elements across those candidates range
0.0114–0.0528. Two intersected cells are not two resolved opening elements.
Intact-side identification remains unaccepted, and fit sensitivity and a
localization quadrature warning are preserved in the receipt. These
measurements establish under-resolution of the candidate opening, not a
verified physical-viscosity opening range. Transverse phase-flow diagnostics
are separate.


The tight-water own-tip phase profiles now have a labeled five-page physical-
unit PDF and CSV in `physical-grain-tight-water-n96-own-tip-profiles-labeled-r1`.
The flux conversion q=phi(v_f-v_s) agrees within6.94e-18m/s. Relative flux
outside the opening candidates ranges92.88–99.96%. The separate localization
CSV `physical-grain-tight-water-n96-own-tip-localization-r2` retains half-
damage widths70.2–138.5micrometres and the unavailable strain-localization
width at the100micrometre section. The source warning is retained rather
than replaced with zero. These are saved-field diagnostics, not physical-wall,
slit-conductance or propagation acceptance.

`explicit-grain-WL-figure2-drag-cutoff-identification-r1` repeats parameter
reconstruction using source-supported Darcy exponents4,6,8, after18 exact
exponent4 reference replays. Best fitted closed-profile maximum errors remain
40.6%,42.4%,52.0%, respectively. The open profile is held out. This does not
recover Figure2 or verify compiled new-exponent runs, and no physical or KGD
parameter is changed.


### Fresh one-solid explicit-surface consolidation

`explicit-grain-WL-consolidation-smoke-r1` executes the current finite material
with one solid and explicit beta_s=0. The generator input port is reversed
byte for byte to verify that only the material interface changes. Damage and
gas saturation are fixed zero, with centered EG pressure and quadratic
motion/relative flux. The paired entropy-diffusion terms vanish in this
constant-saturation reduction; it is not a detector or core-flood gate.

`explicit-grain-WL-consolidation-smoke-fields-r1` independently reconstructs
the intact mineral root and all saved cell/continuous mass rows. Maximum
cell/continuous mass-rate defects are9.22e-16/8.99e-16; compiled inventory
difference4.52e-13 and global inventory defect3.93e-14 pass the unchanged
1e-8/1e-9/1e-7 gates. Omitting the centered pressure penalty gives7.10e-6,
above the mass-row gate. Quadrature and end samples remain admissible.

The100/40 joint refinement also passes execution and field checks: maximum
cell/continuous defects3.43e-14/3.43e-14, compiled inventory difference
5.44e-13 and global inventory defect6.77e-9. Its maximum normalized
settlement/pressure errors against the Biot series are.01124/.03550.
The200/80 and400/160 cases also pass execution and independent field gates.
Across all three refinements the maximum cell/continuous defects stay below
1.24e-13 and compiled inventory differences below6.44e-13. Global inventory
defects remain below4.28e-8. The finest normalized series errors are
.00296558/.00942156 for settlement/pressure. The labeled comparison
`explicit-grain-WL-figure04-explicit-labeled-r2` records source-curve maximum
differences.00168459/.00279518 and preserves each mesh's discrepancies.
The method, assumptions, series, table and figure are in
`sections/wl_consolidation_checks.tex`. The effective storage is matched
with explicitly compressible water. These runs cover the explicit-
surface Figure4(c,d), not the diffuse surface or fracture propagation.
See `agent_workflows/wilson-landis-consolidation.md`.


The tight-matrix fine1ms water history subsequently passes all required
transfer, sampled domain, mass, corrected essential-test mechanical and
fluid-work gates. Maximum relative mechanical and chemical-mass defects are
3.20e-12 and1.17e-13; cell water mass-rate defect1.92e-14. Its raw mechanical
receipt remains failed because that test did not satisfy the essential
conditions. The corrected-test receipt records the lift and its work; it does
not overwrite the failure. The same-material10ms native continuation is live,
with new transfer and history gates pending. Existing sub-element tip advance
and unresolved candidate openings remain unchanged in scope.


The fresh coarse fixed-absent EOS control terminated at dtmin before any
loaded step: `fixed-absent-EOS-coarse-coupled-control-outcome-r1` verifies
that the only material difference is the unused gas bulk modulus. Rate,
mesh count, time controls, quadrature and physical grain compliance match
the old coarse case; rank/library verification passes. Removing the extra
unused gas density bound is therefore insufficient to recover this solve.
No causal diagnosis or solver improvement is established. The independently
audited fine water history with the original law and its10ms native
continuation retain separate scope.


### Thin-cell numerical sensitivity and live native initial fields

`thin-Q2-current-material-translation-r1` completes60 compiled affine-patch
probes with the unchanged current finite-compliance library. Exact rigid-
translation invariance supplies the reference. Maximum J/Piola-extreme
changes are2.00e-14/9.60e-14 at aspect1e4,2.74e-12/1.06e-11 at1e6, and
2.19e-11/8.48e-11 at1e7. This reports numerical sensitivity rather than
passing a new physical or coupled-residual gate. The cause of a live
preparation's difficulty remains unestablished.

`physical-grain-tight-water-n96-native-t1-initial-fields-r1` passes the
existing5e-11 native transfer gate with exactly zero nodal/elemental field
difference from the audited source endpoint. The first slice of the live
Exodus file is captured twice and agrees exactly. An immutable NPZ binds
the captured slice; the growing live Exodus file is explicitly outside that
binding. All four observed ranks load the source library. Material history,
subsequent phase balances and final native-history acceptance remain separate.


### Current one-solid diffuse-surface consolidation

`explicit-grain-WL-reservoir-smoke-r1` passes actual execution with explicit
beta_s=0 in the current finite material. The generator changes only the
one-solid interface and required compliance; a reverse-input check restores
the original deck. The same-mesh negative-X reservoir prescribes pressure
and full damage, with a tested constant motion extension. Its constrained
mass rows supply reactions. The named legacy flux-gradient/printed-trace
closure is a benchmark specialization, with fixed absent gas.

`verify_explicit_reservoir_fields.py` uses the current independent scalar
energy and preserves the existing solid-cell, prescribed-state and motion
gates. The80/12 smoke cell/global/compiled inventory defects are
1.51e-14/1.39e-13/7.82e-14. All prescribed reservoir pressure, enrichment
and damage defects are zero; motion differences are below1.74e-18.
Omitting the pressure penalty gives1.60e-5, above the unchanged1e-8 cell gate.
Fresh width20 and penalty10 controls pass their field gates and the1e-8
normalized observable gate: settlement differences0 and pressure differences
below1.01e-14. See `explicit-grain-WL-reservoir-coarse-controls-r1`.

The400/80 refinement passes with cell defect8.89e-14 and global solid-water
inventory defect4.30e-8. Its sampled minimum pore fraction is0.0999805.
The800/160 and1600/320 refinements remain in progress/queued. The published
mesh widthell0/4 corresponds to800 positive-X cells. The80/12 curve plot is
coarse diagnostic evidence; it does not establish source-curve recovery.
The additional reservoir assumptions and compressible-water calibration
remain explicit in `agent_workflows/wilson-landis-diffuse-consolidation.md`.

`figure4-panel-description-correction-r1` records a source-layout correction:
(a,b) are geometry schematics; explicit and diffuse numerical curves both
appear in(c,d). The r2 explicit-surface plot preserves all r1 numerical
comparisons, corrects the footer, and is included in the rebuilt manuscript.
The rendered corrected page31 was inspected. Historical annotations remain
preserved with their correction record.

The viscosity-regime energy-based row-scaling control passes all queued
common-damage, mass, domain and work gates. Its matched first interval takes
13 Newton iterations; the original full-range solve's first interval takes6.
`WL-viscosity-energy-row-iteration-comparison-r1` records that deterioration.
No wall-time or conditioning improvement is claimed; the original full-range
run remains primary and its subsequent history still needs its own audits.

The69,120-cell physical-compliance normal8 preparation now passes actual
execution and sampled admissibility. Its independently fitted static opening
candidates at x3.5/3.875mm are69.90/39.38nm. Full current normal chords are
5.46–5.64nm, with12.41/7.21 effective elements across the candidates.
Physical walls remain unaccepted. The finer126,912-cell preparation is live.
These are static preparation measurements, not propagation or a verified
physical-viscosity flow range; see `physical-water-normal8-static-opening-r1`.


The800/160 diffuse-surface run subsequently passes: cell mass-rate defect
9.93e-14, global solid-water inventory defect2.31e-8, compiled inventory
difference5.55e-13. The1600/320 execution completes and its independent
field audit is pending. No final diffuse-source-curve agreement is inferred.
The boundary assumptions and passed coarse controls are now in the manuscript;
the build passes and rendered pages30–31 were inspected.

The finer normal-mesh preparation passes actual execution and sampled domain
checks in2 Newton iterations. Its first opening reader rejects a valid patch
point because the global coordinate sum differs by4.44e-16, above the
2.60e-16 guard. The saved70-digit witness has exact forward-map error0.
`centered-reference-opening-map-controls-r1` preserves the same guard on
8,988 saved patch points and verifies unchanged displacement, damage and F.
The old calculation rejects2 finer points; the centered one rejects none.
The old failure remains preserved. The qualified wrapper's finer candidate
openings are69.90/39.38nm with24.82/14.42 effective current elements,
versus12.41/7.21 on the first grid. The finer strain-localization integrals
remain unavailable with their recorded roundoff warnings. These static
candidates do not establish physical walls, propagation or resolved flow.

The sequential `physical-water-normal8-16-loading-r1` pipeline starts physical-
viscosity loading from those own equilibria and retains all original phase,
work and admissibility gates. It uses the original default permeability;
its scope is separate from the running tight-matrix native water trajectory.

`physical-water-normal8-16-static-comparison-r1` checks the bound preparation
measurements at matched reference stations. The primary opening candidates
change by0.00537nm at x3.5mm and0.00251nm at x3.875mm, respectively0.00768%
and0.00637% of the finer values. Changing the side-fit window, degree and
damage threshold spans1.590nm and3.455nm on the first grid: about296 and1378
times these mesh changes. Thus small mesh changes alone do not settle the
physical side identification. The half-damage widths are138.45 and134.00um,
recorded separately from the69.90 and39.38nm opening candidates. The finer
localization quadrature warnings remain unresolved. This comparison establishes
neither propagating-flow convergence nor a physical-viscosity opening range.


The1600/320 diffuse-surface audit passes: maximum cell mass-rate defect
1.01e-13, compiled inventory difference1.20e-12 and global water-inventory
defect1.20e-8. `explicit-grain-WL-reservoir-refinements-r1-execution` confirms
all execution and independent field gates for the controls and three levels.
`explicit-grain-WL-figure04-diffuse-labeled-r1` binds each passed history and
labels the diffuse curves in Figure4(c,d). The400/80 to800/160 and800/160
to1600/320 maximum normalized changes are respectively0.002774/0.001448
for settlement and0.009042/0.004686 for pressure. Space and time change
together; separate error orders are not established. The finest maximum
source-curve differences are0.006157 and0.012918 and increase under this
sequence. This is a quantified remaining discrepancy, not exact recovery.
The labeled figure and numerical limits are incorporated into
`sections/wl_consolidation_checks.tex`.


A separate800-cell/320-step diffuse-surface control is running under
`explicit-grain-WL-reservoir-separated-refinement-r1`. It retains the same
material, load, reservoir assumptions and strict field gates. After its own
independent audit, comparison with800/160 will isolate temporal refinement,
and comparison with1600/320 will isolate spatial refinement. These results
are pending and do not change the measured source-curve discrepancy.


`physical-water-normal16-localization-roundoff-witness-r1` captures the two
actual failed quadrature chords. At32 retained callback points,
`physical-water-normal16-localization-gradient-witness-r1` repeats the gradient
with70-digit shape derivatives at identical natural coordinates and the same
background gradient. Maximum original density relative errors are1.02e-9
and1.45e-9, compared with the1e-9 quadrature tolerance. Subtracting the cell
center in the reference Jacobian reduces these errors to2.57e-10 and1.87e-10.
`centered-gradient-opening-reader-controls-r1` verifies this source change is
the sole difference in the new reader and binds the same-point references.
The new saved-field measurement is running with unchanged quadrature and map
tolerances. Complete localization remains pending. This evidence does not
establish a cause in the coupled solver or authorize changing its gradients.


`explicit-grain-WL-current-comparison-r1` bundles the fresh one-solid
Figures2–4 plots into five pages with a scope/status cover. Each PDF is
validated against its evidence receipt and the bound source files. The
cover records the unresolved Figure2 profiles, Figure4 discrepancies,
compressibility/reservoir assumptions and pending complete KGD and other
figure families. The older dossier is preserved. This is a comparison
artifact, not an additional numerical verification gate.


`physical-water-normal8-16-signed-primitive-r1` independently integrates the
signed excess normal gradient from primitive endpoint differences, including
the fitted-background switch. Cell sums and global endpoint values agree
within4.86e-16 in normalized length on both static meshes. On the first grid,
available adaptive signed integrals agree within6.39e-16, under the unchanged
1e-9 relative gate. This supplies a signed integral on the finer grid while
preserving its original localization warnings. Positive/negative parts,
localization widths, physical wall acceptance and propagating-flow resolution
are not established by this identity.


The centered-gradient finer reader completes without warnings at both static
stations and retains the original1e-9 integration tolerance.
`physical-water-normal16-localization-centered-gradient-check-r1` verifies
unchanged side fits, candidate openings, geometry and damage widths, and signed
integrals agree with the independent primitive within2.54e-16. The positive
strain5–95% widths are440.60nm at x3.5mm and412.45nm at x3.875mm;132 and125
cells carry90% of the positive integral. Opening candidates remain69.90nm
and39.38nm and half-damage widths138.45um and134.00um. These three widths
measure distinct quantities. The same-reader coarse calculation is running
before reporting their refinement. Physical sides, flow localization and
propagation remain unverified. Original failed reader evidence is preserved.


The first coarse same-reader attempt terminates143 without output and its
process is absent; no scientific gate is inferred. The immutable termination
record and original log are preserved. Its detached unchanged measurement
completes, then `physical-water-normal8-localization-centered-gradient-check-r1`
passes unchanged fits/geometry and signed-primitive checks. The consistent
comparison `physical-water-normal8-16-localization-comparison-r1` gives
strain5–95% width changes0.02925% and0.01145% at x3.5/3.875mm. Whole-cell
inclusion brackets on the finer grid place7.36–7.99% and4.53–5.19% of the
recorded positive excess strain inside the corresponding fitted opening.
These are bookkeeping brackets over numerical integrals, not rigorous error
certificates or physical-wall/phase-flow verification.

Intermediate simulated finite-grain-compliance review r1 has three exact
ACCEPT reports on one963-file snapshot, but two root-identified reproduction
package gaps require revision. The r2 snapshot supplies the exact cited
pressure-coupling source with its original verified provenance, corrects the
confined-cell entry point, and labels the static table column Opening
candidate. Three fresh independent reviewers returned exact ACCEPT on r2;
the scoped acceptance summary binds their reports to the same969-file snapshot. This is not
final manuscript acceptance and leaves items9/10 propagation gates open.


`explicit-grain-WL-reservoir-separated-refinement-check-r1` validates matched
inputs and the identical320-step spatial-pair time sequence. Temporal changes
at800 cells are0.001457/0.004692 in normalized settlement/pressure; spatial
changes at320 steps are0.00008935/0.000007170. The labeled r2 figure and these
limits are in the manuscript; build and rendered pages32–33 pass inspection.

The physical normal8 loading exits137 before a completed loaded interval.
Kernel logs identify global OOM rank2 PID2146422; all observed ranks used f79.
`physical-water-normal8-resource-failure-r1` preserves that result. Normal16
loading is not started. Two small native-output factor controls complete:
original versus in-memory checkpoint fields differ4.71e-15, disk-backed versus
in-memory fields differ3.54e-14, under the unchanged5e-11 gate. The disk-backed
case passes transfer, sampled domain, mass, explicit essential-test lift and
fluid-work audits. Raw exact-zero mechanical failure remains preserved.
The bounded normal8 factor-budget diagnostic differs only in two PETSc option
lines, with observed8GiB worker address-space limits and2048MB local MUMPS
budget. This resource diagnostic is not a solved-flow or propagation result.
See `agent_workflows/factor-storage-controls.md` for scope and disk constraints.

The bounded normal8 diagnostic is terminal139 during MUMPS analysis/METIS
ordering: a350,582,336-byte allocation fails under the explicit8GiB worker
address-space ceiling. Its first loaded interval is uncompleted. The preserved
`physical-water-normal8-factor-budget-r1-ordering-failure-r1` log and receipt
identify this stage; no factor-size or constitutive-failure conclusion follows.
The n24 AMD ordering control completes and differs from the qualified default
ordering by6.78e-15 across physical fields, below the unchanged5e-11 gate.
Independent small-case mass/work/domain audits precede the refined replay.

Diffuse Figure4 coefficient controls preserve the same finite material and
zero damaged-grain compliance. The unit-coefficient adapter reproduces input
bytes and saved fields exactly. Scaling viscosity and permeability together
by1e-4 at400cells/80steps preserves the intact Darcy ratio and initial state;
the independent ledger passes. Maximum normalized changes over the full
time window are0.001427 in settlement and1.271e-6 in pressure. These changes
do not establish a missing source parameter or exact figure agreement.
The r3 coefficient plot corrects the early-time display range while preserving
all r2 numerical comparisons. The six-page labeled current comparison r2
includes the separated diffuse refinement and this sensitivity result;
the older five-page bundle remains preserved.

`WL-viscosity-original-controller-stagnation-r1` records accepted steps31–40
and the framework growth rule. The original target8/window2 requires fewer
than6 Newton iterations for growth, while later accepted steps take6–7.
The separate target12 continuation changes only the adaptive target and end
time from an audited closed native prefix, retaining the original tolerances,
material, library and source. It is a candidate time-control test, not an
accepted benchmark trajectory. Comparison time is physical time divided by1e6;
neither short-prefix completion nor controller acceleration verifies the full
comparison interval or time accuracy. The original full run remains separate.

Thin-cell intrinsic profile measurement now has its own qualified reader.
`conditioned-compliant-flow-reconstruction-r2` passes the unchanged16 analytic
water/gas-water and compliance controls, plus eight90-digit thin-cell checks
at the original2e-12 relative gate. Full gradient-sum centering failed at
1.56e-9 on the thinnest manufactured cell; its source and failed output remain
archived. Taking Q2 derivatives along tensor lines and Q1 derivatives along
edges reduces the independent thin-cell error to5.55e-16. This changes only
measurement of saved polynomials, not compiled equations or tolerances.

`conditioned-current-section-profiles-controls-r1` passes the original slit,
fraction, orientation, moving-solid and phase-flux integration controls with
the qualified current inverse. The fresh receipt resolves the correctly
rejected historical section-source binding without rewriting the old control.
`conditioned-compliant-n24-profile-equivalence-r1` compares new and recorded
coarse profiles on exactly the same Exodus: maximum peak-normalized sample
and flux difference2.52e-14, below2e-12. Historical baseline source differences
are reported rather than recertifying the old reader. Current opening
resolution and propagating flow remain outstanding; the refined normal8
AMD resource replay is live on its original physical inputs.

`explicit-physical-grain-intrinsic-channel-r1` and
`explicit-zero-grain-intrinsic-channel-r1` replace the pre-compliance fixed
opening results as current-library evidence. Each suite has twenty frozen-f79
executions, with actual mapped rank verification and explicit compliance.
Fraction sweeps, cubic-width scaling, gas/water pure-fluid approaches,
Darcy--Brinkman blending and variable-fraction aggregate work pass unchanged
flux/work gates. The compiled average fractions also agree with independent
mineral roots within2e-12. Maximum relative flux error is5.9261e-9 and
absolute weak-work error8.9998e-15. The local material state has prescribed
pressure/saturation; a mean pressure-gradient forcing drives the uniform
channels. These are flow-operator checks, not a coupled longitudinal pressure
solution or EG transport verification. The physical full-damage base fixture
has total fluid fraction0.80066335 rather than the zero-compliance0.8.

`explicit-grain-intrinsic-channel-comparison-r1` binds both suites and labels
phase-weighted conductance and aggregate work. The active manuscript now
uses these current-material results, expresses the manufactured fluxes and
powers through their actual total fluid fraction, and retains the item9
qualification. LuaLaTeX builds the55-page manuscript without warnings;
rendered pages21–22 and the labeled figure were inspected. Historical source
and the previous paper are archived before this evidence replacement.

The coupled homogeneous capillary box now also has fresh explicit-compliance
evidence. `explicit-compliance-capillary-box-summary-r1` binds eight f79
executions: zero/physical compliance, intrinsic/relative fluid primaries and
independent/displacement-derived solid velocity. Every actual application
mapping is verified. Original mass, power and Jacobian gates pass unchanged.
The complete field audit includes pressure/saturation enrichment and the
zero initial displacement-derived rate. Maximum saved-field error2.67e-15,
phase-mass defect3.53e-15, power defect6.77e-13 and relative coupled-Jacobian
difference5.90e-8 are now in the paper. Each compliance has its own initial
inventory at the common prescribed initial state. Final water pressures
are0.34822047 physical and0.35836121 zero; this is not a same-inventory
solver-conditioning comparison. The55-page paper builds without warnings
and rendered pages21–22 are inspected. See
`agent_workflows/compliant-capillary-box.md`. Items9/10 propagation and full
Wilson--Landis recovery remain incomplete.

The normal8 AMD resource diagnostic completes symbolic analysis but rejects
its2048MB per-rank factor cap with MUMPS INFOG1=-19. Estimated in-core memory
is10183MB maximum/37739MB total; OOC RAM is1344/5203MB. Estimated factor
entries3,585,975,414 imply about28.69GB of double values before file overhead,
already above available disk. These are estimates, not completed factor sizes.
The NaN Newton direction and NaN-J trial rejections follow the failed linear
solve and do not demonstrate a physical constitutive failure. No loaded step
is accepted. After preserving the report, the isolated diagnostic is stopped
on the verified memory-budget failure, not on an observation timeout.

The next protected control, `physical-water-normal8-metis-budget12-r1`, retains
the same physical problem and local factor cap but raises the address-space
ceiling to12GiB for default METIS analysis. The global6GiB available-memory
guard remains and explicit MUMPS budget rejection stops this resource probe.
Its analysis will determine whether the default ordering permits a feasible
factorization; it is not a propagating-flow result.

The default METIS analysis also completes: estimated in-core memory8574MB
maximum/33430MB total, OOC RAM1575/6049MB, and3,100,161,504 factor entries.
About24.80GB of estimated double factor values still exceeds available disk
before overhead. The2GB factor cap again gives INFOG1=-19 and the protected
supervisor stops only its own diagnostic. No loaded step is accepted.

`iterative-water-n24-schwarz-r1` keeps the matched physical/nonlinear deck
after removing solver options, but FGMRES with local MUMPS Schwarz factors
fails at1000 iterations. The final true residual is8.8721e-8, or6.7370e-4
of its right-hand side, against requested1e-11. This control is rejected;
it does not qualify a refined iterative run or justify a looser tolerance.

The earlier tight-water n96 native continuation is terminal exit1 at accepted
time0.2, before requested time1. Its first NaN direction follows
`FACTOR_OUTMEMORY`; specific MUMPS workspace/allocation diagnostics were not
enabled, so host OOM is not established. The independent accepted-prefix
domain check passes all saved states0.1–0.2 with minimum sampled pore
fraction0.191298. The failed execution is unchanged and its full prefix
mass/work audits remain outstanding. A protected half-step/workspace control
restarts from the earlier fully audited successful0.1 source, not the failed
run; actual first step0.125 withdt0.025 is confirmed. Physical material,
viscosities and nonlinear tolerances stay unchanged.

The current graded verification fixture now has two fresh f79 executions
with explicit physical/zero grain compliance. Both independent audit suites
pass unchanged gates, including exact source-free stationarity and exact
seed/boundary data. Physical compliance has maximum water cell-rate defect
2.4283e-10, global defect5.5878e-13, relative mechanical work1.0586e-9 and
chemical mass work1.4536e-10. Zero compliance has8.6750e-14,1.3358e-15,
2.6462e-10 and6.2962e-13, respectively. Both sampled domain checks pass;
minimum porosities are0.19834/0.19808. These use verification-unit viscosity,
not item9 physical-viscosity flow. The paper's paired table is rebuilt and
rendered pages22–23 inspected. Audit-only EOS metadata views preserve the
original receipts and fields. See `explicit-compliance-graded-water-summary-r1`.

The small two-rank pressure Schur control
`iterative-water-n24-pressure-schur-r1` fails with exit 139 before accepting
its loaded step. An exact two-rank debugger replay locates the crash in
PETSc's MPIAIJ submatrix extraction through field-split setup and the
reduced-space bound solver. The full-system semismooth control
`iterative-water-n24-pressure-schur-ssls-r1` completes, but fails the existing
5e-11 field gate against the qualified direct solve: maximum damage
difference is 3.5815e-7. Its first monitored true linear relative residual
is 6.0878e-11, above the requested 1e-11. Neither experiment qualifies a
refined replay. Preserve the failed field comparison and debugger evidence;
see `agent_workflows/pressure-schur-control.md`.

The physical-water absolute-tolerance candidate
`physical-grain-tight-water-n96-nltol1em12-r1` retains the physical laws and
dt 0.05, while using absolute Newton tolerance 1e-12 and unchanged relative
tolerance 1e-13. Its actual four-rank input and first time step are verified,
and its native initial fields match exactly. All subsequent field, mass,
work and domain gates remain required. A read-only audit pipeline waits on
the verified loading supervisor. The strict reference's failed execution
will retain its status when comparing its saved accepted states.

The application-local compact field mapping now completes the small bounded
water solve. The qualified third cohort uses explicit true-residual
convergence, restart length ten and the original linear/nonlinear tolerances.
`vi-true-water-small-controls-r1` passes its source-equivalent rebuilt direct
baseline, MPI2 fields, every true linear residual, transfer, domain, separate
mass, mechanical work and chemical-mass work, plus serial field/true-residual
parity. Maximum MPI2 field difference is 1.1443e-14; serial/MPI2 difference
is 1.2393e-14. Element/global water mass defects are 2.3012e-16/2.7713e-16.
The first linear solve needs 151 iterations; the loaded step uses five Newton
and 178 linear iterations versus four/four for the direct control. Report
this accuracy cost. Capillary gas-water controls also pass as recorded below;
refined-memory feasibility and propagation remain unverified.

The n96 absolute-tolerance candidate completes and passes transfer, sampled
domain, mass and work gates. Its strict accepted-state field comparison fails:
damage differs by 2.4284e-6 and water x-velocity by 1.2287e-7 against the
unchanged 5e-11 field gate. Preserve the failed strict reference's status and
all candidate evidence. Do not adopt the looser nonlinear tolerance for new
loading merely from its successful balances. The separate original-tolerance
half-step run remains active.


The capillary sequence `vi-true-gas-water-small-controls-r4` passes the rebuilt
direct-field baseline, two-rank fields and true residuals, independent transfer,
sampled domain, separate gas/water mass and work, and serial field/residual
controls. The flat pressure/saturation block includes both representation
gauges. Maximum two-rank/direct field difference is 3.056e-14; serial/two-rank
difference is 7.048e-14. Element gas/water mass-rate defects are
4.766e-19/2.142e-16; global defects are 4.337e-19/6.111e-16.
The two-rank step needs 980 linear and five Newton iterations, against
six/six for its direct control; the first linear solve needs 881 iterations.
These small physical-compliance controls qualify solver accuracy, with a
substantial iteration cost. They establish no refined factor-memory,
physical-opening range or propagating-crack acceptance. The refined normal8
physical-water input is replayed under a guarded memory budget with unchanged
physics, quadrature, mesh, loading and nonlinear tolerances.


## Scalar constraints and repeated automatic scaling

The pinned framework flattens automatic factors by system variable number but
applies them to spatial fields followed by scalars. Interleaving the pressure
gauge before damage exchanges the two factors. A native n96 diagnostic with
zero Newton updates reproduces damage factors 0.0277778, 3.67432e-6 and
6.42888e-14, while its gauge factors grow from 209.999 to 9.07361e13.
The pinned-source permutation predicts the printed pairs within 4.03e-6.
This verifies a scaling defect separately from the original trial failures.

Fresh scalar-last water and capillary n24 direct controls preserve every input
byte after canonical variable-block permutation. All saved fields agree with
the prior direct controls within 6.284e-15 and 4.562e-14 respectively. Transfer,
sampled admissibility, separate phase masses, mechanical and chemical-mass
work pass. Their proofs are `scalar-last-small-water-qualification-20261207-r1`
and `scalar-last-small-capillary-qualification-20261207-r1` under `provenance/`.
A corrected water native zero-update test preserves every initial field
exactly. Its gauge factor has zero printed drift across three attempts; the
damage-factor ratio is 1.001218 with physical damage viscosity retained.

The corrected MPI2 VI block solve passes all-field and true-residual gates
with field error 1.162e-14, four Newton iterations and 41 linear iterations.
Its dependent work and serial gates remain pending. Fresh zero-compliance
water and capillary controls are being prepared for the matched item10 solver
comparison under this ordering. Existing runs retain their original input,
normalization and library scope. Refined current-opening propagation and all
remaining Wilson--Landis figures are still outstanding.


## Closed-core spatial capillary redistribution — 7 December 2026

The current finite material passes a closed-core capillary diffusion check on
16, 32 and 64 cells, with joint time refinement. The solid is fixed and intact,
with explicit physical beta_s=1/K_s=1e-14; both fluids are incompressible.
Constant unit phase mobilities and capillary curvature 0.2 give the independent
cosine diffusion solution with D=0.4. Pressure and saturation retain CG1+P0
centered conservative EG. The parent accepted-state entropy-viscosity objects
remain active; their transport-speed cap is zero in this constant-mobility
limit. Gas pressure jumps include the capillary saturation enrichment.

- Input and reduction: `reference_model/capillary_matrix_redistribution.py`,
  `capillary_matrix_traceability.yml`, and
  `../agent_workflows/capillary-matrix-redistribution.md`.
- Independent phase mass, reference and energy-work audit:
  `reference_model/audit_capillary_matrix_redistribution_r2.py`.
- Scalar mineral root, inventories, pore bounds and detector:
  `reference_model/audit_capillary_matrix_material.py`.
- Finite-grain energy remainder using a stable pore-volume increment:
  `reference_model/audit_capillary_matrix_grain_work.py`.
- Consolidated evidence and labeled figure:
  `evidence/reference-model/physical-grain-capillary-matrix-refinement-r3.json`.

Saturation L1 errors at time 0.2 decrease from 4.5551e-4 to 2.5489e-4 and 1.3414e-4.
Mean-free pressure and both physical phase fluxes also converge. Global phase
mass defects are below 8.33e-17 and elemental mass-rate defects below 1.57e-14.
The closed discrete energy ledger includes Darcy and pressure-penalty
heating plus the backward-Euler capillary and mineral remainders; its largest relative
defect is 9.73e-11. Raw saturation stays in [0.4,0.6], and the scalar-root
inventory, stored-energy and same-state detector reconstructions pass.

This evidence covers spatial capillarity in the rigid nearly incompressible
grain limit. It does not establish pressure-datum accuracy in that limit,
compressible spatial capillary transport, damage growth, or physical-viscosity
propagating-opening resolution. Those gates retain their existing scope.


## Finite-grain spatial capillary redistribution — 7 December 2026

The fixed intact core now has a separate finite-mineral-compliance sequence,
with nondimensional K_s=25 and beta_s=0.04. Both fluids are intrinsically
incompressible. The existing centered conservative CG1+P0 EG/EV objects,
quadratic fixed displacement and phase fluxes, closed boundaries and constant
mobilities are retained. Only K_s and its physical compliance change from
the preceding nearly incompressible-grain input at each mesh level.

Fresh 16/32/64-cell cases pass actual application/library binding, independent
mineral energy and inventories, exact cell-load pore extrema, entropy-detector
reconstruction, both phase ledgers and complete closed work. Joint mesh/time
refinement reduces saturation L1 error 4.5335e-4 to 1.3357e-4, absolute water
pressure L2 error 5.0991e-5 to 1.4884e-5, gas-flux L2 error 1.6041e-4 to 4.6654e-5
and mean-pressure error 6.4689e-6 to 1.1578e-6. The water-flux errors agree to
the reported digits. Maximum global phase-mass defect 4.97e-15, elemental
rate defect 1.49e-14 and relative closed-work defect 8.48e-11 pass the unchanged
gates. Raw saturations remain in [0.4,0.6]; pore fractions are bounded between
0.250689 and 0.250717 throughout the one-dimensional cells.

The independent 128/256/512-cell conservative finite-volume/BDF reference
includes the finite mineral root and both conserved phase volumes. Finest
adjacent differences are 3.51e-7 in saturation L1 and 3.91e-8 in pressure L2.
Tighter time integration changes saturation by at most 3.03e-10 and pressure
by 5.02e-11. The reference fixes the absolute pressure mean through inventory;
it is not the mean-free incompressible-grain cosine solution. This sequence
does not isolate spatial order or verify a compressible fluid EOS or a
propagating fracture. Its source mapping is
`finite_grain_capillary_matrix_traceability.yml`, and its verification proof is
`provenance/finite-grain-capillary-matrix-verification-20261207-r1.json`.
The paper includes Section 7.2.4, Eqs 74–75, Table 5 and labeled Figure 3;
new scientific acceptance remains pending. Items 9–10 remain outstanding.

## Short capillary loading with active entropy diffusion — 7 December 2026

The physical-compliance 24-by-24 gas--water calculation now extends to2ms
with unchanged0.5ms steps and one source-free initial interval. Two loaded
steps use nonzero accepted-state frozen entropy viscosity. Actual application
and library bindings, exact initial transfer, all saved sampled pore/saturation
bounds, separate phase ledgers, essential-test mechanical work and complete
fluid work pass. Maximum local gas/water mass-rate defects are2.76e-19 and
2.71e-16; relative mechanical and chemical mass-work defects are1.43e-13
and6.93e-12. The scalar and batched ledgers agree within5.34e-23 for the
compared observables. Omitting entropy diffusion in the independent ledger
raises the gas defect to2.13e-7 and fails the unchanged3e-8 gate.

This is a coupled implementation and work check, not a propagating-opening
or mesh-convergence gate. The source/equation mapping is
`active_entropy_capillary_traceability.yml`; full evidence is bound by
`provenance/active-entropy-capillary-short-history-verification-20261207-r1.json`.
The results are included in `sections/two_phase_active_entropy_checks.tex`.

## Growing-water mass and fixed current cuts — 7 December 2026

The independent scalar phase-mass audit passes on all 201 states of the
immutable growing-water snapshot. Its maximum local water mass-rate defect
is2.05705e-9 against the unchanged3e-8 gate. The batched audit agrees with
the scalar local defects within3.26e-19. This verifies the saved-history mass
ledger; mechanical, essential-boundary and fluid work remain separate gates.

The first attempt to pair wider wall fits with the original flow window
failed the strict current-origin check. Fitted wall midpoints move along
the crack when the fit window changes. The corrected diagnostic reader
rebases both wall maps at a common reference point aligned to the fixed
current cut, then recomputes candidate element chords. Rotated polynomial
controls pass, and incompatible slip, midpoint and reversed-map controls
are rejected. All five full-window flux records at the first growth stage
are reproduced exactly. The complete comparison is reported below.

This is a geometry and measurement check. Physical walls, resolved opening
flow and moving-section mass balances are not established by these profiles.
The earlier sensitivity plots retain their common-reference-anchor scope;
use aligned fits for matched current-cut comparisons. See
`agent_workflows/fixed-current-cut-fit-alignment.md` and
`provenance/fixed-current-cut-alignment-and-growing-mass-20261207-r1.json`.
Items 9–10 remain outstanding.

The completed aligned comparison now covers all four growth stages, five
own-tip distances and two wider fitting windows:40 provisional candidate
sections. All full-window records remain exactly unchanged. Candidate
openings range from0.5132 to4.4083 micrometers; their intersected current
element chords range from250.36 to251.77 micrometers. The largest candidate
opening divided by its largest intersected chord is0.01751. None satisfies
the approximately-eight-elements opening criterion. Squared velocity-gradient
localization spans226.6–998.4 micrometers, heating spans135.7–367.1 micrometers,
and the damage half-level width spans68.24–670.29 micrometers. These are
different measurements and remain separate from the opening candidates.

Signed candidate-to-window flux ratios can be negative because opposing
flows can occur in the candidate and its surroundings. These ratios are
not bounded mass fractions. Porous flow outside the fitted interval is
permitted. Slit assumptions and physical side identification remain
unverified. The quantitative summary is
`physical-water-growth-aligned-current-cut-summary-r1.json` under
`validation/evidence/reference-model/`, with its CSV under
`build/reference-model/`. No physical opening range or near-tip resolution
limit is accepted from this coarse history.

## Current scalar-last physical-water history and endpoint damage work

`physical-water-scalar-last-n24-early-snapshot-r1` preserves 31 accepted states
from 0.001 to 0.016 s while its source solve continues. All 30 intervals pass
sampled pore-volume admissibility, centered-EG water conservation, nodal damage
constraints, and raw, essential-boundary and constrained mechanical work.
Maximum local water-mass defect is 9.23e-15 against 3e-8; maximum relative
mechanical-work defect is 5.50e-12 against 2e-6. The minimum sampled pore
fraction is 0.19999997. This is sampled admissibility, not a polynomial
positivity certificate. No new node reaches the upper damage bound in this
early interval. The separate fluid-energy audit remains pending.

`fluid-damage-constraint-work-controls-r1` verifies endpoint-work signs and
preservation of physical heating. Its history postprocessor requires accepted
independent nodal and constrained mechanical ledgers. See
`agent_workflows/fluid-damage-constraint-work.md`. These controls do not establish
time convergence at a new full-damage event. Items 9 and 10 remain open.

The completed scalar and batched mechanical readers for the older 200-interval
growth history retain the same four physical failures. Their separate
`physical-water-growth-complete-mechanical-reader-comparison-r1` comparison
fails the 1e-10 reader gate with maximum normalized difference 2.215e-10.
The physical 2e-6 work gate and the failed old-history classifications remain
unchanged. This comparison does not supersede the accepted scope of the six
short-history batch-reader controls.

### Physical-water source-free current-opening geometry — 7 December 2026

`physical-water-normal8-source-free-opening-geometry-r1` measures the unchanged
prepared state at reference station3.875, using physical beta_s=1/K_s and
physical viscosity. The primary side-fit opening candidate is39.3801nm;
18 degree/threshold/window choices give36.8989–40.3537nm, an8.77% range.
Physical-side identification and opening convergence remain unaccepted.
Eight current cells intersect that candidate interval. Their full deformed
normal chords span5.4592–5.4628nm, giving effective resolution7.2088 from
opening divided by the largest full chord.

The excess normal-strain5–95% span is412.4004nm. The63 largest-contribution
cells carry90% of the positive integral. Damage-band widths at d=0.1,0.5,0.9
are439.6935,133.9965,20.3802micrometres and are recorded separately.
`physical-water-normal8-source-free-opening-geometry-labeled-r1` binds the
three-panel PDF/PNG and candidate CSV to the measured fields and methods.
Rendered labels were inspected. This is a geometry diagnostic of the initial
state; it does not establish loaded flow, propagation, physical-side acceptance,
velocity/flux convergence or a verified physical opening range. Items9/10
remain open. See `references/notes/physical-water-initial-opening-geometry-20261207.md`.

### Captured scalar-last water state qualification — 7 December 2026

`physical-water-scalar-last-n24-native-capture-qualification-r1` binds the
time4.5 native capture and its4.55 replay to complete source/replay domain,
phase-mass, nodal-force, constrained mechanical and fluid-work gates. It checks
the actual same-library application, physical compliance and scalar-last
variable order. Every saved time and interval is required; the88 source
intervals and one replay interval pass. The field gate remains5e-11 and the
mechanical/chemical work gates remain2e-6. Eight receipt controls reject
wrong-case mass evidence, missing fluid intervals, failed nodal-force evidence
and omitted fraction-gradient work for each history.

This is restart-state qualification, not an additional nonlinear solve or
propagation result. It leaves the original capture receipt immutable and
unqualified there; the supplemental qualification applies only to the named
copied state and tested overlap. The later time20 capture must pass its own
complete sequence. See `agent_workflows/captured-native-qualification.md`.

### Complete mechanical-reader comparison with matched roots

`physical-water-growth-complete-scalar-root-reader-comparison-r1` compares
all200 intervals of the preserved older growth snapshot. Using the same
independent scalar Brent mineral root in both assemblies reduces the maximum
normalized power difference to2.7474e-12, passing the unchanged1e-10 numerical
comparison gate. The maximum relative-work-defect difference is2.3810e-12.
The previous bisection-root comparison and its failed comparison receipt remain
preserved. No application field, work expression or physical gate changed.

Both complete auditors still reject physical intervals169,176,180,188 with
identical failure classifications. Numerical agreement of these readers does
not accept that older trajectory, resolve its failed nodal-force checks or
establish convergence of finite-step damage-constraint work. The current
scalar-last history requires its own complete audits. The full evidence is
bound by `provenance/complete-scalar-root-mechanical-reader-comparison-20261207-r1.json`.

### Current scalar-last water history through time14.45

`physical-water-scalar-last-n24-growth-snapshot14-r1` captures288 accepted
states and287 intervals from the still-running current physical-water source.
`physical-water-scalar-last-n24-growth14-domain-r1` passes every saved state's
volume, facet and corner admissibility samples. A separate direct nodal
observation finds no new upper-bound hits at distance threshold1e-12. Complete
mass, nodal-force and work audits are running under distinct receipt names.
This snapshot does not certify source completion, native restart, event-time
convergence or physical opening resolution.

`physical-water-scalar-last-native-time-grid-controls-r1` prepares one, two
and four intervals over the previously qualified native4.5–4.55 overlap.
It retains accepted target times, the same material/mesh/loading/solver, and
changes only the time sequence and proportional cutback floor. Nonuniform-grid
controls pass and repeated, reversed, nonfinite and invalid-focus grids are
rejected. No nonlinear solve is launched by the planner; this is input
infrastructure for subsequent event-time studies, not an event-convergence
result. The MOOSE parser checks have separate execution receipts. See
`agent_workflows/captured-water-time-refinement.md`.

The subsequent `physical-water-scalar-last-n24-growth14-mass-r1` audit passes
all287 intervals. Maximum element water-mass rate defect is1.8443e-13 and
global water-mass defect2.7228e-14 in the verification variables. Independent
constitutive mass reconstruction differs by at most1.0825e-15. Gas saturation
is identically zero. These are complete saved-history mass checks for the
current scalar-last trajectory; mechanical, nodal-force and fluid-energy
acceptance remain separate pending gates.

`physical-water-scalar-last-native-time-grid-input-check-r1` passes MOOSE
input checking for all three original/half/quarter grids on two MPI ranks.
Each execution exits0 with `Syntax OK`. These checks load the named copied
native mesh and validate the generated objects; they execute no nonlinear
loading solve and establish no timestep-convergence result.

### Executed native TimeSequenceStepper baseline

`physical-water-scalar-last-native-time-grid-factor1-r1` completes the actual
4.5–4.55 native replay with both C3 rank libraries verified. Initial fields
match exactly and loaded overlap differs by at most6.12184e-13 at the unchanged
5e-11 field gate. The complete sampled-domain, water-mass, nodal-force,
constrained mechanical/boundary and fluid-work gates pass. Maximum cell
mass-rate defect is2.53776e-14, relative mechanical work5.73848e-13, chemical
mass-work4.92278e-13 and constraint-accounted reconstruction3.93910e-15.
No new upper-damage nodes occur.

`physical-water-scalar-last-native-time-grid-factor1-qualification-r1` binds
the captured source and tested replay, including the existing negative receipt
controls. This establishes native restart consistency for the original target
grid; smaller-step execution and event-time convergence remain pending.
See `references/notes/native-time-sequence-baseline-20261207.md`.

The half-step trajectory
`physical-water-scalar-last-native-time-grid-factor2-r1` now passes both
intervals and every independent history gate. Native initial fields agree
exactly and all planned target times are retained. Maximum cell water-mass
rate defect is3.4713e-14, relative mechanical work5.5964e-13, chemical
mass-work9.6026e-13 and constraint-accounted reconstruction6.7088e-16.
No new upper-damage nodes occur. Its full evidence is bound by
`physical-water-scalar-last-native-time-grid-factor2-history-qualification-r1`.
The gated quarter-step run is live; the three-history comparison and actual
growth-event timestep convergence remain outstanding.

The quarter-step run and all independent gates subsequently complete.
`physical-water-scalar-last-native-three-grid-comparison-r1` compares the
qualified0.5,0.25,0.125ms histories over45–45.5ms. Maximum saved nondimensional
coefficient differences from the quarter grid are1.7371e-8 and5.8234e-9.
Successive tip-damage and physical-dissipation changes have ratios1.9904 and
1.9999. The labeled three-panel PDF/PNG and CSV are bound by
`physical-water-scalar-last-native-three-grid-labeled-r1`; rendering was
inspected. All upper endpoint work is zero and no new upper nodes occur.
This completes the short preflight, not the growth-event convergence or item9
opening-resolution gate. See `references/notes/native-time-preflight-comparison-20261207.md`.

### Small SuperLU_DIST preconditioner reuse control

`small-water-superlu-reuse-preconditioner-r1` completes with verified C3 ranks,
field difference5.0724e-15 and passed true-linear-residual checks. All independent
domain, mass, nodal-force, constrained mechanical and fluid-work gates pass.
Newton/Krylov counts remain4/17. Fluid factorization records decrease from4
to3, while reported factorization totals are0.622s reference and1.486s reuse.
Concurrent work and different priorities prevent a controlled timing conclusion.
Only the reuse setting and explicit default reset threshold25 differ.

Maximum cell mass-rate defect is2.2308e-16, relative mechanical work3.0607e-14,
chemical mass-work9.7482e-14 and constraint-accounted reconstruction3.2371e-15.
This is a qualified small numerical control at physical compliance. No refined
solver improvement, conditioning estimate or physical opening range is
established. The original refined run is unchanged. See
`references/notes/small-preconditioner-reuse-control-20261207.md`.

### Fresh a10 circular mechanical preparations

`current-circular-mechanical-preparation-a10-h0p5-R60-r1` passes unloaded
equilibrium, energy, sampled pore admissibility and its native manifest.
Normalized displacement residual is5.2604e-14, damage KKT/Gc5.1871e-15 and
relative energy difference2.1791e-15. Minimum sampled pore fraction is
0.000999999826618416. It uses the current finite material with explicit beta_s=0.

Its fresh opening-variable preparation
`circular-a10-sixpoint-energy-normalized-preparation-r1` also passes its own
recorded six-point equilibrium and domain checks. Normalized displacement
residual is5.8265e-13, damage KKT/Gc6.3245e-15 and relative energy difference
5.9431e-15. The material is unchanged; the damage row uses1/Gc normalization.
`circular-a10-sixpoint-opening-prefix-r1` is a newly launched two-increment
native opening control. Initial transfer and loaded domain/work remain pending.
Neither preparation supplies a pressure peak or fluid-transport validation.
The older inadmissible a10 peak remains excluded.

### Qualified short time refinement in the manuscript

The three qualified physical-water histories over45–45.5ms and their labeled
comparison now appear in the grain-compliance section. The canonical manuscript
build completes with61 pages, no undefined references or overfull boxes; rendered
page19 was inspected. The text retains separate physical dissipation and endpoint
constraint work, states that no new upper-damage event occurs, and leaves event
convergence and propagating opening resolution outstanding. Proof:
`provenance/native-time-preflight-paper-20261207-r1.json`.

### Completed adaptive viscosity prefix: independent checks pending

`WL-viscosity-adaptive-target12-prefix-r1` finishes with exit0 at comparison
time0.01. Its73 saved states retain explicit beta_s=0 in the finite material
and the published apparent-viscosity correction. The separate audit sequence
checks the endpoint common damage inequality, every noninitial frame's damage
inequality, all saved sampled pore states, and the mass and weak-work histories
with qualified precise mineral volumes. A failed gate stops the sequence.
Execution completion establishes neither a full figure comparison nor permission
to adopt an unaudited continuation. Launch proof:
`provenance/WL-viscosity-target12-prefix-audit-launch-20261207-r1.json`.

The native continuation's original CSV has no header, so its original `history`
dictionary is unsuitable for plotting. Named Exodus recovery passes a complete
value comparison for all42 CSV rows and writes a73-state table, including31
inherited frames. The original headered source passes all31 rows. Four malformed
data controls are rejected. These reporting checks leave the original run files
and receipts unchanged and confer no scientific acceptance. See
`agent_workflows/named-continuation-observables.md` and the receipts
`WL-viscosity-target12-named-observables-r1` and
`WL-viscosity-original-header-named-observables-r1`.

### Viscosity energy-row control: worse observed Newton count

The completed `WL-viscosity-next-interval-energy-scale-r1` passes its recorded
endpoint damage, domain, precise-volume mass and work checks. Increasing the
damage-row multiplier to106666.66666666667 requires13 Newton updates for the
first loaded step, compared with6 for the original10000 multiplier at the same
source state and step. Bound first-step log prefixes preserve the observation.
Strict same-field equivalence and all inherited damage frames are not certified
by these endpoint checks. The larger scaling remains unadopted for viscosity;
its toughness qualification retains its own scope. This beta_s=0 numerical
control is separate from the paired mineral-compliance experiment. See
`provenance/viscosity-energy-row-control-deterioration-20261207-r1.json`.

### Additional physical-viscosity case with a more compliant skeleton

A fresh24-cell-per-direction equilibrium preparation uses G=1MPa, K=2.5MPa
and unchanged physical mineral modulus K_s=30GPa. Water viscosity is0.001Pa s
and beta_s=1/K_s throughout damage. The existing finite law, centered EG/EV
recipe and quadratic displacement are retained. The actual worker maps the
qualified C3 library6163b11d. The case has its own initial equilibrium and
queued independent equilibrium/domain checks; none has yet passed.

This additional illustrative data set aims to provide larger finite openings
for the physical flow study. The stiff-solid cases and their pending normal8/16
propagation gates retain their scope. Neither this launch nor coarse geometry
can establish a resolved opening range. Data, scales and sequencing are recorded
in `agent_workflows/compliant-skeleton-physical-opening.md`; launch proof is
`provenance/compliant-skeleton-physical-preparation-launch-20261207-r1.json`.

The preparation subsequently converges in5 Newton updates and passes independent
equilibrium and sampled-domain gates. Normalized free force is1.0594e-16,
normalized damage KKT9.5207e-16 and relative energy error1.4128e-14. Minimum
final sampled pore fraction is0.19883239. Coarse initial opening candidates at
stations3.5/3.875mm span2.89–4.03microns; their sides and resolution remain
unverified. The new two-step water loading from this own preparation is launched,
with exact-transfer, domain, phase mass, nodal forces and mechanical/fluid-work
consumers queued. These loaded gates remain pending. Proof:
`provenance/compliant-skeleton-equilibrium-and-loading-20261207-r1.json`.

The short water loading completes with3 full Newton updates in the injection
step and passes prepared-state transfer, sampled-domain and phase-mass gates.
Mean water pressure at0.1s is118.1277kPa. Mechanical, nodal-force and fluid-work
gates remain in progress; no complete coupled or propagation acceptance follows
from the completed checks. Proof:
`provenance/compliant-skeleton-two-step-transfer-domain-mass-20261207-r1.json`.

The short compliant-skeleton water history subsequently passes all nodal-force,
lifted mechanical-work and fluid-work gates. The raw homogeneous-boundary flag
remains failed for its1.58e-28 displacement increment; the explicit boundary lift
accounts for the work with unchanged limits. Named mean pressure118127.68Pa
agrees with independent reference-volume integration; standard deviation is
35.32Pa and the source-weighted mean118253.50Pa. The pressure reader passes
affine moment controls. These checks establish no propagation or resolved opening.
Proof: `provenance/compliant-skeleton-short-water-qualified-20261207-r1.json`.
A fresh preparation starts for a controlled permeability change1e-14 to1e-18m2;
stiffness, compliance, fluids and planned loading remain the same.

The lower-permeability preparation passes its own equilibrium and sampled-domain
checks. Its mesh, saved times and every saved displacement/damage coefficient
match the first preparation exactly. The two loading decks differ only in the
two permeability coefficients and the path to their respective preparation.
The matched lower-permeability two-step loading and its complete independent
audit sequence are active. Comparison completion and propagation remain pending.
Proof: `provenance/compliant-skeleton-permeability-input-and-preparation-parity-20261207-r1.json`.

### Current stiff-solid water prefix: nodal forces and constrained work

The immutable current-material water snapshot through144.5ms now passes all287
nodal damage-force ledgers, with maximum relative normal-cone equation defect
4.9756e-10. No new upper-bound nodes occur. Constraint-accounted mechanical weak
work also passes, with maximum relative defect8.6136e-12. The fluid-work audit
remains active, so complete coupled acceptance is pending. These results do not
verify growth-event time convergence or a physical opening range. Receipts are
`physical-water-scalar-last-n24-growth14-damage-ledger-r1` and
`physical-water-scalar-last-n24-growth14-constrained-work-r1`; force proof is
`provenance/current-water-growth14-nodal-forces-20261207-r1.json`.


## Current KGD propagation and numerical-controller checkpoint — 8 December 2026

The sole finite material with explicit fully damaged grain compliance zero
and the published Wilson--Landis flow correction remains the matched KGD
model. Its audited toughness history through normalized injected volume0.31002
passes the six constraint-accounted physical gates. The measured d=0.5
reference half-length is20.51174008; target profiles25,50 and75 are not yet
available. Endpoint inlet pressure divided by sigma0 is0.1459265743, compared
with digitized source center0.1361839884 and printed half-stroke0.0054674432.
The center discrepancy is7.1540percent; the computed value also lies above
the printed stroke. This is a discrepancy, not a passed curve comparison.
The full pressure/injection range, physical crack-surface opening comparison,
mesh/time and small-opening convergence remain unverified.

- Physical checks: `evidence/reference-model/KGD-constraint-profile-range-mpi4-t0p31002-r1-constraint-audits-r1-execution.json`.
- Observables and labeled progress: `evidence/reference-model/KGD-constraint-profile-range-mpi4-t0p31002-r1-constraint-qualified-observables-r1.json`
  and `KGD-constraint-profile-range-mpi4-t0p31002-r1-constraint-qualified-labeled-progress-r1.json`.
- Revised-storage viscosity startup at injected volume0.01002 passes its own
  six physical gates; propagation continues separately. The source's clipped
  startup strokes are not resolved pressure points. See
  `evidence/reference-model/WL-figure6-viscosity-startup-clipping-r1.json`.
- The original fine startup converged but failed exact prescribed seed
  consistency by6.66e-16. It remains failed. The rerun with an explicit unit
  lower bound on the prescribed starter is still pending. Its continuation
  and coarse/fine diagnostic require all six unchanged physical audits.
  The narrow input-equivalence controls and revised spatial reader are
  qualified; neither supplies a mesh-convergence verdict.
- Endpoint flux timestep discrepancies remain failed. The next serial
  0.005/0.0025 pair is active; parallel field parity does not replace it.

The original adaptive controller inherited a clipped final step and halved
it after converged28-iteration solves. The replacement coarse producer resets
window startup to normalized step0.01 and uses iteration target40/window8,
with unchanged maximum step0.02, equations, nonlinear tolerance and physical
audits. The live log confirms the reset step; improved performance and
completed propagation are not yet established. Original interrupted prefix
and checkpoint files are preserved. See
`../agent_workflows/kgd-adaptive-endpoint-recovery.md` and
`../provenance/KGD-adaptive-controller-recovery-checkpoint-20261208-r1.json`.

The canonical69-page manuscript remains bound by
`evidence/reference-model/KGD-viscosity-startup-source-context-r1-manuscript.json`.
This records rendered figures and source context; it does not certify the
outstanding full KGD, unequal-density propagating capillary fracture or
physical-viscosity approximately eight/finer current-opening requirements.
Items9--10 require physical mineral compliance and phase viscosities; the
zero-compliance matched benchmarks do not discharge those gates. Final
scientific and editorial acceptance remain outstanding.

## Attained KGD profiles and solver controls — 9 December 2026

This checkpoint supersedes the dated propagation status above. The sole
finite material, EG pressure and quadratic displacement remain active.
Matched Wilson--Landis runs use the explicit zero fully damaged grain
compliance and the published flow correction. They do not replace the
physical-compliance and physical-viscosity studies in completion items 9--10.

| Category | Completed evidence | Scope and remaining condition |
| --- | --- | --- |
| Implementation and balance | `KGD-constraint-profile-range-mpi4-t1p31002-r3-constraint-audits-r3-execution.json` in `evidence/reference-model/` | All six physical checks pass for 88 accepted intervals through normalized volume 1.31002. This does not establish mesh or time convergence. |
| Benchmark comparison | `KGD-constraint-profile-range-mpi4-t1p31002-r3-WL-figure7-target-profiles-r1.json` | Targets 25 and 50 are attained. The nearest second state has damage-contour half-length 49.9079; its three displacement-trace L2 differences are 6.07%,6.51% and6.79%. The source sampling height is unspecified, so these are not physical-opening errors. Target 75 remains outstanding. |
| Restart infrastructure | `KGD-target50-prefix-qualification-r1.json` and `KGD-target50-native-readback-r1.json` | All 47 archived Exodus variables and masks match the completed prefix. The selected four-rank native state replays with zero advances and zero solution-field differences. |
| Refined-core extent diagnostic | `KGD-target 25-core40-h0p5-sequence-step42-r1-core120-vs40-all-saved-stages-r1.json` and `KGD-target 25-core40-completed-history-traces-r1.json` | The complete compact history passes all six physical checks. All 43 saved times match the full-core history and all 43 states are compared through normalized volume 0.51002. Across those states, maximum displacement-increment/pressure/flux relative L2 differences are 3.128e-7/2.429e-7/1.079e-6. At the target-25 state 37, both histories have volume 0.42017625; damage-contour half-lengths 24.817284907/24.817285069 differ by 1.624e-7. All 47 inherited variables match the prior compact prefix exactly. Outer physical radius 160 is unchanged. This supports the same-spacing core-width reduction for the first profile study only; it does not verify spacing convergence, target-50/75 core extent or physical-opening accuracy. |
| Fine refined-core extent diagnostic | `KGD-fine-core40-matched-step08-r2-fine-core120-vs40-all-saved-stages-r1.json` and `KGD-fine-core40-matched-prefix-r2-execution.json` | The complete retained fine history passes all six physical checks, its own initial-state transfer and profile lookup checks. At spacing 0.2, core widths 120/40 retain the same physical radius 160 and use 26880/9280 bulk cells. All nine shorter-history times and states through volume 0.04627 match the longer prefix and are compared. Maximum flux/displacement-increment relative L2 differences are 7.931e-07/1.153e-08; endpoint flux difference is 6.432e-08. All 47 variables in the eight inherited states remain exact. Both the retained-history producer and extent observer completed normally. No target-25/50/75 profile is reached in this short fine history. This qualifies an early same-spacing extent comparison, not later propagation, spacing/time convergence or a production mesh change. |
| Calculation control | `KGD-current-growth-elision-overlap-verification-r1.json`, `KGD-current-growth-elision-observed-cost-r1.json` and `KGD-fine-gradient-elision-overlap-verification-r3.json` | The coarse overlap and one fine native advance pass all six physical checks with exactly matching saved fields. The fine control retains all 47 inherited Exodus variables and masks and the original timestepper. Fine observed execution fell from 4113.00s to 3501.34s in one shared-hardware comparison with different logical CPU placements. No isolated speedup, production adoption or intrinsic-shear elision is established. |
| Matched-history mesh diagnostic | `KGD-spatial-core40-h0p5-matched-step08-r1-h0p5-vs0p2-matched-history-r1.json` and `KGD-spatial-matched-step08-flux-localization-r1.json` | The paired retained-history study is complete. Both histories pass all six physical checks and share all nine saved times through normalized volume 0.04627 within the original 1e-12 matching tolerance. Over the common reference region [0,40] by [0,4], spacings 0.5/0.2 give endpoint displacement-increment/pressure/relative-volume-flux L2 differences 9.257%/6.550%/63.847%, relative to the fine field. The inlet strip X=0–1 carries 75.63% of the squared flux difference; section-integrated Piola flux differences at reference X=1/3/5 remain 8.26%/8.08%/21.52%. Earlier stages and receipts remain preserved. These quantify substantial mesh sensitivity with matched time histories; they do not establish spatial convergence or physical-opening accuracy. |
| Joint small-opening path | `KGD-eta0p01-vs0p005-growth-through0p15002-r1.json` and `KGD-eta0p005-matched-growth-step16-r1-owner-execution.json` | Eta 0.01/0.005 use the revised fixed-B0/porosity path on the same mesh, with independent prepared states and all 17 shorter-history times matched through normalized volume 0.15002. Both histories pass all six physical checks. Scaled displacement-increment/EG-pressure/relative-flux L2 differences at the latest state are 0.6096%/0.0141%/0.0215%. The capped four-increment application remains preserved; exact zero-advance recovery qualified its 16 accepted states, and a separate final increment reaches the original endpoint in 16 Newton updates with unchanged physical input/tolerances. All 47 variables/masks of its 16 inherited states remain exact. At the last state, omitting discrete damage-constraint power gives a 2.9684% work defect; accounting for it gives 1.401e-12 against the unchanged 2e-6 gate. This qualifies the requested accepted history, not an asymptotic rate, full KGD agreement or physical-opening resolution. |
| Maintained-app continuation protocol | `KGD-maintained-continuation-preflight-r1.json` | A source-specific fresh-state readback driver and cross-library continuation driver are prepared. On the qualified0.05002 source, both generated inputs pass MOOSE syntax checks; whole-input comparison permits only endpoint, initial dt within IterationAdaptiveDT and guarded unused-gradient edits. A wrong-kind bridge is rejected before output creation. Plan-only readback is not classified as passed. No advance or duplicate producer is launched. The intended0.07002 to0.09002 handoff remains conditional on the current source owner, its own fresh readback, new input checks and full physical audits. |
| Maintained-app two-rank native recovery | `KGD-canonical-two-rank-native-r2.json` and `native-final-output-positive-negative-r1.json` | Original F79, maintained default and maintained unused-gradient-disabled applications each recover the same13-state two-rank checkpoint successfully. All47 inherited variables/masks remain exact. A fresh final-only output independently verifies44 mesh/field/scalar entries at the decoded endpoint exactly, with both actual rank libraries observed. A conflicting-IC recovery and a genuine no-recovery negative control qualify this readout. The preliminary copied-history-only r1 result is retained with its narrower scope. No new physical advance, two-rank trajectory or speedup is established; running producers are unchanged. |
| KGD inlet-pressure observable | `KGD-inlet-pressure-saved-field-observable-r1.json` | Independent reconstruction at the unique origin CG node and source DG cell agrees exactly with both reported pressure components and their sum across162 saved states in five completed, physically audited histories. The toughness and viscosity plotted-report arrays also match exactly. The origin is fixed in both reference and current configurations. No missing enrichment term or wrong source cell is detected. The source describes central injection but does not supply its postprocessor or an averaging footprint, so exact source-sampling equivalence and a cause for the remaining pressure discrepancy are not established. No figure, physical model or acceptance tolerance changes. |
| Matched native time schedule | `KGD-native-sync-schedule-analytic-r1.json` and `KGD-eta0p005-matched-schedule-to0p51002-input-qualification-r1.json` | The exact ODE control verifies native recovery with the original IterationAdaptiveDT type and all 26 future baseline times. All 28 inherited Exodus variables/masks remain exact; no extra time is saved, schedule error is zero and the exact-solution error is at most1.12e-16. The scientific preflight permits only endpoint, time-function vector and absolute synchronization tolerance changes; nonlinear/physical tolerances and the normalized 1e-12 matching gate remain unchanged. The new smaller-opening continuation is launched; its 26 advances, full physical audits and field comparison remain outstanding. No temporal-accuracy or speedup claim follows from the scheduler control. |
| Fine iteration-budget control | `KGD-fine-iteration-budget80-r1-owner-execution.json` | The original failed fine interval 0.0472075 to 0.04736375 converges in 42 Newton updates with the maximum raised from 40 to 80. Absolute/relative residual tolerances remain 1e-12/1e-13. All six physical audits pass, one new state is accepted and all 47 variables of the 11 inherited states remain exact. Execution takes 9202.12 s without reaching its 21600 s guard. This establishes that 40 iterations were insufficient for this step; timestep accuracy, general solver improvement and full KGD agreement remain unverified. |
| Maintained-app fine forward handoff | `KGD-fine-through0p07002-maintained-native-r1.json`; `KGD-fine-maintained-profile-growth-t0p09002-input-qualification-r1.json` | Source-specific two-rank native recovery freshly exports one final state: all 44 checked mesh, physical field and scalar entries match the qualified 0.07002 endpoint exactly. The new 0.09002 input passes MOOSE syntax checks and differs only in endpoint and guarded unused fraction-gradient settings. Both actual maintained-library workers are observed on CPUs 2/3. The bounded physical continuation is running; inherited-prefix, endpoint and all-six-check qualification remain pending. No speedup or convergence claim follows from recovery. |
| Physical local-well water: second nested equilibrium qualified | `localwell-normal-level106-preparation-r1-equilibrium-r1.json`; `localwell-normal-level106-preparation-r1-domain-r1.json` | The12,384-element intermediate converges in8 Newton updates at1.840068e-17. Independent force/G1.083e-13, damage KKT/Gc1.112e-12 and relative energy difference2.850e-14 pass unchanged gates; both saved-state domain checks pass. Its fields initialize the unchanged65,376-element final grid, now running. This is static initialization, not loaded opening or propagation verification. |
| Physical local-well water: measured pressure distribution | `localwell-n48-water-t1-pressure-distribution-r1.json` | Reconstructing full CG pressure plus cell enrichment in all21 qualified saved states confirms that the named pressure is a reference-volume mean. At1s the mean is2.243723MPa, source-weighted pressure2.398075MPa, spatial standard deviation0.006358MPa and sampled range2.229991–2.428740MPa. The source excess above the mean is0.154351MPa. This is a field measurement; confinement as a cause of negligible crack advance remains a hypothesis. No boundary conditions or material parameters change. |
| Physical local-well water: first nested equilibrium qualified | `localwell-normal-level14-preparation-r1-equilibrium-r1.json`; `localwell-normal-level14-preparation-r1-domain-r1.json` | The3,552-element intermediate converges in7 Newton updates at1.999784e-16, with unchanged settings. Independent normalized displacement force8.08e-15, damage KKT1.96e-14 and relative energy difference2.18e-14 pass their original gates; saved-state domain checks pass. Its fields now initialize the own12,384-element stage. This demonstrates a qualified intermediate initialization, not success on the final65,376-element grid or opening/flow resolution. |
| Physical local-well water: nested own equilibria | `localwell-nested-preparations-plan-r2.json`; `localwell-normal-preparation-hierarchy-r1.json` | Nested grids contain 3,552/12,384/65,376 elements and retain all preceding edges; the final mesh is exactly the original candidate. The first input passes syntax and unchanged-equation comparison and is running on one verified library47a193 worker. Every level requires its own equilibrium/KKT and domain gates. A predeclared stagnation budget limits repeated tiny-step attempts without weakening acceptance. The first supervisor import failure was before any numerical stage and is preserved. No loaded opening-resolution result is established. |
| Physical local-well water: direct initialization stopped | `localwell-normal8-direct-preparation-stagnation-intervention-r1.json` | The direct 65,376-element static initialization was stopped after six tiny updates and less than0.1% residual reduction over20min. This is a preserved budget intervention, not unrestricted nonconvergence or a material-domain failure. No fluid loading or KGD calculation was interrupted. Its unsuccessful terminal receipt remains separate from the nested initialization path. |
| Physical local-well water: prepared normal refinement | `localwell-n48-water-t1-normal8-16-plan-r2.json`; `localwell-n48-water-t1-normal8-16-import-r1.json` | Frozen-map candidate grids contain 65,376/128,544 QUAD9 elements and 264,325/519,629 nodes. Minimum predicted full-current-chord counts are 8.002/16.005 at the five measured sections. Both grids import in the maintained app with verified actual library and boundary names. Forecast/cached subdivision passes independent affine/curved-cell controls; the redundant earlier planner was stopped after replacement success, preserving its interrupted record. No coupled solve, propagation, physical-wall identification or achieved resolution follows. Tangential spacing remains 125 micrometers for phase-field length100 micrometers and needs its own control. |
| Physical local-well water: terminal current sections | `localwell-n48-water-t1-current-sections-summary-r1.json` | Five sections at 25–500 micrometers behind the own half-damage tip use the actual Q2 current normal. At 1s the primary displacement-opening candidates are 1.533–6.396 micrometers, against 125.912–128.432 micrometer maximum full cell chords: 0.01218–0.04980 effective elements. The measured outside-candidate fraction of relative water-flux magnitude is 91.40–98.90%. Both profile quadratures are retained, and fit uncertainty and damage/strain/velocity-gradient/heating widths remain separate. Physical sides, propagation, slit assumptions and opening range are unaccepted. The independently passed loading suite is bound separately; these are frozen coarse-state diagnostics, not mesh convergence. |
| Physical local-well water loading: stationary-ledger qualification | `localwell-n48-stationary-ledger-audits-r2-execution.json`; `localwell-n48-water-t1-qualified-tip-r1.json` | The completed 1s, 48-cell-per-direction physical-compliance history completes all eight audit stages. Actual-operator mass, admissibility and mechanical/fluid/constraint work gates pass. The original raw pressure-work diagnostic and relative idle-force failure remain preserved. Only the exact source-free first repeat inherits the already accepted static force gate; every loaded relative-force gate remains mandatory. Three negative controls reject changed fields, loading and excessive static force. Maximum relative work/mass-work/reconstruction defects are 3.88e-10/2.90e-13/5.66e-15. The half-damage reference tip shifts only 31.04nm on each side, against 125 micrometer tangential cells. This is loading/balance evidence, not resolved crack propagation or item9 completion. |
| Fine growth and joint-path endpoints in the manuscript | `KGD-fine-growth-and-joint-endpoint-r1-manuscript.json` | The 72-page canonical build includes all 17 qualified small-opening states through 0.15002 and the 14-state fine-mesh balance history through 0.07002. Table 16 values use one consistent matched history; every existing figure artifact and equation number is preserved. All 13 placements, 12 distinct figure PDFs and all manifest bindings pass; changed pages 65–72 are rendered and inspected. Complete KGD agreement, timestep/spacing convergence and physical-opening resolution remain open. |
| Fine forward growth to 0.07002 | `KGD-fine-profile-growth-t0p07002-r1-owner-execution.json` | One new broad fine increment reaches normalized volume 0.07002 with 14 saved states. It converges in 42 Newton updates at residual 9.850919e-13 with the existing 80-update limit and unchanged 1e-12/1e-13 stopping tolerances. All six physical audits and its own initial transfer pass. All 47 variables and masks of the 13 inherited states remain exact. Application solve time is 8852.47s; the complete execution receipt records 8875.34s, below the 14400s cap. This larger increment does not establish temporal accuracy, mesh convergence, complete KGD agreement or physical-opening resolution. |
| Fine forward endpoint | `KGD-fine-controller-growth-t0p05002-r1-owner-execution.json` | The recovered broad fine trajectory reaches normalized volume 0.05002 with 13 saved states. Its new increment converges in 34 Newton updates at residual 5.066150e-13, with the accepted 80-iteration limit and unchanged 1e-12/1e-13 stopping tolerances. All six physical audits and its own initial transfer pass; all 47 variables and masks of the 12 inherited states remain exact. The two-rank F79 application takes 7348.50s within its 21600s cap. This completes the original fine endpoint after the preserved controller failure; it does not establish time/spacing convergence or the full KGD profiles. |
| Loaded extrapolated-damage input readiness | `KGD-loaded-affine-damage-predictor-readiness-r1.json` | The last two fully audited Q1 fields at0.31002 have accepted step0.000078125. Affine prediction over the proposed0.01 increment has ratio128 and one node at d=1.001401146; repeating the previous accepted increment stays admissible. Both accepted source fields are bounded. This requires an explicit predictor-domain treatment or a separately matched smaller-step comparison before implementing the time-lagged momentum candidate. No field is clipped, no simulation is advanced and the complete published splitting algorithm remains untested. |
| Approximate mechanics tangent | `KGD-assembled-damage-tangent-omission-analytic-r2.json` and `KGD-loaded-tangent-omission-advance-r1.json` | The analytic matrix/original-solution and loaded initial-transfer gates pass. The actual loaded application fails its second mechanics line search after one accepted mechanics update and 24 reductions, in 344.26s without a resource guard. Each of its two mechanics matrices has 393358 nonzero displacement/damage entries omitted. Its saved physical fields, mesh and initial observables match the earlier failed split exactly; no new time is accepted. The prototype is excluded from production. This tests a tangent-only adaptation and does not establish failure of the full published extrapolation/active-set algorithm. |
| Solver diagnostic | `three-block-split-small-field-comparison-r2.json` and `KGD-loaded-three-block-split-r2.json` | The three-block flow/displacement/damage fixture passes all six audits and the original field gates plus a relative flux check. The added Problem only initializes lower-dimensional shapes on every assembly; all 83 original sources remain unchanged. The loaded trial ended at its 900s diagnostic limit with no accepted physical advance. It establishes neither unrestricted convergence failure nor a speed benefit. |

The physical rows remain those of `eq:ct-virtual-work`, `eq:ct-damage`,
`eq:ct-irreversibility`, `eq:ct-reference-mass` and the existing flow weak
form. The split diagnostics change their numerical solution order; the
pressure iteration term vanishes when the original combined residual is
evaluated. See `three_block_split_traceability.yml` and
`three_block_lower_face_traceability.yml`. The original failed two-block
run, failed three-block lower-face setup and debugger trace remain preserved.

The canonical 70-page manuscript and all 13 figure placements are bound by
`evidence/reference-model/KGD-second-target-profiles-r1-manuscript.json`.
Figure 13 now contains computed targets 25 and 50; figures 1–12 retain their
previous artifact bytes. Its pure-water input omits both saturation
variables, whose material defaults give Sg=0, Sw=1 and zero saturation
gradients, jumps and entropy-diffusion flux. This is a reduction check,
not an active gas--water transport test.

The existing temporal endpoint flux difference remains 4.68% between
normalized steps 0.005 and 0.0025, above the 0.5% working target. The refined
propagation history, full KGD profiles and pressure histories, appropriate
spatial/time/exterior controls, unequal-density capillary propagation,
approximately eight elements across the measured opening against a finer mesh and final scientific
and editorial reviews remain outstanding. No acceptance tolerance is relaxed
by these diagnostic results.

The completed step31 extent comparison retains the exact inherited prefix
of all 47 Exodus variables and masks and an independently verified prepared
initial state. Earlier step26 and shorter-prefix results remain preserved.
The shorter refined core remains a target 25 cost-control candidate;
targets 50/75 retain their full-core trajectories. The passing work
gate includes explicit damage-constraint work at the original relative
tolerance 2e-6. The failed raw work calculation without that contribution
remains preserved. No existing gate or physical equation changed.

`KGD-linked-petsc-active-bound-default-r1.json` checks the actual PETSc 3.24.4
library mapped by both live fine-mesh ranks. Its default active-bound
tolerance is 1e-8, matching the independent damage audit. A zero-tolerance
counterfactual changes the expected synthetic active set and norm. This is
a standalone library diagnostic, with no new fracture solve; it supplies
no evidence for changing that tolerance to address slow damage convergence.

| Verification update | Evidence in `validation/evidence/reference-model/` unless noted | Status and scope |
| --- | --- | --- |
| Extrapolated solid momentum candidate | `.agent-runtime/lee-wheeler-extrapolated-momentum-cohort-r1/build-execution-r1.json`; `KGD-LW-extrapolated-momentum-advance-r1-syntax-r1.json` | An isolated finite-deformation adaptation now compiles. An exact renamed material evaluates the same pressure-coupling law at predicted damage for solid momentum. Current damage, phase masses, EG flow and fluid viscous stresses remain authoritative. The split convergence object reports the candidate residual and original coupled defect separately. All three input checks pass. Loaded readback qualification and an actual split advance remain outstanding. This is not a production solver qualification. |
| Extrapolated momentum: initialization budget | `KGD-LW-extrapolated-momentum-alias-readback-r1.json`; `KGD-LW-extrapolated-momentum-readback-budget-r2-plan.json` | The first zero-advance readback reaches its300-second initialization cap with verified application library and no solve. Its exit124 remains preserved. Fresh600-second alias and predictor readbacks use byte-identical decks and reused byte-verified syntax checks. Physical tolerances do not change. The loaded advance remains gated on both readbacks. |
| Physical opening: final static preparation stopped | `localwell-final-nested-preparation-stagnation-intervention-r1.json`; `localwell-nested-preparations-r2-owner-execution.json` | The final65,376-element static preparation reaches a residual plateau near2.286e-9. Six updates reduce it by0.114% with accepted cubic steps at most1e-3; only its verified owned MPI launcher is stopped. Both intermediate equilibria remain qualified. The final mesh, loaded flow and item9 opening resolution remain unverified. The existing supervisor monitored quadratic steps and global reduction; this separate cubic plateau is preserved as an observed resource intervention, not a proof of unrestricted nonconvergence. |

| Extrapolated momentum: loaded readbacks qualified | `KGD-LW-extrapolated-momentum-readbacks-r1.json` | Both600-second readbacks finish successfully with verified library3f2bd82. Current-damage aliasing gives exactly zero integrated squared solid-stress difference over all tested volume quadrature points. The actual bounded predictor agrees with its two accepted Q1 fields to1.66e-15; exactly one node needs predictor limiting. The distinct predictor gives a nonzero stress difference, confirming that the candidate evaluates its intended state. Accepted damage is unchanged. Both loaded physical-field transfers pass. These are initialization controls, not an advanced root or physical validation. |
| Extrapolated momentum: loaded advance running | `KGD-LW-extrapolated-momentum-qualification-r1-plan.json`; `.agent-runtime/queue-KGD-LW-extrapolated-momentum-advance-r1.py` | The guarded owner now advances the same loaded KGD control from0.31002 to0.32002 with fixed-stress flow followed by coupled mechanics/damage, a bounded accepted-history predictor in solid momentum, the original material elsewhere and the original timestep. It has a3600-second application cap and8GiB address-space cap on one verified rank. Candidate convergence, original coupled-equation defect and original physical audits are distinct outcomes. No production adoption, speedup or full KGD agreement is established. |


Experimental Lee–Wheeler stopping check, 10 December: exact active-bound controls exposed false rejection of valid constraint reactions. The corrected check passes all 11 analytical cases on both one and two MPI ranks, including negative controls. The capped loaded r1 does not establish method failure or speedup. Qualification: `validation/evidence/reference-model/LW-bound-norm-qualification-r1.json`. Physical law, production solver and original fracture acceptance gates are unchanged.


Physical normal-refinement preparation, 10 December: the semismooth VI variant stopped under its declared six-update tiny-step criterion at residual 2.289655e-9. It supplies no qualified refined static state. The delayed directional probe sampled nonlinear iterate 4; its Jacobian counter includes initial scaling evaluations. Residual was dominated by transverse mechanical equilibrium. The branch-crossing analysis documents finite-difference sensitivity and does not establish a missing tangent. A full projected Newton-step comparison is now running with the original reduced-space VI solver, physical law, initialization and tolerances, under twelve-update, hundredfold-growth and 900-second budgets. See `provenance/LW-norm-and-physical-opening-diagnostics-20261210-r1.json` and `validation/evidence/reference-model/localwell-normal658-basic-preparation-r1-plan.json`. Physical opening and propagation remain unverified.


Loaded split and static opening diagnostics, 10 December: the corrected split reports mechanics residual3.16938e-14 but unchanged outer flow residual0.0430509. Its sixteen reported inner norms reproduce the earlier prefix. It was intentionally stopped at this first outer diagnostic; full corrected convergence and cost remain unmeasured. The earlier hour cap cannot be attributed to the false damage norm at that checkpoint. See `KGD-LW-extrapolated-momentum-advance-r2-first-outer-outcome-r1.json`. The full projected-Newton static preparation reached its900-second cap with a repeating three-update residual pattern and no qualified equilibrium; see `localwell-normal658-basic-preparation-r1-outcome-r1.json`. Additional volumetric-switch measurements reproduce the principal-only record and show no branch crossings at the smallest1e-13 probe, leaving the tangent discrepancy unresolved. Physical opening resolution remains outstanding.

The maintained fine KGD calculation accepted one state at normalized volume0.09002 after59 Newton updates, with all47 variables over the14-state inherited prefix preserved. Its six physical audits and initial-transfer verification are pending. A same-library, same-rank continuation toward0.11002 is queued behind complete source qualification. It uses initial step0.005, retains the0.02 maximum, and changes the adaptive iteration target from80 to20. This is an efficiency test with unchanged physical and nonlinear tolerances; neither temporal accuracy nor a speedup is established. Plan: `KGD-fine-maintained-smallstep-t0p11002-r1-plan.json`.


Maintained fine KGD endpoint, 10 December: all15 states through normalized volume0.09002 pass the six physical checks, with unchanged thresholds and exact47-variable14-state inherited prefix. The original owner selected a same-library-only initial-state checker and stopped at its archived/maintained library mismatch. That rejection is preserved. The explicit inherited-state checker requires the source-specific fresh native readback, the previous initialization proof, complete exact prefix and the original direct prepared-field comparisons. Its positive result and missing-readback/wrong-source negative controls qualify the initialization. The supplementary full qualification is `KGD-fine-maintained-profile-growth-t0p09002-r1-owner-execution-r2.json`. No simulation or physical audit was repeated to resolve this metadata rejection.

The canonical72-page paper now reports this endpoint on page68; `KGD-fine-through0p09002-r1-manuscript.json` binds152 files, all13 figures and the single-water input reduction. Existing equations and all figure artifacts remain unchanged. Only page68 and the automatic title date changed in the rendered PDF. Full KGD agreement and physical-opening resolution remain outstanding. The r2 continuation toward0.11002 passed input and syntax controls and is running with the qualified maintained source.

The unscaled static-opening preparation also reached its declared budget without a qualified state. Its final raw residual4.855348e-5 cannot be compared directly with automatically scaled residuals. Independent physical gates are unchanged. Evidence: `localwell-normal658-unscaled-preparation-r1-outcome-r1.json`. The next geometry diagnostic will compare already qualified intermediate preparations before another solver modification.

Physical geometry and boundary controls, 10 December: the intermediate
preparation comparison is complete. Candidate openings differ by approximately
1–3% between the two qualified static meshes. On the finer mesh, full deformed
normal chords give about4.5 effective elements across these candidates;
reference spacing would suggest9–14. Damage-band width, stretch localization
and candidate aperture are measured separately. Centre sections on an exact
mesh face remain unavailable; paired one-sided samples converge under offset
halving. Physical wall identification, flow and propagation remain unverified.
Evidence: `localwell-qualified-preparations-normal-geometry-r1.json`,
`localwell-qualified-preparations-central-limits-r1.json` and
`localwell-qualified-preparations-normal-geometry-summary-r3.json`. The final
diagnostic PDF is not an added manuscript figure.

The qualified clamped water history stores77.3248% of injected reference volume
in water compression and22.6752% in mineral compression, with negligible domain
expansion. Its initial fixed-state uniform-pressure estimate differs from the
final mean pressure by0.0332%. This diagnoses storage allocation without proving
the cause of negligible growth. Evidence:
`localwell-n48-water-t1-closed-storage-partition-r1.json`.

The isolated moving-material fluid boundary passes14 saved serial/MPI controls,
including discrete time rates, zero motion, wrong-data rejection and AD
off-diagonal derivatives. Identical collective MPI reports caused the original
composite reader to reject its count; the supplemental reader verifies every
action/row and rejects conflicting, missing or excessive copies. Original
records remain preserved. Evidence:
`solid-following-fluid-boundary-controls-qualified-r1.json`.

The new traction-free physical preparation on2304 cells converges in3 Newton
updates. Its independent force audit includes765 free exterior displacement
DOFs and excludes only3 rigid pins. Normalized maximum force is3.45e-16,
damage KKT defect2.35e-15 and relative energy discrepancy3.23e-14; the separate
domain audit passes. The initial reader's input-string escape error and its
correction are preserved separately. Evidence:
`localwell-n48-traction-free-preparation-r1-equilibrium-r2.json` and
`localwell-n48-traction-free-preparation-r1-domain-r1.json`.
This qualifies a static initial state, not moving-boundary injection or item9.
The next physical test requires compatible relative-flow boundary data and a
work audit that admits free exterior solid motion. See
`agent_workflows/physical-localwell-boundary-control.md`.

Moving-boundary injection, 10 December: the same physical T1 source and material
are now running from the qualified traction-free preparation. Whole-section
input comparisons retain the clamped case's variables, material, functions,
mass/pressure/facet rows, quadrature, solver and output settings. The initial
source-free step converged; the loaded interval remains unqualified. The
application has a1800-second cap on one verified rank using the isolated
moving-wall library. Evidence: `localwell-n48-moving-boundary-water-t1-r1-input-r1.json`.

Admissible-test controls pass for one and both fluid phases, with three negative
controls for wrong boundary data. The original fixture's0.01 comparison is
preserved and replaced by its exact prescribed affine value0.006; physical
gates are unchanged. Evidence: `moving-boundary-admissible-tests-controls-r2.json`
and `moving-boundary-test-space-readiness-r1.json`. The queued controller
requires all eight applicable trajectory audits before storage or growth
interpretation. The mechanical test retains free exterior solid motion and
uses only the three-pin essential lift. The fluid work assembly retains
separate density weighting and temporal/projection remainders. Traceability:
`validation/moving_boundary_work_traceability.yml`. No propagating-flow,
conductance, opening-resolution or KGD agreement gate follows from readiness.

Qualified moving-boundary prefix, 10 December: an immutable three-state
history through0.1s passes the applicable transfer, domain, complete mass,
nodal damage, actual mechanical work, phase work and endpoint-reconstruction
checks. The source execution remains live, its snapshot exit status is null
and its planned endpoint remains1s. The loaded mechanical-work defect is
7.44e-14 against the unchanged2e-6 gate. Relative exterior fluid velocity is
4.34e-18 in fixture units, within the recorded arithmetic bound. Evidence:
`localwell-n48-moving-boundary-water-through0p1-r1-audits-r1.json`.

At equal added reference water volume5.0e-10m2 per unit width, source-weighted
pressure is134.215kPa with the clamp and16.343kPa with the moving wall. The
moving case accommodates99.9940% of net addition by domain expansion. These
source averages are distinct from the domain mean pressures118.119kPa and
6.646Pa. Half-damage tip advance remains only1.80nm versus2.03nm on125um
reference cells. This establishes a confinement effect on early pressure and
storage, without verifying resolved propagation, physical slit conductance or
the remaining matched KGD discrepancy. Evidence and labeled diagnostic:
`localwell-clamped-vs-moving-through0p1-r2.json` and
`localwell-clamped-vs-moving-through0p1-interpretation-r1.json`.
The translated straight-tip reader exactly reproduces the complete clamped
history; see `advected-straight-tip-clamped-parity-r1.json`. The final diagnostic
render was visually inspected; it adds no manuscript placement. The original
metadata-reader failures, clamped work diagnostic and first render remain
preserved. Full T1 and opening-resolution gates remain outstanding.

Viscosity KGD manuscript update, 10 December: the75-state history through
normalized volume1.31002 passes the six-stage suite with independently
reconstructed damage-cone endpoint work at the original2e-6 tolerance. The
original short-run work rejection remains preserved. Final inlet pressure
is0.23679/sigma0, within the extracted published stroke0.22697–0.24266;
the difference from its midpoint is0.84%. The first target 25 state has
half-length25.1759 at volume0.69504189. Its plotted displacement trace
differences are10.88%,9.98% and10.06% at the declared heights. Source sampling
height, physical crack surfaces and convergence remain unverified.

The canonical73-page paper includes this result as Figure14 on page72.
All14 placements and173 bindings pass; the first13 artifact PDFs and all
equation numbers are preserved, and the first12 figure pages are pixel
identical. The new input reduction verifies Q2 displacement, EG pressure,
default zero gas saturation and its gradient/jump, zero saturation entropy
diffusion, incompressible water, explicit beta_s0 and the published legacy
flow correction. Changed pages69–73 and neighboring page68 were visually
inspected. Current manifest: `KGD-viscosity-first-target-r1-manuscript.json`.
Targets50/75 in this regime, the toughness target75, mesh/time convergence
and physical-viscosity opening studies remain outstanding.

The moving-wall T1 application reached its declared1800-second cap with
seven saved states through0.3s. The original timeout receipt is preserved;
the full1s history is incomplete. A separate null-status immutable snapshot
captures the accepted0.3s prefix, whose physical audits are running. The
qualified0.1s prefix remains applicable. The diagnostic footer now states
that the full test is incomplete; all numerical rows are unchanged.
Evidence: `localwell-n48-moving-boundary-water-t1-r1-capped-outcome-r1.json`.
Current diagnostic: `localwell-clamped-vs-moving-through0p1-r3.json`.

The closed seven-state moving-wall prefix through0.3s subsequently passes
all applicable initialization, domain, mass, damage, mechanical, fluid and
endpoint-work checks. Its source exit code remains124 and its own execution
status remains null. The generalized tip reader completes on the same
qualified fields. Evidence:
`localwell-n48-moving-boundary-water-through0p3-r1-audits-r1.json` and
`localwell-n48-moving-boundary-water-through0p3-r1-audit-pipeline-r1.json`.
This qualification establishes neither the full1s endpoint nor resolved
propagation. The small audit-affinity intervention changes only verified
owned Python postprocessor placement, preserving numerical code and gates.


10 December: the moving-water native replay from0.25 to0.3s completes and
passes all applicable independent domain, mass, damage and work checks. All
represented fields and pressure gauges agree with the previously qualified
closed prefix, maximum absolute difference7.35e-16 at the unchanged5e-11
gate. The fresh replay checkpoint at0.3s is the qualified continuation source;
the original parent timeout124 and null-status data snapshot remain distinct.
Evidence: `localwell-n48-moving-native-overlap0p25-0p30-r1-native-qualified-r1.json`.
The native continuation toward1s is live under a5400s cap, with identical
initial fields and gauge (maximum difference0). All later physical audits,
resolved propagation and current-opening refinement remain outstanding.
Physical water uses beta_s=1/K_s and physical viscosity; matched KGD retains
beta_s=0 and the published correction. Canonical paper remains73pages with
14figure placements and173bound files; no figure rebuild is required.


The accepted moving-water prefix now has six measured current-normal sections
at0.1s and0.3s, at reference distances125,250 and500um behind its own
half-damage tip. Candidate openings span4.07–6.75um, maximum actual current
normal chords127.14–128.31um and effective counts0.0320–0.0526. The
half-damage band spans159.89–172.80um separately. About91.30–94.45% of the
absolute relative-flux integral over the sampling window lies outside the
candidate. Signed relative and absolute volume fluxes are retained separately.
The8/16-order profile sampling differences are at most2.93e-11 in relativeL2;
this checks sampling of the saved field, not mesh convergence. Conditional
slit fluxes are recorded with unsatisfied assumptions, without calling their
difference a physical conductance error. No physical surfaces, resolved
propagation, verified opening range or eight-versus-finer result is established.
Evidence: `localwell-n48-moving-boundary-water-through0p3-r1-current-normal-sections-r1.json`.
All underlying velocity/flux profiles, full normal chords, strain, shear-heating
and flow localizations remain in its bound opening and flow receipts. No new
manuscript figure or canonical build change accompanies this diagnostic.


10 December: a new loaded Lee–Wheeler comparison repeats the actual preceding
accepted normalized increment7.8125e-5 from0.31002. The earlier0.01 increment
was128times larger. The raw damage predictor stays admissible, range
8.236663526e-8 to1, so the auxiliary clamp is inactive. Four MOOSE input
checks pass for separate direct/split readbacks and advances. The queued
owner waits for the actual physical-water application and audit owner to
release their serial slot; no additional Newton solve starts concurrently.
Both readbacks must pass before either bounded advance. Each advance has a
1200s cap, unchanged physical tolerances, independent original-equation
audits and a same-interval field/cost comparison. No production adoption,
loaded convergence or speedup is established by these input checks.
Plan: `KGD-LW-accepted-step-comparison-r1-plan.json`; runbook:
`agent_workflows/lee-wheeler-accepted-step-comparison.md`. All prior failed,
capped and intentionally interrupted comparisons remain preserved.


The captured main KGD log contains seven attempts stopped at40Newton
iterations; the last reported1358.39s before retrying a smaller time step.
The active input sets both the adaptive target and hard limit to40. This
is a solver-control observation, not a failed physical acceptance gate.
Evidence: `KGD-main-iteration-cap-observation-r1.json`. The running input
remains pinned; a changed iteration allowance requires an explicitly
qualified continuation. No speedup from that change has been demonstrated.


10 December: the main four-rank KGD run was stopped deliberately after
preserving all144 accepted states and its complete native checkpoint at
normalized volume2.03308396484375. The original nonzero exit status and
uncompleted2.51002 request remain recorded. The exact zero-advance closure
completes with all saved arrays identical. A separate fresh FINAL-only native
decoding matches all21 solution-field/scalar groups and activity masks
exactly, without using copied history as the decoded output. All reported
postprocessors also match exactly. This qualifies checkpoint fields; the six
physical-history audits are still running before any continuation.

The verified owner waits for those audits, then tests one unchanged physical
increment with an80-iteration allowance, retaining adaptive target40/window8,
nonlinear tolerances and the native adaptive step. A3600s cap and first-failure
stop apply. Only a completed and independently audited control permits the
remaining2.51002 and3.51002 profile windows. Matched KGD keeps beta_s=0 and
the published flow correction. Physical water keeps beta_s=1/K_s and physical
viscosity; its propagation/opening gate and later gas–water gate remain
outstanding. Canonical73-page manuscript and14figure placements are unchanged.
Plan: `KGD-main-iteration80-recovery-r1-plan.json`. Runbook:
`agent_workflows/kgd-main-iteration-headroom-recovery.md`. Observer:r15.


The recovered144-state main KGD prefix subsequently passes all six physical
checks, including all143 noninitial damage inequalities and the original
2e-6 signed constraint-work threshold. Its new diagnostic was freshly
rendered and inspected. Targets25 and50 are available;75 remains missing.
The80-iteration control is now solving the same printed increment as the
previous capped attempt: step144, time2.03461e6, dt1525.88. Its completed
acceptance and physical audits remain pending; no speedup is established.

The physical moving-water continuation reaches1s with exit zero and all14
noninitial intervals passing domain, mass, damage, mechanical, fluid and
endpoint-work checks. The qualified chain covers21 unique saved stages from
0 to1s through the preserved prefix and native overlap. The original source
timeout124 is unchanged. Total half-damage reference tip advance is38.49nm,
against125um along-crack cells. Current tip movement includes material
advection and is not counted as propagation. The final native checkpoint
is qualified, while resolved propagation and item9 remain unverified.
Evidence: `localwell-moving-water-through1s-qualified-chain-r1.json`.
The released serial slot has started the accepted-step Lee–Wheeler comparison.

At equal early injection, the clamped/moving source-pressure ratio is8.212,
while source-minus-reference-volume-mean pressure differs by only1.47%.
That subtraction is an observable, not crack-face driving pressure or remote
total stress. It supplies no causal proof of arrest. Evidence:
`localwell-clamped-vs-moving-source-excess-r1.json`.


The inspected new main KGD diagnostic at normalized volume2.03308396484375
has inlet pressure0.0779795/sigma0, compared with the published stroke
midpoint0.0719990 and half-width0.00302667. The midpoint difference is8.31%;
the computed endpoint is above the stroke footprint. Stroke width is not
statistical uncertainty. This endpoint observation establishes no convergence
or full figure agreement. Evidence:
`KGD-main-accepted-through2p03308-r1-inspected-progress-r1.json`.


The KGD iteration-headroom control accepted the previously rejected physical
increment at update 45 (residual 1.322074e-14). A subsequent unwanted one-ULP
endpoint step exposed a missing precision-aware clock rule in the continuation
driver. The original interrupted record is retained; the actual 145-state
native closure and fresh exact-field replay are separate records. The full
physical suite gates its successor. `KGD-late-time-sync-floor-r1.json` verifies
the 16-ULP correction using an actual MOOSE analytical ODE; it is an execution
check, not KGD validation. The successor owner is
`.agent-runtime/queue-KGD-main-clock-corrected-profiles-r2.py`, observed by r16.

The fine native closure through normalized volume 0.09502 passes all six
physical audits on all 16 saved states, with signed damage-cone endpoint work
at the unchanged 2e-6 tolerance. The original unextended work failure and
original requested-window wall cap remain preserved. Spatial convergence and
full figure agreement remain outstanding.

The accepted-step direct/split comparison reached the 1200 s cap in both
advances, with no new saved physical state. Native transfer passed. There is
no completed solution pair or measured speedup, and no production adoption.
These outcomes do not establish failure of the published splitting method.


The 145-state main KGD accepted history is now qualified by all six physical
checks, including 144 noninitial damage states and the unchanged signed
damage-cone work tolerance. The clock-corrected main successor is advancing
from that endpoint. Its new diagnostic has been visually inspected; computed
endpoint pressure exceeds the published stroke midpoint by 8.26972% and is
above the stroke's upper edge. Targets 25/50 are available, 75 is missing.
This is accepted-history qualification, not complete KGD validation. Evidence:
`KGD-main-iteration80-accepted-step-r1-inspected-progress-r1.json`.

The maintained moving-wall BC source port has a separate frozen-source build
and serial/MPI control owner. It does not overwrite any mapped library. Fresh
build and control completion must be established from their actual receipts;
the existing isolated controls do not stand in for this new build. Observer
r17 includes the build and control owners.


The frozen maintained-source build has completed successfully. All 14 fresh
serial/two-rank moving-wall controls pass: 12 transient solves and two
intentionally terminated Jacobian probes. All protected library/executable
hashes are unchanged. These are compilation, interpolation and AD boundary
gates; they establish no additional coupled fracture or opening validation.
Receipts: `maintained-boundary-source-build-r1-build-r1.json` and
`maintained-boundary-controls-r1.json`.


The complete maintained intrinsic-pressure source port is freshly built and
qualified by compiled rows, all state-column derivatives, independent weak
work, and four small coupled trajectories (water/capillary, original/gradient).
All phase mass, raw-domain, damage and work ledgers pass. The water and
capillary field differences are 2.04e-13 and 4.11e-12, below the unchanged
5e-11 gate. An exact-input capillary two-rank replay passes its own ledgers
and differs from serial by 7.49e-14. The unequal-density total artificial
mass-flux divergence is nonzero; each phase ledger remains satisfied.
This verifies implementation, not physical opening or propagation. Source
map: `validation/intrinsic_pressure_work_maintained_traceability.yml`.

The saved KGD pressure/damage-energy diagnostic passes its finite-affine-map
analytical integration check. Its late damage-energy component per half-damage
contour length is 1.214 times nominal Gc; its incremental ratio is 1.242.
Those are component/contour observables, not measured critical toughness.
The selected benchmark closure's heating is 6.72e-7 of source power, and the
inlet-to-mean pressure drop on the first 80% of the crack is 2.05e-8 sigma0.
These measurements prioritize a matched mesh/time comparison; they establish
no cause attribution or recalibration. Gc stays unchanged. Evidence:
`KGD-main-pressure-damage-energy-interpretation-r1.json`.

### KGD loading-history control, 10 December 2026

The completed coarse and fine histories have different startup increments.
Their observations at equal injected volume do not isolate spatial error in
irreversible damage. `KGD-matched-history-rejection-r1.json` records the failed
schedule guard and preserves the attempted analysis. The new
`KGD-coarse-fine-history-through0p09002-r1` uses the fine run's application,
physical input sections and exact accepted time sequence with the coarse mesh
and its own prepared equilibrium. Syntax passed. Completion requires identical
saved times and all six unchanged physical checks before comparing profiles,
pressure or energy. It supplies one early spatial comparison, not a convergence
rate or the complete KGD validation. The existing production histories continue.

The separate `KGD-joint-path-energy-through0p09002-r2.json` compares fully audited
histories with identical normalized increments. Halving the opening scale along
the specified joint material, porosity, storage and aperture-cutoff path changes
pressure by -0.02067% and the half-damage contour length by +0.03843% at normalized
volume 0.09002. This early observation establishes neither late-trajectory
agreement nor the cause of the later pressure discrepancy. No toughness is fitted.
