# Scalar constraints and automatic scaling

The pinned MOOSE `NonlinearSystemBase::computeScaling` flattens factors in
system-variable-number order. `SystemBase::applyScalingFactors` consumes them
in spatial-field order, followed by scalar order. These orders agree when all
SCALAR variables are declared after every spatial variable.

The prepared water input declares `pressure_gauge` before `d`. Its zero-update
cutback diagnostic reproduces the resulting exchange of the two factors:

| Evaluation | Damage factor | Pressure-gauge factor |
| --- | ---: | ---: |
| First | 0.0277778 | 209.999 |
| First cutback | 3.67432e-6 | 1.58759e6 |
| Second cutback | 6.42888e-14 | 9.07361e13 |

The accepted initial fields match exactly. No Newton update occurs in this
diagnostic. Its three scaled residuals remain 6.340377e-5, 3.187103e-5 and
1.597877e-5. The factor drift is therefore observable before any failed
Newton trajectory. The original run's much larger residual after cutbacks
remains a separate observation; its complete cause is not established.

`verify_scalar_scaling_order.py` predicts both later factor pairs from the
first pair and the pinned indexing operations. Maximum relative error is
4.03e-6, consistent with the six-significant-digit factors in the log. Its
2e-5 gate concerns printed factors; the physical field gate remains 5e-11.
The evidence is `scalar-field-scaling-order-mechanism-r1.json` under
`validation/evidence/reference-model/`.

`prepared_scalar_last_compliant_fracture.py` preserves all variable definitions
and equations and places scalar constraints last before rendering a fresh
system. The small physical-water control must pass all-field equivalence,
preparation transfer, sampled admissibility, mass and work checks before
adoption. A capillary gas-water control and repeated-cutback scaling check
remain required. Reordering variables inside an existing native restart is
not authorized by this input correction; prepare a consistent fresh system.
Keep old inputs, loaded libraries and results under their original bindings.
The pinned framework and source repositories remain unchanged.


The fresh scalar-last direct water and capillary controls now pass all-field,
transfer, sampled-domain, separate mass and both work checks. Their maximum
field differences are 6.284e-15 and 4.562e-14. The corrected native water
zero-update test preserves all initial fields exactly and has zero printed
gauge-factor drift across three attempts. Damage factors vary by a ratio
1.001218 with the physical viscous rate term retained. Corrected MPI2 VI fields, true residuals, independent balances and serial
parity pass for water and capillary gas--water. Refined opening studies
remain pending. Fresh paired finite/zero grain direct controls take four
Newton iterations for water and three for gas--water for either compliance.
The confined cell takes two for physical compliance and one for zero. These
measurements establish no general solver improvement. The paired proof is
`provenance/scalar-last-paired-compliance-paper-20261207-r1.json`.
