# Damage evolution in the source comparison

The active model retains the growth-only normal-cone law in
`eq:ct-irreversibility`. In the single-solid notation, d cannot decrease.
The new consolidation runs implement that choice with the previous accepted
damage as a lower bound. Their compressive loading leaves that bound active;
the successful bound-force checks do not demonstrate a free phase-field
equilibrium profile.

Wilson–Landis give their zero-viscosity microforce constitutive relation in
Eq. (2.57), and display the microforce balance and its weak form in
Eqs. (3.1)–(3.2), journal page 276. Those displayed equations do not contain
the previous-step lower bound used here (their variable is mu=1-d, so our
growth-only restriction would require mu not to increase). Section 4.2
prescribes mu=0 for X<=0, but does not give the interior damage history.
This observation does not establish whether their implementation used an
additional unstated numerical restriction.

The manuscript's constitutive energy, stress, storage and microstress limit
therefore needs its stated qualification about the selected evolution law.
Where the growth-only constraint is inactive, its ordinary microforce
equation is recovered. Where it is active, equality of the constitutive
energy alone does not prove identical damage histories. The source history
is an unresolved comparison assumption for the compressed diffuse layer.
Keep the active irreversible law; do not introduce a healing option to fit
the source curves. Further source evidence or a limiting comparison in which
the constraint has no effect is needed to close that qualification.
