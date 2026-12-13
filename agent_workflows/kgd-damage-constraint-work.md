# Discrete damage-constraint work in KGD propagation

The active inclusion is `eq:ct-irreversibility`. Its normal-cone forces do
no work along an admissible continuous evolution. A finite backward-Euler
increment can first reach the upper damage bound, where the endpoint
multiplier is nonzero although the damage increment is positive.

Let r_i be the unscaled derivative of the discrete pressure potential with
respect to free damage coefficient d_i. The endpoint variational inequality
gives r_i + lambda_i^+ - lambda_i^- = 0, with nonnegative upper and lower
multipliers. At an upper-active coefficient r_i is negative; at a
lower-active coefficient r_i is positive. Testing with the finite increment
gives the signed constraint term

    D_c = -sum_active r_i (d_i - d_i_old)/dt.

The upper-bound contribution is nonnegative. At an exact lower constraint,
the increment is zero. Fixed seed coefficients have zero increment. Retain
any small computed lower-bound contribution and check nonnegativity at the
original relative work tolerance. This is discrete constraint work; it is
separate from physical viscous heating and from the already measured signed
material and exterior backward-Euler remainders.

The short-run `verify_circular_kgd_work.py` excludes new upper-bound nodes
and omits D_c. Preserve it and all its historical results. The profile-range
endpoint at normalized time 0.07002 has three new upper-bound vertices.
Its raw work defect is 3.741275152849107e-16, or 6.40997 percent of the
power scale. Independent nodal assembly gives upper constraint work
3.741275152612509e-16; including the small lower contribution leaves a
relative defect of 4.06094e-12. These values are recorded in
`KGD-profile-range-t0p07002-upper-bound-work-diagnostic-r1.json`.

`verify_kgd_constraint_work.py` reconstructs the nodal derivative from the
pressure potential at every saved endpoint, rather than assigning the raw
work discrepancy to a constraint. It cross-checks contraction of assembled
nodal derivatives against a direct quadrature test with the damage
increment. The source must already pass the complete independent damage
inequality history and the original precise mass audit. Retain the 2e-6
relative work gate and the modal and outer-flux gates. Record the omitted
term and the wrong-sign result as negative controls. A no-new-upper-node
history supplies the regression against the original short-run audit.

`audit_kgd_with_constraint_work.py` retains the original endpoint and
complete-history damage, mass, admissibility and matrix-storage checks.
Its work receipt explicitly includes D_c. Its summary identifies this
extension and does not mark the original short-run suite as passed.
`continue_kgd_constraint_profile_range.py` accepts that explicit summary
while preserving all source, library, checkpoint, rank, material, solver
and tolerance checks of the previous driver. The original failed
profile-range controller remains stopped and immutable.

Passing this work audit establishes discrete balance for the saved history.
It does not pass the separate flux time-resolution, full KGD profile,
finite-scale, mesh or physical opening-resolution gates.
