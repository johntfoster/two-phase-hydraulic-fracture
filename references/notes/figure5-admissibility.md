# Figure 5 pore admissibility and integration control

The completed prescribed-pressure mechanical trajectories have positive
volume Gauss samples but negative one-sided face/corner pore fractions.
Those violations begin before the reported pressure peaks. Their pressure
reversals and damage growth remain measured numerical results; the previous
apparent agreement with LEFM or digitized markers is not physically
admissible verification of the active four-phase theory.

The half-length-5 h=0.2 case first has a negative sampled fraction at loading
time 0.1875, before its reported peak at 0.56875. Its minimum is -0.00256789.
The half-length-10 h=0.1 parent already fails at 0.075, before the resumed
reported peak at 0.58125. Its final resumed minimum is -0.00831977.
The half-length-20 h=0.2 case fails at 0.10625, before its reported peak at
0.59375, and reaches -0.00564147. The h=0.5 and h=0.2 half-length-10 mesh
controls also fail, with minima -0.00104092 and -0.00370925. Refining the
mesh while retaining the same volume rule has not removed the problem.

`diagnose_pressurized_admissibility.py` uses the recorded material data and
actual Q2 displacement, Q1 pressure and Q1 damage fields. It solves the
finite mineral equation through the principal Lambert W branch, verifies
its positive pressure-connected tangent and residual, and compares selected
states with the independent scalar Brent reference. Root differences are
below 1.3e-15. Eighteen separate scalar controls cover pressure sign, stretch
and damage. A fully damaged positive-J state with negative pore volume is
correctly detected, and the exact identity J phi_w=J-phi_s0 is checked.
The diagnostic includes every saved time and each restart segment. It
neither solves nor verifies a fluid mass equation in this prescribed-pressure
fixture; sampled positivity would also not establish mechanical equilibrium
or integration convergence.

The new labeled page shows the volume/corner histories for lengths 5, 10
and 20, with crosses at their reported pressure peaks. Its second panel
reconstructs the compressed layer in the worst a=10, h=0.1 cell at loading
time 0.6. The highest volume Gauss point remains positive while the nearby
face/corner is negative. All original curves and pre-check plot receipts
are archived separately; the current length and mesh plots label their
failed physical domain checks.

A fresh a=5, h=0.2 control uses ELEVENTH-order Gauss-Lobatto integration,
with seven points per direction including endpoints. The finite law, mesh,
outer boundary, nominal 160-step loading schedule, target-opening ramp,
irreversibility bounds and Newton controls match the completed baseline.
Only quadrature and the shorter loading end time 0.25 differ in the deck.
It starts from zero, without transferring an inadmissible state. The
frozen 90a application is observed in the actual serial worker maps. An
independent all-time check using the recorded integration rule follows
either successful completion or a failed prefix. No phase floor or added
stiffness is used. The run completed through load 0.25 with exit code zero.
The independent all-saved-time check passes at volume, face and corner
samples; the minimum pore fraction is 0.0008167417. At the same load the
Gauss baseline has minimum -0.0003903684. The final pressure changes by
+0.4561%, while the fixed propagation probe has not yet grown. The labeled
`figure-05-integration-prefix-labeled.pdf` compares pressure and corner
fractions and binds the actual field and diagnostic hashes. Close pressure
values alone therefore do not establish local physical admissibility.

A same-rule continuation starts from the accepted load-0.25 state. It now
completes through load 0.625 with pressure reversal and probe damage growth
to 0.988093. Every saved volume/face/corner pore sample is positive, minimum
0.000813331. The sampled pressure peak occurs at load 0.56875 and is
0.00024411885. The published infinite-domain LEFM expression gives
0.00024430126 for this length and the recorded material data, a difference
of -0.074666%. The new labeled positive-peak page shows the pressure, damage
and pore-volume histories. This is one numerical peak, with no retained
digitized source marker at a/ell0=5. The finite exterior boundary, B0=0.01,
mesh and load-step assumptions remain explicit; the result does not prove
quadrature or source-figure convergence.

A separate nine-point Lobatto control starts from
zero; no state is transferred between integration rules. Before launch,
compiled one- and two-dimensional degree-16 probes distinguish Gauss8 from
Lobatto9, with errors below 3.9e-15 and independent polynomial moment
defects below 7.8e-16. The nine-point prefix completes through load 0.25
and passes the independent all-saved-time volume/face/corner check. Its
minimum pore fraction is 0.0007243369, compared with 0.0008167417 for seven
points. The nine-point endpoint pressure is 0.013526% below the seven-point
value; the maximum history pressure change is 0.044141% of the seven-point
peak over this prefix. The fixed propagation probe does not grow in either
run. The labeled `figure-05-three-rule-prefix-labeled.pdf` binds all three
rule-specific runs and domain checks. These two Lobatto levels support the
early-interval pressure result but do not establish an asymptotic integration
rate, a propagation peak or physical positivity between sampled points.

Five default input/parameter families remain byte-identical to the frozen
previous generator. Explicit rule metadata and a restart rule/type guard
make subsequent integration controls auditable. The completed peak does not
establish a quadrature-converged mechanical solution or source-figure
agreement.

A fresh a/ell0=10, h/ell0=0.2 Lobatto7 control is queued with the current
stable-storage evaluator. It starts from zero and uses target half-opening
0.006 and the same 160-step loading schedule. The source has a retained
digitized marker near this length. Its input recipe, driver and frozen
cohort remain separate from the completed a=5 run; it has not yet produced
a new numerical result.
