# Small-strain precision in the circular mechanical audit

The independent circular reader evaluates the same finite pressure-coupling
energy and mineral root as the active material. Its authority is
`eq:ct-constituent-energy`, `eq:ct-mineral-pressure-residual`,
`eq:active-constituent-piola` and `eq:active-constituent-damage-force`.
The opening-controlled fixture has one solid, incompressible water and
explicit zero fully damaged grain compliance. No fluid transport is solved.

The original reader forms F=I+H and then diagonalizes F.T@F. An independent
80-digit diagonal test separates lost displacement-gradient digits from
subsequent spectral and exponential-remainder error. At opening scale0.01,
its damage-derivative error divided by reference Gc is7.42746e-12, exceeding
the existing1e-12 force gate. This is a reconstruction/evaluation limitation;
the compiled material already uses shifted eigenvalues from H.

`stable_gradient_pressure_potential.py` retains H directly, uses
C-I=H+H.T+H.T@H, evaluates logarithmic volume with log1p, and evaluates
exp(x)-1-x without subtracting nearly equal values. The mineral root uses
the principal Lambert function with explicit compliance, including its zero
endpoint. These operations evaluate the existing finite energy; no term,
physical coefficient, tolerance or equation changes.

Qualification includes four80-digit controls,36 finite-state directional
checks with both compliance choices and suction, and affine/curved QUAD9
virtual-work checks with Gauss and Lobatto rules. The largest high-precision
error divided by Gc is1.77e-16. The largest best finite-difference relative
error is2.48e-10, and the assembled scalar-energy difference is below1.41e-9.

`audit_stable_gradient_circular_opening.py` uses the same quadrature,
previous-damage projection, exterior work and acceptance gates as the
original audit. On the two loaded qualified replay states, weak-work defects
are below2.69e-15. It still rejects the rescaled-load-row experiment: its
inactive damage residuals remain above1e-12, in agreement with the compiled
stopping norms. Preserve every original receipt, including failed controls.

Require `provenance/circular-stable-gradient-reader-qualification-20261207-r1.json`
before adopting the new reader for the full opening history. The full-history
observer revision3 uses its work gate revision2. Continue to require native
history, damage bounds and sampled pore-domain gates. A numerical pressure
reversal with damage growth remains separate from load, mesh, quadrature
and exterior convergence and from complete Wilson–Landis Figure5 recovery.
