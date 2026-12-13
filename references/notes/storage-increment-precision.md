# Small-increment storage precision

The former backward-Euler implementation evaluated each reference phase
mass and subtracted its saved value before division by the time step.
Although this is the correct discrete equation, that arithmetic can lose
an increment well above the precision of the displacement coefficients.
The active material now evaluates the same difference by increments.

The production-material probe prescribes a spatially affine displacement
with base strain 1e-12 and a single increment of 1e-12, 1e-14 or 1e-16.
The step is 0.001. Pressure and fracture energy are zero, damage is fixed at
zero or one, and reference solid masses are fixed. The cases include intact
and damaged single-water limits and two compressible fluids with fixed
saturations. The exact finite mineral law gives the reference pore volume
directly as a power of the uniaxial volume ratio, allowing an independent
90-digit mass-increment reference. This is a prescribed material history,
not a solved flow problem or a measured solver residual floor.

| Original evaluation | Relative mass-rate error at strain increment 1e-12 | At 1e-14 | At 1e-16 |
| --- | ---: | ---: | ---: |
| Fully damaged water | 0.0126% | 0.184% | 100% |
| Intact water | 0.510% | 61.3% | 100% |
| Fully damaged gas–water, water row | 0.00745% | 0.0799% | 100% |

At increment 1e-16 the original evaluation reports zero rate in every active
fluid row. The prescribed
displacement coefficient increment is representable. Adding the identity
to its gradient, reconstructing a small pore volume from solid fractions,
and subtracting absolute inventories all offer opportunities for loss of
precision. This experiment establishes a numerical accuracy limit; it does
not determine their separate contributions or prove that this limit causes
the stalled large-domain KGD calculation. Conservation audit thresholds stay
unchanged.

For this scalar reduction, a cancellation-resistant increment identity
using `log1p` and `expm1` agrees with the high-precision reference within
1.17e-14 relative error. That identity is currently a candidate arithmetic
check, not the active material implementation. Its evidence must not be
reported as verification of a general multiphase storage update.

The general replacement evaluates the same mass difference as follows:

1. Retain accepted displacement and damage gradients, mineral logarithmic
   volumes, reference solid masses, damage, and continuous/enriched
   pressure and saturation values as numerical history data. Reconstruct
   the old pressure-coupling coefficients from those values. These are not
   additional physical phases or constitutive variables.
2. Compute the volume-ratio increment from old deformation and the gradient
   increment using the determinant's exact multilinear identity, avoiding
   subtraction of two nearly unit determinants. Recover its logarithmic
   increment using `log1p` for relative volume changes below one half.
   For larger changes, subtract the independently evaluated logarithms.
3. Obtain mineral-volume increments from the difference of the same implicit
   mineral equations. Use `expm1` in the incremental scalar equation and
   retain its implicit AD derivative. Check pressure-connected roots and
   avoid adding a large baseline term back to a small target increment.
   When the absolute mineral logarithms differ by at least 0.125, use
   their difference instead. Both evaluations solve the same mineral law;
   these thresholds select numerical arithmetic, not constitutive branches.
4. Evaluate the reference pore-volume increment from the total and separate
   solid-volume increments. Expand the fluid mass product by differences
   of pore volume, saturation and intrinsic density. Preserve both phase
   masses and all current/reference normalizations.
5. Initialize every numerical history property consistently and retain the
   backward-Euler requirement. Keep stress, energy, pressure equilibrium,
   fractions and reaction/phase-appearance scope unchanged.

All nine original tiny-increment cases now agree with the 90-digit reference
within 3.08e-13 relative error. A separate 3D history changes non-diagonal
deformation, damage and its spatial gradient, both reference solid masses,
capillary pressure, saturation and both fluid densities. Independent
bracketed roots and ordinary full mass differences agree within 2.78e-15.
The fifteen material cases pass. Coupled intrinsic and printed-benchmark
Jacobians remain below 2.14e-8 and 5.59e-7; a transient constitutive matrix
with active damage and both enriched fields gives 6.30e-8.

Fresh four-step water and gas-water fracture smoke runs pass complete phase
and cell mass ledgers: maximum cell defects are 2.43e-13 and 4.23e-14.
The weighted-source auditor reads their independent solid velocities and
checks the backward-Euler kinematic relation within 1.4e-18. The old
single-owner audit attempt and an incorrect report label are preserved in
the source/correction archive; neither failure is a physical mass defect.
A condensed-velocity control retains its prior numerical balances.
The parent EG/entropy-viscosity core flood also passes at 16, 32 and 64
cells. Saturation L1 errors are 0.0537636, 0.0302795 and 0.0170111. Both
phase ledgers and the independent accepted-state entropy-coefficient
reconstruction pass on the new library.

The numerical history layout has changed. Older native checkpoints lack
these stateful properties; MOOSE requires an exact property-set match.
Use fresh initialization or a separately verified primary-field transfer
that initializes the new history consistently. Existing frozen-cohort jobs
remain preserved. A new coupled KGD control must still test whether improved
arithmetic changes convergence; the arithmetic probe does not establish
that causal result or reproduce a fracture benchmark.

Sources: `measure_small_increment_storage.py`,
`storage-small-increment-original.json`, and
`storage-small-increment-scalar-identity.json` under the active validation
tree.

## Large finite changes

The initial general increment evaluation fails a prescribed isotropic
compression to stretch 1e-6 with positive pore fraction 0.98945. This is
an extreme arithmetic test, with pressure approximately 1e23 in the
fixture's units, rather than a fracture loading case. The relative volume
increment can round to minus one despite a positive current determinant.
Also, the incremental mineral equation can subtract nearly equal large
terms when its logarithmic-volume change is large and negative. The
original failed execution is retained in
`finite-storage-compression-original.json`.

Selecting the equivalent absolute logarithmic evaluation for large changes
removes that failure. All three prescribed compression cases pass, with
maximum relative phase mass-rate error 7.28e-11 against independently
evaluated 90-digit mineral roots and fluid masses. The nine tiny-increment
cases retain errors below 3.08e-13, and the ordinary 3D history retains its
2.78e-15 absolute defect. The coupled damage/storage Jacobian gives 6.30e-8;
a separate pressure-ramp matrix gives 1.78e-7. These matrices test derivatives,
not physical convergence of their deliberately limited nonlinear solves.
Evidence is recorded separately under `finite-storage-compression-wide`,
`storage-small-increment-wide`, `storage-wide-general-history`,
`storage-wide-damage-jacobian` and `storage-wide-pressure-ramp-jacobian`.

The running coupled KGD control continues on its frozen earlier library.
These arithmetic checks neither change that execution nor establish that
storage accuracy caused its previous nonlinear stall.

## Native restart and accepted entropy data

A same-library native checkpoint test splits the four-step gas-water
fracture smoke run after its second accepted step. Initial conditions are
removed when loading saved fields, including the inline initial saturation.
MOOSE correctly rejects a restart input that retains that fresh-start
condition; the rejected input and log are preserved separately.

The first valid restart reproduces all physical fields and the viscosity
in this fixture, but recomputes the entropy-residual diagnostic during
initialization, changing it by0.00956056 at the restart frame. The viscosity
agreement in this case does not establish correct restoration for every
detector regime. Native initialization now retains the saved accepted
viscosity and its diagnostic fields. Subsequent accepted steps prepare the
next coefficient using the original detector equations.

The corrected native restart matches every saved nodal, elemental and
scalar output of the uninterrupted run within1.74e-18. Both actual worker
library mappings are recorded, and the source checkpoint remains unchanged.
The fresh gas-water baseline passes the independent full phase/cell ledger
and reproduces every saved output of the prior evaluator exactly. These
checks cover a same-library four-step gas-water smoke run, not older
incompatible checkpoint layouts, recovery after failure, or full fracture
convergence. Evidence: `storage-native-restart-preserved-entropy.json`,
`entropy-restart-fracture-mass.json`, and
`entropy-restart-fresh-baseline-comparison.json`.

The old-arithmetic R400 numerical control was intentionally retired at its
last accepted volume0.007 after a verified preservation of its fields,
native checkpoints, inputs, logs and loaded library bindings. The accepted
prefix passes the complete mass/work audit, with global defect9.21e-13
and maximum cell-rate defect9.24e-10; every saved volume/face/corner pore
sample is positive, minimum0.00360219. Its MPI return code1 reflects the
intentional termination and is not a solver-reported convergence failure.
The replacement storage control had already completed0.01 and continued
beyond0.026. This scheduling decision does not identify the cause of the
older nonlinear stall. The advancing toughness control remains live.
See the separately bound retirement receipt and preserved archive manifest.
