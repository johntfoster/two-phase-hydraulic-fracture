# Research objective

Derive and implement phase-field fracture for four compressible reacting phases
by specializing the author's multicomponent reactive-flow formulation. The
reactant and product share a load-bearing skeleton; gas and water retain their
own compressible storage and transport. Damage is an internal variable.

The active formulation resolves solid A and B degradation and fracture
energies separately, with distinct toughnesses G_cA and G_cB contributing to
one shared damage field. The constituent fracture parameters are fixed;
reaction changes their phase-volume weights. Variational, thermodynamic,
and finite-element derivations retain conservation, reference-density
conventions, reaction powers, irreversibility, and limiting cases.
The previous common-solid composition-dependent alternative is historical
and is outside the current manuscript scope (Telegram 7685, 2026-10-26).

The immediate track is source preservation and theory. Implementation, verification
and independent review follow the equation-level specialization contract. The
repository keeps authoritative sources, historical code, references, results and
agent workflow assets separate. No inherited verification or scientific acceptance
is claimed for the new work.
