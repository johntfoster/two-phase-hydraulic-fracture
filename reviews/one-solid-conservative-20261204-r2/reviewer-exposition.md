# Independent simulated AI review: exposition, notation and claims

Snapshot: `b62d74145387e07ceff87b6a03fccf299fad06626a50745c8d93f2c65e4ecc8e`.
Scope: the one-solid conservative gas--water formulation specified in
`snapshot/REVIEW_SCOPE.md`. This is a scoped scientific review. It does not
accept the unfinished one-solid application interface, Wilson--Landis/KGD
propagation results, GOAL item 9 or the whole project.

I hashed the exact bytes of `manifest.json` and obtained the declared snapshot
identifier. I independently rehashed all 148 listed payloads. No file is missing
and no hash differs. I read the frozen author profile, GOAL and VISION, the
manuscript root, governing sections, constitutive energy and reference limit,
flow closure, thermodynamic notation, verification and conclusions. I inspected
pages 4 and 16 rendered directly from the supplied immutable PDF. The rendered
images are in `.agent-runtime/one-solid-r2-exposition/`. I did not inspect prior
or other reviewers' reports or edit any manuscript, snapshot or existing data.

## Required changes

None within this scope.

## Findings

**E1 — The physical system and phase notation are consistent.**
`sections/coupled_theory.tex:4`--`11` identifies one solid and two pore fluids;
each carries mass, and the damage field is an internal variable.
At `:27`--`56`, intrinsic density, partial density, fraction, reference solid
mass and relative mass flux are defined where they enter the balances. The
fixed solid reference mass is distinct from the two evolving fluid masses.
No active A/B mass-conversion or transfer-potential theory remains. The
mechanical normal-reaction multiplier in the boundary appendix is correctly
a constraint force; its name does not introduce chemical conversion.

**E2 — Reference and current normalizations are explained locally.**
`sections/constituent_extension.tex:4`--`13` defines G and K per reference
mixture volume, K_s as mineral bulk modulus and phi_s0 as reference solid
fraction. The specific energy is normalized by the conserved reference solid
mass. At `:33`--`42`, G_cs is defined as the intrinsic fracture-energy
parameter with energy-per-area units, ell_s is the regularization length,
and the current-solid-volume density and its reference pullback retain the
factor J phi_s = phi_s0 bar J. The later parameter map explicitly distinguishes
this parameter from the Wilson--Landis mixture fracture energy. Page 4 is
legible and the bracketed penalty remains on one rendered line.

`sections/coupled_theory.tex:458`--`499` states the reference notation and the
meaning of the reversible Biot tangent B. The intact energy, mineral equation
and pressure transform use G, K, K_s, bar J, W_s, W-prime and W-double-prime.
The damage-variable translation is stated before comparing with the source.
The scalar residual derivative is explained as implicit differentiation,
rather than introduced as a new material coefficient. The exterior subsection
retains phase-volume weighting and explains its cancellation in calibrated
reference-mixture units.

**E3 — Intrinsic shear, flux tests and source-matched flow are distinguished.**
`sections/crack_flow.tex:60`--`100` states why phi_f weights the shear density
and partial stress. The relative-flux gradient and both test terms are given
at `:141`--`180`, including the fraction-gradient term that remains when the
solid velocity is zero. Aggregate viscous work and heating are described
without presenting this term as a new interphase force. The slit law at
`:223`--`239` states its constant-fraction, no-slip and fully developed
assumptions. The source-matched flux-gradient option is distinguished from
the active intrinsic law. The numerical appendix and verification sequence
retain the published apparent-viscosity correction for matched comparisons.
The thermodynamic appendix uses a heat superscript on phase heat flux,
which keeps it distinct from relative volume flux q_f.

**E4 — Figure 1 names its actual observable and limits its claim.**
`sections/two_phase_small_opening_checks.tex:21`--`30` describes normalized
displacements and nodal differences on a fixed mesh. Its caption at
`:36`--`43` identifies panel (a) as transverse displacement at (0,2 ell0)
and panel (b) as differences in normalized displacement increments relative
to the finest finite scale. Page 16's panel title and ordinate agree:
“Normalized displacement” and u_y(0,2 ell0)/eta. The three panels and labels
are legible. This point displacement is not called a measured physical crack
opening or offered as conductance evidence. The initial-state, no-transport,
short-prefix and lack-of-spatial-convergence qualifications are explicit.

**E5 — The scope of demonstrated correspondence is stated accurately.**
`sections/coupled_theory.tex:674`--`686` distinguishes exact intact finite
correspondence, the damaged leading-order constitutive limit, and the
additional dissipative specialization needed for hydraulic comparison.
`sections/verification.tex:35`--`47` separately describes physical-opening,
current-mesh and profile measurements and marks that study outstanding.
The propagation subsection and conclusions leave full KGD profiles,
pressure/injected-volume histories and gas--water fracture comparisons as
verification requirements. Neither the abstract nor conclusions infer exact
hydraulic agreement from the constitutive limit or the short prefixes.

No optional changes are needed for this scoped decision. Full scientific,
implementation, convergence and final-delivery gates remain those in GOAL.md.

ACCEPT
